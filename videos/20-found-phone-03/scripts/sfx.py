#!/usr/bin/env python3
"""Synthetisiert alle Geräusche für „FOUND PHONE – Part 3“ (keine fremden Samples).

Usage: python3 scripts/sfx.py <projekt-ordner>
Schreibt WAV-Dateien (48 kHz, mono, float→16 bit) nach <projekt>/assets/sfx/.
"""
import sys
import wave
from pathlib import Path

import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def t(d):
    return np.arange(int(d * SR)) / SR


def env_exp(d, tau):
    return np.exp(-t(d) / tau)


def band(x, lo, hi):
    """FFT-Bandpass (weiche Flanken)."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    m = np.ones_like(f)
    if lo:
        m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi:
        m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, n)


def reverb(x, decay=0.35, mix=0.25, pre=0.012):
    ir_len = int(decay * 4 * SR)
    ir = rng.standard_normal(ir_len) * np.exp(-np.arange(ir_len) / (decay * SR))
    ir = band(ir, 200, 5000)
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    pad = int(pre * SR)
    n = len(x) + ir_len + pad
    wet = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(np.concatenate([np.zeros(pad), ir]), n), n)
    out = np.zeros(n)
    out[: len(x)] += x * (1 - mix)
    out += wet * mix
    return out


def fade(x, a=0.005, b=0.02):
    x = x.copy()
    na, nb = int(a * SR), int(b * SR)
    if na:
        x[:na] *= np.linspace(0, 1, na)
    if nb:
        x[-nb:] *= np.linspace(1, 0, nb)
    return x


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * peak


def save(name, x, out):
    x = np.clip(x, -1, 1)
    with wave.open(str(out / f"{name}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- Geräusche
def vibration():
    """Handy vibriert in der Hand: zwei kurze Summstöße."""
    def pulse(d):
        tt = t(d)
        base = np.sign(np.sin(2 * np.pi * 172 * tt)) * 0.6 + np.sin(2 * np.pi * 344 * tt) * 0.4
        am = 0.75 + 0.25 * np.sin(2 * np.pi * 31 * tt)
        e = np.minimum(1, tt / 0.015) * np.minimum(1, (d - tt) / 0.03)
        return band(base * am * e, 90, 1800)
    p = pulse(0.32)
    gap = np.zeros(int(0.12 * SR))
    return norm(fade(np.concatenate([p, gap, pulse(0.22)])), 0.55)


def msg_pop():
    tt = t(0.18)
    f = 880 + 420 * np.exp(-tt / 0.02)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(0.18, 0.045)
    return norm(fade(reverb(x, 0.15, 0.15), 0.001, 0.03), 0.35)


def tap():
    x = band(rng.standard_normal(int(0.03 * SR)), 1500, 7000) * env_exp(0.03, 0.004)
    return norm(x, 0.25)


def bell(freq, d=1.6):
    tt = t(d)
    partials = [(1, 1, 0.9), (2.0, 0.45, 0.6), (2.76, 0.25, 0.35), (5.4, 0.1, 0.2)]
    x = sum(a * np.sin(2 * np.pi * freq * r * tt) * np.exp(-tt / (dec * 0.9)) for r, a, dec in partials)
    strike = band(rng.standard_normal(len(tt)), 2000, 8000) * np.exp(-tt / 0.004) * 0.3
    return (x + strike) * np.minimum(1, tt / 0.002)


def doorbell():
    """Klassisches Ding-Dong, durch den Flur gehört (etwas dumpf, mit Raum)."""
    a = bell(659.3)
    b = bell(523.3, 2.0)
    x = np.zeros(int(2.7 * SR))
    x[: len(a)] += a
    o = int(0.55 * SR)
    x[o: o + len(b)] += b[: len(x) - o]
    x = band(x, 250, 3500)
    return norm(fade(reverb(x, 0.45, 0.3), 0.001, 0.2), 0.8)


def knock_one():
    d = 0.16
    tt = t(d)
    body = np.sin(2 * np.pi * 105 * tt) * np.exp(-tt / 0.035)
    wood = band(rng.standard_normal(len(tt)), 300, 1600) * np.exp(-tt / 0.012) * 0.8
    return body + wood


def knocks():
    """Drei Schläge an die Haustür."""
    x = np.zeros(int(1.4 * SR))
    for i, at in enumerate([0.0, 0.26, 0.52]):
        k = knock_one() * (1.0 - 0.1 * i)
        o = int(at * SR)
        x[o: o + len(k)] += k
    return norm(fade(reverb(band(x, 60, 2200), 0.5, 0.35), 0.001, 0.2), 0.85)


def heartbeat():
    def thump(f0, d, a):
        tt = t(d)
        return a * np.sin(2 * np.pi * (f0 * (1 + 0.4 * np.exp(-tt / 0.02))) * tt) * np.exp(-tt / 0.06)
    x = np.zeros(int(0.9 * SR))
    l1 = thump(52, 0.3, 1.0)
    l2 = thump(48, 0.3, 0.7)
    x[: len(l1)] += l1
    o = int(0.22 * SR)
    x[o: o + len(l2)] += l2
    return norm(band(x, 25, 400), 0.95)


def tick():
    x = band(rng.standard_normal(int(0.02 * SR)), 2500, 9000) * env_exp(0.02, 0.0025)
    return norm(x, 0.12)


def roomtone(d):
    """Leiser Wohnungs-Raumton: Kühlschrankbrummen + dunkles Rauschen."""
    tt = t(d)
    brown = np.cumsum(rng.standard_normal(len(tt)))
    brown = band(brown - np.mean(brown), 30, 400)
    brown /= np.max(np.abs(brown)) + 1e-9
    hum = 0.35 * np.sin(2 * np.pi * 50 * tt) + 0.2 * np.sin(2 * np.pi * 100 * tt) + 0.06 * np.sin(2 * np.pi * 150 * tt)
    hum *= 0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * tt)
    return norm(brown * 0.6 + hum * 0.4, 0.06)


def drone(d):
    """Tiefe Spannungsfläche (leicht schwebend), schwillt an."""
    tt = t(d)
    x = (np.sin(2 * np.pi * 55 * tt) + 0.7 * np.sin(2 * np.pi * 55.4 * tt)
         + 0.45 * np.sin(2 * np.pi * 82.4 * tt) + 0.3 * np.sin(2 * np.pi * 110.7 * tt))
    noise = band(rng.standard_normal(len(tt)), 80, 600) * 0.15
    e = np.minimum(1, tt / (d * 0.6)) * np.minimum(1, (d - tt) / 0.6)
    return norm((x + noise) * e, 0.35)


def hit():
    """Dumpfer Einschlag für die Auflösung."""
    tt = t(2.2)
    sub = np.sin(2 * np.pi * (38 + 30 * np.exp(-tt / 0.05)) * tt) * np.exp(-tt / 0.5)
    air = band(rng.standard_normal(len(tt)), 100, 1200) * np.exp(-tt / 0.15) * 0.25
    return norm(fade(reverb(sub + air, 0.8, 0.3), 0.001, 0.3), 0.9)


def key_lock():
    """Schlüssel wird ins Schloss geschoben und gedreht, Riegel springt zurück."""
    x = np.zeros(int(1.6 * SR))
    # Einschieben: kratziges Gleiten
    d = 0.32
    tt = t(d)
    scrape = band(rng.standard_normal(len(tt)), 2500, 9000) * (0.3 + 0.7 * np.abs(np.sin(2 * np.pi * 18 * tt)))
    scrape *= np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.05) * 0.35
    x[: len(scrape)] += scrape
    # Zwei Klicks beim Drehen
    def click(a, f):
        c = band(rng.standard_normal(int(0.04 * SR)), f, 9000) * env_exp(0.04, 0.003) * a
        c[: int(0.02 * SR)] += np.sin(2 * np.pi * 1900 * t(0.02)) * np.exp(-t(0.02) / 0.004) * a * 0.5
        return c
    for at, a in [(0.55, 0.8), (0.78, 1.0)]:
        c = click(a, 1800)
        o = int(at * SR)
        x[o: o + len(c)] += c
    # Riegel: metallisches Klonk
    o = int(0.95 * SR)
    tt = t(0.4)
    clunk = (np.sin(2 * np.pi * 420 * tt) * 0.5 + np.sin(2 * np.pi * 1130 * tt) * 0.3) * np.exp(-tt / 0.05)
    clunk += band(rng.standard_normal(len(tt)), 200, 3000) * np.exp(-tt / 0.02) * 0.6
    x[o: o + len(clunk)] += clunk
    return norm(fade(reverb(band(x, 150, 10000), 0.35, 0.25), 0.001, 0.2), 0.75)


def creak(d=1.3, f0=380, f1=520, amount=0.8):
    """Tür-/Dielenknarren: stotternde Reibschwingung."""
    tt = t(d)
    f = f0 + (f1 - f0) * (0.5 - 0.5 * np.cos(np.pi * tt / d)) + 25 * np.sin(2 * np.pi * 5.3 * tt)
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1) - 1
    stutter = (np.sin(2 * np.pi * (9 + 6 * np.sin(2 * np.pi * 0.8 * tt)) * tt) > -0.2).astype(float)
    stutter = band(stutter, 0, 60)
    x = band(saw * stutter, f0 * 0.8, 3200) * amount
    e = np.minimum(1, tt / 0.08) * np.minimum(1, (d - tt) / 0.15)
    return norm(fade(reverb(x * e, 0.4, 0.3), 0.01, 0.15), 0.5)


def whoosh(d=0.45):
    tt = t(d)
    n = rng.standard_normal(len(tt))
    x = band(n, 300, 3000) * np.sin(np.pi * tt / d) ** 2
    return norm(x, 0.18)


def ringtone():
    """Eigene Klingelton-Melodie (Marimba-artig), zweimal gespielt, aus dem Handy-Lautsprecher."""
    notes = [(0.0, 784), (0.16, 988), (0.32, 1175), (0.48, 988), (0.72, 784), (0.88, 1319)]
    x = np.zeros(int(2.2 * SR))
    for rep in (0.0, 1.1):
        for at, f in notes:
            tt = t(0.45)
            n = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt / 0.01)) * np.exp(-tt / 0.12)
            o = int((rep + at) * SR)
            x[o: o + len(n)] += n[: len(x) - o]
    x = band(x, 500, 5000)
    return norm(fade(x, 0.002, 0.1), 0.45)


def call_end():
    """Drei kurze Töne: Verbindung abgebrochen."""
    x = np.zeros(int(1.2 * SR))
    for i in range(3):
        tt = t(0.16)
        b = np.sin(2 * np.pi * 480 * tt) * np.minimum(1, tt / 0.005) * np.minimum(1, (0.16 - tt) / 0.01)
        o = int(i * 0.36 * SR)
        x[o: o + len(b)] += b
    return norm(band(x, 300, 3400), 0.3)


def bus_horn():
    tt = t(1.1)
    f = 311
    x = sum(a * np.sign(np.sin(2 * np.pi * f * k * tt)) for k, a in [(1, 1), (1.26, 0.8)])
    e = np.minimum(1, tt / 0.03) * np.minimum(1, (1.1 - tt) / 0.12)
    x = band(x * e, 200, 2500)
    return norm(fade(reverb(x, 0.9, 0.35), 0.001, 0.3), 0.75)


def brake():
    """Luftbremse + Quietschen beim Anhalten."""
    d = 1.6
    tt = t(d)
    sq = np.sin(2 * np.pi * np.cumsum(2400 + 300 * np.sin(2 * np.pi * 3 * tt)) / SR) * np.sin(np.pi * tt / d) ** 2 * 0.25
    hiss = band(rng.standard_normal(len(tt)), 2500, 9000) * np.exp(-np.maximum(0, tt - 1.2) / 0.08) * (tt > 1.15) * 0.8
    return norm(fade(sq + hiss, 0.01, 0.1), 0.5)


def door_hiss():
    d = 1.3
    tt = t(d)
    hiss = band(rng.standard_normal(len(tt)), 1500, 8000) * np.exp(-tt / 0.35)
    thunk = np.sin(2 * np.pi * 90 * tt) * np.exp(-np.maximum(0, tt - 0.75) / 0.05) * (tt > 0.75)
    return norm(fade(hiss + thunk * 0.7, 0.002, 0.1), 0.6)


def night(d):
    """Nacht an der Straße: Wind, ferner Verkehr, ein paar Grillen."""
    tt = t(d)
    brown = np.cumsum(rng.standard_normal(len(tt)))
    brown = band(brown - np.mean(brown), 40, 500)
    brown /= np.max(np.abs(brown)) + 1e-9
    wind = band(rng.standard_normal(len(tt)), 200, 1200) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.05 * tt + 1) ** 2) * 0.15
    cr = np.sin(2 * np.pi * 4300 * tt) * (np.sin(2 * np.pi * 30 * tt) > 0.3) * (np.sin(2 * np.pi * 0.9 * tt) > 0.6) * 0.04
    return norm(brown * 0.6 + wind + cr, 0.07)


def bus_engine(d):
    """Dieselmotor nähert sich (wird lauter), dann Leerlauf."""
    tt = t(d)
    rpm = 32 + 10 * np.clip(1 - np.abs(tt - 3.5) / 3.5, 0, 1)
    ph = 2 * np.pi * np.cumsum(rpm) / SR
    x = np.sign(np.sin(ph)) * 0.5 + np.sin(2 * ph) * 0.4 + band(rng.standard_normal(len(tt)), 60, 700) * 0.4
    x = band(x, 30, 900)
    e = np.clip(tt / 4.0, 0, 1) ** 2 * 0.7 + 0.3 * np.clip(tt / 4.0, 0, 1)
    return norm(x * e, 0.5)



def chime():
    """Zweiton-Gong vor der Haltestellenansage."""
    x = np.zeros(int(1.6 * SR))
    for at, f in [(0.0, 880), (0.38, 698)]:
        tt = t(1.1)
        n = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt / 0.35)
        o = int(at * SR)
        x[o: o + len(n)] += n[: len(x) - o]
    return norm(fade(band(x, 300, 4000), 0.002, 0.1), 0.4)


def ringback():
    """Freizeichen beim ausgehenden Anruf (2 s Ton, kurz Pause, dann abgehoben)."""
    tt = t(2.6)
    x = (np.sin(2 * np.pi * 440 * tt) + np.sin(2 * np.pi * 480 * tt)) * (tt < 2.0)
    x *= np.minimum(1, tt / 0.01) * np.minimum(1, np.maximum(0, 2.0 - tt) / 0.02 + 0.0001)
    return norm(band(x, 300, 3400), 0.25)


def bus_speed(tt):
    def ss(a, b, x):
        u = np.clip((x - a) / (b - a), 0, 1)
        return u * u * (3 - 2 * u)
    return 11 * ss(4.5, 18, tt) * (1 - ss(50, 58, tt))


def bus_ride(d):
    """Im Bus: Dieselmotor (Drehzahl folgt der Fahrt), Rollgeräusch, leises Klappern."""
    tt = t(d)
    v = bus_speed(tt) / 11
    rpm = 26 + 22 * v
    ph = 2 * np.pi * np.cumsum(rpm) / SR
    eng = np.sign(np.sin(ph)) * 0.35 + np.sin(2 * ph) * 0.4 + np.sin(0.5 * ph) * 0.3
    eng = band(eng, 25, 600) * (0.55 + 0.45 * v)
    roll = band(rng.standard_normal(len(tt)), 80, 900) * (0.05 + 0.6 * v)
    rattle = band(rng.standard_normal(len(tt)), 1500, 5000) * (np.sin(2 * np.pi * 3.1 * tt) > 0.9) * 0.08 * v
    return norm(eng + roll + rattle, 0.4)


def main():
    out = Path(sys.argv[1]) / "assets" / "sfx"
    out.mkdir(parents=True, exist_ok=True)
    items = {
        "vibration": vibration(),
        "msg_pop": msg_pop(),
        "tap": tap(),
        "heartbeat": heartbeat(),
        "drone": drone(60),
        "hit": hit(),
        "whoosh": whoosh(),
        "ringtone": ringtone(),
        "call_end": call_end(),
        "bus_horn": bus_horn(),
        "brake": brake(),
        "door_hiss": door_hiss(),
        "chime": chime(),
        "bus_ride": bus_ride(84.5),
        "ringback": ringback(),
    }
    for k, v in items.items():
        save(k, v, out)
        print(f"{k}: {len(v)/SR:.2f}s")


if __name__ == "__main__":
    main()
