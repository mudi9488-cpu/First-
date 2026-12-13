#!/usr/bin/env python3
"""Audio-Profil: Lautheit, Sprache/Musik-Anteil, Tempo, Tonart, Impacts, Stille, Spektrum.

Usage: python3 analyze_audio.py <audio.wav> <out.json> [--transcript t.json] [--exclude-tail 4.2]

Messungen (keine Quellentrennung nötig):
- integrierte Lautheit (LUFS, ITU-R BS.1770 via pyloudnorm), True-Peak-Näherung, LRA-Näherung
- Sprache: Zeitfenster aus dem Whisper-Transkript (falls angegeben) -> Sprachanteil, WPM, Pausen
- Musik: Tempo/Beat (librosa) und Tonart (Krumhansl-Schmuckler auf Chroma) aus den Abschnitten OHNE Sprache
- Impacts: Onsets mit starkem Sub-/Tiefbassanteil (< 150 Hz) -> Kandidaten für Booms/Hits
- Whoosh-Kandidaten: breitbandige Anstiege mit hohem Spektralschwerpunkt
- Stille: Abschnitte < -45 dBFS RMS
- Spektrale Balance: Energieanteile Sub/Bass/Mitten/Präsenz/Höhen
"""
import argparse

import librosa
import numpy as np
import pyloudnorm as pyln

from common import load_json, save_json

KEYS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
MAJ = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MIN = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def key_of(chroma):
    v = chroma.mean(axis=1)
    best = max(((np.corrcoef(np.roll(p, k), v)[0, 1], f"{KEYS[k]} {'Dur' if p is MAJ else 'Moll'}")
                for p in (MAJ, MIN) for k in range(12)))
    return best[1], round(float(best[0]), 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio"); ap.add_argument("out")
    ap.add_argument("--transcript")
    ap.add_argument("--exclude-tail", type=float, default=0.0)
    a = ap.parse_args()
    y, sr = librosa.load(a.audio, sr=44100, mono=False)
    stereo = y.ndim == 2
    ym = librosa.to_mono(y) if stereo else y
    end = len(ym) / sr - a.exclude_tail
    ym = ym[: int(end * sr)]
    meter = pyln.Meter(sr)
    data = (y[:, : len(ym)].T if stereo else ym)
    lufs = meter.integrated_loudness(data)
    peak_db = 20 * np.log10(np.max(np.abs(librosa.resample(ym, orig_sr=sr, target_sr=4 * sr // 4))) + 1e-9)
    # Kurzzeit-Lautheit (3 s Fenster, 1 s Hop) -> LRA-Näherung
    st = []
    for t in np.arange(0, end - 3, 1.0):
        seg = data[int(t * sr): int((t + 3) * sr)]
        v = meter.integrated_loudness(seg)
        if np.isfinite(v):
            st.append(v)
    lra = float(np.percentile(st, 95) - np.percentile(st, 10)) if st else None
    hop = 512
    rms = librosa.feature.rms(y=ym, hop_length=hop)[0]
    rdb = 20 * np.log10(rms + 1e-9)
    times = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop)
    # Sprachmaske aus Transkript
    speech = np.zeros(len(rms), bool)
    words = []
    if a.transcript:
        for s in load_json(a.transcript)["segments"]:
            for w in s["words"]:
                words.append(w)
                speech[(times >= w["s"]) & (times <= w["e"])] = True
    sp_dur = float(speech.mean() * end)
    wpm = len(words) / (sp_dur / 60) if sp_dur > 0 else None
    gaps = [round(words[k + 1]["s"] - words[k]["e"], 2) for k in range(len(words) - 1)]
    # Musikabschnitte = keine Sprache
    mus = ym[np.repeat(~speech, hop)[: len(ym)]] if speech.any() else ym
    tempo, beats = librosa.beat.beat_track(y=mus, sr=sr)
    chroma = librosa.feature.chroma_cqt(y=mus[: sr * 60], sr=sr)
    key, kconf = key_of(chroma)
    # Impacts: Onsets mit hohem Tiefbass
    S = np.abs(librosa.stft(ym, n_fft=2048, hop_length=hop))
    f = librosa.fft_frequencies(sr=sr, n_fft=2048)
    low = S[f < 150].sum(0); tot = S.sum(0) + 1e-9
    on = librosa.onset.onset_detect(y=ym, sr=sr, hop_length=hop, units="frames", backtrack=False)
    on_env = librosa.onset.onset_strength(y=ym, sr=sr, hop_length=hop)
    thr = np.percentile(on_env, 90)
    impacts, whooshes = [], []
    cent = librosa.feature.spectral_centroid(S=S, sr=sr)[0]
    for k in on:
        if on_env[k] < thr:
            continue
        lr = float(low[k: k + 8].sum() / tot[k: k + 8].sum())
        t = round(float(times[k]), 2)
        if lr > 0.35 and rdb[k: k + 8].max() > np.percentile(rdb, 80):
            impacts.append({"t": t, "low_ratio": round(lr, 2), "db": round(float(rdb[k: k + 8].max()), 1)})
        elif cent[k] > 4000 and not speech[k]:
            whooshes.append({"t": t, "centroid": int(cent[k])})
    sil, cur = [], None
    for k, v in enumerate(rdb):
        if v < -45 and cur is None:
            cur = times[k]
        elif v >= -45 and cur is not None:
            if times[k] - cur >= 0.25:
                sil.append([round(float(cur), 2), round(float(times[k]), 2)])
            cur = None
    bands = {"sub_20_60": (20, 60), "bass_60_250": (60, 250), "low_mid_250_1k": (250, 1000),
             "mid_1k_4k": (1000, 4000), "presence_4k_8k": (4000, 8000), "air_8k_plus": (8000, 22050)}
    P = (S ** 2).sum(1)
    bal = {k: round(float(P[(f >= lo) & (f < hi)].sum() / P.sum()), 4) for k, (lo, hi) in bands.items()}
    width = None
    if stereo:
        L, R = y[0][: len(ym)], y[1][: len(ym)]
        width = round(float(np.mean((L - R) ** 2) / (np.mean((L + R) ** 2) + 1e-12)), 4)
    # Lautheitskurve 1 s
    curve = [round(float(np.mean(rdb[(times >= t) & (times < t + 1)])), 1) for t in range(int(end))]
    out = {"audio": a.audio, "duration": round(end, 2), "lufs_integrated": round(float(lufs), 1),
           "peak_dbfs": round(float(peak_db), 1), "lra_approx": lra and round(lra, 1),
           "stereo_side_mid_ratio": width, "speech_share": round(sp_dur / end, 3),
           "words": len(words), "wpm_in_speech": wpm and round(wpm), "wpm_overall": round(len(words) / end * 60),
           "pause_median": gaps and round(float(np.median(gaps)), 2),
           "pauses_over_1s": sum(g > 1 for g in gaps),
           "music_tempo_bpm": round(float(np.atleast_1d(tempo)[0]), 1), "music_key": key, "key_conf": kconf,
           "impacts": impacts, "whoosh_candidates": whooshes[:60], "silences": sil,
           "spectral_balance": bal, "rms_db_per_second": curve}
    save_json(out, a.out)
    print(a.out, {k: out[k] for k in ["lufs_integrated", "peak_dbfs", "lra_approx", "speech_share",
                                      "wpm_in_speech", "music_tempo_bpm", "music_key"]},
          "impacts:", len(impacts), "silences:", len(sil))


if __name__ == "__main__":
    main()
