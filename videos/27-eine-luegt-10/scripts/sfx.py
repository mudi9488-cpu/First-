#!/usr/bin/env python3
"""Synthetisiert alle Geräusche für „EINE LÜGT“ (Teil 1–5) (keine fremden Samples).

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


def rattle():
    """Türklinke der Terrassentür wird mehrmals heruntergedrückt (metallisches Klappern)."""
    x = np.zeros(int(1.2 * SR))
    for i, at in enumerate([0.0, 0.22, 0.41, 0.63, 0.8]):
        d = 0.09
        tt = t(d)
        c = (np.sin(2 * np.pi * (1350 + 90 * i) * tt) * 0.5 + np.sin(2 * np.pi * 2870 * tt) * 0.3) * np.exp(-tt / 0.018)
        c += band(rng.standard_normal(len(tt)), 1500, 8000) * np.exp(-tt / 0.006) * 0.6
        o = int(at * SR)
        x[o: o + len(c)] += c * (1.0 - 0.08 * i)
    return norm(fade(reverb(band(x, 300, 9000), 0.3, 0.25), 0.001, 0.15), 0.7)


def glass_knock():
    """Drei harte Schläge an eine Glasscheibe: kurzer Klopfer + gläsernes Nachklingen."""
    x = np.zeros(int(1.5 * SR))
    for i, at in enumerate([0.0, 0.24, 0.48]):
        d = 0.35
        tt = t(d)
        k = np.sin(2 * np.pi * 160 * tt) * np.exp(-tt / 0.025) * 0.8
        k += band(rng.standard_normal(len(tt)), 900, 5000) * np.exp(-tt / 0.008) * 0.7
        for f, a in [(1830, 0.25), (2710, 0.18), (4120, 0.1)]:
            k += np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.09) * a
        o = int(at * SR)
        x[o: o + len(k)] += k * (1.0 - 0.05 * i)
    return norm(fade(reverb(x, 0.4, 0.3), 0.001, 0.2), 0.85)


def ring():
    """Freizeichen (425 Hz, ca. 1 s) und Abheben-Klick, leicht nach Telefon gefiltert."""
    x = np.zeros(int(1.5 * SR))
    tt = t(1.0)
    tone = np.sin(2 * np.pi * 425 * tt) * np.minimum(1, tt / 0.01) * np.minimum(1, (1.0 - tt) / 0.01) * 0.5
    x[: len(tone)] += tone
    o = int(1.35 * SR)
    c = band(rng.standard_normal(int(0.03 * SR)), 800, 4000) * env_exp(0.03, 0.004)
    x[o: o + len(c)] += c
    return norm(band(x, 300, 3400), 0.6)


def wind(d):
    """Kalte Nachtluft durch die offene Haustür: leises, langsam schwankendes Rauschen."""
    tt = t(d)
    n = band(rng.standard_normal(len(tt)), 120, 1200)
    lfo = 0.55 + 0.45 * np.sin(2 * np.pi * 0.13 * tt) * np.sin(2 * np.pi * 0.07 * tt + 1)
    return norm(n * lfo, 0.12)


def siren(d=12.0):
    """Martinshorn aus der Ferne (zwei Töne im Wechsel), kommt näher: dumpf, mit Raum."""
    tt = t(d)
    f = np.where((tt % 1.3) < 0.65, 466.0, 622.0)
    # weiches Umschalten
    k = int(0.02 * SR)
    f = np.convolve(f, np.ones(k) / k, mode="same")
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph) + 0.12 * np.sin(5 * ph)
    x = band(x, 300, 2600)
    amp = np.clip(tt / (d * 0.75), 0, 1) ** 1.6 * 0.85 + 0.15
    x = reverb(x * amp, 0.45, 0.35)[: len(tt)]
    x = fade(x, 0.3, 1.5)
    return norm(x, 0.55)


def switch():
    """Lichtschalter-Klick, leise, aus einem Nebenzimmer."""
    d = 0.12
    x = band(rng.standard_normal(int(d * SR)), 900, 6000) * env_exp(d, 0.004)
    x += 0.6 * np.sin(2 * np.pi * 1800 * t(d)) * env_exp(d, 0.006)
    return norm(reverb(x, 0.25, 0.3), 0.7)


def keys():
    """Schlüsselbund klimpert: mehrere kurze metallische Anschläge."""
    d = 0.7
    out = np.zeros(int(d * SR))
    r = np.random.default_rng(5)
    for k in range(9):
        a = int(r.uniform(0, 0.45) * SR)
        f = r.uniform(2400, 5200)
        n = int(0.18 * SR)
        tt = np.arange(n) / SR
        x = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.51 * tt)) * np.exp(-tt / 0.03)
        x += band(r.standard_normal(n), 3000, 9000) * np.exp(-tt / 0.004) * 0.6
        out[a:a + n] += x[: len(out) - a] * r.uniform(0.4, 1.0)
    return norm(reverb(out, 0.2, 0.2), 0.7)


def pocket_ring():
    """Klingelton aus einer Jackentasche: kleine Melodie, dumpf, mit Vibrationssummen (ca. 5 s)."""
    d = 5.0
    tt = t(d)
    notes = [880, 1175, 988, 1319]
    x = np.zeros(len(tt))
    step = 0.18
    for i in range(int(d / step)):
        if (i // 8) % 2 == 1 and i % 8 > 5:
            continue
        a = int(i * step * SR); n = int(0.16 * SR)
        f = notes[i % 4]
        nt = np.arange(n) / SR
        x[a:a + n] += (np.sin(2 * np.pi * f * nt) + 0.3 * np.sin(4 * np.pi * f * nt)) * np.exp(-nt / 0.08)
    x = band(x, 300, 1600)  # durch den Stoff gedämpft
    buzz = np.sin(2 * np.pi * 160 * tt) * (np.sin(2 * np.pi * 1.0 * tt) > 0) * 0.35
    x = x + band(buzz, 80, 600)
    x[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))
    return norm(reverb(x, 0.3, 0.25)[: len(tt)], 0.6)


def radio_on():
    """Funkgerät: Rauschstoß + Klick."""
    d = 0.35
    x = band(rng.standard_normal(int(d * SR)), 500, 4000) * np.exp(-t(d) / 0.12) * 0.7
    x[: int(0.01 * SR)] += 0.9
    return norm(x, 0.6)


def radio_off():
    d = 0.25
    x = band(rng.standard_normal(int(d * SR)), 500, 4000) * np.exp(-t(d) / 0.05) * 0.8
    return norm(x, 0.55)


def car_door():
    """Autotür draußen, entfernt: dumpfer Schlag mit Hall."""
    d = 0.9
    x = band(rng.standard_normal(int(d * SR)), 60, 700) * env_exp(d, 0.05)
    x += np.sin(2 * np.pi * 85 * t(d)) * env_exp(d, 0.07) * 0.8
    x = band(x, 50, 1500)
    return norm(reverb(x, 0.6, 0.45)[: int(1.6 * SR)], 0.7)


def engine():
    """Motor springt draußen an, heult auf und fährt weg (synthetisch)."""
    d = 4.5
    tt = t(d)
    f0 = 38 + 30 * np.clip((tt - 0.6) / 1.2, 0, 1) - 8 * np.clip((tt - 2.4) / 2, 0, 1)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    x = np.sign(np.sin(ph)) * 0.4 + np.sin(2 * ph) * 0.5 + np.sin(3 * ph) * 0.25
    x += band(rng.standard_normal(len(tt)), 80, 900) * 0.5
    starter = (tt < 0.6) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 14 * tt)))
    x = x * (1 - (tt < 0.6)) + band(rng.standard_normal(len(tt)), 200, 1500) * starter * 0.6
    env = np.clip(tt / 0.05, 0, 1) * np.clip((d - tt) / 2.0, 0, 1)
    x = band(x * env, 40, 1800)
    return norm(reverb(x, 0.5, 0.35)[: int(5.2 * SR)], 0.7)


def main():
    out = Path(sys.argv[1]) / "assets" / "sfx"
    out.mkdir(parents=True, exist_ok=True)
    items = {
        "vibration": vibration(),
        "msg_pop": msg_pop(),
        "tap": tap(),
        "doorbell": doorbell(),
        "knocks": knocks(),
        "heartbeat": heartbeat(),
        "tick": tick(),
        "roomtone": roomtone(50),
        "drone": drone(16),
        "hit": hit(),
        "key_lock": key_lock(),
        "door_creak": creak(1.4, 330, 470, 0.8),
        "floor_creak": creak(0.7, 210, 260, 0.6),
        "whoosh": whoosh(),
        "rattle": rattle(),
        "glass_knock": glass_knock(),
        "ring": ring(),
        "wind": wind(30),
        "siren": siren(12.0),
        "switch": switch(),
        "keys": keys(),
        "car_door": car_door(),
        "engine": engine(),
        "pocket_ring": pocket_ring(),
        "radio_on": radio_on(),
        "radio_off": radio_off(),
    }
    for k, v in items.items():
        save(k, v, out)
        print(f"{k}: {len(v)/SR:.2f}s")


if __name__ == "__main__":
    main()
