#!/usr/bin/env python3
"""Stimmen objektiv vergleichen (ohne Hören): Verständlichkeit + Prosodie.

Usage: python3 voice_benchmark.py "<Referenztext>" a.wav b.wav ... [--out report.json]

Pro Datei: Whisper-Rücktranskription -> Wortfehlerrate (WER), f0-Streuung in Halbtönen
(Monotonie-Maß; natürliche Erzählstimme ~2–4 HT), Silben/s, Pausenanteil, Clipping.
Kein Ersatz für ein menschliches Ohr – aber reproduzierbar und gut für Regressionen.
"""
import argparse
import json
import re

import librosa
import numpy as np


def norm(t):
    return re.sub(r"[^a-zäöüß ]", "", t.lower()).split()


def wer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    d = np.zeros((len(r) + 1, len(h) + 1), int)
    d[:, 0] = range(len(r) + 1); d[0, :] = range(len(h) + 1)
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (r[i - 1] != h[j - 1]))
    return d[-1, -1] / max(1, len(r))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("text"); ap.add_argument("files", nargs="+")
    ap.add_argument("--out"); ap.add_argument("--model", default="small")
    a = ap.parse_args()
    import whisper
    m = whisper.load_model(a.model, device="cpu")
    rows = []
    for f in a.files:
        y, sr = librosa.load(f, sr=16000)
        hyp = m.transcribe(f, language="de", fp16=False)["text"]
        f0, vf, _ = librosa.pyin(y, fmin=50, fmax=400, sr=sr)
        st = 12 * np.log2(f0[vf] / np.nanmedian(f0[vf])) if vf.any() else np.array([0])
        rms = librosa.feature.rms(y=y)[0]
        pause = float((20 * np.log10(rms + 1e-9) < -40).mean())
        syl = len(re.findall(r"[aeiouäöüy]+", a.text.lower())) / (len(y) / sr)
        rows.append({"file": f, "wer": round(wer(a.text, hyp), 3), "hyp": hyp.strip(),
                     "f0_median": round(float(np.nanmedian(f0[vf])), 1) if vf.any() else None,
                     "f0_spread_st": round(float(np.std(st)), 2), "syll_per_s": round(syl, 2),
                     "pause_share": round(pause, 3), "clip": int((np.abs(y) > 0.99).sum()),
                     "dur": round(len(y) / sr, 2)})
        print(json.dumps(rows[-1], ensure_ascii=False))
    if a.out:
        json.dump(rows, open(a.out, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
