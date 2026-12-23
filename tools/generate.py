#!/usr/bin/env python3
"""Ashfall Requiem generator: clones core_2 content into this mod with translated IDs.

Run from anywhere:  python tools/generate.py
Reads:  ../core_2 (sibling mod folder)
Writes: this mod's character.json / locations.json / entities / buildings /
        building_maps / events / npc (tools and docs are preserved).
"""
import copy
import glob
import json
import os
import shutil
import sys

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.normpath(os.path.join(MOD_ROOT, "..", "core_2"))
PREFIX = "ashfall"
ROLES = ["adult", "child", "leader", "recruit", "rebel", "adventurer"]


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")


# key, race display name, source race id in core_2, entity source race (fallback)
FACTIONS = [
    dict(key="imperium", race_name="Imperial", culture="imperial", source="0",
         tags=["1", "9"], stat_delta={}, entity_delta={}, health_mult=1.0,
         spawn=0.7, war=["conquest", "ride_for_wealth"],
         aggression_default=False,
         aggression={"chaos": True, "necrons": True, "tyranids": True, "genestealer": True, "orks": True},
         tiers=[("Hive Ruins", "Ruins of {}"), ("Frontier Settlement", "{} Frontier"),
                ("Governorial Town", "{}"), ("Hive City", "{} Hive")],
         biomes=["grasslands"], difficulty=2, image=148, size=3, color=[210, 180, 90],
         building_prefix="Imperial", orphan="of Ashfall",
         description="Subjects of the Emperor on Ashfall Prime: soldiers, bureaucrats and pilgrims clinging to the last hive cities while the warp storm cuts them off from Terra. All Statistics +1.",
         role_names={"adult": "Imperial Citizen", "leader": "Imperial Castellan", "recruit": "Imperial Guardsman"},
         extra_male=["Severin", "Cassian", "Rurik", "Dorian"], extra_female=["Mira", "Sable", "Odette", "Vera"],
         event=("Tithe Muster", "Regiments muster in the square as the Administratum demands its tithe of men and materiel.", "A tithe muster gathers volunteers in the settlement."),
         event2=("Hive Harvest Boom", "The hive's forges run night and day to meet the tithe; every guild swears it is a miracle.", "The hive works at full tilt, and production surges.", 1.3)),
    dict(key="mechanicus", race_name="Mechanicus Adept", culture="mechanicus", source="1",
         tags=["6", "9", "32"], stat_delta={"intelligence": 1}, entity_delta={"intelligence": 3}, health_mult=1.0,
         spawn=0.35, war=["ride_for_wealth"],
         aggression_default=False,
         aggression={"necrons": True, "chaos": True, "tyranids": True, "orks": True},
         tiers=[("Forge Ruins", "Ruins of {}"), ("Forge Shrine", "{} Forge"), ("Manufactorum", "{} Manufactorum"),
                ("Forge World Enclave", "{} Prime")],
         biomes=["mountain", "high_mountain"], difficulty=3, image=180, size=2, color=[200, 120, 40],
         building_prefix="Forge", orphan="of the Machine",
         description="Priests of the Omnissiah who carve manufactorums into the mountains of Ashfall. Half flesh, half augmetic, they trade machine-lore for plasteel and keep the old workings grinding. Endurance +2, Willpower +2, Intelligence +1.",
         role_names={"adult": "Tech-Adept", "leader": "Dominus", "recruit": "Skitarii"},
         extra_male=["Zeta-9", "Kappa", "Ohm-7", "Numeri"], extra_female=["Zeta-9", "Kappa", "Ohm-7", "Numeri"],
         event=("Machine Blessing", "The priesthood blesses the manufactorum engines; every piston must sing before the tithe is met.", "Tech-priests consecrate the settlement's engines with chant and incense."),
         event2=("Canticle of Efficiency", "The priesthood recites the Canticle of Efficiency and the manufactorum answers in perfect, tireless rhythm.", "The manufactorum's output rises as the machine-spirits sing.", 1.35)),
    dict(key="orks", race_name="Ork", culture="ork", source="8",
         tags=["9", "12", "26"], stat_delta={}, entity_delta={}, health_mult=1.2,
         spawn=0.8, war=["conquest", "ride_for_wealth"],
         aggression_default=True, aggression={},
         tiers=[("Scrap Ruins", "{} Ruins"), ("Warboss Camp", "{} Camp"), ("Fortress", "{} Fortress"),
                ("Waaagh! Citadel", "{} Citadel")],
         biomes=["low_mountain", "grasslands"], difficulty=2, image=300, size=3, color=[90, 170, 60],
         building_prefix="Ork", orphan="da Ashfall",
         description="Ashfall's Orks multiply in the scrap wastes, paint their war machines skull-white and wait for a bad moon to call the Waaagh!. Endurance +2, Strength +2.",
         role_names={"adult": "Ork Boy", "leader": "Warboss", "recruit": "Ork Raider"},
         extra_male=["Ghaz", "Mork", "Uzgash", "Bazdak", "Krogg"], extra_female=["Ghaz", "Mork", "Uzgash", "Bazdak", "Krogg"],
         event=("Waaagh! Drumming", "War drums beat day and night: the boyz are gathering for a proper fight.", "A Waaagh! warband assembles in the settlement."),
         event2=("Scrap Frenzy", "Somebody found a whole wreck. The boyz are tearing it into choppas at a frightening pace.", "The camp works in a frenzy of scrap and sparks.", 1.4)),
    dict(key="aeldari", race_name="Aeldari", culture="aeldari", source="2",
         tags=["7", "9"], stat_delta={}, entity_delta={}, health_mult=0.95,
         spawn=0.25, war=["conquest"],
         aggression_default=False,
         aggression={"chaos": True, "necrons": True, "tyranids": True, "orks": True},
         tiers=[("Broken Webway Gate", "Ruins of {}"), ("Watchpost", "{} Watch"), ("Craftworld Shrine", "Shrine of {}"),
                ("Craftworld Heart", "{}")],
         biomes=["forest"], difficulty=4, image=149, size=2, color=[120, 200, 220],
         building_prefix="Aeldari", orphan="of the Webway",
         description="A splinter Craftworld drifted too close to Ashfall when the storm closed. Its kin watch the webway gates and prune the timeline with surgical cruelty. Dexterity +2, Intelligence +2.",
         role_names={"adult": "Aeldari Guardian", "leader": "Farseer", "recruit": "Aeldari Warhost"},
         extra_male=["Kael", "Thandor", "Illyan", "Sarath"], extra_female=["Lia", "Saer", "Nerys", "Talya"],
         event=("The Seer Wakes", "The Farseer has dreamed of fire coming to Ashfall. Her kin take up their spears.", "An Aeldari seer rallies defenders in the settlement."),
         event2=("Webway Resonance", "The gate hums with old power; the seers channel it into the craftworld's quiet workshops.", "The craftworld's works resonate with webway power.", 1.25)),
    dict(key="necrons", race_name="Necron", culture="necron", source="17",
         tags=["20", "4"], stat_delta={}, entity_delta={"strength": 4, "endurance": 4}, health_mult=1.1,
         spawn=0.5, war=["soul_harvest"],
         aggression_default=True, aggression={},
         tiers=[("Silent Tomb", "Tomb of {}"), ("Tomb Outpost", "{} Outpost"), ("Necropolis", "Necropolis of {}"),
                ("Crownworld", "{} Crown")],
         biomes=["desert", "mountain"], difficulty=5, image=154, size=3, color=[120, 160, 140],
         building_prefix="Necron", orphan="the Silent",
         description="Ancient machines of living metal sleeping beneath Ashfall's deserts. When the tomb wakes, the harvest begins and the galaxy is presumed absent. Undead: healed by death, immune to fear.",
         role_names={"adult": "Necron Warrior", "child": "Necron Warrior", "leader": "Overlord", "recruit": "Necron Flayed One"},
         extra_male=["Zahndrekh", "Obyron", "Trazyn", "Nemesor"], extra_female=["Zahndrekh", "Obyron", "Trazyn", "Nemesor"],
         event=("The Tomb Wakes", "Gravimetric tremors shatter the desert floor. The silent legion rises to repossess its world.", "A Necron tomb opens and its warriors march."),
         event2=("Tomb Awakening", "The tomb's reactors spin up and the silent forges begin to shape living metal once more.", "The tomb's forges wake and begin to shape living metal.", 1.4)),
    dict(key="votann", race_name="Kin (Votann)", culture="votann", source="1",
         tags=["6", "9"], stat_delta={}, entity_delta={"endurance": 2}, health_mult=1.05,
         spawn=0.35, war=["ride_for_wealth"],
         aggression_default=False,
         aggression={"orks": True, "tyranids": True, "chaos": True},
         tiers=[("Abandoned Hold", "Ruins of {}"), ("Kin Hold", "{} Hold"), ("Trade Keep", "{} Exchange"),
                ("Great Hold", "{} Ancestral")],
         biomes=["mountain", "high_mountain", "hills"], difficulty=3, image=183, size=2, color=[220, 160, 60],
         building_prefix="Votann", orphan="Kinborn",
         description="The Leagues of Votann cloned miners who hold Ashfall's richest seams and answer only to their Ancestors. Stone, grudges and very good rifles. Endurance +2, Willpower +2.",
         role_names={"adult": "Kin Miner", "leader": "Kâhl", "recruit": "Kin Warrior"},
         extra_male=["Borund", "Durgan", "Hewas", "Uthar"], extra_female=["Borund", "Durgan", "Hewas", "Mira"],
         event=("Grudge Reckoning", "The Ancestors demand a debt be settled. Every Kin takes up hammer and bolter.", "Kin warriors muster to settle an old grudge."),
         event2=("Ancestral Yield", "The Ancestors judge the hold worthy: a rich seam opens and the Kin work it without rest.", "The hold strikes a rich seam and every anvil rings.", 1.35)),
    dict(key="genestealer", race_name="Genestealer Hybrid", culture="genestealer", source="6",
         tags=["23", "38", "4", "17"], stat_delta={}, entity_delta={"dexterity": 2}, health_mult=1.0,
         spawn=0.45, war=["conquest"],
         aggression_default=False, aggression={},
         tiers=[("Empty Hive Level", "Ruins of {}"), ("Infested Block", "{} Block"), ("Cult Stronghold", "{} Ascendant"),
                ("Patriarch Throne", "Throne of {}")],
         biomes=["grasslands", "swamp"], difficulty=3, image=185, size=3, color=[170, 80, 160],
         building_prefix="Cult", orphan="the Fourth Chalice",
         description="A mining cult that worships the Star Children and infects Ashfall block by block. The Patriarch dreams of the Day of Ascension while the Imperium dithers. Undead by the hunger of the hive, mutant by birth.",
         role_names={"adult": "Cult Neophyte", "child": "Cult Neophyte", "leader": "Patriarch", "recruit": "Aberrant"},
         extra_male=["Vellan", "Gorath", "Milo", "Sask"], extra_female=["Vella", "Gora", "Mila", "Saska"],
         event=("The Day of Ascension", "Bells ring for the Star Children beneath the floor plates. The whole block rises as one.", "The cult reveals itself and seizes the streets."),
         event2=("Cult Infiltration", "New converts fill the block's workshops, and the Patriarch's children work with feverish devotion.", "The cult's workshops swell with new converts.", 1.3)),
    dict(key="chaos", race_name="Chaos Renegade", culture="chaos", source="0",
         tags=["1", "9", "17"], stat_delta={"strength": 1, "willpower": 1}, entity_delta={"strength": 2, "willpower": 2}, health_mult=1.05,
         spawn=0.5, war=["conquest", "soul_harvest"],
         aggression_default=True, aggression={"genestealer": False},
         tiers=[("Burned Chapel", "Ruins of {}"), ("Renegade Camp", "{} Camp"), ("Warband Stronghold", "{} Slaughterhold"),
                ("Daemonic Citadel", "{} Throne")],
         biomes=["desert", "forest", "swamp"], difficulty=4, image=303, size=3, color=[190, 50, 50],
         building_prefix="Chaos", orphan="the Marked",
         description="Ashfall's governor sold the planet to the Dark Gods for one more decade of life. His renegade regiments now tithe in blood and souls. Strength +3, Willpower +3.",
         role_names={"adult": "Renegade Militia", "leader": "Chaos Lord", "recruit": "Cultist Warband"},
         extra_male=["Vargh", "Mordecai", "Skar", "Haveloc"], extra_female=["Mora", "Sekh", "Vex", "Havoc"],
         event=("Blood Tithe", "The warband drags its tithe of skulls to the altar. The gods are watching, and hungry.", "A Chaos warband gathers for a blood tithe."),
         event2=("Warp Surge", "The veil thins over the altar; the warband's smiths work with daemonic speed and daemonic hunger.", "Warp energy floods the warband's forges.", 1.35)),
    dict(key="tau", race_name="Tau", culture="tau", source="0",
         tags=["1", "9"], stat_delta={"intelligence": 1, "dexterity": 1}, entity_delta={"intelligence": 2, "dexterity": 2}, health_mult=0.9,
         spawn=0.3, war=["conquest"],
         aggression_default=False,
         aggression={"chaos": True, "orks": True, "necrons": True, "tyranids": True},
         tiers=[("Burned Colony", "Ruins of {}"), ("Tau Colony", "{} Colony"), ("Sept Outpost", "{} Sept"),
                ("Tau Enclave Capital", "{} Enclave")],
         biomes=["grasslands", "savanna", "desert"], difficulty=2, image=173, size=2, color=[90, 160, 200],
         building_prefix="Tau", orphan="of the Greater Good",
         description="A colony fleet of the T'au Empire, stranded when the warp storm closed. The Ethereals preach the Greater Good; the Fire Caste keeps its pulse rifles oiled. Intelligence +2, Dexterity +2.",
         role_names={"adult": "Tau Colonist", "leader": "Ethereal", "recruit": "Fire Warrior"},
         extra_male=["Shas'la", "Por'ui", "Fio", "Kor"], extra_female=["Shas'ui", "Por", "Fio", "Kor"],
         event=("Greater Good Muster", "The colony musters its Fire Warriors to defend the Greater Good against the dark.", "Tau Fire Warriors muster in the colony."),
         event2=("Greater Good Drive", "The Ethereals call for a season of devotion, and the colony answers with tireless, cheerful labour.", "The colony labours in a wave of devotion to the Greater Good.", 1.3)),
    dict(key="tyranids", race_name="Tyranid", culture=None, source="20", entity_source="31",
         tags=["9", "18"], stat_delta={}, entity_delta={"strength": 5, "endurance": 5, "dexterity": 2}, health_mult=1.4,
         spawn=0.0, war=[], aggression_default=None, aggression={},
         tiers=[], biomes=["forest", "swamp", "grasslands"], difficulty=6, image=185, size=4, color=[200, 100, 160],
         building_prefix="Tyranid", orphan="the Swarm",
         description="The ravening shadow. Bioforms adapted from Ashfall's own predators by the Hive Mind's hunger: fast, countless and hungry. Strength +5, Endurance +5, Dexterity +2. No cities survive them.",
         role_names={"adult": "Tyranid Warrior", "leader": "Hive Tyrant", "recruit": "Termagant Brood"},
         extra_male=["Gaunt"], extra_female=["Gaunt"],
         event=("Hive Fleet Tendril", "Chitin spires erupt overnight. The swarm does not negotiate; it consumes.", "A Tyranid swarm breaks the surface."),
         event2=("Biomass Bloom", "The hive mind floods the region with feeder organisms; the land itself is being digested.", "The swarm feeds and the region's biomass surges.", 0.7)),
]

FACTION_BY_KEY = {f["key"]: f for f in FACTIONS}


def race_id(f):
    return f"{PREFIX}_{f['key']}"


def build_indexes():
    races = {str(r["id"]): r for r in load_json(os.path.join(CORE, "character.json"))["races"]}
    entities = {}
    for path in glob.glob(os.path.join(CORE, "entities", "*.json")):
        try:
            e = load_json(path)
        except Exception:
            continue
        entities[str(e.get("id"))] = (path, e)
    buildings = []
    for path in glob.glob(os.path.join(CORE, "buildings", "*.json")):
        try:
            buildings.append((path, load_json(path)))
        except Exception:
            continue
    smaps = glob.glob(os.path.join(CORE, "building_maps", "*.smap"))
    locations = load_json(os.path.join(CORE, "locations.json"))
    return races, entities, buildings, smaps, locations


def shift_ranges(stats, delta):
    out = {}
    for k, v in (stats or {}).items():
        if isinstance(v, list) and len(v) == 2:
            d = delta.get(k, 0)
            out[k] = [v[0] + d, v[1] + d]
        else:
            out[k] = v
    return out


def clone_entity(src, f, role, new_id):
    e = copy.deepcopy(src)
    e["id"] = new_id
    e["name"] = f["role_names"].get(role, f"{f['race_name']} {role.title()}")
    if "humanoid" in e and isinstance(e["humanoid"], dict):
        e["humanoid"]["race"] = race_id(f)
    if "tags" in e:
        e["tags"] = list(f["tags"])
    ai = e.get("artificial_intelligence")
    if isinstance(ai, dict):
        ai["allies"] = list(f["tags"])
        ai["enemies"] = []
    if isinstance(e.get("health"), (int, float)):
        e["health"] = int(round(e["health"] * f["health_mult"]))
    if isinstance(e.get("statistics"), dict):
        e["statistics"] = shift_ranges(e["statistics"], f["entity_delta"])
    glyph = e.get("glyph")
    if isinstance(glyph, dict):
        for fr in glyph.get("frames") or []:
            if isinstance(fr, dict):
                fr["color"] = list(f["color"])
    if "minimap_pixel" in e:
        e["minimap_pixel"] = list(f["color"])
    e["description"] = f"{f['race_name']} of Ashfall Prime (Ashfall Requiem)."
    return e


def main():
    races, entities, buildings, smaps, locations = build_indexes()
    smap_by_building = {}
    for p in smaps:
        base = os.path.basename(p)
        if base.endswith(".smap") and "_" in base:
            bid = base[:-5].rsplit("_", 1)[-1]
            smap_by_building.setdefault(bid, []).append(p)

    # clean generated areas
    for sub in ["entities", "buildings", "building_maps", "events", "npc"]:
        target = os.path.join(MOD_ROOT, sub)
        if os.path.isdir(target):
            shutil.rmtree(target)
        os.makedirs(target)

    out_races = []
    out_cultures = []
    out_settlements = []
    out_specials = []
    stats = {"entities": 0, "buildings": 0, "smaps": 0, "events": 0, "names": 0}
    id_by_key = {f["key"]: race_id(f) for f in FACTIONS}

    for f in FACTIONS:
        src_race = races[f["source"]]
        ent_src_id = f.get("entity_source", f["source"])
        ent_src = races[ent_src_id]
        base_map = {}
        src_base = ent_src.get("base_entities") or {}
        for role in ROLES:
            src_eid = src_base.get(role) or src_base.get("adult")
            if src_eid is None or str(src_eid) not in entities:
                continue
            new_id = f"{race_id(f)}_{role}"
            e = clone_entity(entities[str(src_eid)][1], f, role, new_id)
            dump_json(os.path.join(MOD_ROOT, "entities", f"{new_id}.json"), e)
            base_map[role] = new_id
            stats["entities"] += 1

        # names files (clone every path the source race declares)
        new_names = {}
        for kind, rel in (ent_src.get("names") or {}).items():
            src_path = os.path.join(CORE, *rel.split("/"))
            if not os.path.isfile(src_path):
                continue
            subdir = os.path.dirname(rel)
            base = os.path.basename(rel)
            dest_rel = os.path.join(subdir, f"{PREFIX}_{f['key']}_{base}").replace(os.sep, "/")
            dest_path = os.path.join(MOD_ROOT, *dest_rel.split("/"))
            os.makedirs(os.path.dirname(dest_path), exist_ok=True)
            text = open(src_path, encoding="utf-8", errors="replace").read()
            if base.endswith(".txt"):
                extra = f["extra_male"] if "male" in base else f["extra_female"]
                text = "\n".join(extra) + "\n" + text
            with open(dest_path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            new_names[kind] = dest_rel
            stats["names"] += 1

        # race entry
        r = copy.deepcopy(src_race)
        r["id"] = race_id(f)
        r["name"] = f["race_name"]
        r["description"] = f["description"]
        r["tags"] = list(f["tags"])
        r["playable"] = True
        r["items"] = []
        r["recipes"] = []
        r.pop("subraces", None)
        r.pop("options", None)
        r.pop("courting", None)
        r.pop("trade_restrictions", None)
        if new_names:
            r["names"] = new_names
        else:
            r.pop("names", None)
        st = copy.deepcopy(src_race.get("statistics") or {})
        for k, v in f["stat_delta"].items():
            st[k] = st.get(k, 0) + v
        if st:
            r["statistics"] = st
        else:
            r.pop("statistics", None)
        if f["key"] == "tyranids":
            r["ages"] = {"adult": 5, "child": 1, "elder": 10}
        if f.get("passives") is not None:
            r["passives"] = list(f["passives"])
        # state crests: fresh ids, same images as source
        if r.get("state_crests"):
            for i, c in enumerate(r["state_crests"]):
                c["id"] = f"{race_id(f)}_crest_{i}"
        r["orphan_surname"] = f["orphan"]
        if base_map:
            r["base_entities"] = base_map
        # settlement profile (civilizations only)
        if f["culture"] is None:
            r.pop("settlement", None)
        elif src_race.get("settlement"):
            s = copy.deepcopy(src_race["settlement"])
            s["start_spawn_rate"] = f["spawn"]
            if f["war"]:
                s["war_causes"] = list(f["war"])
            agg = {id_by_key[f["key"]]: False}
            for k, v in f["aggression"].items():
                agg[id_by_key[k]] = v
            s["aggression_per_race"] = agg
            if f["aggression_default"] is None:
                s.pop("aggression_default", None)
            else:
                s["aggression_default"] = bool(f["aggression_default"])
            r["settlement"] = s
        out_races.append(r)

        if f["culture"] is None:
            continue
        out_cultures.append({"id": race_id(f), "name": f["culture"]})
        # settlement tiers cloned from source culture
        src_tiers = [s for s in locations["settlements"] if str(s.get("culture")) == f["source"]]
        src_tiers.sort(key=lambda s: s.get("level", 0))
        for i, tier in enumerate(src_tiers[:4]):
            t = copy.deepcopy(tier)
            t["culture"] = race_id(f)
            if i < len(f["tiers"]):
                t["name"], t["full_name"] = f["tiers"][i]
            if i == 1 and "biomes" not in t:
                t["biomes"] = list(f["biomes"])
            out_settlements.append(t)

        # cloned buildings of the source race (one smap each)
        adult_id = base_map.get("adult")
        for bpath, b in buildings:
            if str(b.get("race")) != f["source"]:
                continue
            old_id = str(b.get("id"))
            cand = sorted(smap_by_building.get(old_id, []))
            if not cand:
                continue
            nb = copy.deepcopy(b)
            new_bid = f"{race_id(f)}_bld_{old_id}"
            nb["id"] = new_bid
            nb["race"] = race_id(f)
            nb["name"] = f"{f['building_prefix']} {b.get('name', '')}".strip()
            if adult_id:
                nb["occupation"] = adult_id
            nb.pop("occupation_per_race", None)
            # NOTE: building loader keys by filename stem == internal id (template pattern);
            # a "<Name>_<id>.json" name registers under the first token and lookups fail.
            dump_json(os.path.join(MOD_ROOT, "buildings", f"{new_bid}.json"), nb)
            stats["buildings"] += 1
            # copy first smap, rewrite header building id (3rd |-field)
            smap_name = os.path.basename(cand[0])
            new_smap_name = f"{PREFIX}_{f['key']}_{smap_name[:-5].rsplit('_', 1)[0]}_{new_bid}.smap"
            text = open(cand[0], encoding="utf-8", errors="replace").read()
            parts = text.split("|")
            if len(parts) > 2:
                parts[2] = new_bid
            text = "|".join(parts)
            dest = os.path.join(MOD_ROOT, "building_maps", new_smap_name)
            with open(dest, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            stats["smaps"] += 1

        # one settlement world-event per civilization
        ev_name, ev_flavor, ev_begin = f["event"]
        recruit = base_map.get("recruit") or adult_id
        event = {
            "id": f"{race_id(f)}_event",
            "name": ev_name,
            "category": "settlement",
            "flavor": ev_flavor,
            "icon": 29,
            "small_icon": 29,
            "rarity": "uncommon",
            "restrict_races": [race_id(f)],
            "trigger": {"base_probability": 0.01, "conditions": [
                {"type": "settlement_population_min", "value": 30},
                {"type": "settlement_tier_min", "value": 1},
                {"type": "min_unemployed", "value": 1}]},
            "duration": {"type": "temporary", "days": [20, 40]},
            "effects": [{"type": "spawn_group", "amount": [2, 4], "group_type": "settlement",
                         "entity": recruit, "border_color": list(f["color"])}],
            "extra_dialogues": [],
            "interactions": [],
            "history_events": {"begin": ev_begin, "end": "The gathering disperses and the settlement returns to its grim routine."},
        }
        dump_json(os.path.join(MOD_ROOT, "events", "settlement", f"{ev_name.replace(' ', '_')}.json"), event)
        stats["events"] += 1

        # second settlement event: a faction-flavoured production boom / hardship
        ev2_name, ev2_flavor, ev2_begin, ev2_mult = f["event2"]
        event2 = {
            "id": f"{race_id(f)}_event2",
            "name": ev2_name,
            "category": "settlement",
            "flavor": ev2_flavor,
            "icon": 29,
            "small_icon": 29,
            "rarity": "common",
            "restrict_races": [race_id(f)],
            "trigger": {"base_probability": 0.02, "conditions": [
                {"type": "settlement_population_min", "value": 25},
                {"type": "settlement_tier_min", "value": 1}]},
            "duration": {"type": "temporary", "days": [15, 30]},
            "effects": [{"type": "production_multiplier", "multiplier": ev2_mult}],
            "extra_dialogues": [],
            "interactions": [],
            "history_events": {"begin": ev2_begin,
                               "end": "The works settle back into their grim rhythm."},
        }
        dump_json(os.path.join(MOD_ROOT, "events", "settlement", f"{ev2_name.replace(' ', '_')}.json"), event2)
        stats["events"] += 1

    # Tyranid creature clones (swarm bodies for events / special locations)
    tyr = FACTION_BY_KEY["tyranids"]
    swarm_ids = []
    for i, src_eid in enumerate(["1066", "1067"]):
        if src_eid not in entities:
            continue
        new_id = f"ashfall_tyranids_swarm_{i}"
        e = clone_entity(entities[src_eid][1], tyr, "adult", new_id)
        e["name"] = ["Tyranid Gaunt", "Tyranid Warrior-Beast"][i]
        dump_json(os.path.join(MOD_ROOT, "entities", f"{new_id}.json"), e)
        swarm_ids.append(new_id)
        stats["entities"] += 1

    # Tyranid wilderness event + Warp Storm event
    if swarm_ids:
        ev = {
            "id": "ashfall_tyranid_swarm_event",
            "name": tyr["event"][0],
            "category": "wilderness",
            "flavor": tyr["event"][1],
            "icon": 0, "small_icon": 0, "rarity": "rare",
            "trigger": {"base_probability": 0.05},
            "duration": {"type": "temporary", "days": [10, 30]},
            "max_per_region": 1,
            "restrict_biomes": ["grasslands", "forest", "swamp"],
            "effects": [{"type": "roaming_spawn", "entity": swarm_ids[0], "amount": [4, 10], "spawn_behaviors": []}],
            "history_events": {"begin": tyr["event"][2], "end": "The swarm is purged... for now. The surface remembers teeth."},
        }
        dump_json(os.path.join(MOD_ROOT, "events", "wilderness", "Hive_Fleet_Tendril.json"), ev)
        stats["events"] += 1
    ev = {
        "id": "ashfall_warp_storm_event",
        "name": "Warp Storm",
        "category": "wilderness",
        "flavor": "The storm that holds Ashfall Prime speaks through the static: colours bleed, compasses spin and the dead briefly use their old names.",
        "icon": 19, "small_icon": 19, "rarity": "uncommon",
        "trigger": {"base_probability": 0.01},
        "duration": {"type": "temporary", "days": [5, 20]},
        "max_per_region": 1,
        "permanent_weather": "15",
        "effects": [],
        "history_events": {"begin": "A warp storm rolls over the region, and reality holds its breath.",
                           "end": "The warp storm fades. The survivors pretend nothing happened."},
    }
    dump_json(os.path.join(MOD_ROOT, "events", "wilderness", "Warp_Storm.json"), ev)
    stats["events"] += 1

    # one special location per faction
    for f in FACTIONS:
        rid = race_id(f)
        spawns = []
        if f["key"] == "tyranids":
            for sid in swarm_ids:
                spawns.append({"amount": [5, 12], "chance": 1.0, "entities": [sid]})
        else:
            spawns.append({"amount": [4, 8], "chance": 1.0, "entities": [f"{rid}_recruit"]})
            spawns.append({"amount": [1, 2], "chance": 0.5, "entities": [f"{rid}_leader"]})
        spec = {
            "algorithm": {"id": "simple_spawn", "parameters": {"size": f["size"], "starting_z_level": 0}},
            "biomes": list(f["biomes"]),
            "difficulty": f["difficulty"],
            "id": f"{rid}_special_0",
            "image": f["image"],
            "name": f"{f['race_name']} Enclave — Ashfall",
            "scenarios": [{"building_maps": [], "internal_name": f"{f['race_name']} Landing",
                           "rewards": [{"chance": 1.0, "entity": "2421", "objective": True, "value": 500}],
                           "spawns": spawns}],
        }
        out_specials.append(spec)

        # second special location: elite ruins, harder and better rewarded
        ruins_spawns = []
        if f["key"] == "tyranids":
            for sid in swarm_ids:
                ruins_spawns.append({"amount": [8, 16], "chance": 1.0, "entities": [sid]})
        else:
            ruins_spawns.append({"amount": [6, 12], "chance": 1.0, "entities": [f"{rid}_recruit"]})
            ruins_spawns.append({"amount": [2, 4], "chance": 0.8, "entities": [f"{rid}_leader"]})
            ruins_spawns.append({"amount": [3, 6], "chance": 1.0, "entities": [f"{rid}_adult"],
                                 "placement": "random_spread"})
        ruins = {
            "algorithm": {"id": "simple_spawn", "parameters": {"size": f["size"] + 1, "starting_z_level": 0}},
            "biomes": list(f["biomes"]),
            "difficulty": min(f["difficulty"] + 2, 10),
            "id": f"{rid}_special_1",
            "image": f["image"],
            "name": f"{f['race_name']} Ruins — Ashfall",
            "scenarios": [{"building_maps": [], "internal_name": f"{f['race_name']} Ruined Outpost",
                           "rewards": [
                               {"chance": 1.0, "entity": "2421", "objective": True, "value": 1200},
                               {"chance": 1.0, "entity": "2421", "objective": True, "value": 1200}],
                           "spawns": ruins_spawns}],
        }
        out_specials.append(ruins)

    dump_json(os.path.join(MOD_ROOT, "character.json"), {"races": out_races})
    dump_json(os.path.join(MOD_ROOT, "locations.json"),
              {"cultures": out_cultures, "settlements": out_settlements, "special": out_specials})
    print("generated:", stats)
    print("races:", len(out_races), "| cultures:", len(out_cultures),
          "| settlement tiers:", len(out_settlements), "| specials:", len(out_specials))
    return 0


if __name__ == "__main__":
    sys.exit(main())
