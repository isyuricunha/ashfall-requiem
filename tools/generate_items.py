#!/usr/bin/env python3
"""Generate 40k-themed weapons, ammo and armor for Ashfall Requiem.

Uses only component/field shapes present in core_2 entities (item, weapon,
armor, craftable, glyph, minimap_pixel, value, weight). Item/weapon type ids
come from core_2/messages.json:

  weapon.type: 0 Axe, 1 Sword, 2 Mace, 3 Dagger, 4 Polearm, 5 Bow, 6 Unarmed,
               7 Crossbow, 8 Improvised, 9 Any, 10 Natural, 11 Throwing
  item.type:   1 Head Armor, 4 Torso Armor, 7 Legs Armor, 9 Boots, 11 Gloves,
               13 Weapon, 14 Shield, 15 Arrow, 21 Bolt

Armor keys follow core: acid, death, electricity, fire, frost, holy, parry,
physical, poison.
"""
import json
import os

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# resource type ids from core: 1 Metal, 2 Leather, 3 Wood
METAL = [{"amount": 2, "id": 1}]
METAL1 = [{"amount": 1, "id": 1}]
LEATHER = [{"amount": 2, "id": 2}]
TOOLS_SMITH = [1]   # anvil
TOOLS_TAILOR = [14]


def item_entity(iid, name, itype, image, glyph, minimap, value, weight, desc,
                weapon=None, armor=None, craftable=None, stackable=False):
    comps = ["craftable", "glyph", "item", "minimap_pixel", "name", "position_2d",
             "value", "weight"]
    if weapon:
        comps.insert(0, "weapon")
    if armor:
        comps.insert(0, "armor")
    if stackable:
        comps.append("stackable")
    e = {
        "components": comps,
        "glyph": {"frames": [{"color": [255, 255, 255], "delay": 0, "index": glyph}],
                  "random_frame_start": False},
        "id": iid,
        "item": {"image": image, "type": itype},
        "minimap_pixel": minimap,
        "name": name,
        "position_2d": None,
        "value": value,
        "weight": weight,
    }
    if stackable:
        e["stackable"] = None
    if desc:
        e["description"] = desc
    if weapon:
        e["weapon"] = weapon
    if armor:
        e["armor"] = armor
    if craftable:
        e["craftable"] = craftable
    return e


def melee(wtype, dmg_min, dmg_max, dmg_type, speed, hit, parry, hands):
    return {"attack_speed": speed,
            "damage": [{"dmg_max": dmg_max, "dmg_min": dmg_min, "dmg_type": dmg_type}],
            "hands": hands, "hit_bonus": hit, "parry_bonus": parry, "range": 1, "type": wtype}


def ranged(wtype, dmg_min, dmg_max, dmg_type, speed, hit, rng, hands):
    return {"attack_animation": "5", "attack_speed": speed,
            "damage": [{"dmg_max": dmg_max, "dmg_min": dmg_min, "dmg_type": dmg_type}],
            "hands": hands, "hit_bonus": hit, "parry_bonus": 0, "range": rng, "type": wtype}


def armor(phys, fire=0, frost=0, elec=0, death=0, holy=0, acid=0, poison=0, parry=0):
    return {"acid": acid, "death": death, "electricity": elec, "fire": fire, "frost": frost,
            "holy": holy, "parry": parry, "physical": phys, "poison": poison}


def craft(time, resource_types, tools, magic_slots=1):
    return {"magic_slots": magic_slots, "resource_types": resource_types,
            "resources": None, "time": time, "tools": tools}


# id, name, weapon-or-None, desc, craftable, glyph, image, value, weight, armor(optional)
GEAR = [
    # --- Imperium ---
    ("ashfall_lasgun", "Lasgun", ranged(5, 3, 7, "electrical", 1.2, 3, 8, 2),
     "A standard-issue lasgun: reliable, cheap, and deadly in volleys.",
     craft(60, METAL1, TOOLS_SMITH), 490, 33, 900, 2.0, None),
    ("ashfall_bolter", "Bolter", ranged(7, 6, 12, "physical", 1.0, 2, 6, 2),
     "A mass-reactive bolter. Each round is a small, angry miracle.",
     craft(90, METAL, TOOLS_SMITH), 97, 33, 3000, 4.0, None),
    ("ashfall_chainsword", "Chainsword", melee(1, 6, 11, "physical", 1.1, 2, 1, 1),
     "A roaring chainsword, teeth bared for the Emperor's enemies.",
     craft(75, METAL, TOOLS_SMITH), 301, 156, 2200, 3.0, None),
    ("ashfall_flak_armor", "Flak Armor", None,
     "Layered flak plates that stop shrapnel, if not much else.",
     craft(60, LEATHER, TOOLS_TAILOR), 361, 122, 1200, 3.0, armor(3, fire=1)),
    # --- Mechanicus ---
    ("ashfall_arc_rifle", "Arc Rifle", ranged(5, 4, 8, "electrical", 1.0, 2, 7, 2),
     "A Mechanicus arc rifle; its coil hums with the Omnissiah's wrath.",
     craft(80, METAL, TOOLS_SMITH), 490, 200, 1800, 3.5, None),
    ("ashfall_power_axe", "Power Axe", melee(0, 8, 14, "electrical", 0.9, 1, 0, 2),
     "A power axe sheathed in a crackling energy field.",
     craft(85, METAL, TOOLS_SMITH), 32, 200, 2600, 4.0, None),
    ("ashfall_forge_plate", "Forge Plate", None,
     "Heavy plated vestments of the Machine Cult.",
     craft(70, METAL, TOOLS_SMITH), 361, 220, 2000, 5.0, armor(6, fire=2, elec=2)),
    # --- Orks ---
    ("ashfall_choppa", "Choppa", melee(0, 5, 10, "physical", 1.2, 1, 0, 1),
     "A crude Ork choppa. It cuts because it believes it can.",
     craft(40, METAL1, TOOLS_SMITH), 32, 90, 400, 2.5, None),
    ("ashfall_shoota", "Shoota", ranged(7, 3, 8, "physical", 1.4, 0, 5, 1),
     "A dakka-spitting Ork shoota; accuracy optional.",
     craft(50, METAL1, TOOLS_SMITH), 97, 90, 600, 3.0, None),
    ("ashfall_ork_plate", "Ork Plate", None,
     "Scrap hammered into something like armour.",
     craft(35, METAL1, TOOLS_SMITH), 361, 90, 500, 3.5, armor(4, fire=1)),
    # --- Aeldari ---
    ("ashfall_shuriken_catapult", "Shuriken Catapult", ranged(5, 4, 9, "physical", 1.3, 3, 7, 1),
     "Aeldari shuriken catapult: a storm of mono-molecular blades.",
     craft(80, METAL1, TOOLS_SMITH), 490, 220, 2000, 2.0, None),
    ("ashfall_witchblade", "Witchblade", melee(1, 7, 12, "death", 1.2, 3, 2, 1),
     "A psyker's blade, humming with warp-light.",
     craft(80, METAL1, TOOLS_SMITH), 301, 220, 2400, 1.5, None),
    ("ashfall_rune_suit", "Rune Suit", None,
     "Aeldari rune-woven armour, light as thought.",
     craft(60, LEATHER, TOOLS_TAILOR), 361, 220, 1800, 1.5, armor(3, frost=2, death=1, parry=1)),
    # --- Necrons ---
    ("ashfall_gauss_flayer", "Gauss Flayer", ranged(5, 5, 11, "death", 0.9, 2, 7, 2),
     "A gauss flayer; it strips a target to its atoms.",
     craft(90, METAL, TOOLS_SMITH), 490, 120, 3200, 4.5, None),
    ("ashfall_hyperphase_sword", "Hyperphase Sword", melee(1, 9, 15, "death", 1.0, 2, 1, 1),
     "A blade of phased living metal.",
     craft(90, METAL, TOOLS_SMITH), 301, 120, 3000, 3.0, None),
    ("ashfall_living_metal_dermis", "Living Metal Dermis", None,
     "Necron carapace that heals its wounds.",
     craft(85, METAL, TOOLS_SMITH), 361, 120, 2400, 4.0, armor(7, death=2, acid=2)),
    # --- Votann ---
    ("ashfall_kin_bolter", "Kin Bolter", ranged(7, 5, 10, "physical", 1.0, 3, 6, 2),
     "A Votann bolter, built to last a hundred grudges.",
     craft(85, METAL, TOOLS_SMITH), 97, 220, 2400, 4.0, None),
    ("ashfall_plasma_axe", "Plasma Axe", melee(0, 8, 13, "fire", 0.9, 2, 0, 2),
     "A Kin plasma axe, hot enough to part plate.",
     craft(85, METAL, TOOLS_SMITH), 32, 220, 2600, 4.0, None),
    ("ashfall_kin_plate", "Kin Plate", None,
     "Ancestral plate, handed down for centuries.",
     craft(75, METAL, TOOLS_SMITH), 361, 220, 2200, 5.0, armor(7, fire=1, frost=1)),
    # --- Genestealer ---
    ("ashfall_rending_claws", "Rending Claws", melee(10, 4, 8, "physical", 1.3, 2, 0, 1),
     "Genestealer claws: fast, cruel, and close.",
     craft(30, LEATHER, TOOLS_SMITH), 32, 128, 300, 1.0, None),
    ("ashfall_cult_garb", "Cult Garb", None,
     "Hooded robes hiding a third arm.",
     craft(40, LEATHER, TOOLS_TAILOR), 361, 128, 400, 1.5, armor(2)),
    # --- Chaos ---
    ("ashfall_warp_blade", "Warp Blade", melee(1, 8, 14, "death", 1.1, 2, 1, 1),
     "A blade that drinks blood and whispers promises.",
     craft(85, METAL, TOOLS_SMITH), 301, 208, 2800, 2.5, None),
    ("ashfall_renegade_plate", "Renegade Plate", None,
     "Defiled armour, studded and spiked.",
     craft(70, METAL, TOOLS_SMITH), 361, 208, 2000, 5.0, armor(6, death=1)),
    # --- Tau ---
    ("ashfall_pulse_rifle", "Pulse Rifle", ranged(5, 4, 9, "electrical", 1.2, 4, 8, 2),
     "A T'au pulse rifle: precise, clean, and very loud.",
     craft(80, METAL1, TOOLS_SMITH), 490, 173, 2200, 3.0, None),
    ("ashfall_bonding_knife", "Bonding Knife", melee(3, 4, 8, "physical", 1.4, 3, 1, 1),
     "A T'au bonding knife, carried with quiet pride.",
     craft(45, METAL1, TOOLS_SMITH), 301, 173, 700, 1.0, None),
    ("ashfall_fire_caste_armor", "Fire Caste Armor", None,
     "T'au armour of layered composites.",
     craft(65, METAL1, TOOLS_SMITH), 361, 173, 1800, 3.0, armor(5, fire=1, elec=1)),
    # --- Tyranids ---
    ("ashfall_scything_talons", "Scything Talons", melee(10, 6, 11, "physical", 1.2, 2, 0, 2),
     "Chitin talons grown for one purpose.",
     craft(30, LEATHER, TOOLS_SMITH), 32, 185, 500, 2.0, None),
    ("ashfall_chitin_carapace", "Chitin Carapace", None,
     "A Tyranid's own hardened shell.",
     craft(35, LEATHER, TOOLS_SMITH), 361, 185, 600, 3.0, armor(5, acid=1)),
]

AMMO = [
    ("ashfall_charge_cell", "Charge Cell", 15, 389, "A lasgun charge cell.",
     craft(20, METAL1, TOOLS_SMITH), 700, 40, 0.05),
    ("ashfall_bolt_round", "Bolt Round", 21, 97, "A mass-reactive bolt round.",
     craft(15, METAL1, TOOLS_SMITH), 600, 60, 0.1),
]

# faction -> starting gear (entity ids). Written into race.items as {amount, index}.
STARTING = {
    "imperium":    [("ashfall_lasgun", 1), ("ashfall_charge_cell", 20), ("ashfall_flak_armor", 1)],
    "mechanicus":  [("ashfall_arc_rifle", 1), ("ashfall_forge_plate", 1)],
    "orks":        [("ashfall_choppa", 1), ("ashfall_ork_plate", 1)],
    "aeldari":     [("ashfall_shuriken_catapult", 1), ("ashfall_rune_suit", 1)],
    "necrons":     [("ashfall_gauss_flayer", 1), ("ashfall_living_metal_dermis", 1)],
    "votann":      [("ashfall_kin_bolter", 1), ("ashfall_kin_plate", 1)],
    "genestealer": [("ashfall_rending_claws", 1), ("ashfall_cult_garb", 1)],
    "chaos":       [("ashfall_warp_blade", 1), ("ashfall_renegade_plate", 1)],
    "tau":         [("ashfall_pulse_rifle", 1), ("ashfall_fire_caste_armor", 1)],
    "tyranids":    [("ashfall_scything_talons", 1), ("ashfall_chitin_carapace", 1)],
}


def main():
    ent_dir = os.path.join(MOD_ROOT, "entities")
    os.makedirs(ent_dir, exist_ok=True)
    written = 0
    for iid, name, weapon, desc, craftable, glyph, image, value, weight, arm in GEAR:
        itype = 13 if weapon else 4
        minimap = [156, 160, 161] if weapon else [122, 93, 57]
        e = item_entity(iid, name, itype, image, glyph, minimap, value, weight, desc,
                        weapon=weapon, armor=arm, craftable=craftable)
        json.dump(e, open(os.path.join(ent_dir, iid + ".json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1, sort_keys=True)
        written += 1

    for iid, name, itype, image, desc, craftable, glyph, value, weight in AMMO:
        e = item_entity(iid, name, itype, image, glyph, [198, 153, 97], value, weight, desc,
                        craftable=craftable, stackable=True)
        json.dump(e, open(os.path.join(ent_dir, iid + ".json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1, sort_keys=True)
        written += 1

    # give each faction its signature gear as starting items
    ch_path = os.path.join(MOD_ROOT, "character.json")
    ch = json.load(open(ch_path, encoding="utf-8"))
    kitted = 0
    for r in ch["races"]:
        key = r["id"].replace("ashfall_", "")
        gear = STARTING.get(key)
        if not gear:
            continue
        r["items"] = [{"amount": amt, "index": iid} for iid, amt in gear]
        kitted += 1
    json.dump(ch, open(ch_path, "w", encoding="utf-8", newline="\n"),
              ensure_ascii=False, indent=1, sort_keys=True)
    open(ch_path, "a", encoding="utf-8").write("\n")

    print(f"items written: {written} ({len(GEAR)} gear + {len(AMMO)} ammo) | races with starting gear: {kitted}")


if __name__ == "__main__":
    main()
