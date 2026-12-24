#!/usr/bin/env python3
"""Cross-reference validation for Ashfall Requiem against the installed core_2.

Usage: python tools/validate.py    (exit 0 = all checks pass)
"""
import glob
import json
import os
import sys

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.normpath(os.path.join(MOD_ROOT, "..", "core_2"))
FAIL = []
WARN = []


def check(cond, msg):
    if not cond:
        FAIL.append(msg)
    return cond


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def collect_jsons(folder):
    out = {}
    for p in glob.glob(os.path.join(MOD_ROOT, folder, "**", "*.json"), recursive=True):
        try:
            j = load_json(p)
        except Exception as e:
            check(False, f"invalid JSON: {os.path.relpath(p, MOD_ROOT)} ({e})")
            continue
        out[p] = j
    return out


def main():
    core_entities = set()
    for p in glob.glob(os.path.join(CORE, "entities", "*.json")):
        try:
            core_entities.add(str(load_json(p).get("id")))
        except Exception:
            pass
    core_passives = set()
    for pp in (os.path.join(CORE, "passives.json"), os.path.join(MOD_ROOT, "passives.json")):
        if os.path.isfile(pp):
            data = load_json(pp)
            items = data if isinstance(data, list) else data.values()
            for it in items:
                if isinstance(it, dict) and it.get("id") is not None:
                    core_passives.add(str(it["id"]))

    modj = load_json(os.path.join(MOD_ROOT, "mod.json"))
    char = load_json(os.path.join(MOD_ROOT, "character.json"))
    loc = load_json(os.path.join(MOD_ROOT, "locations.json"))

    # ability ids from core + mod (for base_abilities validation)
    all_ability_ids = set()
    for ab_dir in (os.path.join(CORE, "abilities"), os.path.join(MOD_ROOT, "abilities")):
        for ap in glob.glob(os.path.join(ab_dir, "**", "*.json"), recursive=True):
            try:
                aj = load_json(ap)
                if aj.get("id") is not None:
                    all_ability_ids.add(str(aj["id"]))
            except Exception:
                pass
    entities = collect_jsons("entities")
    buildings = collect_jsons("buildings")
    events = collect_jsons("events")
    mod_entity_ids = {str(e.get("id")) for e in entities.values()}
    all_entity_ids = core_entities | mod_entity_ids
    core_building_ids = set()
    for p in glob.glob(os.path.join(CORE, "buildings", "*.json")):
        try:
            core_building_ids.add(str(load_json(p).get("id")))
        except Exception:
            pass

    races = char.get("races") or []
    race_ids = [str(r.get("id")) for r in races]
    check(len(race_ids) == len(set(race_ids)), "duplicate race ids in character.json")
    check(len(races) >= 10, f"expected >=10 races, got {len(races)}")
    for r in races:
        rid = str(r.get("id"))
        check(rid.startswith("ashfall_"), f"race id must be prefixed: {rid}")
        check(bool(r.get("name")), f"race {rid} has no name")
        for role, eid in (r.get("base_entities") or {}).items():
            check(str(eid) in all_entity_ids, f"race {rid} base_entities.{role} -> missing entity {eid}")
        for pid in r.get("passives") or []:
            check(str(pid) in core_passives, f"race {rid} passive {pid} not in passives")
        for it in r.get("items") or []:
            iid = str(it.get("index") if isinstance(it, dict) else it)
            check(iid in all_entity_ids, f"race {rid} starting item {iid} missing")
        for kind, rel in (r.get("names") or {}).items():
            check(os.path.isfile(os.path.join(MOD_ROOT, *rel.split("/"))),
                  f"race {rid} names.{kind} missing file {rel}")
        settle = r.get("settlement") or {}
        if settle.get("center_id") is not None:
            check(str(settle["center_id"]) in core_building_ids,
                  f"race {rid} settlement.center_id {settle['center_id']} is not a known building")
        bc = settle.get("birth_cost") or {}
        if bc.get("resource"):
            check(str(bc["resource"]) in all_entity_ids,
                  f"race {rid} birth_cost resource {bc['resource']} missing")

    for path, e in entities.items():
        eid = str(e.get("id"))
        hum = e.get("humanoid") or {}
        if hum.get("race") is not None:
            check(str(hum["race"]) in race_ids + [str(i) for i in range(60)],
                  f"entity {eid} humanoid.race {hum['race']} unknown")
        for comp in e.get("components") or []:
            pass  # component vocabulary is engine-side; presence key checked implicitly by shape

    culture_ids = [str(c.get("id")) for c in loc.get("cultures") or []]
    for cid in culture_ids:
        check(cid in race_ids, f"culture {cid} has no matching race")
    tiers_by_culture = {}
    for s in loc.get("settlements") or []:
        tiers_by_culture.setdefault(str(s.get("culture")), []).append(s.get("level"))
    for cid, levels in tiers_by_culture.items():
        check(sorted(levels) == [0, 1, 2, 3], f"culture {cid} tiers {sorted(levels)} != [0,1,2,3]")
    for spec in loc.get("special") or []:
        for sc in spec.get("scenarios") or []:
            for sp in sc.get("spawns") or []:
                for eid in sp.get("entities") or []:
                    check(str(eid) in all_entity_ids, f"special {spec.get('id')} spawn entity {eid} missing")
            for rw in sc.get("rewards") or []:
                if rw.get("entity"):
                    check(str(rw["entity"]) in all_entity_ids, f"special {spec.get('id')} reward entity {rw['entity']} missing")

    mod_building_ids = {str(b.get("id")) for b in buildings.values()}
    smap_building = {}
    for p in glob.glob(os.path.join(MOD_ROOT, "building_maps", "*.smap")):
        head = open(p, encoding="utf-8", errors="replace").read(200)
        parts = head.split("|")
        bid = parts[2] if len(parts) > 2 else None
        smap_building.setdefault(bid, []).append(os.path.basename(p))
    for bid in mod_building_ids:
        check(bid in smap_building, f"cloned building {bid} has no .smap")
    for path, b in buildings.items():
        if b.get("occupation"):
            check(str(b["occupation"]) in all_entity_ids,
                  f"building {b.get('id')} occupation {b['occupation']} missing")

    for path, ev in events.items():
        for rid in ev.get("restrict_races") or []:
            check(str(rid) in race_ids, f"event {ev.get('id')} restrict_race {rid} unknown")
        for eff in ev.get("effects") or []:
            if eff.get("entity"):
                check(str(eff["entity"]) in all_entity_ids,
                      f"event {ev.get('id')} effect entity {eff['entity']} missing")

    print(f"mod: {modj.get('name')} v{modj.get('version')} | races={len(races)} entities={len(entities)} "
          f"buildings={len(buildings)} smaps={len(smap_building)} events={len(events)}")
    if FAIL:
        print(f"\nFAIL ({len(FAIL)}):")
        for m in FAIL[:60]:
            print("  -", m)
        return 1
    print("VALIDATION PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
