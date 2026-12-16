"""Einheitliches Folgen-Cover (1080x1920): Szenen-Plate + PROTOTYP-Titel + große Teilnummer + Teaser + Kanalmarke.

Usage: python3 make_cover.py <plate.png> <teil> "<Teaser-Frage>" <out.jpg> [Serientitel, Standard PROTOTYP]
Die Kanalmarke kommt aus branding/local/brand.json (nicht versioniert). Ohne Datei bleibt die Markenzeile weg.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, "/home/user/First-/.claude/skills/cinematic-video-director/scripts")
import overlays as O  # noqa: E402

BRAND = Path(__file__).resolve().parents[1] / "local/brand.json"


def main(plate, part, teaser, out, series="PROTOTYP"):
    W, H = 1080, 1920
    im = Image.open(plate).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x0, y0, x0 + W, y0 + H))
    a = np.asarray(im, np.float32) / 255
    yy = np.linspace(0, 1, H)[:, None, None]
    a = a * (0.55 + 0.45 * np.clip(1 - np.abs(yy - 0.55) * 1.6, 0, 1))      # oben/unten abdunkeln für Schrift
    a = np.clip((a - 0.5) * 1.12 + 0.5, 0, 1)
    base = Image.fromarray((a * 255).astype(np.uint8)).convert("RGBA")
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))                          # weiches dunkles Band hinter dem Teaser
    ImageDraw.Draw(band).rectangle((0, 1250, W, 1500), fill=(0, 0, 0, 150))
    base.alpha_composite(band.filter(ImageFilter.GaussianBlur(40)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    gold, paper = O.rgba("#C9A45C"), O.rgba("#EDE3CC")
    O.spaced(d, (W / 2, 250), series, O.font("title", 120 if len(series) <= 9 else 100), paper, 10)
    d.line((W / 2 - 260, 330, W / 2 + 260, 330), fill=gold, width=3)
    O.spaced(d, (W / 2, 560), f"TEIL {part}", O.font("title", 230), paper, 8)
    words, lines, cur = teaser.split(), [], ""
    for w in words:
        if len(cur) + len(w) > 18:
            lines.append(cur.strip()); cur = ""
        cur += w + " "
    lines.append(cur.strip())
    for k, ln in enumerate(lines):
        O.spaced(d, (W / 2, 1330 + k * 92), ln.upper(), O.font("label", 70), gold, 4)
    if BRAND.exists():
        b = json.loads(BRAND.read_text())
        O.spaced(d, (W / 2, 1700), b.get("endcard", ""), O.font("hud", 62), O.rgba("#B48CFF"), 12)
    glow = lay.filter(ImageFilter.GaussianBlur(14))
    base.alpha_composite(glow); base.alpha_composite(lay)
    base.convert("RGB").save(out, quality=94)
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:6])
