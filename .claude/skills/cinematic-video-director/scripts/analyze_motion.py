#!/usr/bin/env python3
"""Kamerabewegung pro Shot schätzen (globale Ähnlichkeitstransformation aus KLT-Tracking).

Usage: python3 analyze_motion.py <video> <scenes.json> <out.json> [--fps 10]

Pro Shot: mittlere Translation (px/s, normiert auf 1080 px Breite), Zoomrate (%/s),
Rotation (°/s), Jitter (Handheld/Shake), Objekt-Bewegung (Fluss-Residuum) und eine
Klassifikation: static | push_in | pull_out | pan_left/right | tilt_up/down | handheld | shake.
Das ist eine Messung des Bildes, keine Aussage über die echte 3D-Kamera (Dolly vs. Zoom
lassen sich 2D nicht sicher trennen).
"""
import argparse

import cv2
import numpy as np

from common import load_json, save_json


def shot_motion(cap, t0, t1, fps, W=270):
    ts = np.arange(t0 + 0.05, t1 - 0.02, 1 / fps)
    prev, rec = None, []
    for t in ts:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(cv2.resize(f, (W, int(f.shape[0] * W / f.shape[1]))), cv2.COLOR_BGR2GRAY)
        if prev is not None:
            p0 = cv2.goodFeaturesToTrack(prev, 200, 0.01, 6)
            if p0 is not None and len(p0) >= 8:
                p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None)
                a, b = p0[st == 1], p1[st == 1]
                if len(a) >= 8:
                    M, inl = cv2.estimateAffinePartial2D(a, b, ransacReprojThreshold=2.0)
                    if M is not None:
                        s = float(np.hypot(M[0, 0], M[1, 0]))
                        rot = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
                        pred = a @ M[:, :2].T + M[:, 2]
                        resid = float(np.median(np.linalg.norm(b - pred, axis=1)))
                        rec.append((M[0, 2], M[1, 2], s, rot, resid, float(inl.mean())))
        prev = g
    if len(rec) < 2:
        return None
    r = np.array(rec)
    k = 1080 / W * fps  # px/Schritt -> px/s bei 1080 Breite
    dx, dy = r[:, 0] * k, r[:, 1] * k
    zoom = (r[:, 2] - 1) * fps * 100
    jit = float(np.median(np.abs(np.diff(r[:, 0]))) * k + np.median(np.abs(np.diff(r[:, 1]))) * k) / 2  # robust gegen Einzelausreißer
    out = {"tx": round(float(np.median(dx)), 1), "ty": round(float(np.median(dy)), 1),
           "zoom_pct_s": round(float(np.median(zoom)), 2), "rot_deg_s": round(float(np.median(r[:, 3]) * fps), 2),
           "jitter": round(jit, 1), "object_motion": round(float(np.median(r[:, 4]) * k), 1),
           "inliers": round(float(r[:, 5].mean()), 2),
           "accel": round(float(np.polyfit(np.arange(len(dx)), np.hypot(dx, dy), 1)[0]) if len(dx) > 2 else 0, 2)}
    out["class"] = classify(out)
    return out


def classify(m):
    z, tx, ty, j = m["zoom_pct_s"], m["tx"], m["ty"], m["jitter"]
    if m["inliers"] < 0.6:
        return "tracking_3d"   # starke Parallaxe/Fahrzeugbewegung: 2D-Modell passt nicht
    if j > 80:
        return "shake"
    if abs(z) >= 1.5 and abs(z) * 8 >= max(abs(tx), abs(ty)) / 10:
        return "push_in" if z > 0 else "pull_out"
    if max(abs(tx), abs(ty)) >= 25:
        if abs(tx) >= abs(ty):
            return "pan_left" if tx > 0 else "pan_right"   # Bildinhalt wandert nach rechts = Kamera nach links
        return "tilt_up" if ty > 0 else "tilt_down"
    if j > 25:
        return "handheld"
    return "static"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("scenes"); ap.add_argument("out")
    ap.add_argument("--fps", type=float, default=10)
    ap.add_argument("--exclude-tail", type=float, default=0.0)
    a = ap.parse_args()
    sc = load_json(a.scenes)
    end = sc["tech"]["duration"] - a.exclude_tail
    cap = cv2.VideoCapture(a.video)
    res = []
    for s in sc["shots"]:
        if s["start"] >= end or s["dur"] < 0.3:
            continue
        m = shot_motion(cap, s["start"], min(s["end"], end), a.fps)
        if m:
            m.update(i=s["i"], start=s["start"], dur=s["dur"]); res.append(m)
    from collections import Counter
    c = Counter(r["class"] for r in res)
    tot = sum(r["dur"] for r in res) or 1
    share = {k: round(sum(r["dur"] for r in res if r["class"] == k) / tot, 3) for k in c}
    save_json({"video": a.video, "class_time_share": share, "shots": res}, a.out)
    print(a.out, share)


if __name__ == "__main__":
    main()
