#!/usr/bin/env python3
"""Einzelbilder + beschriftete Kontaktbögen.

Usage:
  python3 extract_frames.py every <video> <outdir> --step 0.25          # Raster alle N s
  python3 extract_frames.py shots <video> <scenes.json> <sheet.jpg>     # 1 Bild pro Shot (Mitte)
  python3 extract_frames.py range <video> <t0> <t1> <sheet.jpg> [--step 1/30]  # Frame-genau
"""
import argparse
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from common import load_json


def grab(video, times, w=180):
    cap = cv2.VideoCapture(str(video))
    out = []
    for t in times:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, f = cap.read()
        if not ok:
            continue
        h = int(f.shape[0] * w / f.shape[1])
        out.append((t, cv2.cvtColor(cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)))
    return out


def sheet(frames, path, cols=8, labels=None):
    if not frames:
        return
    h, w = frames[0][1].shape[:2]
    rows = (len(frames) + cols - 1) // cols
    img = Image.new("RGB", (cols * w, rows * (h + 16)), (20, 20, 20))
    d = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    for k, (t, f) in enumerate(frames):
        x, y = (k % cols) * w, (k // cols) * (h + 16)
        img.paste(Image.fromarray(f), (x, y + 16))
        lab = labels[k] if labels else f"{t:.2f}s"
        d.text((x + 3, y + 2), lab, fill=(255, 220, 80), font=font)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    img.save(path, quality=88)
    print(path, len(frames), "Bilder")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["every", "shots", "range"])
    ap.add_argument("args", nargs="+")
    ap.add_argument("--step", default="0.25")
    ap.add_argument("--width", type=int, default=180)
    ap.add_argument("--cols", type=int, default=8)
    a = ap.parse_args()
    step = eval(a.step, {}, {})  # erlaubt "1/30"
    if a.mode == "every":
        video, outdir = a.args
        Path(outdir).mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", f"fps={1/step}",
                        "-q:v", "3", f"{outdir}/f_%05d.jpg"], check=True)
        print(outdir, len(list(Path(outdir).glob("*.jpg"))), "Bilder")
    elif a.mode == "shots":
        video, scenes, out = a.args
        sh = load_json(scenes)["shots"]
        times = [(s["start"] + s["end"]) / 2 for s in sh]
        labs = [f"#{s['i']} {s['start']:.1f}s ({s['dur']:.1f})" for s in sh]
        sheet(grab(video, times, a.width), out, a.cols, labs)
    else:
        video, t0, t1, out = a.args
        times = list(np.arange(float(t0), float(t1), step))
        sheet(grab(video, times, a.width), out, a.cols)


if __name__ == "__main__":
    main()
