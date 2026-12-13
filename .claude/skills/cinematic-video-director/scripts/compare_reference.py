#!/usr/bin/env python3
"""PHASE 13b – Direkter Vergleich: neue Produktion vs. Referenzvideos (gleiche Analyzer, gleiche Metriken).

1. Analysiert das neue Video mit denselben Skripten wie die Referenzen (Szenen, Farbe, Bewegung, Audio)
2. Tabelle: unser Wert vs. Referenz-Median und -Spanne (min–max über alle Referenzen) + Urteil
3. Side-by-Side-Tafel vergleichbarer dramaturgischer Momente (Eröffnung … Schlussbild)
4. Diagramme: Luma-Histogramm, Farbton-Verteilung, Shot-Längen-Verteilung, Lautheitsverlauf
Ausgabe: <prod>/quality-control/compare/{report.md, side_by_side.jpg, charts.png, ours_*.json}
Usage: python3 compare_reference.py <prod_dir> <video_nosubs.mp4> <mix.wav> [--refs-dir analysis] [--videos references/original-videos]
Hinweis: Keine Einzelmetrik beweist kreative Qualität – die Tabelle zeigt Stilnähe, nicht „Güte“.
"""
import argparse
import glob
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_json, save_json  # noqa: E402

HERE = Path(__file__).resolve().parent
ENDCARD = 4.2
# Dramaturgische Momente: (Name, Anteil der Referenz-Laufzeit, Beat-Schlüsselwort im Plan)
MOMENTS = [("Eröffnungsbild", 0.01, "Hook"), ("Figuren-Vorstellung", 0.14, "Masken"), ("Konflikt / Problem", 0.35, "Problem"),
           ("Tiefpunkt / Fehler", 0.55, "Fehler"), ("Wendepunkt", 0.68, "TWIST"), ("Höhepunkt", 0.78, "Emotional"),
           ("Eskalation", 0.88, "Eskalation"), ("Schlussbild / Wahl", 0.95, "Wahl")]


def run(script, *args):
    subprocess.run([sys.executable, str(HERE / script), *map(str, args)], check=True, capture_output=True)


def ref_stats(refs_dir):
    R = {"scenes": [], "colors": [], "motion": [], "audio": []}
    for f in sorted(glob.glob(f"{refs_dir}/technical/scenes-ref-*.json")):
        R["scenes"].append(load_json(f))
    for f in sorted(glob.glob(f"{refs_dir}/visual/colors-ref-*.json")):
        R["colors"].append(load_json(f))
    for f in sorted(glob.glob(f"{refs_dir}/cinematic/motion-ref-*.json")):
        R["motion"].append(load_json(f))
    for f in sorted(glob.glob(f"{refs_dir}/music/audio-ref-*.json")):
        R["audio"].append(load_json(f))
    return R


def metric_rows(R, ours):
    def coll(kind, fn):
        vals = []
        for d in R[kind]:
            try:
                v = fn(d)
                if v is not None:
                    vals.append(v)
            except Exception:
                pass
        return vals
    defs = [
        ("Ø Shot-Länge (s)", "scenes", lambda d: d["stats"]["mean"], "stil"),
        ("Median Shot-Länge (s)", "scenes", lambda d: d["stats"]["median"], "stil"),
        ("Schnitte pro Minute", "scenes", lambda d: d["stats"]["cuts_per_min"], "stil"),
        ("Anteil Shots < 1 s", "scenes", lambda d: d["stats"]["share_under_1s"], "stil"),
        ("Luma-Mittel (0–255)", "colors", lambda d: d["summary"]["luma_mean"], "stil"),
        ("Schwarzwert p1", "colors", lambda d: d["summary"]["black_p1"], "stil"),
        ("Weißwert p99", "colors", lambda d: d["summary"]["white_p99"], "stil"),
        ("Kontrast (Luma-Std)", "colors", lambda d: d["summary"]["contrast_std"], "stil"),
        ("Sättigung Ø", "colors", lambda d: d["summary"]["sat_mean"], "stil"),
        ("Blau−Rot (Kühle)", "colors", lambda d: d["summary"]["warmth_b_minus_r"], "stil"),
        ("Clipping-Anteil", "colors", lambda d: d["summary"]["clip_share"], "qual-low"),
        ("Schärfe (Laplace-Var.)", "colors", lambda d: d["summary"]["sharpness"], "qual-high"),
        ("Kamera statisch (Zeitanteil)", "motion", lambda d: d["class_time_share"].get("static", 0), "stil"),
        ("Kamera Push-in (Zeitanteil)", "motion", lambda d: d["class_time_share"].get("push_in", 0), "stil"),
        ("Lautheit (LUFS)", "audio", lambda d: d["lufs_integrated"], "info"),
        ("Sprachanteil", "audio", lambda d: d["speech_share"], "stil"),
        ("Wörter/min (in Sprache)", "audio", lambda d: d["wpm_in_speech"], "stil"),
        ("Musik-Tempo (BPM-Schätzer)", "audio", lambda d: d["music_tempo_bpm"], "stil"),
        ("Bass 60–250 Hz Anteil", "audio", lambda d: d["spectral_balance"]["bass_60_250"], "stil"),
        ("Stereo Seite/Mitte", "audio", lambda d: d["stereo_side_mid_ratio"], "stil"),
    ]
    rows = []
    for name, kind, fn, mode in defs:
        rv = coll(kind, fn)
        try:
            ov = fn(ours[kind])
        except Exception:
            ov = None
        if not rv or ov is None:
            continue
        lo, med, hi = min(rv), float(np.median(rv)), max(rv)
        if mode == "stil":
            verdict = "✅ im Referenzbereich" if lo <= ov <= hi else ("⚠️ knapp außerhalb" if lo - 0.15 * (hi - lo + 1e-9) <= ov <= hi + 0.15 * (hi - lo + 1e-9) else "❌ außerhalb")
        elif mode == "qual-low":
            verdict = "✅ besser (weniger)" if ov <= med else "⚠️ höher"
        elif mode == "qual-high":
            verdict = "✅ besser (schärfer)" if ov >= med else "⚠️ weicher"
        else:
            verdict = "ℹ️ bewusst (Plattform-Norm −14 LUFS)"
        rows.append((name, ov, med, lo, hi, verdict))
    return rows


def grab(video, t, size=(270, 480)):
    cap = cv2.VideoCapture(str(video))
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, fr = cap.read()
    cap.release()
    if not ok:
        return np.zeros((size[1], size[0], 3), np.uint8)
    return cv2.resize(fr, size, interpolation=cv2.INTER_AREA)


def side_by_side(prod, video, tl, ref_videos, out):
    from PIL import Image, ImageDraw, ImageFont
    plan_shots = tl["shots"]
    cols = len(ref_videos) + 1
    w, h = 270, 480
    lab = 40
    img = Image.new("RGB", (cols * w + 200, len(MOMENTS) * h + lab), (12, 12, 14))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype("/home/user/First-/video-production/assets/fonts/Lato-Medium.ttf", 20)
    fb = ImageFont.truetype("/home/user/First-/video-production/assets/fonts/Rajdhani-Bold.ttf", 24)
    for c, (rv, name) in enumerate(ref_videos + [(video, "NEU: " + Path(video).stem)]):
        d.text((200 + c * w + 8, 8), name[:26], font=fb, fill=(255, 220, 90) if c == cols - 1 else (220, 220, 220))
    for r, (mname, frac, key) in enumerate(MOMENTS):
        y = lab + r * h
        d.text((8, y + h / 2 - 12), mname, font=f, fill=(230, 230, 230))
        for c, (rv, _) in enumerate(ref_videos):
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(rv)],
                                       capture_output=True, text=True).stdout) - ENDCARD
            fr = grab(rv, max(0.3, dur * frac))
            img.paste(Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)), (200 + c * w, y))
        sh = next((s for s in plan_shots if key.lower() in s["spec"].get("beat", "").lower()), None)
        t = (sh["start"] + sh["dur"] * 0.6) if sh else tl["duration"] * frac
        fr = grab(video, t)
        img.paste(Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)), (200 + (cols - 1) * w, y))
    img.save(out, quality=88)


def hist_data(video, n=60, exclude_tail=0.0):
    cap = cv2.VideoCapture(str(video))
    total = cap.get(cv2.CAP_PROP_FRAME_COUNT) / (cap.get(cv2.CAP_PROP_FPS) or 30)
    total -= exclude_tail
    L = np.zeros(64); Hh = np.zeros(36)
    for k in range(n):
        cap.set(cv2.CAP_PROP_POS_MSEC, total * (k + 0.5) / n * 1000)
        ok, fr = cap.read()
        if not ok:
            continue
        fr = cv2.resize(fr, (288, 512))
        y = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        L += np.histogram(y, 64, (0, 256))[0]
        hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
        m = hsv[..., 1] > 50
        Hh += np.histogram(hsv[..., 0][m], 36, (0, 180))[0]
    return L / max(1, L.sum()), Hh / max(1, Hh.sum())


def charts(R, ours, video, ref_videos_all, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 2, figsize=(13, 9))
    Lr, Hr = np.zeros(64), np.zeros(36)
    for rv in ref_videos_all:
        l, hh = hist_data(rv, 40, ENDCARD); Lr += l; Hr += hh
    Lr /= len(ref_videos_all); Hr /= len(ref_videos_all)
    Lo, Ho = hist_data(video, 60)
    x = np.arange(64) * 4
    ax[0, 0].plot(x, Lr, label="Referenz (Ø 9 Videos)", color="#888"); ax[0, 0].plot(x, Lo, label="Neu", color="#d4a017")
    ax[0, 0].set_title("Helligkeits-Histogramm (Luma)"); ax[0, 0].legend()
    hx = np.arange(36) * 10
    ax[0, 1].bar(hx - 2, Hr, width=4, label="Referenz", color="#888"); ax[0, 1].bar(hx + 2, Ho, width=4, label="Neu", color="#d4a017")
    ax[0, 1].set_title("Farbton-Verteilung (gesättigte Pixel, Hue in Grad)"); ax[0, 1].legend()
    rs = [s["dur"] for d in R["scenes"] for s in d["shots"]]
    os_ = [s["dur"] for s in ours["scenes"]["shots"]]
    bins = np.arange(0, 10.5, 0.5)
    ax[1, 0].hist(rs, bins, density=True, alpha=0.6, label="Referenz", color="#888")
    ax[1, 0].hist(os_, bins, density=True, alpha=0.6, label="Neu", color="#d4a017")
    ax[1, 0].set_title("Shot-Längen-Verteilung (s)"); ax[1, 0].legend()
    for d in R["audio"]:
        ax[1, 1].plot(d["rms_db_per_second"], color="#888", alpha=0.35)
    ax[1, 1].plot(ours["audio"]["rms_db_per_second"], color="#d4a017", lw=2, label="Neu")
    ax[1, 1].set_title("Pegelverlauf (RMS dB/s) – grau: Referenzen"); ax[1, 1].legend()
    fig.tight_layout(); fig.savefig(out, dpi=110)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prod"); ap.add_argument("video"); ap.add_argument("mix")
    ap.add_argument("--refs-dir", default="/home/user/First-/video-production/analysis")
    ap.add_argument("--videos", default="/home/user/First-/video-production/references/original-videos")
    ap.add_argument("--side-refs", default="ref-09,ref-02")
    a = ap.parse_args()
    prod = Path(a.prod)
    od = prod / "quality-control/compare"
    od.mkdir(parents=True, exist_ok=True)
    tl = load_json(prod / "edit/timeline.json")
    # Transkript im Referenzformat aus der Timeline (Skript-Wörter mit Whisper-Zeiten)
    tr = {"segments": [{"words": [{"w": w, "s": s, "e": e} for w, s, e in ln["words"]]} for ln in tl["events"]["lines"]]}
    save_json(tr, od / "ours_transcript.json")
    run("detect_scenes.py", a.video, od / "ours_scenes.json")
    run("analyze_colors.py", a.video, od / "ours_scenes.json", od / "ours_colors.json")
    run("analyze_motion.py", a.video, od / "ours_scenes.json", od / "ours_motion.json")
    run("analyze_audio.py", a.mix, od / "ours_audio.json", "--transcript", od / "ours_transcript.json")
    ours = {"scenes": load_json(od / "ours_scenes.json"), "colors": load_json(od / "ours_colors.json"),
            "motion": load_json(od / "ours_motion.json"), "audio": load_json(od / "ours_audio.json")}
    R = ref_stats(a.refs_dir)
    rows = metric_rows(R, ours)
    refs = [(Path(a.videos) / f"{r}.mp4", r) for r in a.side_refs.split(",")]
    side_by_side(prod, a.video, tl, refs, od / "side_by_side.jpg")
    charts(R, ours, a.video, sorted(Path(a.videos).glob("ref-*.mp4")), od / "charts.png")
    ok = sum(1 for r in rows if r[5].startswith("✅"))
    md = ["# Vergleich neue Produktion vs. Referenz", "",
          f"Gemessen mit denselben Analyzern. {ok}/{len(rows)} Metriken im Referenzbereich bzw. besser.", "",
          "| Metrik | Neu | Referenz-Median | Referenz min–max | Urteil |", "|---|---|---|---|---|"]
    fmt = lambda v: f"{v:.3f}" if abs(v) < 1 else f"{v:.1f}"
    for n, ov, med, lo, hi, vd in rows:
        md.append(f"| {n} | **{fmt(ov)}** | {fmt(med)} | {fmt(lo)}–{fmt(hi)} | {vd} |")
    md += ["", "![Side by side](side_by_side.jpg)", "", "![Charts](charts.png)", "",
           "Hinweis: Referenzen liegen nur als 576×1024-TikTok-Encodes vor; Schärfe/Clipping sind daher Qualitäts-, keine Stilmetriken."]
    (od / "report.md").write_text("\n".join(md), encoding="utf-8")
    save_json({"rows": rows}, od / "metrics.json")
    print("\n".join(md[:len(rows) + 6]))


if __name__ == "__main__":
    main()
