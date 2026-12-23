#!/usr/bin/env python3
"""Ashfall Requiem glossary: 40k re-skin of UI strings via mod messages.json.

Copies core_2/messages.json and rewrites the player-facing vocabulary that a
40k player would notice immediately: weapon types, damage types, biomes,
world event labels, races list shown in UI, difficulty names, etc.
Only text fields are changed - ids/indices/colors stay untouched so the
engine mapping still works.
"""
import copy
import json
import re
import os

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.normpath(os.path.join(MOD_ROOT, "..", "core_2"))

# weapon_type list order in core: Axe Sword Mace Dagger Polearm Bow Unarmed Crossbow Improvised Any Natural Throwing
WEAPON_TYPES = {
    "Axe": "Chainaxe",
    "Sword": "Powersword",
    "Mace": "Blunt",
    "Dagger": "Combat Knife",
    "Polearm": "Halberd",
    "Bow": "Lasgun",
    "Crossbow": "Bolter",
    "Unarmed": "Fists",
    "Improvised": "Scrap",
    "Natural": "Claws",
    "Throwing": "Grenade",
}
# damage_type order: Physical Fire Frost Electrical Death Nature Acid Holy None True
DAMAGE_TYPES = {
    "Physical": "Kinetic",
    "Fire": "Promethium",
    "Frost": "Cryo",
    "Electrical": "Arc",
    "Death": "Warp",
    "Nature": "Toxic",
    "Acid": "Chem",
    "Holy": "Sanctic",
}
# biome display names (index order preserved from core)
BIOMES = {
    "Shallow Ocean": "Shallow Ocean",
    "Deep Ocean": "Deep Ocean",
    "Grasslands": "Ash Plains",
    "Forest": "Dead Forest",
    "Desert": "Ash Wastes",
    "Tundra": "Radiant Tundra",
    "Jungle": "Fungal Jungle",
    "Swamp": "Toxic Swamp",
    "Savanna": "Dust Savanna",
    "Boreal Forest": "Boreal Deadwood",
    "Hills": "Rust Hills",
    "Mountains": "Mountains",
    "High Mountains": "High Mountains",
    "Peak": "Spires",
}
DIFFICULTIES = {"High Fantasy": "Dark Imperial", "Low Fantasy": "Frontier World", "Sandbox": "Open Rebellion"}
CASUS_BELLI = {"Soul Harvest": "Biomass Harvest"}
YEAR_PARTS = {"Spring": "Dawn Watch", "Summer": "High Watch", "Autumn": "Dusk Watch", "Winter": "Night Watch"}
TAGS = {"Goblin": "Grotesque", "Human": "Imperial", "Undead": "Unliving"}

GLOSSARY = [
    ("Emperor", "Emperor"),
    ("magic", "warp"),
    ("Magic", "Warp"),
    ("kingdom", "domain"),
    ("Kingdom", "Domain"),
    ("king ", "governor "),
    ("King ", "Governor "),
    ("gods", "the Dark Powers"),
    ("Gods", "the Dark Powers"),
    ("temple", "shrine"),
    ("Temple", "Shrine"),
    ("priest", "minister"),
    ("Priest", "Minister"),
    ("sword", "blade"),
    ("Sword", "Blade"),
    ("axe", "chainblade"),
    ("Axe", "Chainblade"),
    ("bow", "lasp"),
    ("Bow", "Lasp"),
    ("arrow", "charge cell"),
    ("Arrow", "Charge Cell"),
    ("crossbow", "bolter"),
    ("Crossbow", "Bolter"),
    ("bolt", "bolt round"),
    ("Bolt", "Bolt Round"),
    ("horse", "mount"),
    ("Horse", "Mount"),
    ("wizard", "sanctioned psyker"),
    ("Wizard", "Sanctioned Psyker"),
    ("witch", "unsanctioned psyker"),
    ("Witch", "Unsanctioned Psyker"),
    ("necromancy", "necrotech"),
    ("Necromancy", "Necrotech"),
    ("vampire", "soul-leech"),
    ("Vampire", "Soul-leech"),
    ("orc", "ork"),
    ("Orc", "Ork"),
    ("demon", "daemonic entity"),
    ("Demon", "Daemonic entity"),
    ("goblin", "scavvy"),
    ("Goblin", "Scavvy"),
    ("gold", "throne gelt"),
    ("Gold", "Throne gelt"),
]


def apply_text(s):
    if not isinstance(s, str):
        return s
    for a, b in GLOSSARY:
        s = s.replace(a, b)
    return s


def walk(obj):
    if isinstance(obj, str):
        return apply_text(obj)
    if isinstance(obj, list):
        return [walk(x) for x in obj]
    if isinstance(obj, dict):
        return {k: (walk(v) if k not in ("id",) and k not in ("file",) else v) for k, v in obj.items()}
    return obj


def main():
    data = json.load(open(os.path.join(CORE, "messages.json"), encoding="utf-8"))
    out = copy.deepcopy(data)

    # Protect enum values that the exact-name renames below will set: the glossary
    # walk would otherwise rewrite inside them ("Bow"->"Lasgun" becomes "Lasp").
    shields = {}  # token -> original value
    protect = []

    def collect(lst):
        for i, e in enumerate(lst):
            if isinstance(e, str) and e in WEAPON_TYPES:
                protect.append((lst, i, e))
            elif isinstance(e, dict):
                k = "name"
                if isinstance(e.get(k), str) and e[k] in (
                    set(DAMAGE_TYPES) | set(BIOMES) | set(DIFFICULTIES) | set(CASUS_BELLI) | set(YEAR_PARTS) | set(TAGS)
                ):
                    protect.append((e, k, e[k]))

    for key in ("weapon_type", "damage_type", "biomes", "difficulties", "casus_belli", "year_part", "tag"):
        collect(out.get(key) or [])
    for container, key, val in protect:
        tok = f"\ue000{len(shields)}\ue001"
        shields[tok] = val
        container[key] = tok

    # glossary over all free text
    out = walk(out)

    # restore protected values
    def unshield(obj):
        if isinstance(obj, str):
            if obj in shields:
                return shields[obj]
            return obj
        if isinstance(obj, list):
            return [unshield(x) for x in obj]
        if isinstance(obj, dict):
            return {k: unshield(v) for k, v in obj.items()}
        return obj

    out = unshield(out)

    # enums replaced by exact-name lookup AFTER glossary walk (protected values are
    # restored by now, so mapping keys match the ORIGINAL core names).
    for i, e in enumerate(out.get("weapon_type") or []):
        if isinstance(e, str) and e in WEAPON_TYPES:
            out["weapon_type"][i] = WEAPON_TYPES[e]
    for i, e in enumerate(out.get("damage_type") or []):
        if isinstance(e, dict) and e.get("name") in DAMAGE_TYPES:
            out["damage_type"][i]["name"] = DAMAGE_TYPES[e["name"]]
    for i, e in enumerate(out.get("biomes") or []):
        if isinstance(e, dict) and e.get("name") in BIOMES:
            out["biomes"][i]["name"] = BIOMES[e["name"]]
    for i, e in enumerate(out.get("difficulties") or []):
        if isinstance(e, dict) and e.get("name") in DIFFICULTIES:
            out["difficulties"][i]["name"] = DIFFICULTIES[e["name"]]
        elif isinstance(e, str) and e in DIFFICULTIES:
            out["difficulties"][i] = DIFFICULTIES[e]
    for i, e in enumerate(out.get("casus_belli") or []):
        if isinstance(e, dict) and e.get("name") in CASUS_BELLI:
            out["casus_belli"][i]["name"] = CASUS_BELLI[e["name"]]
    for i, e in enumerate(out.get("year_part") or []):
        if isinstance(e, str) and e in YEAR_PARTS:
            out["year_part"][i] = YEAR_PARTS[e]
    for i, e in enumerate(out.get("tag") or []):
        if isinstance(e, str) and e in TAGS:
            out["tag"][i] = TAGS[e]

    dest = os.path.join(MOD_ROOT, "messages.json")
    with open(dest, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("messages.json written:", dest)
    print("weapon types:", out.get("weapon_type"))
    print("damage types:", [d.get("name") for d in out.get("damage_type", []) if isinstance(d, dict)])
    print("biomes:", [b.get("name") for b in out.get("biomes", []) if isinstance(b, dict)])


if __name__ == "__main__":
    main()
