#!/usr/bin/env python3
"""Tonspur + Timing für „Habibo – Same Brice“.
Schneidet die ElevenLabs-Aufnahmen in Zeilen, legt sie mit bewussten Pausen auf eine Zeitachse, mischt Effekte
und schreibt src/timing.json (Wortzeiten, Mundöffnung) für den Renderer.
  python3 audio.py            (braucht: numpy, librosa, soundfile, ffmpeg)
"""
import json, subprocess
from pathlib import Path
import numpy as np, librosa, soundfile as sf
H = Path(__file__).resolve().parent; SR = 48000
TEMPO = 1.18
def load(p, tempo=1.0):
    af = ["-af", f"rubberband=tempo={tempo}"] if tempo != 1 else []
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), *af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
V = {k: load(H / f"assets/voice/{k}.mp3", TEMPO if k.startswith("habibo") else 1.0) for k in ["habibo-1", "habibo-2", "habibo-3", "mahmoud", "kiosk"]}
# id, Datei, von, bis (Sekunden im Original), Pause davor, Lautstärke, [Untertitel, Startzeit im Original]
L = [
 ("mama",   "habibo-1", 0.08, 1.56, 0.12, 1.0, [("Mama buy me lettuce.", 0.12)]),
 ("see",    "habibo-1", 3.26, 4.94, 0.14, 1.0, [("Den I see\nde brice.", 3.32)]),
 ("six1",   "habibo-1", 6.0, 7.58, 0.75, 1.05, [("SIX NINETY-NINE?!", 6.06)]),
 ("rob",    "habibo-1", 8.5, 10.62, 0.12, 1.0, [("WALLAH!", 8.55), ("Dey ROB you, Mama!", 9.33)]),
 ("village","habibo-1", 11.65, 14.16, 0.25, 1.0, [("In my village…", 11.7), ("for seven dollar…", 12.92)]),
 ("farm",   "habibo-1", 14.51, 16.14, 0.08, 1.0, [("you get de\nwhole farm.", 14.56)]),
 ("camel",  "habibo-1", 17.3, 18.1, 0.22, 1.0, [("De camel.", 17.34)]),
 ("cousin", "habibo-1", 19.84, 20.98, 0.55, 1.0, [("And my cousin\nMahmoud.", 19.88)]),
 ("salam",  "mahmoud", 0.12, 1.06, 0.22, 1.0, [("Salam.", .15)]),
 ("khalas", "habibo-2", 0.0, 0.66, 0.32, 1.0, [("Khalas.", 0.03)]),
 ("boss",   "habibo-2", 0.89, 2.06, 0.08, 1.0, [("I talk to de boss.", 0.93)]),
 ("friend", "habibo-2", 3.54, 6.7, 1.20, 1.0, [("My friend!", 3.58), ("How are you?", 4.57), ("How is de family?", 5.58)]),
 ("two",    "habibo-2", 7.81, 8.55, 0.22, 1.0, [("Two dollar.", 7.85)]),
 ("scan",   "kiosk", 0.06, 1.42, 0.38, .9, [("Please scan\nyour item.", .1)]),
 ("tree",   "habibo-2", 9.8, 11.78, 0.30, 1.0, [("Tree dollar.", 9.84), ("Final brice.", 10.85)]),
 ("unexp",  "kiosk", 2.86, 5.25, 0.45, .9, [("Unexpected item", 2.9), ("in the bagging area.", 4.05)]),
 ("unexp2", "habibo-2", 12.88, 14.68, 0.75, 1.0, [("Unexpected…", 12.92), ("ITEM?", 14.08)]),
 ("guest",  "habibo-2", 15.61, 17.02, 0.40, 1.05, [("I AM A GUEST!", 15.66)]),
 ("four",   "habibo-2", 19.64, 20.72, 0.65, 1.0, [("Four hours.", 19.7)]),
 ("strong", "habibo-2", 21.49, 23.66, 0.20, 1.0, [("Dis man…", 21.53), ("is strong.", 22.78)]),
 ("thank",  "kiosk", 6.28, 7.85, 0.45, .9, [("Thank you for\nshopping with us.", 6.3)]),
 ("win",    "habibo-3", 1.61, 3.12, 0.20, 1.0, [("HA!", 1.65), ("I WIN!", 2.2)]),
 ("lettuce","habibo-3", 4.51, 6.7, 0.80, 1.0, [("Lettuce…", 4.56), ("six ninety-nine.", 5.42)]),
 ("turtle", "habibo-3", 7.69, 8.36, 0.25, 1.0, [("Turtle…?", 7.73)]),
 ("six2",   "habibo-3", 9.43, 10.88, 0.75, 1.05, [("SIX NINETY-NINE?!", 9.48)]),
 ("same",   "habibo-3", 11.41, 13.83, 0.10, 1.0, [("I am de SAME BRICE", 11.46), ("like de LETTUCE?!", 12.76)]),
 ("take",   "kiosk", 8.64, 9.98, 0.45, .9, [("Please take\nyour turtle.", 8.7)]),
 ("home1",  "habibo-3", 14.65, 15.46, 0.65, 1.0, [("Khalas.", 14.7)]),
 ("home2",  "habibo-3", 15.57, 16.52, 0.25, 1.0, [("I walk home.", 15.62)]),
]
def fade(x, a=.006, b=.03):
    n, m = int(a * SR), int(b * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 6) * 1 / (1 + (f / hi) ** 6); return np.fft.irfft(X, len(x)).astype(np.float32)
def norm(x, target):
    r = np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) if np.any(np.abs(x) > .02) else 1; return x * target / r
t, rows, buf = 0.0, [], np.zeros(SR * 90, np.float32); vo = buf.copy()
for (i, f, a, b, gap, vol, caps) in L:
    k = TEMPO if f.startswith("habibo") else 1.0
    x = fade(V[f][int(a / k * SR):int(b / k * SR)])
    x = norm(x, .17) * vol
    if f == "kiosk": x = np.tanh(band(x, 420, 4200) * 2.4) * .55
    if f == "mahmoud": x = librosa.effects.pitch_shift(x, sr=SR, n_steps=-2.5).astype(np.float32)
    x = np.tanh(x * 1.5) / 1.25
    t += gap; s = int(t * SR); vo[s:s + len(x)] += x; d = len(x) / SR
    env = librosa.feature.rms(y=np.pad(x, (0, 1600)), frame_length=2048, hop_length=SR // 60, center=True)[0]
    env = np.clip((env / (np.percentile(env, 92) + 1e-6)) ** .8, 0, 1.1)
    rows.append(dict(id=i, who=f.split("-")[0], t0=round(t, 3), t1=round(t + d, 3), env=[round(float(v), 2) for v in env[:int(d * 60) + 1]], caps=[[c, round(t + max(0, (ct - a)) / k, 3)] for c, ct in caps]))
    t += d
T = {r["id"]: r for r in rows}; END = round(t + 1.2, 2)
# ---------- Effekte ----------
fx = np.zeros_like(vo); mu = np.zeros_like(vo); rs = np.random.default_rng(4)
def sfx(n): return load(H / f"assets/sfx/{n}.mp3")
def put(x, at, g=1.0, tr=fx):
    s = int(max(0, at) * SR); x = x[:len(tr) - s]; tr[s:s + len(x)] += x.astype(np.float32) * g
def tone(f, d, g=.3, a=.004, dec=None, kind="sin"):
    n = int(d * SR); tt = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, n)) / SR
    y = np.sin(ph) if kind == "sin" else np.sign(np.sin(ph)) * .5 if kind == "sq" else 2 / np.pi * np.arcsin(np.sin(ph)); e = np.minimum(1, tt / a) * np.minimum(1, (d - tt) / .02) * (np.exp(-tt / dec) if dec else 1); return (y * e * g).astype(np.float32)
def noise(d, lo, hi, g=.3, env=None):
    n = int(d * SR); y = band(rs.normal(0, 1, n).astype(np.float32), lo, hi); y /= np.abs(y).max(); return y * (np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5 if env is None else env(np.linspace(0, 1, n))) * g
def boing(f=170, d=.42, g=.3): tt = np.arange(int(d * SR)) / SR; return tone(f * (1 + .9 * tt / d) * (1 + .09 * np.sin(2 * np.pi * 17 * tt)), d, g, dec=.2, kind="tri")
def thud(g=.8): tt = np.arange(int(.34 * SR)) / SR; return tone(48 + 95 * np.exp(-tt * 28), .34, g, dec=.1)
def step(g=.12): return noise(.05, 300, 1800, g, lambda u: (1 - u) ** 3) + tone(150, .05, g * .5, dec=.015)
def doum(g=.6): tt = np.arange(int(.28 * SR)) / SR; return tone(82 + 50 * np.exp(-tt * 40), .28, g, dec=.09)
def tek(g=.3): return noise(.06, 1800, 7000, g, lambda u: (1 - u) ** 4)
def oudn(f, d=.5, g=.4):
    n = int(d * SR); p = int(SR / f); y = np.zeros(n); y[:p] = rs.uniform(-1, 1, p) * np.hanning(p) ** .3
    for i in range(p, n): y[i] += .4975 * (y[i - p] + y[i - p - 1 if i > p else 0])
    return (y / np.abs(y).max() * g * np.minimum(1, np.linspace(6, 0, n))).astype(np.float32)
riff = lambda at, notes, g=.4, dt=.13: [put(oudn(f, .42, g), at + i * dt, 1, mu) for i, f in enumerate(notes) if f]
D, Eb, Fs, G, A, Bb = 146.8, 155.6, 185, 196, 220, 233.1     # Hijaz auf D
W, imp, pop = sfx("whoosh-short"), sfx("impact-bass-2"), sfx("pop")
g = lambda k, e="t0": T[k][e]
put(pop, .05, .5); put(boing(220, .25, .16), .1)
put(noise(.12, 900, 5000, .22, lambda u: (1 - u) ** 2), .32)                                        # Salat landet
put(tone(660, .09, .1), g("see") + .05)
put(W, g("see", "t1") + .02, .8); put(tone(1250, .7, .1, dec=.25), g("see", "t1") + .12); put(imp, g("see", "t1") + .10, .5)   # Preisschild
put(thud(.8), g("six1") - .02); put(imp, g("six1") - .02, .45)
put(W, g("rob") - .1, .6); put(boing(150, .4, .2), g("rob") + .02)
put(sfx("sparkle"), g("village") - .1, .35)
oud = load(H / "assets/sfx/oud.mp3"); fa, fb = g("village") + .2, g("salam", "t1") + .25
ob = oud[:int((fb - fa) * SR)].copy(); n = int(.25 * SR); ob[:n] *= np.linspace(0, 1, n); ob[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR)); put(norm(ob, .05), fa, 1, mu)
put(W, g("farm") - .06, .6); put(load(H / "assets/sfx/camel.mp3"), g("camel", "t1") - .12, .55); put(W, g("cousin") - .08, .5)
put(sfx("sparkle"), g("salam") - .22, .45); put(tone(2100, .5, .08, dec=.16), g("salam") - .2)
tt = np.arange(int(.24 * SR)) / SR; put(noise(.24, 500, 3800, .32) * (1 + np.sin(2 * np.pi * (40 - 90 * tt) * tt)), g("khalas") - .36)          # Musik stoppt abrupt
put(thud(.5), g("khalas") - .02)
for i in range(16): put(step(.15), g("boss") + i * .085)                                             # Trippelschritte
put(noise(1.35, 250, 1600, .1), g("boss")); 
kz = g("boss", "t1") + .22; put(imp, kz, .7); put(thud(.9), kz)                                      # Auftritt der Kasse
for i, f in enumerate([293.7, 370, 440, 587.3]): put(tone(f, 1.05, .055, a=.12), kz + .03)
beep = tone(1480, .11, .16, kind="tri")
put(boing(240, .22, .12), g("friend") - .06); put(tone(520, .06, .09), g("two", "t1") + .2)
put(beep, g("scan") - .17); put(boing(200, .2, .12), g("tree") - .05); put(W, g("tree", "t0") + .75, .45)
for i in range(3): put(tone(620 if i % 2 else 830, .15, .17, kind="sq"), g("unexp") - .36 + i * .155)
put(tone(62, 1.9, .13, a=.5), g("unexp2") - .15)
put(thud(1.0), g("guest") - .03); put(imp, g("guest") - .03, .65)
put(tone(np.linspace(420, 110, int(.4 * SR)), .4, .16, kind="tri"), g("four") - .58); put(tone(110, .5, .1, dec=.2), g("four") - .3)       # Licht aus
cr = tone(4300, .035, .035, kind="tri")
for i in range(9): put(cr, g("four") - .15 + i * .42 + (.06 if i % 2 else 0)); put(cr, g("four") - .09 + i * .42)
put(tone(784, .14, .15), g("thank") - .34); put(tone(1046, .28, .15, dec=.14), g("thank") - .2)
put(pop, g("win") - .04, .9); put(noise(.5, 1500, 9000, .16, lambda u: (1 - u) ** 2), g("win"))
for i, (f, h) in enumerate(zip([D * 2, Eb * 2, Fs * 2, G * 2, A * 2, G * 2, Fs * 2, A * 2, D * 4], "dttdtdtdd")): put(oudn(f, .4, .3), g("win") + .1 + i * .15, 1, mu); put(doum(.4) if h == "d" else tek(.22), g("win") + .1 + i * .15, 1, mu)
put(load(H / "assets/sfx/printer.mp3"), g("win", "t1") + .12, .7)
put(tone(700, .05, .08), g("turtle") - .06); put(tone(60, .8, .16, a=.2), g("turtle", "t1") - .1)
put(thud(1.0), g("six2") - .02); put(imp, g("six2") - .02, .6); put(W, g("same") - .08, .5)
put(beep, g("take") - .2)
for i, f in enumerate([Bb, A, G, Fs * .97]): put(oudn(f, .55 if i < 3 else 1.1, .26), g("take", "t1") + .12 + i * .17, 1, mu)     # trauriger Abgang
at = g("home1") - .05
while at < END - .15: put(step(.07), at); put(tone(900 + 200 * rs.random(), .03, .022, kind="tri"), at + .02); at += .23
# ---------- Mischung ----------
n = int(END * SR); vo, fx, mu = vo[:n], fx[:n], mu[:n]
duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(4800) / 4800, "same"); duck = 1 - .45 * np.clip(duck * 2, 0, 1)
mix = vo * 1.0 + (fx * .8 + mu * .85) * duck; mix = np.tanh(mix * 1.15); mix[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))
sf.write(H / "assets/mix-raw.wav", np.stack([mix, mix], 1), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(H / "assets/mix-raw.wav"), "-af", "loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", "48000", str(H / "assets/mix.wav")], check=True); (H / "assets/mix-raw.wav").unlink()
json.dump(dict(end=END, lines=rows), open(H / "src/timing.json", "w"), ensure_ascii=False)
print("Länge", END); [print(f"{r['id']:8s} {r['t0']:6.2f} {r['t1']:6.2f}") for r in rows]
