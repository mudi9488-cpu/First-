#!/usr/bin/env python3
"""Stimmprofil pro Transkript-Segment: Grundfrequenz (pYIN), Tempo, Klangfarbe, Lautheit.

Usage: python3 analyze_voices.py <audio.wav> <transcript.json> <out.json>

Gibt pro Segment f0-Median/-Spanne (Hz), Silben/s (Vokalgruppen-Schätzung), Spektralschwerpunkt
und RMS aus und clustert Segmente grob nach f0+Schwerpunkt in Sprecherprofile. Die Musik liegt
unter der Sprache -> f0-Werte sind Schätzungen (pYIN ignoriert unstimmhafte Rahmen).
"""
import argparse
import re

import librosa
import numpy as np

from common import load_json, save_json


def syllables(text):
    return max(1, len(re.findall(r"[aeiouäöüy]+", text.lower())))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio"); ap.add_argument("transcript"); ap.add_argument("out")
    a = ap.parse_args()
    y, sr = librosa.load(a.audio, sr=16000)
    segs = []
    for s in load_json(a.transcript)["segments"]:
        for part in ([s] if not s["words"] else _split(s)):
            x = y[int(part["start"] * sr): int(part["end"] * sr)]
            if len(x) < sr * 0.3:
                continue
            f0, vf, _ = librosa.pyin(x, fmin=60, fmax=400, sr=sr, frame_length=1024)
            f0 = f0[vf] if vf.any() else np.array([np.nan])
            dur = part["end"] - part["start"]
            segs.append({"start": part["start"], "end": part["end"], "text": part["text"],
                         "f0_median": round(float(np.nanmedian(f0)), 1),
                         "f0_p10_p90": [round(float(np.nanpercentile(f0, 10)), 1),
                                        round(float(np.nanpercentile(f0, 90)), 1)],
                         "syll_per_s": round(syllables(part["text"]) / dur, 2),
                         "centroid": int(np.mean(librosa.feature.spectral_centroid(y=x, sr=sr))),
                         "rms_db": round(float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)), 1)})
    save_json({"segments": segs}, a.out)
    for s in segs:
        print(f"{s['start']:6.2f} f0={s['f0_median']:6.1f} ({s['f0_p10_p90'][0]:.0f}-{s['f0_p10_p90'][1]:.0f}) "
              f"syl/s={s['syll_per_s']:4.1f} cen={s['centroid']:4d} | {s['text']}")


def _split(s):
    """Segment an Satzzeichen in Teilsätze aufteilen (oft wechselt dort der Sprecher)."""
    out, cur = [], []
    for w in s["words"]:
        cur.append(w)
        if re.search(r"[.!?]$", w["w"]):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return [{"start": c[0]["s"], "end": c[-1]["e"], "text": " ".join(w["w"] for w in c)} for c in out]


if __name__ == "__main__":
    main()
