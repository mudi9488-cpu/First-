#!/usr/bin/env python3
"""Style-Bible-Paletten: gruppiert alle Shots aller Referenzen nach Licht-Charakter und leitet je
Szenenkategorie eine Palette (HEX/RGB) + Zielwerte ab.

Kategorien (regelbasiert, nachvollziehbar statt Black-Box-Clustering):
  night_exterior   Luma < 45 und Blau > Rot (warmth_b_minus_r > 2)
  night_warm       Luma < 45 und warmth <= 2 (Natriumlicht, Feuer, Rücklichter)
  interior_mid     45 <= Luma < 75
  bright           Luma >= 75 (Tag, helle Hallen, Schnee, Titelkarten)
Eingabe: analysis/visual/colors-ref-*.json   Ausgabe: style-bible/palettes.json + palettes.png
Usage: python3 style_palettes.py <analysis_dir> <out_dir>
"""
import glob
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from sklearn.cluster import KMeans


def category(s):
    l, w = s["luma_mean"], s.get("warmth_b_minus_r", 0)
    if l < 45:
        return "night_exterior" if w > 2 else "night_warm"
    if l < 75:
        return "interior_mid"
    return "bright"


def main(analysis, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    cats = {}
    for f in sorted(glob.glob(f"{analysis}/visual/colors-ref-*.json")):
        d = json.load(open(f))
        ref = Path(f).stem.replace("colors-", "")
        for s in d["shots"]:
            c = category(s)
            cats.setdefault(c, {"shots": [], "colors": [], "weights": []})
            cats[c]["shots"].append({"ref": ref, **{k: s[k] for k in ("luma_mean", "black_p1", "white_p99", "contrast_std",
                                                                     "sat_mean", "warmth_b_minus_r") if k in s}})
            for p in s["palette"]:
                cats[c]["colors"].append(p["rgb"]); cats[c]["weights"].append(p["share"])
    res = {}
    for c, v in cats.items():
        X = np.array(v["colors"], float); wts = np.array(v["weights"], float)
        k = min(7, len(X))
        km = KMeans(k, n_init=10, random_state=0).fit(X, sample_weight=wts)
        share = np.bincount(km.labels_, weights=wts, minlength=k); share /= share.sum()
        order = np.argsort(-share)
        pal = [{"hex": "#%02X%02X%02X" % tuple(int(round(x)) for x in km.cluster_centers_[i]),
                "rgb": [int(round(x)) for x in km.cluster_centers_[i]], "share": round(float(share[i]), 3)} for i in order]
        st = v["shots"]
        def rng(key):
            a = np.array([s[key] for s in st if key in s]);
            return [round(float(np.percentile(a, 10)), 1), round(float(np.median(a)), 1), round(float(np.percentile(a, 90)), 1)]
        res[c] = {"n_shots": len(st), "refs": sorted({s["ref"] for s in st}), "palette": pal,
                  "luma_mean_p10_med_p90": rng("luma_mean"), "black_p1": rng("black_p1"), "white_p99": rng("white_p99"),
                  "contrast_std": rng("contrast_std"), "sat_mean": rng("sat_mean"), "warmth_b_minus_r": rng("warmth_b_minus_r")}
    json.dump(res, open(out / "palettes.json", "w"), indent=1)
    # Farbtafel
    rows = list(res)
    W, rh = 1400, 150
    im = Image.new("RGB", (W, rh * len(rows)), (20, 20, 22))
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype("/home/user/First-/video-production/assets/fonts/Lato-Medium.ttf", 20)
    except Exception:
        f = None
    for r, c in enumerate(rows):
        y = r * rh
        d.text((10, y + 8), f"{c}  ({res[c]['n_shots']} Shots, Luma {res[c]['luma_mean_p10_med_p90'][1]})", fill=(230, 230, 230), font=f)
        x = 10
        for p in res[c]["palette"]:
            w = int((W - 20) * p["share"])
            d.rectangle((x, y + 40, x + w, y + rh - 30), fill=tuple(p["rgb"]))
            if w > 70:
                lum = sum(p["rgb"]) / 3
                d.text((x + 6, y + rh - 58), p["hex"], fill=(0, 0, 0) if lum > 120 else (240, 240, 240), font=f)
            x += w
    im.save(out / "palettes.png")
    for c in rows:
        print(c, res[c]["n_shots"], [p["hex"] for p in res[c]["palette"]])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
