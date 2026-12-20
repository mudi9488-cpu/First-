#!/usr/bin/env python3
"""Mischt Stimmen + Geräusche nach timeline.js zu renders/mix.wav (48 kHz, Stereo) und schreibt die SRT.

Usage: python3 scripts/mix.py <projekt-ordner>
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 48000
ROOT = Path(sys.argv[1]).resolve()
TL = json.loads((ROOT / "timeline.js").read_text().split("=", 1)[1].strip().rstrip(";"))
N = int(TL["total"] * SR)


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def band(x, lo, hi):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    m = np.ones_like(f)
    if lo:
        m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi:
        m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, n)


def room(x, decay=0.5, mix=0.35):
    rng = np.random.default_rng(3)
    L = int(decay * 4 * SR)
    ir = rng.standard_normal(L) * np.exp(-np.arange(L) / (decay * SR))
    ir = band(ir, 150, 2500)
    ir /= np.sqrt(np.sum(ir ** 2))
    n = len(x) + L
    wet = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)
    out = wet * mix
    out[: len(x)] += x * (1 - mix)
    return out


L = np.zeros(N)
R = np.zeros(N)


def place(x, at, gain=1.0, pan=0.0):
    i = int(round(at * SR))
    if i >= N:
        return
    x = x[: N - i] * gain
    gl = np.cos((pan + 1) * np.pi / 4)
    gr = np.sin((pan + 1) * np.pi / 4)
    L[i: i + len(x)] += x * gl * 1.414
    R[i: i + len(x)] += x * gr * 1.414


def db(v):
    return 10 ** (v / 20)


# ---- Stimmen
def level(x, target_db=-20.0):
    """Sprachpegel angleichen: RMS über die lauten 20-ms-Blöcke auf target_db."""
    blk = int(0.02 * SR)
    n = len(x) // blk
    r = np.sqrt(np.mean(x[: n * blk].reshape(n, blk) ** 2, 1))
    act = r[r > 10 ** (-45 / 20)]
    cur = 20 * np.log10(np.sqrt(np.mean(act ** 2)) + 1e-9)
    return x * 10 ** ((target_db - cur) / 20)


for v in TL["voice"]:
    x = level(load(ROOT / "assets" / "voice" / f"{v['id']}.mp3"))
    w = v["who"]
    if w == "glass":
        # durch die Glastür von draußen: dumpf, etwas Raum, leicht links
        x = band(x, 200, 2800)
        x = room(x, 0.3, 0.18)
        place(x, v["at"], db(-1.0), 0.0)
    elif w == "door":
        # Stimme draußen hinter der geschlossenen Haustür, durch den Flur gehört: dumpf, Raum
        x = band(x, 180, 2600)
        x = room(x, 0.4, 0.25)
        place(x, v["at"], db(-2.0), -0.15)
    elif w == "phone":
        # Notruf über Lautsprecher: Telefonband, leicht angezerrt
        x = band(x, 320, 3300)
        x = np.tanh(x * 2.2) / 2.2
        place(x, v["at"], db(-2.5), 0.15)
    elif w == "sandra":
        # Sandra steht im Flur: etwas Raum, leicht links
        x = band(x, 100, 0)
        x = room(x, 0.3, 0.12)
        place(x, v["at"], db(-1.0), -0.12)
    elif w == "cop":
        # Polizist im Flur: etwas Raum, mittig
        x = band(x, 100, 0)
        x = room(x, 0.3, 0.12)
        place(x, v["at"], db(-0.5), 0.0)
    elif w == "copout":
        # Polizist draußen vor der offenen Haustür: mehr Raum, etwas weiter weg
        x = band(x, 140, 6000)
        x = room(x, 0.45, 0.25)
        place(x, v["at"], db(-1.5), 0.05)
    elif w == "fake":
        # Mann in der offenen Haustür: etwas Raum, mittig
        x = band(x, 110, 0)
        x = room(x, 0.35, 0.18)
        place(x, v["at"], db(-1.0), 0.0)
    elif w == "radio":
        # Polizeifunk: schmales Band, angezerrt, leises Rauschen
        x = band(x, 400, 3000)
        x = np.tanh(x * 3.0) / 3.0
        x = x + band(np.random.default_rng(3).standard_normal(len(x)), 600, 4000) * 0.012
        place(x, v["at"], db(-2.0), -0.1)
    elif w in ("vidk", "vidj", "vidp"):
        # Ton aus dem Handy-Video: kleiner Lautsprecher, draußen aufgenommen
        x = band(x, 300, 5000)
        x = np.tanh(x * 1.6) / 1.6
        x = room(x, 0.2, 0.25)
        place(x, v["at"], db(-3.0 if w != "vidk" else -5.0), 0.05)
    elif w == "matsfar":
        # Mats flüstert am Fenster, hinten rechts
        x = band(x, 150, 6000)
        x = room(x, 0.45, 0.3)
        place(x, v["at"], db(-7.0), 0.55)
    elif w == "mats":
        x = band(x, 120, 0)
        x = room(x, 0.3, 0.15)
        place(x, v["at"], db(-1.5), 0.1)
    else:
        # Merle: nah, trocken, mittig
        x = band(x, 90, 0)
        place(x, v["at"], db(0))

# ---- Geräusche
sfx = {}
def S(name):
    if name not in sfx:
        sfx[name] = load(ROOT / "assets" / "sfx" / f"{name}.wav")
    return sfx[name]

PAN = {"floor_creak": 0.45, "switch": 0.5, "siren": -0.1, "key_lock": -0.2, "door_creak": -0.35, "rattle": 0.1, "glass_knock": 0.05, "ring": 0.15}
for e in TL["sfx"]:
    place(S(e["id"]), e["at"], e["gain"] * db(-7), PAN.get(e["id"], 0.0))

for b in TL["beds"]:
    x = S(b["id"])
    if "every" in b:
        t = b["from"]
        k = 0
        while t < b["to"]:
            place(x * (1.0 if k % 2 == 0 else 0.7), t, b["gain"] * db(-4), -0.3)
            t += b["every"]
            k += 1
        continue
    d = b["to"] - b["from"]
    n = int(d * SR)
    seg = np.resize(x, n).copy()
    f = int(0.8 * SR)
    seg[:f] *= np.linspace(0, 1, f)
    seg[-f:] *= np.linspace(1, 0, f)
    if b["id"] == "drone":
        # Stille-Moment: Fläche bleibt vor der Auflösung kurz weg (bei 39.0 übernimmt der Schlag)
        tt = np.arange(n) / SR + b["from"]
        seg *= 1.0
    place(seg, b["from"], b["gain"] * db(-3))

# Schritte
def step():
    n = int(0.12 * SR); tt = np.arange(n) / SR
    rng = np.random.default_rng(11)
    return band(rng.standard_normal(n), 60, 900) * np.exp(-tt / 0.02) * 0.6 + np.sin(2 * np.pi * 70 * tt) * np.exp(-tt / 0.03)
st = step() / np.max(np.abs(step()))
for a, b in TL.get("porchsteps", []):
    k = 0
    t = a
    while t < b:
        place(band(st, 80, 1200) * (0.9 if k % 2 else 1.0) * (0.4 + 0.6 * (t - a) / (b - a)), t, db(-15), -0.05)
        t += 0.55; k += 1
for a, b in TL.get("runsteps", []):
    k = 0
    t = a
    while t < b:
        place(st * (0.9 if k % 2 else 1.0) * (1 - 0.6 * (t - a) / (b - a)), t, db(-12), -0.05)
        t += 0.3; k += 1
for a, b in TL["steps"]:
    k = 0
    t = a
    while t < b:
        place(st * (0.9 if k % 2 else 1.0), t, db(-16), -0.15 if k % 2 else 0.15)
        t += 0.52; k += 1

# Stille vor der Abstimmung: Raumton allein (33.4–35.0) wird zusätzlich gesenkt
tt = np.arange(N) / SR
duck = np.ones(N)
fo = tt > TL['total'] - 0.6
duck[fo] = np.linspace(1, 0.0, fo.sum())
L *= duck
R *= duck

mix = np.stack([L, R], 1)
peak = np.max(np.abs(mix))
mix = mix / peak * db(-1.5)
out = ROOT / "renders" / "mix.wav"
out.parent.mkdir(exist_ok=True)
with wave.open(str(out), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
print("mix", out, f"{N / SR:.2f}s")

# ---- SRT (gleiche Häppchen wie im Bild)
WORDS = json.loads((ROOT / "assets" / "voice" / "words.json").read_text())
chunks = []
for v in TL["voice"]:
    cur = []
    def flush():
        global cur
        if cur:
            chunks.append([v["at"] + cur[0][1], v["at"] + cur[-1][2] + .12, " ".join(w[0] for w in cur), v["who"]])
        cur = []
    for w in WORDS[v["id"]]:
        cur.append(w)
        if len(cur) >= 3 or w[0][-1] in ".!?:,…“":
            flush()
    flush()
for j in range(len(chunks) - 1):
    chunks[j][1] = min(chunks[j][1] + .25, chunks[j + 1][0])

def ts(x):
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"

NAMES = {"merle": "", "read": "", "mats": "Mats: ", "sandra": "Sandra: ", "phone": "(Notruf) ", "glass": "(Glastür) ", "cop": "Polizist: ", "copout": "Polizist: ", "fake": "Mann: ", "radio": "(Funk) ", "vidk": "(Video) Mats: ", "vidj": "(Video) Mann: ", "vidp": "(Video) Papa: ", "matsfar": "Mats: ", "door": "(Haustür) "}
lines = [f"{j}\n{ts(a)} --> {ts(b)}\n{NAMES[w]}{x}\n" for j, (a, b, x, w) in enumerate(chunks, 1)]
(ROOT / "renders" / "eine-luegt-10.srt").write_text("\n".join(lines), encoding="utf-8")
print("srt ok", len(lines))
