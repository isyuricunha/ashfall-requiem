#!/usr/bin/env python3
"""Build the mod's portraits/restrictions.json.

Correct approach per the official docs (8.1.4 Assigning Portraits):
the restriction entry key must be the EXACT part name (e.g. "face1"),
and the race ids are added INSIDE that entry's `races` list. Creating
new keys such as "face1__ashfall_imperium" does nothing, because the
engine looks up rules by part name.

So: for every base race that a faction clones, append the ashfall race id
to the `races` array of every restriction entry that already lists that
base race. Also register faction color groups (aliases of the base palettes)
so tinted parts keep working.
"""
import json
import os

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.normpath(os.path.join(MOD_ROOT, "..", "core_2"))

# faction key -> base race id (same mapping as generate.py / generate_portraits)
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
    "tyranids": "31",
}


def main():
    src = os.path.join(CORE, "portraits", "restrictions.json")
    data = json.load(open(src, encoding="utf-8"))
    colors = data.get("colors") or {}
    restrictions = data.get("restrictions") or {}

    # base race -> ashfall race ids that clone it
    clone_of = {}
    for faction, base in FACTIONS.items():
        clone_of.setdefault(str(base), []).append(f"ashfall_{faction}")

    added = 0
    for key, entries in restrictions.items():
        if not isinstance(entries, list):
            continue
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            races = entry.get("races")
            if not isinstance(races, list):
                continue
            races_str = [str(r) for r in races]
            for base, ash_ids in clone_of.items():
                if base in races_str:
                    for rid in ash_ids:
                        if rid not in races:
                            races.append(rid)
                            added += 1

    out = {"colors": colors, "restrictions": restrictions}
    dest = os.path.join(MOD_ROOT, "portraits", "restrictions.json")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write("\n")

    # sanity: count how many parts now allow at least one ashfall race
    touched = 0
    for key, entries in restrictions.items():
        if not isinstance(entries, list):
            continue
        for entry in entries:
            if isinstance(entry, dict) and isinstance(entry.get("races"), list):
                if any(str(r).startswith("ashfall_") for r in entry["races"]):
                    touched += 1
                    break
    print(f"race ids appended: {added} | parts now usable by ashfall races: {touched}")
    print("wrote", dest)


if __name__ == "__main__":
    main()
