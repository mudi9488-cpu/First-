#!/usr/bin/env python3
"""Prozeduraler Score im Referenz-Profil (presets/music-profile.json).

Gemessen an den Referenzen (analysis/music/audio-ref-*.json): D-Moll in 6/9 Videos, Puls 161–167 BPM
(= 80–83 BPM Halbzeit), Spektrum bass-lastig (60–250 Hz ≈ 44–54 %), fast mono, getragene Fläche mit
Obertonlinien + gleichmäßiger Puls, Musik ~10 dB unter Sprache, Stille/Drop vor der Pointe.

Cues (aus plan.json, Startzeit = Shot-Start):
  intro   Fläche allein, dunkel, gefiltert                    pulse  + Bass-Achtel-Ostinato + Uhr-Ticks (hoch)
  main    + Kick/Taiko auf 1 und 3, Arpeggio, Fläche offen     drop   Fläche tief gefiltert + Sub, kein Puls
  silence fast nichts (Sub-Drohne −30 dB)                      swell  großer Akkord-Aufbau (Bb → D-Dur, Picardie)
  outro   main-Reprise, endet auf Dm-Schlag mit Ausklang
Ausgabe: stereo 48 kHz WAV (leichte Breite nur in Fläche/Arpeggio).
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000
SKILL = Path(__file__).resolve().parents[1]
PROFILE = json.loads((SKILL / "presets/music-profile.json").read_text())

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7,
        "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def hz(name):
    """'D3' -> Hz"""
    n, o = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((NOTE[n] + 12 * (o + 1) - 69) / 12)


def lp(x, f, order=2):
    return sosfilt(butter(order, min(f, SR / 2 - 100), btype="low", fs=SR, output="sos"), x, axis=0)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x, axis=0)


def saw(f, t, phase=0.0):
    """bandbegrenzte Sägezahn-Näherung (additiv, Obertöne bis 8 kHz)."""
    out = np.zeros_like(t)
    k = 1
    while k * f < 8000 and k <= 40:
        out += np.sin(2 * np.pi * k * f * t + phase * k) / k
        k += 1
    return out * 0.6


def adsr(n, a, d, s, r, sr=SR):
    a, d, r = int(a * sr), int(d * sr), int(r * sr)
    a = min(a, n)  # kurze Noten/Abschnitte: Attack darf nicht länger als die Note sein
    env = np.full(n, s, np.float32)
    env[:a] = np.linspace(0, 1, a) if a else 1
    if d:
        env[a:a + d] = np.linspace(1, s, min(d, max(0, n - a)))[: max(0, min(d, n - a))]
    if r and n > r:
        env[-r:] *= np.linspace(1, 0, r)
    return env


CHORDS = {   # Stimmen der Fläche (tief -> hoch); Bass separat
    "Dm": ["D3", "A3", "D4", "F4", "A4"], "Bb": ["Bb2", "F3", "Bb3", "D4", "F4"],
    "Gm": ["G2", "D3", "G3", "Bb3", "D4"], "A": ["A2", "E3", "A3", "C#4", "E4"],
    "F": ["F2", "C3", "F3", "A3", "C4"], "C": ["C3", "G3", "C4", "E4", "G4"],
    "D": ["D3", "A3", "D4", "F#4", "A4"], "Asus": ["A2", "E3", "A3", "D4", "E4"],
}
BASS = {"Dm": "D2", "Bb": "Bb1", "Gm": "G1", "A": "A1", "F": "F1", "C": "C2", "D": "D2", "Asus": "A1"}


class Score:
    def __init__(self, dur, bpm=None, seed=7):
        self.bpm = bpm or PROFILE["bpm_half"]
        self.beat = 60 / self.bpm
        self.bar = 4 * self.beat
        self.n = int(dur * SR) + SR
        self.L = np.zeros((self.n, 2), np.float32)
        self.rng = np.random.default_rng(seed)
        self.stems = {k: np.zeros((self.n, 2), np.float32) for k in ("pad", "bass", "perc", "arp", "fx")}

    def add(self, stem, x, t0, pan=0.0, width=0.0):
        i = int(t0 * SR)
        if i >= self.n:
            return
        x = x[: self.n - i]
        l = x * (1 - pan) * 0.5 ** 0.5 * 1.41
        r = x * (1 + pan) * 0.5 ** 0.5 * 1.41
        if width:
            d = int(0.011 * SR)
            r = r * (1 - width) + np.concatenate([np.zeros(d), r])[: len(x)] * width
        self.stems[stem][i:i + len(x), 0] += l
        self.stems[stem][i:i + len(x), 1] += r

    # ------------------------------------------------ Instrumente
    def pad(self, chord, t0, dur, cutoff=1600, gain=0.16, attack=1.2):
        n = int(dur * SR)
        t = np.arange(n) / SR
        x = np.zeros(n)
        for k, nm in enumerate(CHORDS[chord]):
            f = hz(nm)
            for det in (-0.07, 0.0, 0.06):       # Detune in Halbtönen (Chorus-Breite)
                ff = f * 2 ** (det / 12)
                x += saw(ff, t, self.rng.uniform(0, 6)) * (1.0 if k < 4 else 0.7)
        # langsame Filterbewegung = "atmende" Fläche
        x = lp(x, cutoff, 2) * adsr(n, attack, 0.5, 0.85, min(1.5, dur * 0.4))
        x *= 1 + 0.06 * np.sin(2 * np.pi * 0.21 * t)
        self.add("pad", (x / 12 * gain * 8).astype(np.float32), t0, width=0.06)

    def organ_line(self, note, t0, dur, gain=0.05):
        """sustained tonal line mit klaren Obertönen (Referenz: Linien bei ~500/1000/1500/2000 Hz)"""
        n = int(dur * SR)
        t = np.arange(n) / SR
        f = hz(note)
        x = sum(np.sin(2 * np.pi * f * h * t) / h ** 1.3 for h in (1, 2, 3, 4))
        x *= adsr(n, 0.8, 0.2, 0.9, 1.0) * (1 + 0.03 * np.sin(2 * np.pi * 5.2 * t))
        self.add("pad", (x * gain).astype(np.float32), t0, width=0.04)

    def bass_pulse(self, chord, t0, dur, div=2, gain=0.33, cutoff=420):
        step = self.beat / div
        f = hz(BASS[chord])
        k = 0
        while k * step < dur - 0.01:
            L = int(step * 0.92 * SR)
            t = np.arange(L) / SR
            x = saw(f, t) * 0.5 + np.sin(2 * np.pi * f * t) * 0.9 + np.sin(np.pi * f * t) * 0.35
            acc = 1.0 if k % (2 * div) == 0 else 0.72
            x = lp(x, cutoff) * np.exp(-t * 7) * acc
            self.add("bass", (x * gain).astype(np.float32), t0 + k * step)
            k += 1

    def kick(self, t0, gain=0.55):
        L = int(0.9 * SR)
        t = np.arange(L) / SR
        f = 55 + 80 * np.exp(-t * 28)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5.5)
        x += lp(self.rng.standard_normal(L), 900) * np.exp(-t * 60) * 0.25   # Fell-Anschlag (Taiko-artig)
        self.add("perc", (x * gain).astype(np.float32), t0)

    def tick(self, t0, gain=0.07):
        L = int(0.03 * SR)
        x = hp(self.rng.standard_normal(L), 5000) * np.exp(-np.arange(L) / SR * 220)
        self.add("perc", (x * gain).astype(np.float32), t0, pan=0.03)

    def arp(self, chord, t0, dur, gain=0.06, div=4):
        notes = [nm[:-1] + str(int(nm[-1]) + 1) for nm in CHORDS[chord][2:5]]
        step = self.beat / (div / 2)
        k = 0
        while k * step < dur - 0.01:
            nm = notes[[0, 1, 2, 1][k % 4]]
            L = int(1.2 * SR)
            t = np.arange(L) / SR
            f = hz(nm)
            x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 4.5)
            self.add("arp", (x * gain).astype(np.float32), t0 + k * step, pan=0.04 * (-1) ** k, width=0.05)
            k += 1

    def swell(self, t0, dur, gain=0.32):
        """Großer Aufbau auf den Twist: Bb -> (Ziel) D-Dur, Crescendo, öffnender Filter, Picardie-Terz."""
        n = int(dur * SR)
        t = np.arange(n) / SR
        x = np.zeros(n)
        for nm in CHORDS["D"] + ["D5", "F#5"]:
            for det in (-0.05, 0.05):
                x += saw(hz(nm) * 2 ** (det / 12), t, self.rng.uniform(0, 6))
        env = np.clip(t / (dur * 0.35), 0, 1) ** 1.5 * adsr(n, 0.01, 0.1, 1.0, dur * 0.4)
        cut = 600 + 3800 * np.clip(t / (dur * 0.5), 0, 1)
        # Filter-Sweep blockweise
        y = np.zeros(n)
        B = 2400
        for i in range(0, n, B):
            y[i:i + B] = lp(x[i:i + B], float(cut[i]), 1)
        self.add("pad", (y * env * gain / 10).astype(np.float32), t0, width=0.06)

    def sub_drone(self, t0, dur, note="D2", gain=0.12):
        n = int(dur * SR)
        t = np.arange(n) / SR
        x = np.sin(2 * np.pi * hz(note) * t) * adsr(n, 0.6, 0.1, 1.0, 0.8)
        self.add("bass", (x * gain).astype(np.float32), t0)

    def final_hit(self, t0):
        self.kick(t0, 0.8)
        self.pad("Dm", t0, 5.0, cutoff=2600, gain=0.22, attack=0.02)
        self.sub_drone(t0, 4.0, gain=0.2)

    # ------------------------------------------------ Abschnitte
    def section(self, kind, t0, t1):
        prog = PROFILE["progressions"].get(kind, PROFILE["progressions"]["main"])
        t = t0
        k = 0
        while t < t1 - 0.05:
            ch = prog[k % len(prog)]
            d = min(self.bar, t1 - t)
            if kind == "intro":
                self.pad(ch, t, d + 0.8, cutoff=1400, gain=0.13)
                self.organ_line("A4" if k % 2 == 0 else "D5", t, d + 0.5, gain=0.04)
                self.sub_drone(t, d + 0.3, gain=0.08)
            elif kind == "pulse":
                self.pad(ch, t, d + 0.8, cutoff=1700, gain=0.12)
                self.bass_pulse(ch, t, d, div=2, gain=0.28)
                for b in range(8):
                    if b * self.beat / 2 < d:
                        self.tick(t + b * self.beat / 2, 0.05 if b % 2 else 0.08)
            elif kind in ("main", "outro"):
                self.pad(ch, t, d + 0.8, cutoff=2600, gain=0.15)
                self.organ_line({"Dm": "A4", "Bb": "F4", "Gm": "D5", "A": "C#5", "F": "A4", "C": "G4"}.get(ch, "A4"), t, d + 0.4, gain=0.05)
                self.bass_pulse(ch, t, d, div=2, gain=0.3)
                for b in (0, 2):
                    if b * self.beat < d:
                        self.kick(t + b * self.beat, 0.5)
                if k % 2 == 1 or kind == "outro":
                    self.arp(ch, t, d, gain=0.045)
            elif kind == "drop":
                self.pad(ch, t, d + 0.8, cutoff=650, gain=0.16)
                self.sub_drone(t, d + 0.3, gain=0.14)
            elif kind == "silence":
                self.sub_drone(t, d + 0.3, note="D2", gain=0.04)
            elif kind == "swell":
                if k == 0:
                    self.swell(t, min(t1 - t + 0.6, 6.0))
                    self.kick(t + 0.0, 0.7)
                self.bass_pulse("D", t, d, div=1, gain=0.2)
            t += self.bar
            k += 1

    def mix(self, peak=0.89):
        g = PROFILE["stem_gain_db"]
        out = sum(self.stems[k] * 10 ** (g.get(k, 0) / 20) for k in self.stems)
        out = hp(out, 38, 2)
        m = np.max(np.abs(out)) + 1e-9
        return (out / m * peak).astype(np.float32), {k: v for k, v in self.stems.items()}


def render(cues, dur, out_path, stems_dir=None):
    """cues: [(t_start, kind)] sortiert; letzte Sektion bis dur. outro endet mit final_hit."""
    sc = Score(dur)
    cues = sorted(cues)
    for i, (t0, kind) in enumerate(cues):
        t1 = cues[i + 1][0] if i + 1 < len(cues) else dur
        sc.section(kind, t0, t1)
        if kind == "outro":
            pass
    end_hit = [c for c in cues if c[1] == "outro_hit"]
    for t0, _ in end_hit:
        sc.final_hit(t0)
    out, stems = sc.mix()
    out = out[: int(dur * SR)]
    try:   # Raum: kurzer Plate-Hall wie Referenz (kein großer Hall)
        from pedalboard import Pedalboard, Reverb
        pb = Pedalboard([Reverb(room_size=0.55, damping=0.6, wet_level=0.16, dry_level=0.9, width=0.35)])
        out = pb(out.T, SR).T.astype(np.float32)
        out /= np.max(np.abs(out)) / 0.89
    except Exception:
        pass
    sf.write(out_path, out, SR)
    if stems_dir:
        Path(stems_dir).mkdir(parents=True, exist_ok=True)
        for k, v in stems.items():
            sf.write(Path(stems_dir) / f"music_{k}.wav", v[: int(dur * SR)], SR)
    return out_path


if __name__ == "__main__":
    # Demo: alle Cues hintereinander, je 2 Takte
    cues, t = [], 0.0
    for k in ("intro", "pulse", "main", "drop", "silence", "swell", "outro"):
        cues.append((t, k)); t += 2 * 4 * 60 / PROFILE["bpm_half"]
    cues.append((t, "outro_hit"))
    out = sys.argv[1] if len(sys.argv) > 1 else "music_demo.wav"
    render(cues, t + 4.0, out)
    print(out)
