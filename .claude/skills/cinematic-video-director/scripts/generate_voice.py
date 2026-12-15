#!/usr/bin/env python3
"""Alle Sprechzeilen einer plan.json vertonen (lokal, CPU) + Figuren-Effekte.

Usage: python3 generate_voice.py <plan.json> <out_dir> [--only s07,s14] [--force]

Engines (in plan.cast):
  coqui  – Coqui-TTS (idiap-Fork), z. B. tts_models/de/thorsten/vits (Erzähler, Apache-2.0-Modell)
  piper  – Piper (GitHub-Release v0.0.2), z. B. karlsson-low
  file   – vorhandene Aufnahme (ElevenLabs-Export, eigene Stimme): cast.X.dir/<shot>_<k>.(wav|mp3|flac)
Effekte (cast.X.fx): narrator | mask_deep | mask_chrome | radio | none  (+ pitch in Halbtönen)

Ausgabe: <out_dir>/<shot>_<k>.wav (48 kHz mono, normalisiert) und lines.json mit Dauern.
Cache: Zeilen werden nur neu erzeugt, wenn sich Text/Stimme/FX geändert haben (Hash).
"""
import argparse
import hashlib
import json
import re
import sys
import wave
from pathlib import Path

import numpy as np

SR = 48000
PIPER_DIR = Path.home() / ".cache" / "piper-voices"
PIPER_URL = "https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-de-{name}.tar.gz"

NUM = {"1.400": "vierzehnhundert", "1,9": "eins Komma neun", "0:40": "vierzig Sekunden"}


def speakable(text):
    """Text für TTS aufbereiten (Zahlen/Sonderzeichen ausschreiben, Gedankenstrich = Pause)."""
    for k, v in NUM.items():
        text = text.replace(k, v)
    text = text.replace("–", ",").replace("…", ",")
    return re.sub(r"\s+", " ", text).strip()


_COQUI = {}


def tts_coqui(text, model, speed):
    from TTS.api import TTS
    if model not in _COQUI:
        _COQUI[model] = TTS(model_name=model, progress_bar=False)
    t = _COQUI[model]
    try:
        t.synthesizer.tts_model.length_scale = 1.0 / speed
    except Exception:
        pass
    wav = np.array(t.tts(text=text), dtype=np.float32)
    return wav, t.synthesizer.output_sample_rate


_PIPER = {}


def tts_piper(text, name, speed):
    import subprocess
    from piper import PiperVoice, SynthesisConfig
    if name not in _PIPER:
        d = PIPER_DIR / name
        onnx = d / f"de-{name}.onnx"
        if not onnx.exists():
            d.mkdir(parents=True, exist_ok=True)
            tgz = d / "v.tar.gz"
            import urllib.request
            urllib.request.urlretrieve(PIPER_URL.format(name=name), tgz)
            subprocess.run(["tar", "xzf", str(tgz), "-C", str(d)], check=True)
        _PIPER[name] = PiperVoice.load(str(onnx))
    v = _PIPER[name]
    import io
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        v.synthesize_wav(text, w, syn_config=SynthesisConfig(length_scale=1.0 / speed))
    buf.seek(0)
    with wave.open(buf) as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a, sr


def resample(x, sr, to=SR):
    import librosa
    return librosa.resample(x, orig_sr=sr, target_sr=to) if sr != to else x


def trim(x, thr=0.01, pad=0.04):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(pad * SR))
    b = min(len(x), idx[-1] + int(pad * 2 * SR))
    return x[a:b]


def fx_chain(x, fx, pitch=0.0):
    import pedalboard as pb
    if pitch:
        import librosa
        x = librosa.effects.pitch_shift(x, sr=SR, n_steps=pitch, res_type="soxr_hq")
    if fx == "narrator":
        # v2: Thorsten-VITS ist ab Werk sehr dunkel (1–4 kHz ≈ 1 % Energie, Referenz-Mix 8–18 %) ->
        # Bass absenken, Präsenz 2,8 kHz +4,5 dB, Luft-Shelf; gemessen: 1–4 kHz 1,1 % -> 4,1 %
        board = pb.Pedalboard([pb.HighpassFilter(90), pb.LowShelfFilter(160, gain_db=-3.0), pb.PeakFilter(300, gain_db=-1.5, q=1.0),
                               pb.PeakFilter(2800, gain_db=4.5, q=0.7), pb.HighShelfFilter(6500, gain_db=2.5),
                               pb.Compressor(threshold_db=-20, ratio=3, attack_ms=5, release_ms=80),
                               pb.Reverb(room_size=0.12, wet_level=0.04, dry_level=1.0, damping=0.6)])
    elif fx == "narrator_v3":
        # v3: Piper pavoque-low ist ab Werk referenznah (Band-Balance 0,14/0,56/0,26/0,04, f0 124 Hz, Spread 5,1 HT,
        # 173 WPM, WER 0) -> nur sanfte Korrektur, kein Präsenz-Boost; Kompression + kaum Raum wie Referenz-Erzähler
        board = pb.Pedalboard([pb.HighpassFilter(80), pb.LowShelfFilter(180, gain_db=1.5), pb.PeakFilter(3200, gain_db=1.0, q=0.8),
                               pb.Compressor(threshold_db=-20, ratio=2.5, attack_ms=5, release_ms=80),
                               pb.Reverb(room_size=0.10, wet_level=0.03, dry_level=1.0, damping=0.6)])
    elif fx == "mask_deep":
        # v2 (Whisper-WER-Test 3 Sätze: alt −6 HT/LP 3,4 kHz = 0,75 → diese Kette −3 HT = 0,00):
        # Wärme bei 240 Hz, Präsenz 2,6 kHz statt hartem Tiefpass, nur leichte Sättigung
        board = pb.Pedalboard([pb.HighpassFilter(70), pb.PeakFilter(240, gain_db=3, q=1.0), pb.PeakFilter(2600, gain_db=4, q=0.9),
                               pb.LowpassFilter(6000), pb.Distortion(drive_db=2),
                               pb.Compressor(threshold_db=-22, ratio=3, attack_ms=3, release_ms=60),
                               pb.Reverb(room_size=0.18, wet_level=0.05, dry_level=1.0, damping=0.7)])
    elif fx == "mask_chrome":
        board = pb.Pedalboard([pb.HighpassFilter(90), pb.Chorus(rate_hz=0.4, depth=0.12, mix=0.18, centre_delay_ms=4),
                               pb.PeakFilter(1800, gain_db=3, q=3.0), pb.LowpassFilter(5200),
                               pb.Compressor(threshold_db=-20, ratio=3),
                               pb.Reverb(room_size=0.25, wet_level=0.09, dry_level=1.0, damping=0.5)])
    elif fx == "radio":
        board = pb.Pedalboard([pb.HighpassFilter(400), pb.LowpassFilter(3000), pb.Distortion(drive_db=10),
                               pb.Compressor(threshold_db=-25, ratio=6)])
    else:
        board = pb.Pedalboard([])
    y = board(x.astype(np.float32), SR)
    return y


def loudnorm(x, target_lufs=-20.0):
    import pyloudnorm as pyln
    m = pyln.Meter(SR)
    l = m.integrated_loudness(x) if len(x) > SR * 0.5 else None
    if l is None or not np.isfinite(l):
        rms = np.sqrt(np.mean(x ** 2)) + 1e-9
        g = 10 ** ((target_lufs + 3) / 20) / rms
    else:
        g = 10 ** ((target_lufs - l) / 20)
    y = x * g
    pk = np.max(np.abs(y))
    return y / pk * 0.89 if pk > 0.89 else y


def write_wav(path, x):
    a = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())


def atempo(x, factor):
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as td:
        a, b = Path(td) / "a.wav", Path(td) / "b.wav"
        write_wav(a, x)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(a), "-af", f"atempo={factor}", "-ar", str(SR), str(b)], check=True)
        import soundfile as sf
        y, _ = sf.read(str(b), dtype="float32")
    return y if y.ndim == 1 else y.mean(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan"); ap.add_argument("out")
    ap.add_argument("--only"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    plan = json.loads(Path(a.plan).read_text())
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    idx_path = out / "lines.json"
    idx = json.loads(idx_path.read_text()) if idx_path.exists() else {}
    only = set(a.only.split(",")) if a.only else None
    for s in plan["shots"]:
        if only and s["id"] not in only:
            continue
        for k, ln in enumerate(s["lines"]):
            c = plan["cast"][ln["who"]]
            key = f"{s['id']}_{k}"
            h = hashlib.sha1(json.dumps([ln, c], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]
            f = out / f"{key}.wav"
            if not a.force and f.exists() and idx.get(key, {}).get("hash") == h:
                continue
            text = speakable(ln.get("say", ln["text"]))
            if c["engine"] == "coqui":
                x, sr = tts_coqui(text, c["model"], c.get("speed", 1.0))
            elif c["engine"] == "piper":
                x, sr = tts_piper(text, c["model"], c.get("speed", 1.0))
            elif c["engine"] == "file":
                import librosa
                d = Path(c["dir"])
                src = next((d / f"{key}{ext}" for ext in (".wav", ".mp3", ".flac") if (d / f"{key}{ext}").exists()), None)
                if src is None:
                    sys.exit(f"Aufnahme fehlt: {d}/{key}.(wav|mp3|flac)")
                x, sr = librosa.load(str(src), sr=None, mono=True)
            else:
                sys.exit(f"unbekannte Engine {c['engine']}")
            x = trim(resample(x, sr))
            if c.get("tempo", 1.0) != 1.0:   # Sprechtempo ohne Tonhöhenänderung (ffmpeg atempo, WSOLA)
                x = atempo(x, c["tempo"])
            x = fx_chain(x, c.get("fx", "none"), c.get("pitch", 0))
            x = loudnorm(x, -19 if ln["who"] == "N" else -20)
            write_wav(f, x)
            idx[key] = {"hash": h, "who": ln["who"], "text": ln["text"], "dur": round(len(x) / SR, 3)}
            print(f"{key} {ln['who']:5s} {idx[key]['dur']:5.2f}s  {ln['text']}", flush=True)
            idx_path.write_text(json.dumps(idx, ensure_ascii=False, indent=1))
    if not only:  # Zeilen, die nicht mehr im Plan stehen -> nach _obsolete/ verschieben (nicht löschen)
        live = {f"{s['id']}_{k}" for s in plan["shots"] for k in range(len(s["lines"]))}
        for key in [k for k in idx if k not in live]:
            (out / "_obsolete").mkdir(exist_ok=True)
            if (out / f"{key}.wav").exists():
                (out / f"{key}.wav").replace(out / "_obsolete" / f"{key}.wav")
            idx.pop(key)
        idx_path.write_text(json.dumps(idx, ensure_ascii=False, indent=1))
    tot = sum(v["dur"] for v in idx.values())
    print(f"fertig: {len(idx)} Zeilen, {tot:.1f} s Sprache")


if __name__ == "__main__":
    main()
