#!/usr/bin/env python3
"""One-shot build for Ashfall Requiem.

Runs every generator in dependency order, then validates the whole mod against
the installed core_2. Use after a game patch:

    python tools/build.py

Steps:
  1. generate.py            races, cultures, settlements, entities, buildings,
                            building maps, events, special locations, names
  2. generate_portraits.py  portrait rules (append ashfall race ids in-place)
  3. generate_messages.py   40k glossary (messages.json)
  4. validate.py            cross-reference check, exit 0 = ok
"""
import subprocess
import sys
import os

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = ["generate.py", "generate_portraits.py", "generate_messages.py", "generate_kits.py", "generate_items.py", "generate_brand.py", "validate.py"]


def main():
    for step in STEPS:
        path = os.path.join(HERE, step)
        print(f"\n=== {step} " + "=" * (60 - len(step)))
        r = subprocess.run([sys.executable, path], cwd=os.path.dirname(HERE))
        if r.returncode != 0:
            print(f"\nFAILED at {step} (exit {r.returncode})")
            return r.returncode
    print("\nBUILD OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
