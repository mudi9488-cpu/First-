#!/usr/bin/env python3
"""Tonspur + Timing für „Habibo – De Door Is Oben“ (gleiches Prinzip wie ../16-habibo-turtle/audio.py).
  python3 audio.py            (braucht: numpy, librosa, soundfile, ffmpeg)
"""
import json, subprocess
from pathlib import Path
import numpy as np, librosa, soundfile as sf
H = Path(__file__).resolve().parent; O = H.parent / "16-habibo-turtle"; SR = 48000
TEMPO = 1.10; RUN = 3.4                     # RUN = Schrittzyklen pro Sekunde, muss zu film.js passen
def load(p, tempo=1.0):
    af = ["-af", f"rubberband=tempo={tempo}"] if tempo != 1 else []
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), *af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
V = {k: load(H / f"assets/voice/{k}.mp3", TEMPO) for k in ["habibo-1", "habibo-2", "habibo-3", "habibo-4"]}
V["mama"] = load(H / "assets/voice/mama.mp3"); V["mahmoud"] = load(O / "assets/voice/mahmoud.mp3")
# id, Datei, von, bis (Sekunden im Original), Pause davor, Lautstärke, [Untertitel, Startzeit im Original]
L = [
 # --- 1:1-Teil: gleiche Reihenfolge, Einstellungen und Pausen wie die Vorlage
 ("a1", "habibo-1", 0.09, 1.70, 0.06, 1.0, [("Mama say I am slow.", .13)]),
 ("a2", "habibo-1", 2.63, 3.45, 0.36, 1.0, [("Slow…?!", 2.67)]),
 ("a3", "habibo-1", 4.65, 5.30, 0.55, 1.0, [("Khalas.", 4.69)]),
 ("a4", "habibo-1", 6.10, 7.70, 0.40, 1.0, [("Watch dis,\nya habibi.", 6.14)]),
 ("b1", "habibo-1", 8.83, 9.76, 0.35, 1.0, [("Yesterday…", 8.87)]),
 ("b2", "habibo-1", 10.34, 12.18, 0.38, 1.0, [("Mama leave\nde door oben.", 10.38)]),
 ("c1", "habibo-1", 13.10, 14.98, 0.50, 1.15, [("I see my\nobbortunity.", 13.14)]),
 ("c2", "habibo-1", 15.87, 17.55, 0.42, 1.05, [("YALLA!", 15.91), ("I AM GONE!", 16.66)]),
 ("d",  "habibo-2", 0.05, 1.10, 0.22, 1.0, [("Full sbeed!", .08)]),
 ("e1", "habibo-2", 2.68, 3.95, 0.50, 1.0, [("I don't stob.", 2.72)]),
 ("e2", "habibo-2", 4.75, 6.06, 0.38, 1.0, [("I don't look back.", 4.79)]),
 # --- Verlängerung: er glaubt immer mehr
 ("f1", "habibo-2", 6.95, 8.34, 0.42, 1.0, [("I bass de camel.", 6.99)]),
 ("f2", "habibo-2", 9.00, 10.48, 0.42, 1.0, [("Salam, ya camel!", 9.04)]),
 ("g",  "habibo-2", 11.51, 14.34, 1.25, 1.0, [("I see balm trees…", 11.55), ("Ya salaam!", 13.27)]),
 ("h",  "habibo-2", 15.21, 17.75, 0.45, 1.0, [("De sun is\nburning me,", 15.25), ("wallah!", 17.0)]),
 ("i",  "habibo-2", 18.58, 22.0, 1.95, 1.0, [("Ya akhi…", 18.62), ("I think I am\nin DUBAI.", 20.42)]),
 ("j",  "habibo-3", 0.06, 2.03, 0.62, 1.08, [("HURRIYA!", .09), ("FREEDOM!", 1.25)]),
 # --- wieder 1:1: Stille, Ruf, Kamerafahrt nach oben
 ("k",  "habibo-3", 3.62, 7.10, 0.70, 1.0, [("Ahhh…", 3.66), ("nobody catch\nme now.", 5.52)]),
 ("mama1", "mama", 0.07, 1.10, 1.55, .85, [("Habibo…?", .11)]),
 ("l1", "habibo-3", 8.27, 8.84, 0.55, 1.05, [("Shu?!", 8.31)]),
 ("l2", "habibo-3", 9.55, 11.70, 0.38, 1.0, [("How she find me", 9.59), ("in DUBAI?!", 10.86)]),
 ("m1", "habibo-3", 12.86, 14.20, 2.75, 1.0, [("Astaghfirullah.", 12.9)]),
 ("m2", "habibo-3", 15.34, 16.80, 0.50, 1.0, [("I am still\non de mat.", 15.38)]),
 # --- Auflösung
 ("n1", "habibo-3", 17.98, 20.0, 0.75, 1.0, [("De camel…", 18.02), ("is toy.", 19.04)]),
 ("n2", "habibo-3", 20.81, 22.78, 0.62, 1.0, [("De balm tree…", 20.85), ("is blant.", 21.94)]),
 ("n3", "habibo-3", 23.68, 25.66, 0.55, 1.0, [("And de sun…", 23.72), ("is lamb.", 24.79)]),
 ("n4", "habibo-4", 0.08, 1.52, 0.70, 1.0, [("And DUBAI…", .12)]),
 ("n5", "habibo-4", 2.90, 4.10, 0.45, 1.0, [("is Mama barfume.", 2.94)]),
 ("mama2", "mama", 2.25, 7.20, 1.10, 1.0, [("Three hours,\nya habibi.", 2.29), ("Mashallah…", 4.67), ("so fast.", 6.04)]),
 ("salam", "mahmoud", 0.12, 1.06, 1.35, 1.0, [("Salam.", .15)]),
 ("o",  "habibo-3", 26.63, 28.68, 1.15, 1.0, [("He is cheating,", 26.67), ("wallah.", 27.95)]),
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
    if f.startswith("kiosk"): x = np.tanh(band(x, 420, 4200) * 2.4) * .55
    if f == "mahmoud": x = librosa.effects.pitch_shift(x, sr=SR, n_steps=-2.5).astype(np.float32)
    x = np.tanh(x * 1.5) / 1.25
    t += gap; s = int(t * SR); vo[s:s + len(x)] += x; d = len(x) / SR
    env = librosa.feature.rms(y=np.pad(x, (0, 1600)), frame_length=2048, hop_length=SR // 60, center=True)[0]
    env = np.clip((env / (np.percentile(env, 92) + 1e-6)) ** .8, 0, 1.1)
    rows.append(dict(id=i, who=f.split("-")[0], t0=round(t, 3), t1=round(t + d, 3), env=[round(float(v), 2) for v in env[:int(d * 60) + 1]], caps=[[c, round(t + max(0, (ct - a)) / k, 3)] for c, ct in caps]))
    t += d
T = {r["id"]: r for r in rows}; END = round(t + 2.0, 2)
# ---------- Effekte ----------
fx = np.zeros_like(vo); mu = np.zeros_like(vo); rs = np.random.default_rng(4)
def sfx(n): return load(O / f"assets/sfx/{n}.mp3")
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
put(pop, .03, .4); put(boing(200, .25, .1), .06)
put(tone(520, .05, .08), g("a1", "t1") + .02); put(W, g("a2") - .14, .5); put(boing(240, .3, .16), g("a2") - .03)
put(doum(.7), g("a3") - .03); put(W, g("a3") + .28, .7); put(imp, g("a3") + .42, .4)
# Tür: Licht, Vögel, Oud
put(sfx("sparkle"), g("b1") - .1, .45); oud = load(O / "assets/sfx/oud.mp3"); fa, fb = g("b1") - .05, g("b2", "t1") + .30
ob = oud[:int((fb - fa) * SR)].copy(); n = int(.2 * SR); ob[:n] *= np.linspace(0, 1, n); ob[-n:] *= np.linspace(1, 0, n); put(norm(ob, .055), fa, 1, mu)
def birds(a, b, gg=.03):
    at = a
    while at < b: [put(tone(np.linspace(3100 + 500 * rs.random(), 4200, int(.07 * SR)), .07, gg * (.6 + .4 * rs.random())), at + k * .1) for k in range(rs.integers(2, 5))]; at += .7 + rs.random() * .6
birds(g("b1"), g("b2", "t1") + .2); put(tone(np.linspace(180, 260, int(.7 * SR)), .7, .03, kind="tri"), g("b1") + .1)   # Tür knarzt
for i, f in enumerate([D * 2, Eb * 2]): put(oudn(f, .4, .28), g("c1") - .18 + i * .72, 1, mu)                                 # schaut links, rechts
put(thud(.9), g("c2") - .03); put(imp, g("c2") - .03, .55); put(W, g("c2", "t1") - .18, .9)
# Lauf: Schritte, Wind, Darbuka + Oud
r0, r1 = g("c2", "t1") + .08, g("j", "t1") + .12
slow = (g("h", "t1") + .30, g("i") - .30)                                                                                 # „3 HOURS LATER“
at = r0; i = 0
while at < r1:
    s_ = slow[0] < at < slow[1]
    put(step(.12 if i % 2 else .16), at); at += (.40 if s_ else .5 / RUN); i += 1
wn = noise(r1 - r0, 300, 1500, .055, lambda u: np.minimum(1, np.minimum(u * 20, (1 - u) * 30)) * (1 + .4 * np.sin(u * 90))); put(wn, r0)
beat = .1765; pat = "D-tkD-t-D-tkD-tk"; mel = [D, 0, Eb, Fs, 0, G, Fs, Eb, D, 0, A, G, Fs, 0, Eb, 0]; mel2 = [A, 0, Bb, A, 0, G, Fs, G, A, 0, Fs, Eb, D, 0, D, 0]; at = r0; i = 0
while at < r1 - .05:
    if not (slow[0] - .1 < at < slow[1]):
        c_ = pat[i % 16]; put(doum(.42), at, 1, mu) if c_ == "D" else put(tek(.17 if c_ == "t" else .1), at, 1, mu) if c_ != "-" else None
        f = (mel if (i // 16) % 2 == 0 else mel2)[i % 16]
        if f: put(oudn(f * 2, .34, .17), at, 1, mu)
    at += beat; i += 1
put(W, g("d") - .1, .8); put(W, g("e1") - .3, .5); put(W, g("e2") - .22, .6)
put(W, g("f1") - .12, .6); put(load(O / "assets/sfx/camel.mp3"), g("f2", "t1") + .10, .75)
put(sfx("sparkle"), g("g") - .25, .5); put(sfx("sparkle"), g("g") + 1.5, .35)
put(noise(2.3, 3500, 9000, .05, lambda u: np.minimum(1, u * 8) * (.7 + .3 * np.sin(u * 60))), g("h") - .1); put(tone(1200, 2.2, .018, a=.6), g("h") - .1)
b0 = slow[0]; put(tone(1046, .5, .13, dec=.2), b0 + .02); put(tone(1568, .6, .09, dec=.25), b0 + .14); [put(tek(.16 if k % 2 else .22), b0 + .28 + k * .2) for k in range(6)]
put(noise(.9, 200, 900, .10, lambda u: np.sin(np.pi * u * 2) ** 2), b0 + .3)                                               # Hecheln
sk = g("i") + (g("i", "t1") - g("i")) * .53; put(sfx("sparkle"), sk, .55); [put(tone(f, 1.6, .035, a=.25), sk + .05) for f in (293.7, 370, 440, 587.3)]
put(thud(.9), g("j") - .03); put(imp, g("j") - .03, .5)
tt = np.arange(int(.24 * SR)) / SR; put(noise(.24, 500, 3800, .26) * (1 + np.sin(2 * np.pi * (40 - 90 * tt) * tt)), r1 - .05)    # Musik stoppt
birds(g("k") - .2, g("mama1") - .5, .035); [put(oudn(f, 1.0, .13), g("k") + .1 + i * .5, 1, mu) for i, f in enumerate([D, Fs, A, D * 2, A])]
put(thud(1.0), g("l1") - .04); put(imp, g("l1") - .04, .7); put(tone(70, 1.6, .13, a=.3), g("l1") + .1)
# Kamerafahrt nach oben
p0, p1 = g("l2", "t1") + .12, g("m1") - .28; n = int((p1 - p0) * SR); u = np.linspace(0, 1, n); put(tone(1150 * (1 - u) ** 1.2 + 170 + 14 * np.sin(u * 95), p1 - p0, .1, a=.05, kind="tri"), p0); put(W, p0 + .55, .8); put(thud(1.0), p1); put(doum(.8), p1)
# Auflösung
def squeak(gg=.2): return tone(np.concatenate([np.linspace(900, 1900, int(.07 * SR)), np.linspace(1900, 1300, int(.09 * SR))]), .16, gg, kind="tri")
c1 = lambda k, i=1: next(r for r in rows if r["id"] == k)["caps"][i][1]
for k in ("n1", "n2", "n3"): put(W, c1(k) - .22, .5)
put(squeak(), c1("n1") + .30); put(squeak(.16), g("n1", "t1") + .1); put(squeak(.12), g("n1", "t1") + .3)
put(tone(410, .16, .3, dec=.04, kind="tri"), c1("n2") - .02); put(noise(.25, 2500, 8000, .07), c1("n2") + .1)
put(sfx("click"), g("n3", "t1") + .08, 1.0); put(tone(150, .3, .16, dec=.08), g("n3", "t1") + .1)
put(sfx("sparkle"), g("n4") - .1, .4); [put(tone(f, 1.3, .03, a=.25), g("n4")) for f in (293.7, 370, 440)]
put(W, g("n5") - .3, .5); put(noise(.22, 2600, 9000, .24, lambda u: (1 - u) ** 1.5), g("n5", "t1") + .10); put(noise(.3, 2600, 9000, .24, lambda u: (1 - u) ** 1.5), g("n5", "t1") + .38)
put(thud(.8), g("mama2") - .42); put(thud(.6), g("mama2") - .2); put(pop, c1("mama2", 2) - .03, .5)
# Mahmoud rollt auf dem Spielzeugkamel hinaus
at = g("salam") - 1.05; k = 0
while at < g("salam", "t1") + .9: put(noise(.03, 700, 2600, .10, lambda u: (1 - u) ** 2), at); (put(squeak(.05), at) if k % 5 == 0 else None); at += .085; k += 1
put(noise(2.7, 120, 500, .09), g("salam") - 1.0); put(sfx("sparkle"), g("salam") - .15, .45); put(tone(2100, .5, .07, dec=.16), g("salam") - .1)
for i, f in enumerate([D * 2, Fs * 2, A * 2, Bb * 2, A * 2, D * 4]): put(oudn(f, .4, .2), g("salam") - .9 + i * .3, 1, mu); put(doum(.35) if i % 2 == 0 else tek(.2), g("salam") - .9 + i * .3, 1, mu)
for i, f in enumerate([A, G, Fs, Eb, D]): put(oudn(f, .5 if i < 4 else 1.2, .22), g("o", "t1") + .25 + i * .19, 1, mu)
# ---------- Mischung ----------
n = int(END * SR); vo, fx, mu = vo[:n], fx[:n], mu[:n]
duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(4800) / 4800, "same"); duck = 1 - .45 * np.clip(duck * 2, 0, 1)
mix = vo * 1.0 + (fx * .8 + mu * .85) * duck; mix = np.tanh(mix * 1.15); mix[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))
sf.write(H / "assets/mix-raw.wav", np.stack([mix, mix], 1), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(H / "assets/mix-raw.wav"), "-af", "loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", "48000", str(H / "assets/mix.wav")], check=True); (H / "assets/mix-raw.wav").unlink()
json.dump(dict(end=END, lines=rows), open(H / "src/timing.json", "w"), ensure_ascii=False)
print("Länge", END, flush=True); [print(f"{r['id']:8s} {r['t0']:6.2f} {r['t1']:6.2f}") for r in rows]
