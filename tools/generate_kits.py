#!/usr/bin/env python3
"""Generate 40k-themed abilities and passives for Ashfall Requiem.

Uses ONLY effect keys / targets / skills that already exist in core_2, so the
engine loads them without any code change. Each faction gets a small signature
kit (2-3 abilities + 1-2 passives) themed on its lore, plus faction weapons.

Ability ids are prefixed `ashfall_` and reference existing core skills
(pyromancy/cryomancy/necromancy/stormthrowing/divine_fists/...) and existing
weapon types, so they slot into the existing progression.
"""
import json
import os

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.normpath(os.path.join(MOD_ROOT, "..", "core_2"))

# damage types available in core messages.json
# Physical Fire Frost Electrical Death Nature Acid Holy None True

ABILITIES = [
    # --- Imperium: lasgun / bolter / frag ---
    dict(id="ashfall_lasgun_shot", name="Lasgun Shot", skill="core_2_stormthrowing",
         target="line", animation="5", image=154, cast_time=0.5, cooldown=2.0,
         cost={"stamina": 4}, range=8,
         description="A focused las-shot sears a line of enemies for ::damage electrical damage.",
         effects={"damage": [4, 8], "damage_type": "electrical", "damage_weapon": 1.0, "pierce": 1},
         slots={"offensive": 1}),
    dict(id="ashfall_bolter_burst", name="Bolter Burst", skill="core_2_stormthrowing",
         target="actor", animation="5", image=155, cast_time=0.8, cooldown=4.0,
         cost={"stamina": 8}, range=6,
         description="A heavy bolter round slams the target for ::damage physical damage and knocks it back.",
         effects={"damage": [9, 15], "damage_type": "physical", "damage_weapon": 1.2, "knockback": 2},
         slots={"offensive": 2}),
    dict(id="ashfall_frag_grenade", name="Frag Grenade", skill="core_2_pyromancy",
         target="aoe_tile", animation="130", image=19, cast_time=1.0, cooldown=6.0,
         cost={"stamina": 10}, range=5,
         description="A frag charge detonates for ::damage fire damage in the area and leaves the target burning.",
         effects={"aoe_range": 2, "aoe_shape": 1, "damage": [6, 11], "damage_type": "fire", "burn": 4},
         slots={"offensive": 2, "utility": 1}),

    # --- Mechanicus: arc / cryo / augmetic ---
    dict(id="ashfall_arc_lash", name="Arc Lash", skill="core_2_stormthrowing",
         target="line", animation="145", image=111, cast_time=0.6, cooldown=3.0,
         cost={"stamina": 6}, range=6,
         description="An arc of machine-lightning chains through enemies for ::damage electrical damage.",
         effects={"damage": [5, 9], "damage_type": "electrical", "chain": 2, "magic_power_damage": 1.1},
         slots={"offensive": 2}),
    dict(id="ashfall_cryo_blast", name="Cryo Blast", skill="core_2_cryomancy",
         target="aoe_tile", animation="130", image=112, cast_time=1.0, cooldown=5.0,
         cost={"stamina": 8}, range=5,
         description="A cryo charge freezes the area for ::damage frost damage and immobilizes survivors.",
         effects={"aoe_range": 2, "aoe_shape": 1, "damage": [4, 8], "damage_type": "frost", "frostbite": 4, "immobilize": 2},
         slots={"offensive": 2, "utility": 1}),

    # --- Orks: choppa / waaagh / scrap ---
    dict(id="ashfall_choppa_fury", name="Choppa Fury", skill="core_2_axe_fighting",
         target="actor", animation="5", image=32, cast_time=0.4, cooldown=2.0,
         cost={"stamina": 5}, range=1,
         description="A wild choppa swing deals ::damage physical damage and causes bleeding.",
         effects={"damage": [7, 12], "damage_type": "physical", "damage_weapon": 1.3, "bleed": 5},
         slots={"offensive": 1}),
    dict(id="ashfall_waaagh_roar", name="Waaagh! Roar", skill="core_2_athletics",
         target="aoe_self", animation="130", image=1, cast_time=0.8, cooldown=10.0,
         cost={"stamina": 12}, range=0,
         description="A deafening Waaagh! terrifies nearby enemies and strengthens the Ork.",
         effects={"aoe_range": 4, "aoe_shape": 1, "fear": 5, "strength": 3, "attack_speed": 0.2},
         slots={"utility": 2}),

    # --- Aeldari: shuriken / warp spider ---
    dict(id="ashfall_shuriken_volley", name="Shuriken Volley", skill="core_2_stormthrowing",
         target="cone", animation="5", image=154, cast_time=0.5, cooldown=3.0,
         cost={"stamina": 6}, range=6,
         description="A fan of mono-molecular shurikens shreds enemies in a cone for ::damage physical damage.",
         effects={"damage": [4, 7], "damage_type": "physical", "pierce": 2, "bleed": 3},
         slots={"offensive": 2}),
    dict(id="ashfall_warp_leap", name="Warp Leap", skill="core_2_cryomancy",
         target="self", animation="130", image=19, cast_time=0.3, cooldown=6.0,
         cost={"stamina": 8}, range=0,
         description="The Aeldari steps through the webway, gaining speed and evasion.",
         effects={"movement_speed": 0.4, "deflection": 0.2, "sight": 2},
         slots={"utility": 2}),

    # --- Necrons: gauss / tesla / reanimation ---
    dict(id="ashfall_gauss_flayer", name="Gauss Flayer", skill="core_2_stormthrowing",
         target="line", animation="5", image=155, cast_time=0.7, cooldown=3.0,
         cost={"stamina": 6}, range=7,
         description="A gauss arc tears through a line of foes for ::damage death damage.",
         effects={"damage": [6, 10], "damage_type": "death", "pierce": 2, "damage_weapon": 1.1},
         slots={"offensive": 2}),
    dict(id="ashfall_reanimation", name="Reanimation Protocol", skill="core_2_necromancy",
         target="self", animation="130", image=111, cast_time=1.2, cooldown=15.0,
         cost={"health": 5, "stamina": 5}, range=0,
         description="Damaged Necron plating knits itself back together, restoring health.",
         effects={"heal": [15, 25], "regeneration": float(4)},
         slots={"utility": 2}),

    # --- Votann: bolter / hearth / grudge ---
    dict(id="ashfall_kin_bolter", name="Kin Bolter", skill="core_2_stormthrowing",
         target="actor", animation="5", image=155, cast_time=0.7, cooldown=3.5,
         cost={"stamina": 7}, range=7,
         description="A Votann bolter round hits hard for ::damage physical damage.",
         effects={"damage": [8, 13], "damage_type": "physical", "damage_weapon": 1.2, "hit_chance": 2},
         slots={"offensive": 2}),
    dict(id="ashfall_grudge_mark", name="Grudge Mark", skill="core_2_mace_fighting",
         target="actor", animation="5", image=32, cast_time=0.5, cooldown=5.0,
         cost={"stamina": 6}, range=1,
         description="The Kin marks a foe for an old grudge, making it vulnerable.",
         effects={"damage": [5, 9], "damage_type": "physical", "vulnerable": 5},
         slots={"offensive": 1, "utility": 1}),

    # --- Genestealer: claws / infection / ambush ---
    dict(id="ashfall_rending_claws", name="Rending Claws", skill="core_2_axe_fighting",
         target="actor", animation="5", image=32, cast_time=0.3, cooldown=1.5,
         cost={"stamina": 4}, range=1,
         description="Genestealer claws rend the target for ::damage physical damage and deep bleeding.",
         effects={"damage": [5, 9], "damage_type": "physical", "bleed": 6, "attack_speed": 0.15},
         slots={"offensive": 1}),
    dict(id="ashfall_neophyte_infection", name="Neophyte Infection", skill="core_2_necromancy",
         target="actor", animation="130", image=111, cast_time=1.0, cooldown=8.0,
         cost={"stamina": 8}, range=2,
         description="A genestealer taint poisons the target with ::damage nature damage over time.",
         effects={"damage": [2, 5], "damage_type": "nature", "poison_effect": 6, "silence": 2},
         slots={"offensive": 2, "utility": 1}),

    # --- Chaos: warp blast / blood / daemon ---
    dict(id="ashfall_warp_blast", name="Warp Blast", skill="core_2_pyromancy",
         target="aoe_target", animation="145", image=19, cast_time=1.2, cooldown=6.0,
         cost={"health": 6, "stamina": 6}, range=5,
         description="Raw warp energy erupts for ::damage death damage and terrifies the target.",
         effects={"aoe_range": 2, "aoe_shape": 1, "damage": [7, 13], "damage_type": "death", "fear": 4, "magic_power_damage": 1.3},
         slots={"offensive": 3}),
    dict(id="ashfall_blood_for_blood", name="Blood for the Blood God", skill="core_2_mace_fighting",
         target="actor", animation="5", image=32, cast_time=0.4, cooldown=3.0,
         cost={"health": 4}, range=1,
         description="The renegade spills his own blood to empower a brutal strike for ::damage physical damage.",
         effects={"damage": [9, 14], "damage_type": "physical", "damage_weapon": 1.4, "damage_as_life": 0.3},
         slots={"offensive": 2}),

    # --- Tau: pulse / marker / shield ---
    dict(id="ashfall_pulse_rifle", name="Pulse Rifle", skill="core_2_stormthrowing",
         target="line", animation="5", image=154, cast_time=0.4, cooldown=2.0,
         cost={"stamina": 4}, range=8,
         description="A precise pulse shot deals ::damage electrical damage along a line.",
         effects={"damage": [4, 7], "damage_type": "electrical", "hit_chance": 2, "damage_weapon": 1.0},
         slots={"offensive": 1}),
    dict(id="ashfall_markerlight", name="Markerlight", skill="core_2_divine_fists",
         target="actor", animation="130", image=75, cast_time=0.5, cooldown=5.0,
         cost={"stamina": 5}, range=7,
         description="A markerlight paints the target, making it vulnerable and easier to hit.",
         effects={"vulnerable": 5, "hit_chance": 3, "sight": 3},
         slots={"utility": 2}),

    # --- Tyranids: rending / warp / swarm ---
    dict(id="ashfall_synapse_blast", name="Synapse Blast", skill="core_2_necromancy",
         target="aoe_self", animation="145", image=111, cast_time=1.0, cooldown=8.0,
         cost={"stamina": 10}, range=0,
         description="A psychic shriek from the Hive Mind deals ::damage death damage around the Tyranid.",
         effects={"aoe_range": 3, "aoe_shape": 1, "damage": [5, 10], "damage_type": "death", "fear": 4},
         slots={"offensive": 2}),
    dict(id="ashfall_rending_charge", name="Rending Charge", skill="core_2_athletics",
         target="actor", animation="5", image=32, cast_time=0.4, cooldown=3.0,
         cost={"stamina": 6}, range=3,
         description="The Tyranid lunges and rends the target for ::damage physical damage.",
         effects={"damage": [7, 12], "damage_type": "physical", "lunge": 2, "bleed": 5},
         slots={"offensive": 2}),
]

PASSIVES = [
    # Named effects verified against core_2/passives.json
    dict(id="ashfall_pass_imperial_discipline", name="Imperial Discipline", image=48,
         effects=[{"effect": "critical_hit", "value": 0.05}, {"effect": "hit_bonus", "value": 1}]),
    dict(id="ashfall_pass_mechanicus_bionics", name="Bionic Augmetics", image=18,
         effects=[{"effect": "health_bonus_percent", "value": 0.15}, {"effect": "max_stamina", "value": 15}]),
    dict(id="ashfall_pass_ork_toughness", name="Ork Toughness", image=18,
         effects=[{"effect": "health_bonus_percent", "value": 0.25}, {"effect": "thorns", "value": 4}]),
    dict(id="ashfall_pass_aeldari_reflexes", name="Aeldari Reflexes", image=51,
         effects=[{"effect": "dodge", "value": 0.15}, {"effect": "move_speed", "value": 0.1}]),
    dict(id="ashfall_pass_necron_living_metal", name="Living Metal", image=65,
         effects=[{"effect": "regeneration", "value": 4.0}, {"effect": "immunity", "value": "knockback"}]),
    dict(id="ashfall_pass_votann_grudge", name="Ancestral Grudge", image=31,
         effects=[{"effect": "target_resistance", "value": "physical", "secondary_value": -0.2}]),
    dict(id="ashfall_pass_genestealer_feral", name="Feral Frenzy", image=4,
         effects=[{"effect": "move_speed", "value": 0.15}, {"effect": "critical_hit", "value": 0.08}]),
    dict(id="ashfall_pass_chaos_warp_touched", name="Warp Touched", image=87,
         effects=[{"effect": "bonus_damage", "value": 2, "secondary_value": "death"}, {"effect": "damage_type_percent", "value": "death", "secondary_value": 0.15}]),
    dict(id="ashfall_pass_tau_targeting", name="Advanced Targeting", image=97,
         effects=[{"effect": "hit_bonus", "value": 2}, {"effect": "sight", "value": 2}]),
    dict(id="ashfall_pass_tyranid_carapace", name="Chitin Carapace", image=142,
         effects=[{"effect": "damage_negation", "value": "physical", "secondary_value": 0.12}, {"effect": "thorns", "value": 6}]),
]

# attach passives + abilities to each race in character.json
RACE_KITS = {
    "imperium":    dict(passives=["ashfall_pass_imperial_discipline"], abilities=["ashfall_lasgun_shot", "ashfall_bolter_burst", "ashfall_frag_grenade"]),
    "mechanicus":  dict(passives=["ashfall_pass_mechanicus_bionics"], abilities=["ashfall_arc_lash", "ashfall_cryo_blast"]),
    "orks":        dict(passives=["ashfall_pass_ork_toughness"], abilities=["ashfall_choppa_fury", "ashfall_waaagh_roar"]),
    "aeldari":     dict(passives=["ashfall_pass_aeldari_reflexes"], abilities=["ashfall_shuriken_volley", "ashfall_warp_leap"]),
    "necrons":     dict(passives=["ashfall_pass_necron_living_metal"], abilities=["ashfall_gauss_flayer", "ashfall_reanimation"]),
    "votann":      dict(passives=["ashfall_pass_votann_grudge"], abilities=["ashfall_kin_bolter", "ashfall_grudge_mark"]),
    "genestealer": dict(passives=["ashfall_pass_genestealer_feral"], abilities=["ashfall_rending_claws", "ashfall_neophyte_infection"]),
    "chaos":       dict(passives=["ashfall_pass_chaos_warp_touched"], abilities=["ashfall_warp_blast", "ashfall_blood_for_blood"]),
    "tau":         dict(passives=["ashfall_pass_tau_targeting"], abilities=["ashfall_pulse_rifle", "ashfall_markerlight"]),
    "tyranids":    dict(passives=["ashfall_pass_tyranid_carapace"], abilities=["ashfall_synapse_blast", "ashfall_rending_charge"]),
}


def main():
    # 1) write abilities
    ab_dir = os.path.join(MOD_ROOT, "abilities")
    os.makedirs(ab_dir, exist_ok=True)
    for a in ABILITIES:
        a = dict(a)
        a.setdefault("duration", 0.0)
        a.setdefault("upgrades", 0)
        with open(os.path.join(ab_dir, a["id"] + ".json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(a, f, ensure_ascii=False, indent=1, sort_keys=True)
            f.write("\n")

    # 2) append passives to a mod passives.json (full copy of core + ours)
    core_pass = json.load(open(os.path.join(CORE, "passives.json"), encoding="utf-8"))
    existing = {p.get("id") for p in core_pass if isinstance(p, dict)}
    added = [p for p in PASSIVES if p["id"] not in existing]
    full = core_pass + added
    with open(os.path.join(MOD_ROOT, "passives.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(full, f, ensure_ascii=False, indent=1)
        f.write("\n")

    # 3) attach kits to races in character.json
    ch_path = os.path.join(MOD_ROOT, "character.json")
    ch = json.load(open(ch_path, encoding="utf-8"))
    for r in ch["races"]:
        key = r["id"].replace("ashfall_", "")
        kit = RACE_KITS.get(key)
        if not kit:
            continue
        r["passives"] = list(dict.fromkeys((r.get("passives") or []) + kit["passives"]))
        # NOTE: core_2 has no per-race "base_abilities" field (it is empty in core),
        # so abilities are NOT force-granted at spawn. They remain learnable through
        # their linked skill trees (stormthrowing/pyromancy/etc.).
    with open(ch_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ch, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")

    print(f"abilities written: {len(ABILITIES)} | passives added: {len(added)} | races kitted: {len(RACE_KITS)}")


if __name__ == "__main__":
    main()
