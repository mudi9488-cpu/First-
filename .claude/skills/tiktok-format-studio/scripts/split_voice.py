#!/usr/bin/env python3
"""Schneidet eine Sammelaufnahme (eine Rolle, Zeilen durch lange Pausen getrennt) in Einzelzeilen.

Usage: split_voice.py <aufnahme.mp3> <ziel-ordner> "id|Text" "id|Text" ...
Trennt an den N-1 längsten Pausen. Danach IMMER mit words.py prüfen, ob Text und Datei passen.
"""
import subprocess, sys
from pathlib import Path
import numpy as np
SR = 44100
src, out, lines = sys.argv[1], Path(sys.argv[2]), [a.split("|", 1) for a in sys.argv[3:]]
out.mkdir(parents=True, exist_ok=True)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32)
b = int(.01 * SR); n = len(x) // b
rms = np.sqrt((x[:n * b].reshape(n, b) ** 2).mean(1) + 1e-12)
loud = rms > max(rms.max() * 10 ** (-38 / 20), 10 ** (-52 / 20))
idx = np.flatnonzero(loud)
gaps = [(idx[i + 1] - idx[i], idx[i], idx[i + 1]) for i in range(len(idx) - 1) if idx[i + 1] - idx[i] > 12]
cuts = sorted(sorted(gaps, reverse=True)[:len(lines) - 1], key=lambda g: g[1])
if len(cuts) < len(lines) - 1: sys.exit("zu wenige Pausen gefunden")
edges = [idx[0]] + [e for g in cuts for e in (g[1], g[2])] + [idx[-1]]
rest = sorted(gaps, reverse=True)[len(lines) - 1:len(lines)]
print(f"{src}: kleinste Trennpause {min([g[0] for g in cuts], default=0) / 100:.2f}s, größte innere Pause {(rest[0][0] if rest else 0) / 100:.2f}s")
for i, (k, _) in enumerate(lines):
    a = max(0, edges[2 * i] - 4) * b; e = min(n, edges[2 * i + 1] + 12) * b
    seg = x[a:e].copy(); f = int(.01 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-4 * f:] *= np.linspace(1, 0, 4 * f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "160k", str(out / f"{k}.mp3")], input=seg.astype(np.float32).tobytes(), check=True)
