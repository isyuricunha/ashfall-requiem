#!/usr/bin/env python3
"""Generate the mod's icon (64x64) and thumbnail (800x600) as pixel art.

Drawn programmatically so the art is reproducible and carries no third-party
assets: a skull sigil inside a broken halo, ash-grey on charcoal with rust and
gold accents. The title text uses the game's own Romulus font (rendered to
pixels here, not redistributed).
"""
import os
from PIL import Image, ImageDraw, ImageFont

MOD_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.normpath(os.path.join(MOD_ROOT, "..", "core_2"))
FONT = os.path.join(CORE, "assets", "fonts", "romulus.ttf")

CHAR = (26, 24, 24, 255)        # charcoal
ASH = (176, 172, 164, 255)      # bone / ash
ASH_D = (120, 116, 110, 255)    # shadow bone
RUST = (150, 58, 40, 255)       # rust red
GOLD = (196, 158, 78, 255)      # rim
VOID = (12, 11, 11, 255)        # sockets


def draw_sigil(size=32):
    """Pixel-art skull in a broken halo on a `size`x`size` grid."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size // 2

    # background plate
    d.rectangle([0, 0, size - 1, size - 1], fill=CHAR)
    # gold rim
    d.rectangle([0, 0, size - 1, size - 1], outline=GOLD)
    d.rectangle([1, 1, size - 2, size - 2], outline=(120, 92, 44, 255))

    # broken halo (arc with a gap at the top)
    r = size // 2 - 3
    d.arc([c - r, c - r, c + r, c + r], start=200, end=340, fill=RUST, width=2)
    d.arc([c - r, c - r, c + r, c + r], start=20, end=160, fill=RUST, width=2)

    # cranium
    d.ellipse([c - 8, c - 8, c + 8, c + 5], fill=ASH)
    # cheekbones / jaw
    d.rectangle([c - 5, c + 3, c + 5, c + 9], fill=ASH)
    d.rectangle([c - 4, c + 9, c + 4, c + 11], fill=ASH_D)
    # jaw shading
    d.rectangle([c - 5, c + 8, c + 5, c + 8], fill=ASH_D)

    # eye sockets
    d.rectangle([c - 6, c - 3, c - 3, c + 1], fill=VOID)
    d.rectangle([c + 3, c - 3, c + 6, c + 1], fill=VOID)
    # nose
    d.polygon([(c, c + 2), (c - 1, c + 5), (c + 1, c + 5)], fill=VOID)
    # teeth
    for x in range(c - 3, c + 4, 2):
        d.rectangle([x, c + 9, x, c + 10], fill=VOID)
    # rust mark (warp corrosion) on one cheek
    d.rectangle([c + 5, c + 4, c + 6, c + 6], fill=RUST)
    return img


def scale(img, factor):
    return img.resize((img.width * factor, img.height * factor), Image.NEAREST)


def main():
    # icon: 32 grid -> 64 px
    icon = scale(draw_sigil(32), 2)
    icon.save(os.path.join(MOD_ROOT, "ashfall.png"))

    # thumbnail: 800x600 with title
    W, H = 800, 600
    thumb = Image.new("RGBA", (W, H), CHAR)
    d = ImageDraw.Draw(thumb)
    # subtle vertical gradient bands
    for y in range(H):
        t = y / H
        v = int(20 + 16 * t)
        d.line([(0, y), (W, y)], fill=(v, v - 2, v - 2, 255))
    # rust horizon glow
    d.rectangle([0, int(H * 0.72), W, H], fill=(38, 22, 18, 255))
    d.rectangle([0, int(H * 0.72), W, int(H * 0.72) + 2], fill=RUST)

    # big sigil centered
    sig = scale(draw_sigil(32), 8)  # 256px
    thumb.alpha_composite(sig, ((W - sig.width) // 2, 96))

    def font(sz):
        try:
            return ImageFont.truetype(FONT, sz)
        except Exception:
            return ImageFont.load_default()

    def center(text, sz, y, fill):
        f = font(sz)
        bb = d.textbbox((0, 0), text, font=f)
        d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], y), text, font=f, fill=fill)

    center("ASHFALL REQUIEM", 58, 372, GOLD)
    center("a grimdark overhaul for Soulash 2", 26, 448, ASH)
    center("10 factions  ·  enclaves  ·  events  ·  ash", 20, 492, ASH_D)
    thumb.convert("RGBA").save(os.path.join(MOD_ROOT, "ashfall_thumb.png"))

    print("wrote ashfall.png (64x64) and ashfall_thumb.png (800x600)")


if __name__ == "__main__":
    main()
