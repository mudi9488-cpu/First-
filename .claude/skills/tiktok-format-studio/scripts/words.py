#!/usr/bin/env python3
"""Wortzeiten für alle Zeilen: words.py <lines.json> <ordner mit id.mp3> <voice.json> [nur,diese,zeilen]
lines.json = {"id": "Text", ...}. Prüft per Whisper, ob Datei und Text zusammenpassen (WARN = anhören/neu aufnehmen).
Sprache über SPRACHE=en, sonst Deutsch."""
import json, os, sys, re, difflib, subprocess
import torch, whisper
torch.set_num_threads(4)
lines = json.load(open(sys.argv[1])); d = sys.argv[2]; only = sys.argv[4].split(",") if len(sys.argv) > 4 else None
m = whisper.load_model("small"); out = json.load(open(sys.argv[3])) if only else {}
norm = lambda s: re.sub(r"[^a-zäöüß0-9]", "", s.lower())
for k, text in lines.items():
    if only and k not in only: continue
    f = f"{d}/{k}.mp3"
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
    target = text.split(); a = [norm(w) for w in target]; best = None
    for prompt in (None, text):      # zweiter Versuch mit Textvorgabe nur, wenn der erste schwach ist
        r = m.transcribe(f, language=os.environ.get("SPRACHE", "de"), word_timestamps=True, fp16=False, initial_prompt=prompt, condition_on_previous_text=False)
        ws = [w for s in r["segments"] for w in s["words"]]; b = [norm(w["word"]) for w in ws]
        q = difflib.SequenceMatcher(None, "".join(a), "".join(b)).ratio()
        if best is None or q > best[0]: best = (q, r, ws, b)
        if q > .9: break
    ratio, r, ws, b = best
    t = [None] * len(target)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            for i, j in zip(range(i1, i2), range(j1, j2)): t[i] = (ws[j]["start"], ws[j]["end"])
        elif tag == "replace" and i2 - i1 == j2 - j1:
            for i, j in zip(range(i1, i2), range(j1, j2)): t[i] = (ws[j]["start"], ws[j]["end"])
    i = 0
    while i < len(t):            # Lücken nach Wortlänge verteilen
        if t[i] is None:
            j = i
            while j < len(t) and t[j] is None: j += 1
            s = t[i - 1][1] if i else 0.04; e = t[j][0] if j < len(t) else dur - .1
            tot = sum(len(target[q]) + 1 for q in range(i, j)); p = s
            for q in range(i, j):
                n = p + max(e - s, .05) * (len(target[q]) + 1) / tot; t[q] = (p, n); p = n
            i = j
        i += 1
    out[k] = {"text": text, "dur": round(dur, 3), "words": [[w, round(float(x[0]), 2), round(float(x[1]), 2)] for w, x in zip(target, t)]}
    print(f"{'WARN' if ratio < .75 else 'ok  '} {k} {dur:.2f}s {ratio:.2f} | {r['text'].strip()}", flush=True)
json.dump(out, open(sys.argv[3], "w"), ensure_ascii=False, indent=0)
