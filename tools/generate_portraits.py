#!/usr/bin/env python3
"""Build the mod's portraits/restrictions.json.

For every Ashfall race we clone the base race's portrait allowances:
each restriction entry whose `races` list contains the base race id gets a
duplicate entry with the ashfall race id appended/inserted, so portraits
(body, faces, hair, clothes) exist for the new race in the character editor.
Also registers a color group per faction (skin/hair/clothes palettes) so the
cloned parts can use the same palettes as the base race.
"""
import json
import os
from collections import Counter

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.normpath(os.path.join(MOD_ROOT, "..", "core_2"))
PREFIX = "ashfall"

# faction key -> base race id (same mapping as generate.py)
FACTIONS = {
    "imperium": "0",
    "mechanicus": "1",
    "orks": "8",
    "aeldari": "2",
    "necrons": "17",
    "votann": "1",
    "genestealer": "6",
    "chaos": "0",
    "tau": "0",
    "tyranids": "31",  # gnoll body as the playable stand-in
}


def main():
    path = os.path.join(CORE, "portraits", "restrictions.json")
    data = json.load(open(path, encoding="utf-8"))
    colors = data.get("colors") or {}
    restrictions = data.get("restrictions") or {}

    new_colors = dict(colors)
    new_rest = dict(restrictions)
    stats = Counter()

    # color groups for the new races: reference the base race palettes so
    # body/clothes parts cloned from that race tint correctly.
    color_alias = {}
    for faction, base in FACTIONS.items():
        rid = f"{PREFIX}_{faction}"
        for name, val in colors.items():
            # alias e.g. human_skin -> ashfall_imperium_skin
            if name.startswith(tuple(colors)):
                pass
        # find palettes used by the base race entries
    # simpler: collect palettes referenced by entries containing the base race
    used = set()
    for k, entries in restrictions.items():
        if not isinstance(entries, list):
            continue
        for e in entries:
            if not isinstance(e, dict):
                continue
            if any(str(r) in FACTIONS.values() for r in e.get("races", []) if isinstance(e, dict)):
                pass
    # build map: base race -> palette names referenced in its entries
    base_ids = set(FACTIONS.values())
    palettes_by_base = {b: set() for b in base_ids}
    for k, entries in restrictions.items():
        if not isinstance(entries, list):
            continue
        for e in entries:
            if not isinstance(e, dict):
                continue
            rs = e.get("races") or []
            pal = e.get("colors")
            if not pal or not isinstance(pal, str):
                continue
            for b in base_ids:
                if str(b) in [str(x) for x in rs]:
                    palettes_by_base[b].add(pal)

    for b, pals in palettes_by_base.items():
        for p in pals:
            if p in colors and p not in new_colors:
                new_colors[p] = colors[p]

    # duplicate restrictions for each ashfall race
    def clone_entries(entries, new_rid):
        out = []
        for e in entries:
            if isinstance(e, dict):
                e2 = dict(e)
                rs = e2.get("races")
                if isinstance(rs, list):
                    if new_rid in rs:
                        out.append(e2)
                        continue
                    # keep original (base race keeps its parts) and add new race ref
                    e2["races"] = [str(x) for x in rs] + [new_rid]
                elif "entities" in e2 or "ages" in e2:
                    out.append(e2)
                    continue
                else:
                    e2["races"] = [new_rid]
            else:
                e2 = e
            out.append(e2)
        return out

    for k, entries in list(restrictions.items()):
        if not isinstance(entries, list):
            continue
        for faction, base in FACTIONS.items():
            new_rid = f"{PREFIX}_{faction}"
            touched = False
            for e in entries:
                if isinstance(e, dict):
                    rs = [str(x) for x in (e.get("races") or [])]
                    if base in rs:
                        touched = True
            if not touched:
                continue
            new_key = f"{k}__{new_rid}" if new_rid not in k else k
            if new_key in new_rest:
                continue
            new_rest[new_key] = clone_entries(entries, new_rid)
            stats["parts"] += 1

    out = {"colors": new_colors, "restrictions": new_rest}
    dest = os.path.join(MOD_ROOT, "portraits", "restrictions.json")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("colors:", len(new_colors), "restrictions:", len(new_rest), "| cloned part groups:", stats["parts"])
    print("wrote", dest)


if __name__ == "__main__":
    main()
