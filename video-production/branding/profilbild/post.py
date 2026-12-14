"""Aura-Post für das Profilbild: farbiger Energie-Schein hinter jeder Figur (aus der Tiefenmaske),
aufsteigende Flammen-Struktur, Bloom, Grading, Vignette, Korn. Ausgabe 1080×1080 + Kreis-Vorschau."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

HERE = Path(__file__).resolve().parent
src = np.asarray(Image.open(HERE / "aura_raw.png")).astype(np.float32)
src = src / (65535.0 if src.max() > 255 else 255.0)
img = src[..., :3]
H, W = img.shape[:2]
dep = np.load(HERE / "aura_raw_depth.npy").astype(np.float32)
if dep.shape != (H, W):
    dep = np.asarray(Image.fromarray(dep).resize((W, H), Image.BILINEAR))
rng = np.random.default_rng(3)

# Figuren-Maske: oberhalb des Horizonts ist alles mit endlicher Tiefe eine Figur
yy, xx = np.mgrid[0:H, 0:W] / np.array([H, W])[:, None, None]
floor = np.median(np.where(dep < 20, dep, np.nan), axis=1)  # pro Zeile meist Boden
floor = np.nan_to_num(floor, nan=1e9)[:, None]
fig = (dep < 20) & (dep < floor - 0.35) & (yy < 0.8)
fig = nd.binary_opening(fig, iterations=1)

# Pro Figur Farbe (nach x-Spalten); Aura = dilatierte, weichgezeichnete Silhouette × Flammen-Noise
AURA = [((0.0, 0.385), (1.0, 0.36, 0.04)),     # SOL  orange
        ((0.385, 0.615), (0.78, 0.55, 1.0)),   # KUNO violett-weiß
        ((0.615, 1.0), (0.15, 0.62, 1.0))]     # MARA eisblau
noise = rng.standard_normal((H // 4, W // 4)).astype(np.float32)
noise = nd.gaussian_filter(noise, (6, 1.6))                          # vertikal gestreckt = Flammenzungen
noise = np.asarray(Image.fromarray(noise).resize((W, H), Image.BICUBIC))
noise = np.clip(0.55 + noise / (noise.std() * 2.2), 0, 1.4)
aura = np.zeros_like(img)
for (x0, x1), col in AURA:
    m = (fig & (xx >= x0) & (xx < x1)).astype(np.float32)
    m = np.roll(m, -int(0.012 * H), axis=0)                           # Schein steigt nach oben
    g = (nd.gaussian_filter(m, W * 0.006) * 1.0 + nd.gaussian_filter(m, W * 0.018) * 1.2
         + nd.gaussian_filter(m, W * 0.05) * 1.6)
    g = g * (0.65 + 0.6 * noise) * np.clip(1.15 - (yy - 0.25) * 0.6, 0.4, 1.2)
    aura += g[..., None] * np.array(col, np.float32)
aura *= (1 - fig.astype(np.float32))[..., None] * 0.62               # nur hinter/um die Figur
# Spiegelung der Aura im nassen Boden
refl = np.zeros_like(aura)
hz = int(0.765 * H)
up = aura[hz - (H - hz):hz][::-1]
refl[hz:hz + len(up)] = up
refl[hz:] *= np.linspace(0.45, 0.05, H - hz)[:, None, None]
img[int(0.8 * H):] *= np.linspace(1, 0.35, H - int(0.8 * H))[:, None, None]  # Boden-Reflex dämpfen
out = img + aura + nd.gaussian_filter(refl, (6, 1, 0))

# Bloom
lum = out.mean(-1, keepdims=True)
hi = np.clip(out - 0.55, 0, None) * (lum > 0.55)
out += sum(nd.gaussian_filter(hi, (r, r, 0)) * w for r, w in ((6, 0.5), (22, 0.45), (60, 0.35)))

# Grading: Schwarz tief, leichtes S, Tiefen kühl
out = np.clip(out, 0, None)
out = out / (1 + out * 0.35) * 1.25                                    # Highlight-Rolloff
out = np.clip(out, 0, 1) ** 1.08
out[..., 2] += 0.012 * (1 - out.mean(-1))
vig = 1 - 0.55 * (((xx - 0.5) ** 2 + (yy - 0.47) ** 2) / 0.5) ** 1.3
out *= vig[..., None]
out += rng.normal(0, 0.012, out.shape).astype(np.float32) * (0.5 + 0.5 * (1 - out))
out = np.clip(out, 0, 1)

im = Image.fromarray((out * 255).astype(np.uint8)).resize((1080, 1080), Image.LANCZOS)
im.save(HERE / "profilbild_aura.png")
im.save(HERE / "profilbild_aura.jpg", quality=95)
# Kreis-Vorschau, wie TikTok/Instagram es anzeigen
mask = Image.new("L", im.size, 0)
ImageDraw.Draw(mask).ellipse((0, 0, 1079, 1079), fill=255)
prev = Image.new("RGB", im.size, (255, 255, 255))
prev.paste(im, mask=mask)
prev.resize((400, 400), Image.LANCZOS).save(HERE / "vorschau_rund.png")
print("OK")
