#!/usr/bin/env python3
"""Text-/HUD-Overlays im Referenzstil (PIL, RGBA, 1080×1920). Alle Maße aus der Referenzmessung
(576×1024 -> ×1,875). Stil-Werte zentral in presets/overlays.json.

Elemente
- title(): Serien-Titelkarte (Serif Versal, Goldlinie, gesperrtes „TEIL n“)          Ref: oben, y≈300
- subtitle(): Karaoke-Untertitel – gesprochene Wörter weiß, kommende grau, weicher Schatten  Ref: y≈1462
- choice(): A/B-Wahlkarte (goldene Kreise mit Serif-Buchstaben + Label)              Ref: y≈650
- comment_cta(): „Schreib's in die Kommentare“ (Serif, oben)
- spec(): Fahrzeug-Datenkarte (Serif-Name + goldene Datenzeile)
- timer()/alert()/scan()/welcome()/document(): HUD-Elemente (Mono/Rajdhani)
Jede Funktion bekommt t (Sekunden seit Einblendung) und liefert ein RGBA-Bild (Animation eingebaut).
"""
import json
import re
import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SKILL = Path(__file__).resolve().parents[1]
CFG = json.loads((SKILL / "presets/overlays.json").read_text())
FONTS = Path(CFG["font_dir"])
W, H = 1080, 1920


@lru_cache(maxsize=64)
def font(key, size):
    spec = CFG["fonts"][key]
    f = ImageFont.truetype(str(FONTS / spec["file"]), size)
    if "wght" in spec:
        try:
            f.set_variation_by_axes([spec["wght"]])
        except Exception:
            pass
    return f


def rgba(hexs, a=1.0):
    hexs = hexs.lstrip("#")
    return tuple(int(hexs[i:i + 2], 16) for i in (0, 2, 4)) + (int(255 * a),)


def ease_out(u):
    u = min(1, max(0, u))
    return 1 - (1 - u) ** 3


def fade(t, t_in=0.25, t_out=None, dur=None):
    a = ease_out(t / t_in) if t_in else 1.0
    if t_out is not None and dur is not None:
        a *= min(1.0, max(0.0, (dur - t) / t_out))
    return a


def canvas():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def spaced(draw, xy, text, fnt, fill, tracking, anchor="mm"):
    """Gesperrter Text (Letterspacing in px), zentriert um xy."""
    widths = [draw.textlength(c, font=fnt) for c in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = xy[0] - total / 2 if anchor[0] == "m" else xy[0]
    for c, w in zip(text, widths):
        draw.text((x, xy[1]), c, font=fnt, fill=fill, anchor="lm")
        x += w + tracking
    return total


def shadowed(layer, radius=8, opacity=0.65, offset=(0, 3)):
    """Weicher Schlagschatten unter allen deckenden Pixeln der Ebene."""
    a = layer.split()[3]
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: int(v * opacity)))
    sh = sh.filter(ImageFilter.GaussianBlur(radius))
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.alpha_composite(sh, offset)
    out.alpha_composite(layer)
    return out


def with_alpha(img, a):
    if a >= 0.999:
        return img
    r, g, b, al = img.split()
    return Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))


# ---------------------------------------------------------------- Titel
def title(series, part, t, dur=2.6):
    c = CFG["title"]
    im = canvas()
    d = ImageDraw.Draw(im)
    y = c["y"]
    f1 = font("title", c["size"])
    rise = (1 - ease_out(t / 0.6)) * 18
    spaced(d, (W / 2, y + rise), series, f1, rgba(c["color"]), c["tracking"])
    lw = c["line_w"] * ease_out((t - 0.15) / 0.5)
    if lw > 0:
        d.line((W / 2 - lw / 2, y + c["line_dy"], W / 2 + lw / 2, y + c["line_dy"]), fill=rgba(c["gold"]), width=3)
    spaced(d, (W / 2, y + c["part_dy"] + rise * 0.5), part, font("label", c["part_size"]), rgba(c["gold"]), c["part_tracking"])
    return with_alpha(shadowed(im, 10, 0.55), fade(t, 0.35, 0.4, dur))


# ---------------------------------------------------------------- Untertitel (Karaoke)
def subtitle(words, t_now, highlight=True):
    """words: [(wort, start_s, end_s)] einer Phrase; t_now absolute Zeit. Gesprochen = weiß, kommend = grau."""
    c = CFG["subtitle"]
    im = canvas()
    d = ImageDraw.Draw(im)
    f = font("subtitle", c["size"])
    space = d.textlength(" ", font=f)
    widths = [d.textlength(w, font=f) for w, _, _ in words]
    total = sum(widths) + space * (len(words) - 1)
    x = W / 2 - total / 2
    for (w, s, e), wd in zip(words, widths):
        col = c["color_spoken"] if (not highlight or t_now >= s - 0.02) else c["color_upcoming"]
        d.text((x, c["y"]), w, font=f, fill=rgba(col), anchor="lm")
        x += wd + space
    a = min(1.0, max(0.0, (t_now - words[0][1] + 0.08) / 0.08))
    return with_alpha(shadowed(im, c["shadow_blur"], c["shadow_opacity"], (0, 2)), a)


def split_phrases(words, max_chars=None, max_words=None):
    """Wörter (mit Zeiten) zu Untertitel-Phrasen: erst an Satzenden trennen, dann jeden zu langen Satz in
    k ausgewogene Teile (k = kleinste Anzahl, bei der jeder Teil ≤ max_chars/max_words bleibt) – keine Waisen."""
    c = CFG["subtitle"]
    max_chars = max_chars or c["max_chars"]
    max_words = max_words or c["max_words"]
    sents, cur = [], []
    for w in words:
        cur.append(w)
        if w[0][-1] in ".?!":
            sents.append(cur); cur = []
    if cur:
        sents.append(cur)
    out = []
    for sn in sents:
        n = len(sn)
        for k in range(1, n + 1):
            # Gleichmäßig nach Zeichen teilen (DP-frei: greedy auf Zielbreite total/k), Kommas bevorzugt
            total = len(" ".join(x[0] for x in sn))
            target = total / k
            parts, cur, acc = [], [], 0
            for i, w in enumerate(sn):
                cur.append(w); acc = len(" ".join(x[0] for x in cur))
                left = n - i - 1
                if len(parts) < k - 1 and left > 0 and (acc >= target or (w[0][-1] in ",:–" and acc >= 0.6 * target)):
                    parts.append(cur); cur = []
            if cur:
                parts.append(cur)
            if all(len(" ".join(x[0] for x in p)) <= max_chars and len(p) <= max_words for p in parts):
                break
        out += parts
    return out


# ---------------------------------------------------------------- Wahlkarte
def choice(a_label, b_label, t, chosen=None):
    c = CFG["choice"]
    im = canvas()
    d = ImageDraw.Draw(im)
    for k, (letter, label, cx) in enumerate((("A", a_label, W / 2 - c["dx"]), ("B", b_label, W / 2 + c["dx"]))):
        tt = t - k * 0.12
        if tt <= 0:
            continue
        s = ease_out(tt / 0.35)
        r = c["r"] * (0.85 + 0.15 * s)
        y = c["y"]
        d.ellipse((cx - r, y - r, cx + r, y + r), fill=rgba("#000000", 0.35 * s), outline=rgba(c["gold"], s), width=4)
        d.text((cx, y + 2), letter, font=font("title", c["letter_size"]), fill=rgba(c["gold"], s), anchor="mm")
        for j, ln in enumerate(wrap(label, 16)):
            spaced(d, (cx, y + r + c["label_dy"] + j * (c["label_size"] + 8)), ln, font("label", c["label_size"]),
                   rgba(c["label_color"], s), c["label_tracking"])
    return shadowed(im, 8, 0.6)


def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def comment_cta(t, text="Schreib's in die Kommentare"):
    c = CFG["cta"]
    im = canvas()
    d = ImageDraw.Draw(im)
    d.text((W / 2, c["y"]), text, font=font("title", c["size"]), fill=rgba(c["color"]), anchor="mm")
    return with_alpha(shadowed(im, 8, 0.7), fade(t, 0.3))


# ---------------------------------------------------------------- Datenkarte Fahrzeug
def fit(d, text, key, size, trk, max_w=W - 180):
    """Schriftgröße/Sperrung verkleinern, bis der Text in die Safe-Breite passt."""
    while size > 18:
        f = font(key, size)
        if sum(d.textlength(ch, font=f) for ch in text) + trk * (len(text) - 1) <= max_w:
            break
        size -= 1; trk *= 0.95
    return size, trk


def spec(name, sub, t, dur=4.0):
    c = CFG["spec"]
    im = canvas()
    d = ImageDraw.Draw(im)
    ts, tt = fit(d, name, "title", c["size"], c["tracking"])
    spaced(d, (W / 2, c["y"]), name, font("title", ts), rgba(c["color"]), tt)
    # Unterzeile automatisch auf die Safe-Breite (W − 2·90 px) verkleinern statt abzuschneiden
    size, trk = fit(d, sub, "label", c["sub_size"], c["sub_tracking"])
    spaced(d, (W / 2, c["y"] + c["sub_dy"]), sub, font("label", size), rgba(c["gold"]), trk)
    return with_alpha(shadowed(im, 10, 0.6), fade(t, 0.3, 0.3, dur))


# ---------------------------------------------------------------- HUD
def panel(d, box, alpha=0.62):
    d.rounded_rectangle(box, radius=10, fill=(8, 10, 14, int(255 * alpha)), outline=(255, 255, 255, 40), width=2)


def timer(seconds_left, t, label="SCHLEIFE", status=None):
    c = CFG["hud"]
    im = canvas()
    d = ImageDraw.Draw(im)
    y = c["timer_y"]
    panel(d, (W / 2 - 300, y - 150, W / 2 + 300, y + 150), 0.7 * fade(t, 0.2))
    d.text((W / 2, y - 92), label, font=font("hud", 52), fill=rgba(c["green"]), anchor="mm")
    m, s = divmod(max(0, int(math.ceil(seconds_left))), 60)
    col = c["red"] if seconds_left <= 60 else c["green_bright"]
    d.text((W / 2, y + 8), f"{m:02d}:{s:02d}", font=font("mono", 150), fill=rgba(col), anchor="mm")
    if status:
        d.text((W / 2, y + 108), status, font=font("hud", 46), fill=rgba(c["red"]), anchor="mm")
    glow = im.filter(ImageFilter.GaussianBlur(14))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(glow)
    out.alpha_composite(im)
    return with_alpha(out, fade(t, 0.2))


def small_timer(seconds_left, t):
    c = CFG["hud"]
    im = canvas()
    d = ImageDraw.Draw(im)
    m, s = divmod(max(0, int(math.ceil(seconds_left))), 60)
    col = c["red"] if seconds_left <= 60 else c["green_bright"]
    d.text((W / 2, c["small_timer_y"]), f"{m:02d}:{s:02d}", font=font("mono", 64), fill=rgba(col), anchor="mm")
    return with_alpha(shadowed(im, 6, 0.7), fade(t, 0.2))


def alert(text, t):
    c = CFG["hud"]
    im = canvas()
    d = ImageDraw.Draw(im)
    blink = 0.65 + 0.35 * (math.sin(t * 2 * math.pi * 2.0) > 0)
    y = c["alert_y"]
    tw = d.textlength(text, font=font("hud", 58))
    panel(d, (W / 2 - tw / 2 - 40, y - 52, W / 2 + tw / 2 + 40, y + 52), 0.7)
    d.text((W / 2, y), text, font=font("hud", 58), fill=rgba(c["red"]), anchor="mm")
    return with_alpha(im, fade(t, 0.15) * blink)


def scan(text, t):
    c = CFG["hud"]
    im = canvas()
    d = ImageDraw.Draw(im)
    y = c["scan_y"]
    dots = "." * (1 + int(t * 3) % 3)
    d.text((W / 2, y), text + dots, font=font("hud", 50), fill=rgba(c["cyan"]), anchor="mm")
    # Scanlinie
    sy = 560 + (math.sin(t * 2.4) * 0.5 + 0.5) * 700
    d.line((140, sy, W - 140, sy), fill=rgba(c["cyan"], 0.8), width=3)
    for k in range(4):   # Sucher-Ecken
        x0, y0 = (180, 520) if k in (0, 2) else (W - 180, 520)
        if k >= 2:
            y0 = 1300
        sx = 1 if k in (0, 2) else -1
        sy2 = 1 if k < 2 else -1
        d.line((x0, y0, x0 + sx * 70, y0), fill=rgba(c["cyan"]), width=4)
        d.line((x0, y0, x0, y0 + sy2 * 70), fill=rgba(c["cyan"]), width=4)
    glow = im.filter(ImageFilter.GaussianBlur(10))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(glow)
    out.alpha_composite(im)
    return with_alpha(out, fade(t, 0.15))


def welcome(text, t):
    c = CFG["hud"]
    im = canvas()
    d = ImageDraw.Draw(im)
    y = c["welcome_y"]
    n = int(min(len(text), t * 22))      # Schreibmaschinen-Einblendung
    d.text((W / 2, y), text[:n], font=font("hud", 60), fill=rgba(c["cyan"]), anchor="mm")
    d.text((W / 2, y - 80), "GESICHT ERKANNT", font=font("hud", 40), fill=rgba(c["green"]), anchor="mm")
    glow = im.filter(ImageFilter.GaussianBlur(12))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(glow)
    out.alpha_composite(glow)
    out.alpha_composite(im)
    return out


def document(lines, t):
    c = CFG["hud"]
    im = canvas()
    d = ImageDraw.Draw(im)
    y0 = c["doc_y"]
    panel(d, (170, y0 - 40, W - 170, y0 + 40 + 78 * len(lines)), 0.72 * fade(t, 0.25))
    for k, ln in enumerate(lines):
        tt = t - 0.25 - k * 0.35
        if tt < 0:
            continue
        # '█' fehlt in der Mono-Schrift -> Schwärzung als echte Balken zeichnen
        fnt, col, x, y = font("mono", 50), rgba("#E6E2D8", fade(tt, 0.2)), 220, y0 + 30 + k * 78
        for seg in re.split(r"(█+)", ln):
            if not seg:
                continue
            w = d.textlength("M" * len(seg), font=fnt) if seg[0] == "█" else d.textlength(seg, font=fnt)
            if seg[0] == "█":
                d.rectangle((x, y - 22, x + w, y + 22), fill=col)
            else:
                d.text((x, y), seg, font=fnt, fill=col, anchor="lm")
            x += w
    return im


# ---------------------------------------------------------------- Vollbild-HUD-Plates
def plate_cameras(thumbs, t, loop_from=None):
    """3×4 Kamera-Raster (Überwachungsmonitor). thumbs: Liste von PIL-Bildern (Graustufen-Look)."""
    c = CFG["hud"]
    im = Image.new("RGBA", (W, H), (6, 8, 11, 255))
    d = ImageDraw.Draw(im)
    spaced(d, (W / 2, 250), "ÜBERWACHUNG", font("title", 70), rgba("#EDE3CC"), 6)
    status = "KAMERAS: 12 / 12  ·  LIVE" if loop_from is None or t < loop_from else "KAMERAS: 12 / 12  ·  WIEDERHOLUNG"
    col = c["green"] if loop_from is None or t < loop_from else c["amber"]
    spaced(d, (W / 2, 330), status, font("label", 30), rgba(col), 5)
    cw, ch = 300, 400
    for k in range(12):
        r, q = divmod(k, 3)
        x = 75 + q * (cw + 15)
        y = 420 + r * (ch + 15)
        th = thumbs[k % len(thumbs)].resize((cw, ch))
        im.paste(th, (x, y))
        d.rectangle((x, y, x + cw, y + ch), outline=(255, 255, 255, 60), width=2)
        d.text((x + 12, y + 16), f"CAM {k + 1:02d}", font=font("mono", 24), fill=rgba("#D0D0D0"), anchor="lm")
        if loop_from is not None and t >= loop_from:
            d.text((x + cw - 12, y + ch - 18), "↻ 04:00", font=font("mono", 24), fill=rgba(c["amber"]), anchor="rm")
        else:
            d.ellipse((x + cw - 30, y + 10, x + cw - 14, y + 26), fill=rgba(c["red"]))
    return im


def plate_radio(t, lines=("FUNK  ·  WERKSSCHUTZ", "»Halle 4. Bitte kommen.«", "EINSATZ: VANTEK-WERK")):
    c = CFG["hud"]
    im = Image.new("RGBA", (W, H), (5, 7, 10, 255))
    d = ImageDraw.Draw(im)
    spaced(d, (W / 2, 560), lines[0], font("hud", 56), rgba(c["cyan"]), 6)
    # Wellenform
    import random
    rnd = random.Random(int(t * 30))
    for k in range(60):
        x = 140 + k * 13.5
        a = (0.3 + 0.7 * abs(math.sin(k * 0.45 + t * 9))) * (40 + rnd.random() * 120)
        d.line((x, 900 - a, x, 900 + a), fill=rgba(c["cyan"], 0.9), width=6)
    d.text((W / 2, 1160), lines[1], font=font("subtitle", 54), fill=rgba("#E8E8E8"), anchor="mm")
    d.text((W / 2, 1260), lines[2], font=font("hud", 46), fill=rgba(c["red"]), anchor="mm")
    return im


def plate_map(t, dur=3.0):
    """Tracking-Karte (VANTEK-Leitstand): Straßenraster, roter Punkt fährt die Route ab, Fadenkreuz folgt."""
    import random
    c = CFG["hud"]
    im = Image.new("RGBA", (W, H), (4, 7, 12, 255))
    d = ImageDraw.Draw(im)
    rnd = random.Random(12)
    for k in range(-2, 16):                     # Straßenraster leicht gedreht
        y = 300 + k * 110 + rnd.randint(-20, 20)
        d.line((0, y, W, y - 180), fill=(40, 90, 110, 255), width=rnd.choice((2, 2, 4)))
    for k in range(-2, 12):
        x = 60 + k * 120 + rnd.randint(-20, 20)
        d.line((x, 200, x + 160, H - 200), fill=(40, 90, 110, 255), width=rnd.choice((2, 2, 5)))
    d.line((0, 1040, W, 860), fill=(70, 150, 170, 255), width=9)      # Hauptstraße
    u = min(1.0, t / max(0.5, dur))
    x = 120 + u * 820
    y = 1040 - (x / W) * 180
    for k in range(1, 12):                                              # Spur
        xx = x - k * 22
        d.ellipse((xx - 5, 1040 - (xx / W) * 180 - 5, xx + 5, 1040 - (xx / W) * 180 + 5), fill=(255, 60, 50, max(0, 200 - k * 17)))
    r = 16 + 8 * abs(math.sin(t * 6))
    d.ellipse((x - r * 2.4, y - r * 2.4, x + r * 2.4, y + r * 2.4), outline=rgba(c["red"], 0.6), width=3)
    d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(c["red"]))
    for a in (0, 1, 2, 3):                                              # Fadenkreuz
        dx, dy = [(1, 0), (-1, 0), (0, 1), (0, -1)][a]
        d.line((x + dx * 70, y + dy * 70, x + dx * 120, y + dy * 120), fill=rgba(c["red"]), width=4)
    spaced(d, (W / 2, 250), "VANTEK  ·  ORTUNG", font("hud", 64), rgba("#F21F1A"), 8)
    spaced(d, (W / 2, 330), "ONYX  ·  SIGNAL AKTIV", font("mono", 38), rgba(c["red"]), 4)
    d.text((80, H - 330), "SEKTOR 7  ·  RING NORD  ·  %02d:%02d" % (2, 41 + int(t) % 10), font=font("mono", 34), fill=rgba("#9FB8C8"))
    d.text((80, H - 280), "%3d KM/H" % (176 + int(6 * math.sin(t * 3))), font=font("mono", 34), fill=rgba("#9FB8C8"))
    return im


def plate_car_screen(t, stage=1):
    """Fahrzeug-Display. stage 1: Fernzugriff angefordert (amber). stage 2: Steuerung übernommen (rot, Glitch)."""
    import random
    c = CFG["hud"]
    im = Image.new("RGBA", (W, H), (2, 3, 5, 255))
    d = ImageDraw.Draw(im)
    box = (70, 520, W - 70, 1400)
    d.rounded_rectangle(box, 38, fill=(8, 12, 18, 255), outline=(60, 70, 80, 255), width=3)
    spaced(d, (W / 2, 610), "ONYX", font("hud", 52), rgba("#5FE3FF" if stage == 1 else c["red"]), 14)
    if stage == 1:
        blink = int(t * 2.5) % 2 == 0
        spaced(d, (W / 2, 820), "NACHRICHT VON", font("mono", 40), rgba("#9FB8C8"), 4)
        spaced(d, (W / 2, 900), "VANTEK", font("hud", 110), rgba("#F21F1A"), 10)
        spaced(d, (W / 2, 1060), "FERNZUGRIFF ANGEFORDERT", font("hud", 50), rgba(c["amber"], 1.0 if blink else 0.45), 4)
        p = min(1.0, t / 2.2)
        d.rounded_rectangle((180, 1180, 180 + int(720 * p), 1210), 12, fill=rgba(c["amber"]))
        d.rounded_rectangle((180, 1180, 900, 1210), 12, outline=rgba(c["amber"], 0.5), width=2)
    else:
        rnd = random.Random(int(t * 24))
        spaced(d, (W / 2, 820), "STEUERUNG", font("hud", 66), rgba("#E8E8E8"), 8)
        spaced(d, (W / 2, 930), "VANTEK", font("hud", 130), rgba(c["red"]), 12)
        for k, lab in enumerate(("LENKUNG", "BREMSE", "ANTRIEB")):
            on = t > 0.35 + k * 0.3
            y = 1090 + k * 80
            d.text((260, y), lab, font=font("mono", 44), fill=rgba("#9FB8C8"), anchor="lm")
            d.text((820, y), "EXTERN" if on else "...", font=font("mono", 44), fill=rgba(c["red"] if on else "#9FB8C8"), anchor="rm")
        if rnd.random() < 0.35:                                         # Glitch-Streifen
            for _ in range(3):
                y = rnd.randint(540, 1380)
                d.rectangle((70, y, W - 70, y + rnd.randint(4, 18)), fill=(255, 40, 40, rnd.randint(60, 160)))
    return im


def brand_header(text, t):
    """Markenzeile über der A/B-Wahl (Endkarte). Text kommt aus der lokalen, nicht versionierten Branding-Datei."""
    im = canvas()
    d = ImageDraw.Draw(im)
    spaced(d, (W / 2, 440), text, font("hud", 72), rgba("#B48CFF"), 12)
    spaced(d, (W / 2, 520), "A ODER B?", font("label", 40), rgba(CFG["choice"]["gold"]), 10)
    return with_alpha(shadowed(im, 14, 0.8), fade(t, 0.35))
