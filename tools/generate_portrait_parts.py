#!/usr/bin/env python3
"""Generate faction portrait parts (art) for Ashfall Requiem - v2.

The portrait system needs FOUR things in sync:
  1. the tilesheet PNG  (assets/gfx/portraits/portrait_parts.png, 52x52 grid)
  2. frames[] in portrait_parts.json  (pixel rects, z-order)
  3. meta.layers[] in portrait_parts.json (part -> slot `group`, same z-order)
  4. an assets.json override pointing the "portraits" tilesheet at our PNG
  5. restrictions.json entries keyed by the exact part name

v1 inserted frames without matching layers and without the tilesheet
override, so the engine drew the wrong things (race thumbnails turned into
scenery). This version inserts BOTH entries at the same z position and ships
an assets.json with the tilesheet override.
"""
import copy
import json
import os
from PIL import Image

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.normpath(os.path.join(MOD_ROOT, "..", "core_2"))
TS = 52


def framekey(name):
    return f"generated_portraits \u2014 obrysyy ({name}).aseprite"


FACTIONS = {
    # faction: base race, skin recolor, cloth recolor, eye glow
    "imperium":    dict(base="0",  skin=None,              cloth=(110, 85, 55),  eyes=None),
    "mechanicus":  dict(base="1",  skin=None,              cloth=(150, 35, 30),  eyes=(255, 90, 40)),
    "orks":        dict(base="8",  skin=(70, 120, 50),     cloth=(90, 80, 55),   eyes=(210, 230, 90)),
    "aeldari":     dict(base="2",  skin=(235, 228, 218),   cloth=(55, 105, 120), eyes=None),
    "necrons":     dict(base="17", skin=(150, 170, 155),   cloth=(90, 105, 95),  eyes=(90, 255, 140)),
    "votann":      dict(base="1",  skin=(228, 185, 150),   cloth=(115, 90, 60),  eyes=None),
    "genestealer": dict(base="0",  skin=(170, 120, 165),   cloth=(80, 55, 90),   eyes=(205, 90, 225)),
    "chaos":       dict(base="0",  skin=(200, 178, 168),   cloth=(95, 30, 30),   eyes=(225, 60, 60)),
    "tau":         dict(base="0",  skin=(150, 170, 185),   cloth=(90, 110, 145), eyes=None),
    "tyranids":    dict(base="31", skin=(165, 90, 135),    cloth=(120, 60, 100), eyes=(235, 60, 80)),
}

# slot group -> (anchor part used as art source, how many variants)
SLOTS = {
    "5_Base_body":  dict(anchor="body1", n=2),
    "6_Base_face":  dict(anchor="face1", n=2),
    "9_Ears":       dict(anchor="ears_human1", n=2),
    "15_Eyes":      dict(anchor="goblin_eyes1", n=1),
    "13_Nose":      dict(anchor="nose1", n=1),
    "17_Mouths":    dict(anchor="mouth1", n=1),
    "24_Hair_TOP_SHORT": dict(anchor="hair_top_fringe1", n=1),
}


def is_skin(r, g, b):
    return r > 95 and g > 70 and b > 55 and r >= g >= b and (r - b) < 95


def is_dark(r, g, b):
    return r < 95 and g < 95 and b < 95


def is_cloth(r, g, b):
    return (max(r, g, b) - min(r, g, b)) > 45 and not is_skin(r, g, b)


def recolor(img, skin=None, cloth=None):
    px = img.load()
    for y in range(TS):
        for x in range(TS):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if skin and is_skin(r, g, b):
                px[x, y] = (skin[0], skin[1], skin[2], a)
            elif cloth and is_cloth(r, g, b):
                px[x, y] = (cloth[0], cloth[1], cloth[2], a)
    return img


def eyes_only(src, color):
    """Keep only two eye dots (for the 15_Eyes slot)."""
    px = src.load()
    out = Image.new("RGBA", (TS, TS), (0, 0, 0, 0))
    op = out.load()
    dark = [(x, y) for y in range(TS // 2) for x in range(TS)
            if px[x, y][3] > 0 and px[x, y][0] < 70 and px[x, y][1] < 70 and px[x, y][2] < 70]
    if dark:
        ys = [y for _, y in dark]
        mid = (min(ys) + max(ys)) // 2
        band = [(x, y) for x, y in dark if abs(y - mid) <= 2]
        pts = [min(band, key=lambda t: t[0]), max(band, key=lambda t: t[0])] if band else dark[:2]
    else:
        pts = [(18, 22), (33, 22)]
    for (x, y) in pts[:2]:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                xx, yy = x + dx, y + dy
                if 0 <= xx < TS and 0 <= yy < TS:
                    op[xx, yy] = color + (255,)
    return out


def main():
    core_port = os.path.join(CORE, "portraits")
    parts = json.load(open(os.path.join(core_port, "portrait_parts.json"), encoding="utf-8"))
    sheet_core = Image.open(os.path.join(CORE, "assets", "gfx", "portraits", "portrait_parts.png")).convert("RGBA")

    frames = parts["frames"]
    layers = parts["meta"]["layers"]

    frame_names = [k.split("(", 1)[1].rsplit(")", 1)[0] for k in frames]
    layer_by_name = {l["name"]: l for l in layers if "name" in l}

    # build new parts
    new_parts = []  # (part_name, PIL image, group, anchor_name)
    for faction, tr in FACTIONS.items():
        rid = f"ashfall_{faction}"
        for group, cfg in SLOTS.items():
            anchor = cfg["anchor"]
            if anchor not in layer_by_name:
                continue
            fi = frame_names.index(anchor)
            x, y = frames[list(frames)[fi]]["frame"]["x"], frames[list(frames)[fi]]["frame"]["y"]
            src = sheet_core.crop((x, y, x + TS, y + TS))
            for n in range(cfg["n"]):
                suffix = f"_{faction}" if cfg["n"] == 1 else f"_{faction}_{n + 1}"
                name = f"{anchor}{suffix}"
                if name in layer_by_name:
                    continue
                if group == "15_Eyes":
                    img = eyes_only(src, tr["eyes"] or (210, 210, 210))
                else:
                    img = recolor(src.copy(), tr["skin"], tr["cloth"])
                new_parts.append((name, img, group, anchor))

    # extend the tilesheet: new columns to the right
    W, H = sheet_core.size
    start_x = ((W + TS - 1) // TS) * TS
    new_w = start_x + TS * len(new_parts)
    sheet = Image.new("RGBA", (new_w, H), (0, 0, 0, 0))
    sheet.paste(sheet_core, (0, 0))

    for i, (name, img, group, anchor) in enumerate(new_parts):
        sheet.paste(img, (start_x + i * TS, 0))

    # rebuild frames + layers with matching insertion points
    new_frames = {}
    new_layers = []
    inserted = set()
    for k, v in frames.items():
        n = k.split("(", 1)[1].rsplit(")", 1)[0]
        new_frames[k] = v
        if n in layer_by_name:
            new_layers.append(layer_by_name[n])
        for j, (name, img, group, anchor) in enumerate(new_parts):
            if anchor == n and name not in inserted:
                nx = start_x + j * TS
                new_frames[framekey(name)] = {
                    "frame": {"x": nx, "y": 0, "w": TS, "h": TS},
                    "rotated": False, "trimmed": False,
                    "spriteSourceSize": {"x": 0, "y": 0, "w": TS, "h": TS},
                    "sourceSize": {"w": TS, "h": TS}, "duration": 100,
                }
                new_layers.append({"name": name, "group": group, "opacity": 255, "blendMode": "normal"})
                inserted.add(name)

    meta = copy.deepcopy(parts["meta"])
    meta["size"] = {"w": new_w, "h": H}
    meta["layers"] = [l for l in new_layers if l]

    os.makedirs(os.path.join(MOD_ROOT, "portraits"), exist_ok=True)
    os.makedirs(os.path.join(MOD_ROOT, "assets", "gfx", "portraits"), exist_ok=True)
    sheet.save(os.path.join(MOD_ROOT, "assets", "gfx", "portraits", "portrait_parts.png"), optimize=True)
    json.dump({"frames": new_frames, "meta": meta},
              open(os.path.join(MOD_ROOT, "portraits", "portrait_parts.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    # assets.json override for the portraits tilesheet.
    # IMPORTANT: every other path in core's assets.json is relative to core_2
    # ("assets/..."), so it must be re-rooted at data/mods/core_2/ or the game
    # fails to open fonts/sfx and never boots.
    assets = json.load(open(os.path.join(CORE, "assets.json"), encoding="utf-8"))

    def reroot(obj):
        if isinstance(obj, dict):
            return {k: reroot(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [reroot(v) for v in obj]
        if isinstance(obj, str) and obj.startswith("assets/"):
            return "data/mods/core_2/" + obj
        return obj

    assets = reroot(assets)
    for t in assets["graphics"]["tilesheets"]:
        if t.get("name") == "portraits":
            t["file"] = "data/mods/ashfall_requiem/assets/gfx/portraits/portrait_parts.png"
    json.dump(assets, open(os.path.join(MOD_ROOT, "assets.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print(f"new parts: {len(new_parts)} | sheet: {new_w}x{H} | frames: {len(new_frames)} | layers: {len(meta['layers'])}")


if __name__ == "__main__":
    main()
