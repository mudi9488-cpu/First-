#!/usr/bin/env python3
"""Nächstliegende freie Schrift für einen Referenz-Schriftzug finden (Bildvergleich).

Usage: python3 match_font.py <frame.png> <x0,y0,x1,y1> "<Text>" <font1.ttf> [...] [--out sheet.png] [--invert]

Ablauf: Referenz-Ausschnitt binarisieren (helle Schrift) -> Kandidat in gleicher Breite rendern ->
auf gemeinsame Box skalieren -> IoU der Glyphenpixel + Abstand der Strichstärke. Höher = ähnlicher.
"""
import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def binarize(gray):
    _, b = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    ys, xs = np.where(b > 0)
    return b[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def render(text, font, h_target):
    size = 200
    wght = None
    if "@" in font:
        font, wght = font.split("@")
    f = ImageFont.truetype(font, size)
    if wght:
        f.set_variation_by_axes([int(wght)])
    l, t, r, b = f.getbbox(text)
    im = Image.new("L", (r - l + 40, b - t + 40), 0)
    ImageDraw.Draw(im).text((20 - l, 20 - t), text, font=f, fill=255)
    a = np.array(im)
    return binarize(a)


def stroke(b):
    d = cv2.distanceTransform((b > 0).astype(np.uint8), cv2.DIST_L2, 3)
    return float(np.percentile(d[b > 0], 90)) / b.shape[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frame"); ap.add_argument("box"); ap.add_argument("text"); ap.add_argument("fonts", nargs="+")
    ap.add_argument("--out")
    a = ap.parse_args()
    x0, y0, x1, y1 = map(int, a.box.split(","))
    g = cv2.cvtColor(cv2.imread(a.frame), cv2.COLOR_BGR2GRAY)[y0:y1, x0:x1]
    g = cv2.resize(g, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    ref = binarize(g)
    res = []
    tiles = [ref]
    for f in a.fonts:
        c = render(a.text, f, ref.shape[0])
        c = cv2.resize(c, (ref.shape[1], ref.shape[0]), interpolation=cv2.INTER_AREA)
        c = (c > 127).astype(np.uint8) * 255
        inter = np.logical_and(ref > 0, c > 0).sum()
        uni = np.logical_or(ref > 0, c > 0).sum()
        iou = inter / uni
        aspect = abs(np.log((ref.shape[1] / ref.shape[0]) / (c.shape[1] / c.shape[0])))
        sd = abs(stroke(ref) - stroke(c))
        nat = render(a.text, f, 0)
        asp_nat = abs(np.log((ref.shape[1] / ref.shape[0]) / (nat.shape[1] / nat.shape[0])))
        score = iou - 2.0 * sd - 0.5 * asp_nat
        res.append((score, iou, asp_nat, sd, Path(f).name))
        tiles.append(c)
    res.sort(reverse=True)
    for r in res:
        print(f"{r[4]:28s} score={r[0]:.3f} IoU={r[1]:.3f} Seitenverh.-Abw={r[2]:.3f} Strich-Abw={r[3]:.4f}")
    if a.out:
        sheet = np.vstack([np.pad(t, ((6, 6), (0, 0))) for t in tiles])
        cv2.imwrite(a.out, sheet)


if __name__ == "__main__":
    main()
