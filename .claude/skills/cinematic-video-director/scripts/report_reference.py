#!/usr/bin/env python3
"""Messdaten einer Referenz (scenes/colors/motion/audio/transcript) zu einem Markdown-Bericht bündeln.

Usage: python3 report_reference.py <analysis-root> <ref-id> <out.md> [--title "..."]
Erwartet: technical/scenes-<id>.json, visual/colors-<id>.json, cinematic/motion-<id>.json,
          music/audio-<id>.json, voices/transcript[-medium]-<id>.json
"""
import argparse
from collections import Counter
from pathlib import Path

from common import load_json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("rid"); ap.add_argument("out")
    ap.add_argument("--title", default="")
    a = ap.parse_args()
    R = Path(a.root)
    sc = load_json(R / f"technical/scenes-{a.rid}.json")
    co = load_json(R / f"visual/colors-{a.rid}.json")
    mo = load_json(R / f"cinematic/motion-{a.rid}.json")
    au = load_json(R / f"music/audio-{a.rid}.json")
    tp = R / f"voices/transcript-medium-{a.rid}.json"
    tr = load_json(tp if tp.exists() else R / f"voices/transcript-{a.rid}.json")
    t, s, c = sc["tech"], sc["stats"], co["summary"]
    L = [f"# {a.rid} {a.title}".strip(), "",
         "> Gemessen = Zahlen aus den Skripten. Beobachtet/Vermutung ist im Text markiert.", "",
         "## Technik (gemessen)", "",
         "| Eigenschaft | Wert |", "|---|---|"]
    for k, v in [("Dauer", f"{t['duration']} s"), ("Auflösung", f"{t['width']}×{t['height']} (9:16)"),
                 ("Framerate", f"{t['fps']} fps konstant"), ("Video", f"{t['vcodec']} {t.get('profile')}, {t['vbitrate']//1000} kbit/s, {t['pix_fmt']}, {t['color_space']}"),
                 ("Audio", f"{t['acodec']} {t['sample_rate']} Hz, {t['channels']} ch, {(t['abitrate'] or 0)//1000} kbit/s"),
                 ("Shots", s["n_shots"]), ("Shotlänge Ø / Median", f"{s['mean']} s / {s['median']} s"),
                 ("kürzester / längster", f"{s['min']} s / {s['max']} s"), ("Schnitte/min", s["cuts_per_min"]),
                 ("Anteil <1 s / 1–3 s / >3 s", f"{s['share_under_1s']:.0%} / {s['share_1_to_3s']:.0%} / {s['share_over_3s']:.0%}")]:
        L.append(f"| {k} | {v} |")
    L += ["", "## Bild (gemessen, ohne Plattform-Endcard)", "", "| Metrik | Wert |", "|---|---|"]
    for k in ["luma_mean", "black_p1", "white_p99", "contrast_std", "clip_share", "warmth_b_minus_r", "sharpness"]:
        L.append(f"| {k} | {c[k]} |")
    L += ["", "Globale Palette: " + " ".join(f"`{p['hex']}` ({p['share']:.0%})" for p in c["global_palette"]), "",
          "## Kamera (gemessen, 2D-Bildbewegung)", "",
          "Zeitanteile: " + ", ".join(f"{k} {v:.0%}" for k, v in sorted(mo["class_time_share"].items(), key=lambda x: -x[1])), "",
          "## Audio (gemessen)", "", "| Metrik | Wert |", "|---|---|"]
    for k in ["lufs_integrated", "peak_dbfs", "lra_approx", "speech_share", "words", "wpm_in_speech",
              "wpm_overall", "pause_median", "music_tempo_bpm", "music_key", "key_conf", "stereo_side_mid_ratio"]:
        L.append(f"| {k} | {au.get(k)} |")
    L += ["", "Impacts (Tiefbass-Onsets): " + ", ".join(f"{i['t']}s" for i in au["impacts"]) or "–",
          "", "## Shot-Liste (gemessen) mit Kamera-Klasse und Helligkeit", "",
          "| # | Start | Dauer | Kamera | Zoom %/s | Luma | Palette |", "|---|---|---|---|---|---|---|"]
    mm = {m["i"]: m for m in mo["shots"]}
    cc = {x["i"]: x for x in co["shots"]}
    for sh in sc["shots"]:
        m, x = mm.get(sh["i"], {}), cc.get(sh["i"], {})
        pal = " ".join(f"`{p['hex']}`" for p in x.get("palette", [])[:3])
        L.append(f"| {sh['i']} | {sh['start']:.2f} | {sh['dur']:.2f} | {m.get('class','–')} | {m.get('zoom_pct_s','–')} | {x.get('luma_mean','–')} | {pal} |")
    # Volltranskript = Drittinhalt -> eigene Datei (gitignored, Repo ist öffentlich); Bericht verlinkt nur
    tx = Path(a.out).with_name(Path(a.out).stem + "-transkript.md")
    T = [f"# Transkript {a.rid} (Whisper, automatisch – Eigennamen fehleranfällig; nur lokal, nicht im Repo)", ""]
    T += [f"- `{g['start']:6.2f}–{g['end']:6.2f}` {g['text']}" for g in tr["segments"]]
    L += ["", f"## Transkript", "", f"Lokal: `{tx.name}` ({len(tr['segments'])} Segmente; Drittinhalt, nicht im öffentlichen Repo)."]
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    tx.write_text("\n".join(T) + "\n")
    Path(a.out).write_text("\n".join(L) + "\n")
    print(a.out)


if __name__ == "__main__":
    main()
