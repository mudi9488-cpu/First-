#!/usr/bin/env python3
"""Sprecher straffen: innere Pausen kürzen + Tempo (Tonhöhe bleibt).  straffen.py <projekt> <max_pause_s> <tempo> [ausser,zeilen] [nur-präfixe]
Liest voice/*.mp3 + voice.json; Originale bleiben in voice/roh. Mehrfach aufrufbar (geht immer vom Original aus)."""
import json, subprocess, sys, shutil, re
from pathlib import Path
import numpy as np
SR = 44100; P = Path(sys.argv[1]); mp = float(sys.argv[2]); tp = float(sys.argv[3]); aus = set((sys.argv[4] if len(sys.argv) > 4 else "").split(",")); nur = (sys.argv[5] if len(sys.argv) > 5 else "").split(",")
R = P / "voice/roh"; R.mkdir(exist_ok=True)
if not (R / "voice.json").exists(): shutil.copy(P / "voice.json", R)
J = json.load(open(R / "voice.json")); O = json.load(open(P / "voice.json")); g = 0
for k, v in J.items():
    f = P / f"voice/{k}.mp3"
    if not (R / f.name).exists(): shutil.copy(f, R)
    if k in aus or (nur != [""] and not any(k.startswith(n) for n in nur)): continue
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(R / f.name), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()
    b = int(.01 * SR); n = len(x) // b; r = np.sqrt((x[:n * b].reshape(n, b) ** 2).mean(1) + 1e-12); laut = r > r.max() * 10 ** (-34 / 20); keep = np.ones(len(x), bool); i = 0
    while i < n:
        if laut[i]: i += 1; continue
        j = i
        while j < n and not laut[j]: j += 1
        weg = (j - i) - int(mp * 100)
        if i > 0 and j < n and weg > 0: m = (i + j) // 2; keep[(m - weg // 2) * b:(m - weg // 2 + weg) * b] = False
        i = j
    c = np.cumsum(keep); y = x[keep]; W = lambda t: float(c[min(int(t * SR), len(c) - 1)]) / SR / tp
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={tp}", "-b:a", "160k", str(f)], input=y.astype(np.float32).tobytes(), check=True)
    d = len(y) / SR / tp; g += v["dur"] - d; O[k] = {"text": v["text"], "dur": round(d, 3), "words": [[w, round(W(a), 2), round(W(e), 2)] for w, a, e in v["words"]]}
json.dump(O, open(P / "voice.json", "w"), ensure_ascii=False, indent=0); print(f"{g:.1f}s gespart")
