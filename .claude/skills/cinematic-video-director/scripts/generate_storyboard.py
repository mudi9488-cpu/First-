#!/usr/bin/env python3
"""PHASE 4/6 – Drehbuch (Markdown) + Storyboard (Bildtafel + Markdown) aus plan.json (+ timeline.json, falls da).

Ausgaben:
  <prod>/screenplay/drehbuch.md        Szenen, Dialog, Regie, Ton – lesbar wie ein Kurzfilm-Drehbuch
  <prod>/storyboard/storyboard.md      Tabelle: Shot, Zeit, Dauer, Plate, Kamera, Text, Ton, Funktion
  <prod>/storyboard/storyboard.jpg     Bildtafel (Plate-Vorschau je Shot, Kamera-Rahmen, Dauer, Text)
Plate-Bilder: scenes/plates/<plate>.png, sonst scenes/drafts/<plate>.png, sonst Platzhalter-Kachel mit Beschreibung.
Usage: python3 generate_storyboard.py <prod_dir>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_json  # noqa: E402

FONT = "/home/user/First-/video-production/assets/fonts/"
CAM_WORDS = lambda c: ("Push-in" if c.get("zoom1", 1) > c.get("zoom0", 1) + 0.01 else
                       "Pull-out" if c.get("zoom1", 1) < c.get("zoom0", 1) - 0.01 else
                       "Seitfahrt" if abs(c.get("x1", 0) - c.get("x0", 0)) > 0.01 else "statisch") + \
                      (f" {c.get('zoom0', 1):.2f}→{c.get('zoom1', 1):.2f}" if c else "") + \
                      (f", Shake {c['shake']}" if c.get("shake") else "") + (f", Ease {c['ease']}" if c.get("ease") else "")


def plate_img(prod, name):
    for d in ("plates", "drafts"):
        p = prod / "scenes" / d / f"{name}.png"
        if p.exists():
            return Image.open(p).convert("RGB")
        q = prod / "scenes" / d / name / "f_0001.png"
        if q.exists():
            return Image.open(q).convert("RGB")
    return None


def main(prod):
    prod = Path(prod)
    plan = load_json(prod / "screenplay/plan.json")
    tl = load_json(prod / "edit/timeline.json") if (prod / "edit/timeline.json").exists() else None
    times = {s["id"]: (s["start"], s["dur"]) for s in tl["shots"]} if tl else {}
    cast = plan.get("cast", {})
    # ---------------- Drehbuch
    out = [f"# {plan['series']} – Teil {plan['part']}", "",
           f"Format 9:16 · {plan.get('fps', 30)} fps · Ziel {plan.get('target_duration', [80, 95])[0]}–{plan.get('target_duration', [80, 95])[1]} s"
           + (f" · Ist {tl['duration']:.1f} s" if tl else ""), "",
           "**Besetzung:** " + " · ".join(f"{k} ({v.get('engine')}/{v.get('fx', 'none')})" for k, v in cast.items()), ""]
    for s in plan["shots"]:
        t = times.get(s["id"])
        head = f"### {s['id'].upper()}" + (f" · {t[0]:05.2f}s · {t[1]:.2f}s" if t else "") + (f" — *{s['beat']}*" if s.get("beat") else "")
        out += [head, "", f"*Bild:* `{s.get('plate')}`" + (f" → `{s['plate_b']}`" if s.get("plate_b") else "")
                + f" · Kamera: {CAM_WORDS(s.get('cam', {}))} · Grade: {s.get('grade')}" + (" · Regen" if s.get("rain") else ""), ""]
        for o in s.get("overlays", []):
            out.append(f"> EINBLENDUNG ({o['type']}): " + ", ".join(f"{k}={v}" for k, v in o.items() if k != "type"))
        for ln in s.get("lines", []):
            out.append(f"**{ln['who']}:** {ln['text']}  ")
        snd = [e["id"] for e in s.get("sfx", [])]
        if snd or s.get("music"):
            out.append(f"\n*Ton:* {', '.join(snd)}" + (f" · Musik-Cue: **{s['music']}**" if s.get("music") else ""))
        out.append("")
    (prod / "screenplay/drehbuch.md").write_text("\n".join(out), encoding="utf-8")
    # ---------------- Storyboard (Tabelle)
    sb = prod / "storyboard"
    sb.mkdir(exist_ok=True)
    rows = ["| Shot | Start | Dauer | Plate | Kamera | Text | Ton | Funktion |", "|---|---|---|---|---|---|---|---|"]
    for s in plan["shots"]:
        t = times.get(s["id"], (None, None))
        txt = " / ".join(f"{l['who']}: {l['text']}" for l in s.get("lines", [])) or "—"
        rows.append(f"| {s['id']} | {t[0]:.2f} | {t[1]:.2f} | {s.get('plate')} | {CAM_WORDS(s.get('cam', {}))} | {txt} | "
                    f"{', '.join(e['id'] for e in s.get('sfx', []))} {('♪' + s['music']) if s.get('music') else ''} | {s.get('beat', '')} |"
                    if t[0] is not None else
                    f"| {s['id']} | – | – | {s.get('plate')} | {CAM_WORDS(s.get('cam', {}))} | {txt} | | {s.get('beat', '')} |")
    (sb / "storyboard.md").write_text(f"# Storyboard {plan['series']} Teil {plan['part']}\n\n![Tafel](storyboard.jpg)\n\n" + "\n".join(rows) + "\n",
                                      encoding="utf-8")
    # ---------------- Bildtafel
    w, h, cols = 216, 384, 9
    n = len(plan["shots"])
    rws = (n + cols - 1) // cols
    cap = 120
    board = Image.new("RGB", (cols * w, rws * (h + cap)), (12, 12, 14))
    d = ImageDraw.Draw(board)
    f1 = ImageFont.truetype(FONT + "Rajdhani-Bold.ttf", 22)
    f2 = ImageFont.truetype(FONT + "Lato-Medium.ttf", 14)
    for k, s in enumerate(plan["shots"]):
        x, y = (k % cols) * w, (k // cols) * (h + cap)
        im = plate_img(prod, s.get("plate", "")) if not s.get("hud") else None
        if im is not None:
            W0, H0 = im.size
            z = s.get("cam", {}).get("zoom0", 1.0)
            cw, ch = W0 / 1.2 / z, H0 / 1.2 / z
            im = im.crop((int((W0 - cw) / 2), int((H0 - ch) / 2), int((W0 + cw) / 2), int((H0 + ch) / 2))).resize((w, h))
            board.paste(im, (x, y))
            z1 = s.get("cam", {}).get("zoom1", 1.0) / max(z, 1e-3)
            if abs(z1 - 1) > 0.01:   # Endrahmen des Push-ins
                bw, bh = w / z1, h / z1
                d.rectangle((x + (w - bw) / 2, y + (h - bh) / 2, x + (w + bw) / 2, y + (h + bh) / 2), outline=(255, 200, 60), width=2)
        else:
            d.rectangle((x + 4, y + 4, x + w - 4, y + h - 4), outline=(80, 160, 120), width=2)
            d.text((x + 12, y + h / 2), f"HUD: {s.get('hud', s.get('plate'))}", font=f1, fill=(120, 220, 160))
        t = times.get(s["id"])
        d.text((x + 6, y + 6), s["id"].upper() + (f"  {t[1]:.1f}s" if t else ""), font=f1, fill=(255, 220, 80))
        txt = " ".join(l["text"] for l in s.get("lines", []))[:110]
        lines, cur = [], ""
        for wd in txt.split():
            if len(cur) + len(wd) > 30:
                lines.append(cur); cur = wd
            else:
                cur = (cur + " " + wd).strip()
        lines.append(cur)
        for j, ln in enumerate(lines[:5]):
            d.text((x + 6, y + h + 6 + j * 18), ln, font=f2, fill=(225, 225, 225))
        if s.get("beat"):
            d.text((x + 6, y + h + cap - 22), s["beat"][:32], font=f2, fill=(200, 160, 90))
    board.save(sb / "storyboard.jpg", quality=88)
    print("->", prod / "screenplay/drehbuch.md", sb / "storyboard.md", sb / "storyboard.jpg")


if __name__ == "__main__":
    main(sys.argv[1])
