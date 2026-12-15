#!/usr/bin/env python3
"""SFX-Bibliothek: lizenzfreie Samples (CC0 sfx-kit) + prozedurale Generatoren (numpy).

Jede SFX-ID aus plan.json wird über presets/sfx-library.json aufgelöst:
  {"file": "<wav im sfx_dir>", "gain_db": -6, "sync": 0.0}        Sample (sync = Sekunde des Treffpunkts im Sample)
  {"gen": "rain", "dur": 6, "gain_db": -20}                         prozedural
Mehrere Schichten: {"layers": [ {...}, {...} ]}.

Prozedurale Generatoren (48 kHz, mono float32):
  room_tone, rain, steps(wet|hall), laser_hum, siren_de (Martinshorn a1/d2), gate_motor, heartbeat, tick,
  ev_motor, ev_pass (Doppler), metal_scrape, tire_brake  (Episode 2)
CLI: python3 sound_design.py preview <id> out.wav   – rendert eine ID zum Anhören/Prüfen
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000
SKILL = Path(__file__).resolve().parents[1]
LIB = json.loads((SKILL / "presets/sfx-library.json").read_text())
SFX_DIR = Path(LIB["sfx_dir"])


def _bp(x, lo, hi, order=2):
    sos = butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return sosfilt(sos, x)


def _lp(x, f, order=2):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def _hp(x, f, order=2):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def _pink(n, rng):
    w = rng.standard_normal(n)
    f = np.fft.rfft(w)
    k = np.arange(len(f)); k[0] = 1
    return np.fft.irfft(f / np.sqrt(k), n).astype(np.float32)


def _norm(x, peak=0.9):
    m = np.max(np.abs(x)) + 1e-9
    return (x / m * peak).astype(np.float32)


def _fade(x, fi=0.02, fo=0.05):
    n = len(x)
    a, b = int(fi * SR), int(fo * SR)
    if a:
        x[:a] *= np.linspace(0, 1, a)
    if b:
        x[-b:] *= np.linspace(1, 0, b)
    return x


# ---------------------------------------------------------------- Generatoren
def room_tone(dur=8.0, seed=1):
    """Große Halle nachts: tiefes Lüftungsrauschen + 50-Hz-Brummen der Leuchten, kaum hörbar."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    air = _lp(_pink(n, rng), 600) * 1.0
    hum = 0.25 * np.sin(2 * np.pi * 50 * t) + 0.12 * np.sin(2 * np.pi * 100 * t) + 0.05 * np.sin(2 * np.pi * 150 * t)
    hum *= 0.8 + 0.2 * np.sin(2 * np.pi * 0.13 * t)
    return _fade(_norm(_norm(air) + 0.35 * hum), 0.5, 0.5)


def rain(dur=8.0, seed=2, heavy=0.7):
    """Regen auf Asphalt: Rauschteppich (Band 400 Hz–9 kHz) + einzelne Tropfen-Klicks."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    bed = _bp(rng.standard_normal(n), 400, 9000) * 0.5 + _lp(_pink(n, rng), 900) * 0.6
    drops = np.zeros(n, np.float32)
    k = int(dur * 220 * heavy)
    for p in rng.integers(0, n - 800, k):
        L = int(rng.uniform(80, 400))
        env = np.exp(-np.arange(L) / (L / 5))
        f = rng.uniform(1800, 6000)
        drops[p:p + L] += env * np.sin(2 * np.pi * f * np.arange(L) / SR) * rng.uniform(0.05, 0.35)
    mod = 1 + 0.15 * _lp(rng.standard_normal(n), 0.8) * 30
    return _fade(_norm((_norm(bed) * 0.8 + _norm(drops) * 0.35) * mod), 0.4, 0.4)


def steps(dur=3.0, kind="wet", rate=1.85, seed=3, people=3):
    """Schritte mehrerer Personen (leicht versetzt). wet: Platschen; hall: harte Sohle auf Beton + Hall."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    out = np.zeros(n, np.float32)
    for p in range(people):
        t0 = rng.uniform(0, 0.4)
        r = rate * rng.uniform(0.93, 1.07)
        t = t0
        while t < dur - 0.2:
            i = int(t * SR)
            L = int(0.18 * SR)
            tt = np.arange(L) / SR
            thud = np.sin(2 * np.pi * (70 + 40 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 38)
            if kind == "wet":
                hiss = _bp(rng.standard_normal(L), 1500, 7000) * np.exp(-tt * 22) * 0.9
                sole = _bp(rng.standard_normal(L), 300, 1500) * np.exp(-tt * 60) * 0.5
            else:
                hiss = _bp(rng.standard_normal(L), 2500, 8000) * np.exp(-tt * 90) * 0.5
                sole = _bp(rng.standard_normal(L), 800, 3000) * np.exp(-tt * 70) * 1.0
            g = rng.uniform(0.6, 1.0) / people ** 0.3
            seg = (thud * 0.9 + hiss + sole) * g
            out[i:i + L] += seg[: max(0, min(L, n - i))]
            t += 1 / r
    if kind == "hall":   # einfacher Hall: verzögerte, gefilterte Kopien
        for d, a in ((0.043, 0.35), (0.091, 0.25), (0.157, 0.18), (0.233, 0.12)):
            k = int(d * SR)
            out[k:] += _lp(out[:-k], 3000) * a
    return _fade(_norm(out), 0.01, 0.1)


def laser_hum(dur=3.0, seed=4):
    t = np.arange(int(dur * SR)) / SR
    x = sum(np.sin(2 * np.pi * 120 * h * t) / h for h in (1, 2, 3, 5)) * (0.85 + 0.15 * np.sin(2 * np.pi * 3.1 * t))
    x += 0.05 * _hp(np.random.default_rng(seed).standard_normal(len(t)), 4000)
    return _fade(_norm(x), 0.3, 0.3)


def siren_de(dur=6.0, distance=0.6, seed=5):
    """Deutsches Martinshorn: Zweiklang a1 (440 Hz) / d2 (587 Hz), je ~0,65 s, Fanfaren-Klang.
    distance 0..1: Tiefpass + Hallanteil (gedämpft hinter dem Hallentor)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    period = 1.3
    f = np.where((t % period) < period / 2, 440.0, 587.33)
    # weiche Übergänge
    f = _lp(f, 30, 1)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = sum(np.sign(np.sin(h * ph)) * (0.6 / h) for h in (1, 2, 3)) + 0.4 * np.sin(ph)
    tone = _lp(tone, 4500 - 3200 * distance)
    env = np.clip(t / 0.8, 0, 1)
    x = tone * env
    for d, a in ((0.061, 0.5), (0.137, 0.35), (0.29, 0.25)):
        k = int(d * SR)
        x[k:] += x[:-k] * a * distance
    return _fade(_norm(x), 0.3, 0.6)


def gate_motor(dur=5.0, seed=6):
    """Rolltor fährt: tiefes Motorbrummen (70 Hz + Oberwellen) + Kettenrasseln (18 Hz AM)."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    motor = sum(np.sin(2 * np.pi * 72 * h * t) / h ** 1.2 for h in (1, 2, 3, 4)) * 0.6
    rattle = _bp(rng.standard_normal(n), 900, 5000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 18 * t))) * 0.5
    clank = np.zeros(n)
    for p in np.arange(0.3, dur - 0.3, 0.55):
        i = int(p * SR); L = int(0.12 * SR)
        clank[i:i + L] += _bp(rng.standard_normal(L), 1200, 4000) * np.exp(-np.arange(L) / SR * 40)
    x = motor + rattle + clank * 0.6
    return _fade(_norm(x), 0.4, 0.5)


def heartbeat(dur=4.0, bpm=72):
    n = int(dur * SR)
    out = np.zeros(n)
    for b in np.arange(0, dur - 0.4, 60 / bpm):
        for off, a in ((0, 1.0), (0.28, 0.7)):
            i = int((b + off) * SR); L = int(0.16 * SR)
            tt = np.arange(L) / SR
            out[i:i + L] += a * np.sin(2 * np.pi * (48 + 30 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 25)
    return _norm(out)


def ev_motor(dur=2.5, f0=180, f1=900, seed=7, curve=0.6):
    """E-Motor-Hochlauf (Hypercar): zwei inharmonische Sinus-Sweeps + Inverter-Pfeifen + Reifenrauschen."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = (t / dur) ** curve
    f = f0 + (f1 - f0) * u
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * 0.6 + np.sin(ph * 2.37) * 0.25 + np.sin(ph * 4.1) * 0.08
    x += _bp(rng.standard_normal(n), 300, 2500) * (0.15 + 0.35 * u)
    sub = np.sin(2 * np.pi * np.cumsum(38 + 30 * u) / SR) * 0.5 * np.exp(-t * 1.5)
    return _fade(_norm(x * (0.4 + 0.6 * u) + sub), 0.03, 0.25)


def ev_pass(dur=2.2, seed=8):
    """Vorbeifahrt mit Doppler: Tonhöhe fällt, Lautstärke-Peak in der Mitte, Gischt vom nassen Asphalt."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    c = dur * 0.45
    f = 620 * (1 + 0.25 * np.tanh(-(t - c) * 5))
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = 1 / (1 + ((t - c) / 0.28) ** 2)
    x = (np.sin(ph) * 0.5 + np.sin(ph * 2.37) * 0.2) * env
    x += _bp(rng.standard_normal(n), 500, 6000) * env * 0.7
    return _fade(_norm(x), 0.05, 0.2)


def metal_scrape(dur=1.6, seed=9):
    """Dach schrammt am Tor: breitbandiges Schaben + quietschende Resonanzen + Funken-Knistern."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = _bp(rng.standard_normal(n), 800, 7000) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))
    for fr in (1830, 2710, 4120):
        x += np.sin(2 * np.pi * fr * t * (1 + 0.01 * np.sin(2 * np.pi * 7 * t))) * 0.25
    crack = (rng.random(n) > 0.9985) * rng.standard_normal(n) * 3
    x += _hp(crack, 2000)
    env = np.exp(-t * 1.2) * np.clip(t / 0.02, 0, 1)
    return _fade(_norm(x * env), 0.005, 0.3)


def tire_brake(dur=1.8, seed=10):
    """Bremsen auf nassem Asphalt: Reifenquietschen (fallend) + Wasserrauschen + Motor fällt ab."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    sq = np.sin(2 * np.pi * np.cumsum(1300 - 250 * t / dur) / SR) * (0.3 + 0.2 * rng.standard_normal(n).cumsum() / np.sqrt(n))
    hiss = _bp(rng.standard_normal(n), 1500, 8000) * 0.6
    motor = np.sin(2 * np.pi * np.cumsum(600 * np.exp(-t * 1.4) + 80) / SR) * 0.3
    env = np.clip(t / 0.05, 0, 1) * np.exp(-t * 1.1)
    return _fade(_norm((sq * 0.5 + hiss + motor) * env), 0.01, 0.4)


GENS = dict(room_tone=room_tone, rain=rain, steps=steps, laser_hum=laser_hum, siren_de=siren_de,
            gate_motor=gate_motor, heartbeat=heartbeat, ev_motor=ev_motor, ev_pass=ev_pass,
            metal_scrape=metal_scrape, tire_brake=tire_brake)


# ---------------------------------------------------------------- Auflösung
def load_wav(path):
    x, sr = sf.read(path, dtype="float32", always_2d=True)
    x = x.mean(1)
    if sr != SR:
        import librosa
        x = librosa.resample(x, orig_sr=sr, target_sr=SR)
    return x


def render_layer(spec, dur_hint=None):
    """-> (mono float32, sync_seconds)"""
    if "file" in spec:
        x = load_wav(SFX_DIR / spec["file"])
        sync = spec.get("sync", 0.0)
    else:
        kw = {k: v for k, v in spec.items() if k not in ("gen", "gain_db", "sync", "offset")}
        if dur_hint and "dur" not in kw:
            kw["dur"] = dur_hint
        x = GENS[spec["gen"]](**kw)
        sync = spec.get("sync", 0.0)
    x = x * 10 ** (spec.get("gain_db", 0) / 20)
    off = spec.get("offset", 0.0)        # Schicht relativ verschieben
    return x.astype(np.float32), sync - off


def render_sfx(sfx_id, dur_hint=None):
    spec = LIB["sounds"].get(sfx_id)
    if spec is None:
        raise KeyError(f"SFX-ID '{sfx_id}' fehlt in presets/sfx-library.json")
    layers = spec.get("layers", [spec])
    parts = [render_layer(s, spec.get("dur", dur_hint)) for s in layers]
    sync = max(p[1] for p in parts)
    n = max(int((sync - p[1]) * SR) + len(p[0]) for p in parts)
    out = np.zeros(n, np.float32)
    for x, s in parts:
        i = int((sync - s) * SR)
        out[i:i + len(x)] += x
    if "layers" in spec:
        out *= 10 ** (spec.get("gain_db", 0) / 20)
    return out, sync


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "preview":
        x, s = render_sfx(sys.argv[2])
        sf.write(sys.argv[3], x, SR)
        print(sys.argv[3], f"{len(x) / SR:.2f}s sync={s:.3f}")
    else:
        print(__doc__)
