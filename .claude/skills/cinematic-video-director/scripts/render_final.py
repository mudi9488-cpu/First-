#!/usr/bin/env python3
"""PHASE 15 – Untertitel (ASS-Karaoke + SRT) und finale Exporte.

Untertitel-Stil = Referenz (presets/overlays.json "subtitle"): Lato Medium, gesprochene Wörter weiß,
kommende grau (#9A9A9A), weicher Schatten, zentriert bei y≈76 %, Phrasen ≤ max_chars / max_words.
ASS-Karaoke {\\k}: Wort springt beim Wortbeginn von Secondary (grau) auf Primary (weiß).

Exporte (<prod>/exports/):
  <name>_master.mp4      H.264 High, CRF 14, 1080x1920/30, AAC 320 kbit/s, mit Untertiteln
  <name>_social.mp4      H.264 CRF 19, maxrate 10 Mbit/s, AAC 192 kbit/s, mit Untertiteln (Upload)
  <name>_nosubs.mp4      wie master, ohne Untertitel
  <name>.ass / .srt      Untertitel-Dateien
  stems/*.wav            dialog, music, sfx, ambience, mix
  <name>_thumb.jpg       Cover (Frame des Twist-Shots + Titel)
  metadata.json          Produktionsdaten
Usage: python3 render_final.py <prod_dir> [--name prototyp_teil1]
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import overlays as O  # noqa: E402
from common import load_json, probe, save_json  # noqa: E402

SUB = O.CFG["subtitle"]


def write_if_changed(path, text):
    """Nur schreiben, wenn sich der Inhalt ändert – sonst würde die mtime alle Exporte unnötig invalidieren."""
    path = Path(path)
    if not (path.exists() and path.read_text(encoding="utf-8") == text):
        path.write_text(text, encoding="utf-8")


def ass_time(t):
    t = max(0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def ass_color(hexs, alpha=0):
    r, g, b = (int(hexs.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    return f"&H{alpha:02X}{b:02X}{g:02X}{r:02X}"


def phrases(tl):
    out = []
    for ln in tl["events"]["lines"]:
        for ph in O.split_phrases([tuple(w) for w in ln["words"]]):
            out.append(ph)
    # Ende jeder Phrase: bis kurz vor die nächste, max +0,6 s nach letztem Wort
    res = []
    for k, ph in enumerate(out):
        nxt = out[k + 1][0][1] if k + 1 < len(out) else ph[-1][2] + 0.6
        res.append((ph, ph[0][1] - 0.05, min(nxt - 0.02, ph[-1][2] + 0.6)))
    return res


NAME = {"size": 60, "tracking": 8, "dy": 118, "color": "#EDE3CC", "min_dur": 1.0, "max_dur": 1.6,
        "colors": {"KUNO": "#EDE3CC", "SOL": "#FF7A2E", "MARA": "#BFD7EA"}}
NAME.update(O.CFG.get("name_label", {}))


def write_ass(tl, path):
    size = SUB["size"]
    margin_v = 1920 - SUB["y"] - int(size * 0.5)
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Name,Cinzel,{NAME['size']},{ass_color(NAME['color'])},{ass_color(NAME['color'])},{ass_color('#000000', 0x60)},{ass_color('#000000', 0x80)},1,0,0,0,100,100,{NAME['tracking']},0,1,1.6,1.0,2,60,60,{margin_v + NAME['dy']},1
Style: Ref,Lato Medium,{int(size * 1.22)},{ass_color(SUB['color_spoken'])},{ass_color(SUB['color_upcoming'])},{ass_color('#000000', 0x70)},{ass_color('#000000', 0x80)},0,0,0,0,100,100,0,0,1,2.2,1.2,2,60,60,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for ph, t0, t1 in phrases(tl):
        parts = []
        cur = t0
        for w, a, b in ph:
            gap = max(0, a - cur)
            parts.append(f"{{\\k{int(round(gap * 100))}}}" if gap > 0.005 else "")
            dur = max(1, int(round((b - a) * 100)))
            parts.append(f"{{\\k{dur}}}{w} ")
            cur = b
        text = "{\\blur3}" + "".join(parts).rstrip()
        ev.append(f"Dialogue: 0,{ass_time(t0)},{ass_time(t1)},Ref,,0,0,0,,{text}")
    # Namens-Label: kurz über dem Untertitel, sobald eine Figur zu sprechen beginnt (plan.json "name_labels": true)
    labels = tl.get("name_labels") or {}
    prev = None
    for ln in tl["events"]["lines"]:
        who = ln["who"]
        if who in labels and who != prev:   # nur beim Sprecherwechsel, nicht bei jeder Zeile derselben Figur
            col = NAME["colors"].get(who, NAME["color"])
            t0 = ln["start"] - 0.05
            t1 = t0 + max(NAME["min_dur"], min(NAME["max_dur"], ln["dur"] + 0.1))
            ev.append(f"Dialogue: 1,{ass_time(t0)},{ass_time(t1)},Name,,0,0,0,,{{\\fad(120,220)\\1c&H{col[5:7]}{col[3:5]}{col[1:3]}&\\blur1.5}}{labels[who].upper()}")
        prev = who
    write_if_changed(path, hdr + "\n".join(ev) + "\n")
    return len(ev)


def write_srt(tl, path):
    def st(t):
        ms = int(round(t * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    rows = []
    for k, (ph, t0, t1) in enumerate(phrases(tl), 1):
        rows.append(f"{k}\n{st(t0)} --> {st(t1)}\n{' '.join(w for w, _, _ in ph)}\n")
    write_if_changed(path, "\n".join(rows))


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def probe_dur(p):
    r = subprocess.run(["ffprobe", "-v", "0", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prod")
    ap.add_argument("--name", default=None)
    ap.add_argument("--thumb-shot", default=None)
    ap.add_argument("--force", action="store_true", help="alle Exporte neu kodieren")
    a = ap.parse_args()
    prod = Path(a.prod)
    plan = load_json(prod / "screenplay/plan.json")
    tl = load_json(prod / "edit/timeline.json")
    name = a.name or f"{plan['series'].lower().replace(' ', '')}_teil{plan['part']}"
    ex = prod / "exports"
    (ex / "stems").mkdir(parents=True, exist_ok=True)
    pic, mix = prod / "edit/picture.mp4", prod / "audio/mix/mix.wav"
    ass, srt = ex / f"{name}.ass", ex / f"{name}.srt"
    n = write_ass(tl, ass)
    write_srt(tl, srt)
    fonts = O.CFG["font_dir"]
    vf = f"ass={ass}:fontsdir={fonts}"
    common_v = ["-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart"]
    want = min(probe_dur(pic), probe_dur(mix))
    srcs = [pic, mix, ass]

    def fresh(out):
        # Export überspringen, wenn er vollständig ist und jünger als alle Eingänge (abgebrochene Encodes werden neu gemacht)
        return (not a.force and out.exists() and out.stat().st_mtime > max(x.stat().st_mtime for x in srcs)
                and abs(probe_dur(out) - want) < 0.2)

    jobs = [("master", ["-vf", vf, "-crf", "14", "-b:a", "320k"]),
            ("nosubs", ["-crf", "14", "-b:a", "320k"]),
            ("social", ["-vf", vf, "-crf", "19", "-maxrate", "10M", "-bufsize", "20M", "-b:a", "192k"])]
    for tag, extra in jobs:
        out = ex / f"{name}_{tag}.mp4"
        if fresh(out):
            print(f"{tag}: aktuell, übersprungen")
            continue
        ff("-i", str(pic), "-i", str(mix), *common_v, "-preset", "slow", *extra,
           "-c:a", "aac", "-ar", "48000", "-shortest", str(out))
    for f in (prod / "audio/mix").glob("*.wav"):
        if f.stem in ("dialog", "music", "sfx", "ambience", "mix"):
            shutil.copy(f, ex / "stems" / f.name)
    # Thumbnail: Twist-Shot (welcome-Overlay) oder angegebener Shot, Mitte des Shots, ohne Untertitel
    tsid = a.thumb_shot or next((o["shot"] for o in tl["events"]["overlays"] if o["type"] == "welcome"), tl["shots"][0]["id"])
    sh = next(s for s in tl["shots"] if s["id"] == tsid)
    ff("-ss", f"{sh['start'] + sh['dur'] * 0.75:.3f}", "-i", str(ex / f"{name}_nosubs.mp4"), "-frames:v", "1", "-q:v", "2",
       str(ex / f"{name}_thumb.jpg"))
    meta = {"name": name, "series": plan["series"], "part": plan["part"], "duration": tl["duration"],
            "shots": len(tl["shots"]), "subtitle_events": n,
            "files": {p.name: probe(p) if p.suffix == ".mp4" else None for p in ex.glob("*.mp4")},
            "mix": load_json(prod / "audio/mix/mix_report.json") if (prod / "audio/mix/mix_report.json").exists() else None,
            "attribution": plan.get("attribution", [])}
    save_json(meta, ex / "metadata.json")
    print("Exporte:", ", ".join(sorted(p.name for p in ex.iterdir())))


if __name__ == "__main__":
    main()
