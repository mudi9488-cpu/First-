#!/usr/bin/env python3
"""Sammelaufnahmen in Zeilen schneiden UND Wortzeiten messen, in einem Whisper-Durchgang je Aufnahme (ersetzt split_voice.py + words.py).
zerlegen.py <projekt> n=erzaehler.mp3 d=du.mp3 z=zwirn.mp3      Präfix = Anfangsbuchstabe der ids in lines.json (Reihenfolge wie dort)
Findet die Zeilengrenzen über den Text, nicht über Pausenlängen. WARN = Zeile anhören oder neu aufnehmen."""
import difflib, json, re, subprocess, sys
from pathlib import Path
import numpy as np, torch, whisper
torch.set_num_threads(4); SR = 44100; P = Path(sys.argv[1]); L = json.load(open(P / "lines.json")); out = {}; (P / "voice").mkdir(exist_ok=True)
norm = lambda s: re.sub(r"[^a-zäöüß0-9]", "", s.lower()); M = whisper.load_model("small")
for arg in sys.argv[2:]:
    p, f = arg.split("=", 1); ids = [k for k in L if k.startswith(p)]
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    r = M.transcribe(f, language="de", word_timestamps=True, fp16=False, beam_size=1, temperature=0, condition_on_previous_text=False)
    W = [w for s in r["segments"] for w in s["words"]]; b = [norm(w["word"]) for w in W]; T = [(k, w) for k in ids for w in L[k].split()]; a = [norm(w) for _, w in T]; t = [None] * len(T)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
            for i, j in zip(range(i1, i2), range(j1, j2)): t[i] = (float(W[j]["start"]), float(W[j]["end"]))
    treffer = [q is not None for q in t]; i = 0
    while i < len(t):
        if t[i] is None:
            j = i
            while j < len(t) and t[j] is None: j += 1
            s = t[i - 1][1] if i else 0.; e = t[j][0] if j < len(t) else len(x) / SR; tot = sum(len(T[q][1]) + 1 for q in range(i, j)); c = s
            for q in range(i, j): n = c + max(e - s, .05) * (len(T[q][1]) + 1) / tot; t[q] = (c, n); c = n
            i = j
        i += 1
    h = int(.01 * SR); rms = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1) + 1e-12); laut = rms > rms.max() * 10 ** (-36 / 20)
    for i, (s, e) in enumerate(t):       # Whisper legt Wortanfänge nach Pausen zu früh: auf den ersten hörbaren Moment schieben
        q = int(s * 100); g = [j for j in range(q, min(int(e * 100), len(laut))) if not laut[j]]
        if g and treffer[i]:
            m = max((j for j in g if j - 5 in g or j == q), default=q) + 1
            if m / 100 < e - .06: t[i] = (max(s, m / 100), e)
    G = {k: [i for i, q in enumerate(T) if q[0] == k] for k in ids}; mitte = [0]
    for k, n in zip(ids, ids[1:]):       # Grenze = Mitte der längsten Stille rund um den Übergang
        lo = int((t[G[k][-1]][0] + .05) * 100); hi = min(len(laut), int((t[G[n][0]][1]) * 100) + 1); best = (0, (lo + hi) // 2); i = lo
        while i < hi:
            if laut[i]: i += 1; continue
            j = i
            while j < hi and not laut[j]: j += 1
            best = max(best, (j - i, (i + j) // 2)); i = j
        mitte.append(best[1])
    mitte.append(len(laut))
    for z, k in enumerate(ids):
        i = np.flatnonzero(laut[mitte[z]:mitte[z + 1]]) + mitte[z]; s = max(mitte[z], i[0] - 4); e = min(mitte[z + 1], i[-1] + 12); y = x[s * h:e * h].copy(); f1 = int(.01 * SR); y[:f1] *= np.linspace(0, 1, f1); y[-4 * f1:] *= np.linspace(1, 0, 4 * f1)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-b:a", "160k", str(P / f"voice/{k}.mp3")], input=y.astype(np.float32).tobytes(), check=True)
        d = len(y) / SR; o = s / 100; ws = [[T[q][1], round(min(max(t[q][0] - o, 0), d), 2), round(min(max(t[q][1] - o, .02), d), 2)] for q in G[k]]; ws[0][1] = min(ws[0][1], .06); ok = sum(treffer[q] for q in G[k]) / len(G[k])
        out[k] = {"text": L[k], "dur": round(d, 3), "words": ws}; print("ok  " if ok >= .6 else "WARN", k, f"{d:.2f}s", f"{ok:.2f}", " ".join(f"{w[0]}@{w[1]}" for w in ws), flush=True)
json.dump({k: out[k] for k in L if k in out}, open(P / "voice.json", "w"), ensure_ascii=False, indent=0)
