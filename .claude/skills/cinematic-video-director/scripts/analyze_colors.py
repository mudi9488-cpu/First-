#!/usr/bin/env python3
"""Farb- und Belichtungsprofil pro Shot und pro Video.

Usage: python3 analyze_colors.py <video> <scenes.json> <out.json> [--exclude-tail 4.2]

Pro Shot (3 Bilder: 25/50/75 %): Palette (k-means, 5 Farben, HEX+RGB+Anteil),
Luma-Mittel, Schwarzwert (p1), Weißwert (p99), Kontrast (Std), Sättigung, Anteil
geclippter Lichter, Farbtemperatur-Proxy (B−R), Schärfe (Laplace-Varianz).
"""
import argparse

import cv2
import numpy as np

from common import hexcol, load_json, save_json


def frame_at(cap, t):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, f = cap.read()
    return f if ok else None


def metrics(frames):
    px = np.concatenate([cv2.resize(f, (72, 128), interpolation=cv2.INTER_AREA).reshape(-1, 3)
                         for f in frames]).astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5)
    _, lab, cen = cv2.kmeans(px, 5, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    cnt = np.bincount(lab.ravel(), minlength=5) / len(lab)
    order = np.argsort(-cnt)
    pal = [{"hex": hexcol(cen[k][::-1]), "rgb": [int(c) for c in cen[k][::-1]],
            "share": round(float(cnt[k]), 3)} for k in order]
    ys, ss, sharp = [], [], []
    for f in frames:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
        ys.append(g)
        ss.append(cv2.cvtColor(f, cv2.COLOR_BGR2HSV)[..., 1].astype(np.float32))
        sharp.append(cv2.Laplacian(g, cv2.CV_32F).var())
    y = np.concatenate([a.ravel() for a in ys]); s = np.concatenate([a.ravel() for a in ss])
    b, g_, r = [float(np.mean(np.concatenate([f[..., c].ravel() for f in frames]))) for c in range(3)]
    return {"palette": pal, "luma_mean": round(float(y.mean()), 1),
            "black_p1": round(float(np.percentile(y, 1)), 1),
            "white_p99": round(float(np.percentile(y, 99)), 1),
            "contrast_std": round(float(y.std()), 1), "sat_mean": round(float(s.mean()), 1),
            "clip_share": round(float((y > 250).mean()), 4),
            "warmth_b_minus_r": round(b - r, 1), "rgb_mean": [round(r, 1), round(g_, 1), round(b, 1)],
            "sharpness": round(float(np.mean(sharp)), 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("scenes"); ap.add_argument("out")
    ap.add_argument("--exclude-tail", type=float, default=0.0,
                    help="Sekunden am Ende ignorieren (z. B. Plattform-Endcard)")
    a = ap.parse_args()
    sc = load_json(a.scenes)
    dur = sc["tech"]["duration"] - a.exclude_tail
    cap = cv2.VideoCapture(a.video)
    res, allf = [], []
    for s in sc["shots"]:
        if s["start"] >= dur:
            continue
        fr = [f for f in (frame_at(cap, s["start"] + s["dur"] * q) for q in (.25, .5, .75)) if f is not None]
        if not fr:
            continue
        m = metrics(fr); m.update(i=s["i"], start=s["start"], dur=s["dur"]); res.append(m)
        allf.append(fr[1])
    keys = ["luma_mean", "black_p1", "white_p99", "contrast_std", "sat_mean", "clip_share",
            "warmth_b_minus_r", "sharpness"]
    w = np.array([r["dur"] for r in res])
    summ = {k: round(float(np.average([r[k] for r in res], weights=w)), 3) for k in keys}
    summ["global_palette"] = metrics(allf)["palette"]
    save_json({"video": a.video, "summary": summ, "shots": res}, a.out)
    print(a.out, {k: summ[k] for k in keys}, [p["hex"] for p in summ["global_palette"]])


if __name__ == "__main__":
    main()
