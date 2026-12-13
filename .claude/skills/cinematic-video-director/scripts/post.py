#!/usr/bin/env python3
"""Look-Post-Processing + 2,5D-Kamera für gerenderte Plates (numpy/OpenCV, CPU).

Pipeline pro Frame:  plate (+depth) -> Kamera-Crop (push-in/pan/shake) -> DOF (Tiefe)
                     -> Bloom/Halation -> Grade (Preset) -> Vignette -> Korn

CLI (Einzelbild-Test):
  python3 post.py still <plate.png> <out.png> [--preset night_blue] [--focus 12] [--aperture 1.0]

Als Modul: post.shot_frames(plate, depth, n_frames, cam=..., look=...) -> Generator (uint8 RGB)
Presets: presets/color-grading.json (Werte aus der Referenzmessung abgeleitet).
"""
import argparse
import json
import math
from pathlib import Path

import cv2
import numpy as np

SKILL = Path(__file__).resolve().parents[1]
GRADES = json.loads((SKILL / "presets/color-grading.json").read_text()) if (SKILL / "presets/color-grading.json").exists() else {}


def load_plate(path):
    img = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if img.dtype == np.uint16:
        img = img.astype(np.float32) / 65535.0
    else:
        img = img.astype(np.float32) / 255.0
    return cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2RGB)


def load_depth(plate_path, shape):
    p = Path(plate_path).with_suffix("")
    f = Path(str(p) + "_depth.npy")
    if not f.exists():
        return None
    d = np.load(f).astype(np.float32)
    if d.shape[:2] != shape[:2]:
        d = cv2.resize(d, (shape[1], shape[0]), interpolation=cv2.INTER_NEAREST)
    return d


# ---------------------------------------------------------------- Kamera (2,5D)

def _noise1d(t, seed, octaves=3):
    v = 0.0
    amp = 1.0
    for o in range(octaves):
        f = 0.7 * (2 ** o)
        v += amp * math.sin(t * f * 2 * math.pi + seed * 12.9898 + o * 1.7) * math.cos(t * f * 1.3 + seed * 3.1 + o)
        amp *= 0.5
    return v


def ease(u, kind="inout"):
    u = min(1.0, max(0.0, u))
    if kind == "linear":
        return u
    if kind == "out":
        return 1 - (1 - u) ** 3
    if kind == "in":
        return u ** 3
    return u * u * (3 - 2 * u)


def camera_crop(img, depth, t, cam, out_wh):
    """cam: dict(zoom0, zoom1, x0, x1, y0, y1, ease, shake, shake_freq, parallax)
    zoom = Vergrößerung relativ zur Plate-Füllung (1.0 = ganzes Bild). x/y: Mittelpunktverschiebung
    in Bildanteilen. parallax>0 verschiebt nahe Tiefen stärker (einfache Tiefen-Parallaxe)."""
    H, W = img.shape[:2]
    ow, oh = out_wh
    u = ease(t, cam.get("ease", "inout"))
    z = cam.get("zoom0", 1.0) + (cam.get("zoom1", 1.0) - cam.get("zoom0", 1.0)) * u
    cx = 0.5 + cam.get("x0", 0) + (cam.get("x1", 0) - cam.get("x0", 0)) * u
    cy = 0.5 + cam.get("y0", 0) + (cam.get("y1", 0) - cam.get("y0", 0)) * u
    sh = cam.get("shake", 0.0)
    if sh:
        tt = t * cam.get("dur", 3.0) * cam.get("shake_freq", 1.0)
        cx += sh * 0.004 * _noise1d(tt, 1)
        cy += sh * 0.004 * _noise1d(tt, 2)
    # Ausschnitt so wählen, dass Seitenverhältnis = Ausgabe
    cw = W / z
    ch = cw * oh / ow
    if ch > H / z:
        ch = H / z
        cw = ch * ow / oh
    x0 = np.clip(cx * W - cw / 2, 0, W - cw)
    y0 = np.clip(cy * H - ch / 2, 0, H - ch)
    M = np.array([[ow / cw, 0, -x0 * ow / cw], [0, oh / ch, -y0 * oh / ch]], np.float32)
    par = cam.get("parallax", 0.0)
    if par and depth is not None:
        # nahe Pixel stärker verschieben: Remap mit tiefenabhängigem Offset (kleine Werte, sonst Risse)
        shift = par * (u - 0.5) * W * 0.02
        inv = 1.0 / np.maximum(depth, 0.5)
        inv = inv / max(1e-6, np.percentile(inv, 99))
        mx, my = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        img = cv2.remap(img, mx - shift * inv, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        depth = cv2.remap(depth, mx - shift * inv, my, cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT)
    out = cv2.warpAffine(img, M, (ow, oh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    d = cv2.warpAffine(depth, M, (ow, oh), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT) if depth is not None else None
    return out, d


# ---------------------------------------------------------------- Optik

def dof(img, depth, focus, aperture=1.0, max_radius=18, levels=6):
    """Tiefenunschärfe: Zerstreuungskreis ~ aperture * |1/f - 1/d|. Geschichtete Unschärfe."""
    if depth is None or aperture <= 0:
        return img
    coc = aperture * np.abs(1.0 - focus / np.maximum(depth, 0.1)) * 0.35
    coc = np.clip(coc, 0, 1) * max_radius * (img.shape[1] / 1080)
    out = img.copy()
    radii = np.linspace(0, coc.max() + 1e-3, levels + 1)[1:]
    prev = img
    blurred = [img]
    for r in radii:
        k = int(r) * 2 + 1
        blurred.append(cv2.GaussianBlur(img, (k, k), r / 2.0) if k > 1 else img)
    idx = np.clip(coc / (radii[-1] / levels), 0, levels - 1e-3)
    lo = np.floor(idx).astype(int)
    fr = (idx - lo)[..., None]
    stack = np.stack(blurred[:levels + 1])
    hy, hx = np.indices(lo.shape)
    a = stack[lo, hy, hx]
    b = stack[np.minimum(lo + 1, levels), hy, hx]
    out = a * (1 - fr) + b * fr
    return out


def bloom(img, threshold=0.72, strength=0.55, radii=(6, 18, 48, 120), tint=(1.0, 0.95, 0.9)):
    s = img.shape[1] / 1080
    lum = img.max(axis=2, keepdims=True)
    hi = img * np.clip((lum - threshold) / (1 - threshold + 1e-6), 0, 1)
    acc = np.zeros_like(img)
    for k, r in enumerate(radii):
        rr = r * s
        small = cv2.resize(hi, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
        bl = cv2.GaussianBlur(small, (0, 0), rr / 4)
        acc += cv2.resize(bl, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR) / (k + 1) ** 0.6
    acc *= np.array(tint, np.float32)
    return img + acc * strength


def grade(img, g):
    """g: dict(exposure, contrast, pivot, lift(rgb), gain(rgb), gamma, saturation, shadow_tint, highlight_tint, black)"""
    x = img * (2 ** g.get("exposure", 0.0))
    p = g.get("pivot", 0.4)
    x = (x - p) * g.get("contrast", 1.0) + p
    x = x * np.array(g.get("gain", [1, 1, 1]), np.float32) + np.array(g.get("lift", [0, 0, 0]), np.float32)
    lum = (x * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(axis=2, keepdims=True)
    sat = g.get("saturation", 1.0)
    x = lum + (x - lum) * sat
    st = np.array(g.get("shadow_tint", [0, 0, 0]), np.float32)
    ht = np.array(g.get("highlight_tint", [0, 0, 0]), np.float32)
    w = np.clip(1 - lum * 2.5, 0, 1)
    x = x + st * w + ht * np.clip(lum * 1.5 - 0.5, 0, 1)
    x = np.clip(x, 0, None)
    x = x ** (1.0 / g.get("gamma", 1.0))
    b = g.get("black", 0.0)
    x = np.clip((x - b) / (1 - b), 0, 1)
    # weiche Schulter für Lichter (kein hartes Clipping)
    x = np.where(x > 0.85, 0.85 + (1 - np.exp(-(x - 0.85) * 4)) * 0.15, x)
    return np.clip(x, 0, 1)


def vignette(img, strength=0.35, roundness=1.0):
    h, w = img.shape[:2]
    y, x = np.ogrid[:h, :w]
    r = np.sqrt(((x - w / 2) / (w / 2)) ** 2 * roundness + ((y - h / 2) / (h / 2)) ** 2)
    v = 1 - strength * np.clip(r - 0.35, 0, 1) ** 1.6
    return img * v[..., None]


def grain(img, amount=0.022, seed=0, size=1.3):
    rng = np.random.default_rng(seed)
    h, w = img.shape[:2]
    n = rng.standard_normal((int(h / size), int(w / size)), dtype=np.float32)
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_LINEAR)
    lum = img.mean(axis=2, keepdims=True)
    return np.clip(img + n[..., None] * amount * (0.4 + 0.6 * (1 - lum)), 0, 1)


def look(img, depth=None, preset="night_blue", focus=None, aperture=None, seed=0, overrides=None):
    g = dict(GRADES.get(preset, {}))
    if overrides:
        g.update(overrides)
    if depth is not None and (focus or g.get("focus")):
        img = dof(img, depth, focus or g["focus"], aperture if aperture is not None else g.get("aperture", 1.0))
    img = bloom(img, g.get("bloom_threshold", 0.72), g.get("bloom_strength", 0.5),
                tint=g.get("bloom_tint", (1.0, 0.95, 0.9)))
    img = grade(img, g)
    img = vignette(img, g.get("vignette", 0.35))
    img = grain(img, g.get("grain", 0.02), seed=seed)
    return img


def to_u8(img):
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)


def shot_frames(plate, n, cam=None, look_kw=None, out_wh=(1080, 1920), depth=None, seed0=0):
    """Generator: n Frames eines 2,5D-Shots aus einer Plate."""
    img = load_plate(plate) if isinstance(plate, (str, Path)) else plate
    if depth is None and isinstance(plate, (str, Path)):
        depth = load_depth(plate, img.shape)
    cam = dict(cam or {})
    cam.setdefault("dur", n / 30)
    for k in range(n):
        t = k / max(1, n - 1)
        fr, d = camera_crop(img, depth, t, cam, out_wh)
        yield to_u8(look(fr, d, seed=seed0 + k, **(look_kw or {})))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["still"])
    ap.add_argument("plate"); ap.add_argument("out")
    ap.add_argument("--preset", default="night_blue")
    ap.add_argument("--focus", type=float)
    ap.add_argument("--aperture", type=float)
    ap.add_argument("--zoom", type=float, default=1.0)
    a = ap.parse_args()
    img = load_plate(a.plate)
    d = load_depth(a.plate, img.shape)
    fr, dd = camera_crop(img, d, 0, {"zoom0": a.zoom, "zoom1": a.zoom}, (1080, 1920))
    out = look(fr, dd, a.preset, a.focus, a.aperture)
    cv2.imwrite(a.out, cv2.cvtColor(to_u8(out), cv2.COLOR_RGB2BGR))
    print(a.out)


if __name__ == "__main__":
    main()
