#!/usr/bin/env python3
"""Tonspur + Timing für „Habibo – De Lamborghini“ (gleiches Prinzip wie ../18-habibo-mercedes/audio.py).
  python3 audio.py            (braucht: numpy, librosa, soundfile, ffmpeg)
Der Beat ist das Serienthema aus Folge 3 (../18-habibo-mercedes/assets/beat.mp3, 152 BPM).
"""
import json, subprocess
from pathlib import Path
import numpy as np, librosa, soundfile as sf
H = Path(__file__).resolve().parent; O = H.parent / "16-habibo-turtle"; M3 = H.parent / "18-habibo-mercedes"; SR = 48000; TEMPO = 1.10
def load(p, tempo=1.0):
    af = ["-af", f"rubberband=tempo={tempo}"] if tempo != 1 else []
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), *af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
V = {k: load(H / f"assets/voice/{k}.mp3", TEMPO) for k in ["habibo-1", "habibo-2", "habibo-3"]}
V |= {"mama": load(H / "assets/voice/mama.mp3"), "mahmoud": load(O / "assets/voice/mahmoud.mp3"), "mahmoud-flat": load(M3 / "assets/voice/mahmoud-dust.mp3")}
BEAT, B0, DROP_SRC = 0.39433, 0.836, 12.272
beat = load(M3 / "assets/beat.mp3")
# id, Datei, von, bis (Sekunden im Original), Pause davor, Lautstärke, [Untertitel, Startzeit im Original]
L = [
 ("a1", "habibo-1", 0.01, 2.02, 0.05, 1.0, [("Yesterday…", .03), ("de Mercedes.", .98)]),
 ("a2", "habibo-1", 3.05, 5.56, 0.16, 1.1, [("TODAY!", 3.09), ("DE LAMBORRRGHINI!", 4.27)]),
 ("a3", "habibo-1", 6.46, 9.16, 0.62, 1.05, [("Shoof! Shoof!", 6.50), ("De SBOILER!", 7.26), ("Mashallah!", 8.19)]),
 ("a4", "habibo-1", 10.10, 14.60, 0.34, 1.0, [("Silk…", 10.14), ("wool…", 11.10), ("cotton…", 12.03), ("FOUR gears,\nya shabab!", 13.06)]),
 ("a5", "habibo-1", 15.60, 17.52, 0.30, 1.1, [("LINEN!", 15.63), ("De TURBO gear!", 16.40)]),
 ("a6", "habibo-1", 18.56, 22.56, 0.40, 1.0, [("Ahhh…", 18.60), ("she has\nSEAT HEATING.", 19.48), ("Very luxury, wallah.", 21.19)]),
 ("a7", "habibo-1", 23.53, 25.38, 0.66, 1.0, [("Shwaya…", 23.57), ("hot.", 24.28)]),
 ("a8", "habibo-1", 26.03, 27.12, 0.50, 1.05, [("VERY hot.", 26.07)]),
 ("a9", "habibo-1", 27.91, 29.32, 0.42, 1.15, [("MY BUTT IS\nSHAWARMA!", 27.95)]),
 # --- Drop
 ("b1", "habibo-2", 0.09, 2.44, 1.00, 1.08, [("WAAAH!", .13), ("TURBO!", .95), ("TURBO!", 1.75)]),
 ("b2", "habibo-2", 3.92, 5.06, 0.42, 1.08, [("Where is de\nBRAKE?!", 3.96)]),
 ("b3", "habibo-2", 6.42, 9.48, 0.42, 1.1, [("Mahmoud!", 6.46), ("IMSHI!", 7.17), ("IMSHI!", 7.87), ("IMSHIII!", 8.61)]),
 ("mah1", "mahmoud", 0.12, 1.06, 0.12, 1.1, [("Salam.", .15)]),
 # --- platt
 ("b4", "habibo-2", 10.79, 11.84, 1.10, 1.0, [("Ya satir…", 10.83)]),
 ("mah2", "mahmoud-flat", 2.85, 3.84, 1.02, .95, [("Salam.", 2.88)]),
 ("b5", "habibo-2", 13.13, 15.98, 0.38, 1.08, [("Mashallah!", 13.17), ("NO WRINKLES!", 14.77)]),
 ("b6", "habibo-2", 17.15, 19.52, 0.22, 1.05, [("He look ten years\nyounger, wallah!", 17.19)]),
 ("b7", "habibo-2", 20.65, 22.78, 0.28, 1.1, [("Yalla, ya shabab!", 20.69), ("To de HIGHWAY!", 21.93)]),
 ("b8", "habibo-2", 23.86, 24.44, 1.45, 1.0, [("Shu…?", 23.90)]),
 ("b9", "habibo-2", 25.67, 26.86, 0.62, 1.12, [("WHO is\nBULLING me?!", 25.71)]),
 # --- Absturz auf das Kleid
 ("c1", "habibo-3", 0.08, 3.76, 1.75, 1.0, [("*sniff sniff*", .12), ("Mmm…", 1.67), ("who is making\nKABAB?", 2.47)]),
 ("mama1", "mama", 0.10, 0.84, 0.35, .85, [("Habibo…?", .13)]),
 ("mama2", "mama", 1.66, 2.88, 0.30, .9, [("What is BURNING?", 1.70)]),
 ("c2", "habibo-3", 4.59, 6.32, 0.28, 1.08, [("KABAB, ya Mama!", 4.63)]),
 ("mama3", "mama", 4.08, 5.42, 1.55, 1.15, [("My WEDDING\ndress?!", 4.12)]),
 ("c3", "habibo-3", 7.18, 9.76, 0.65, 1.0, [("Mama…", 7.22), ("now she has\nAIR CONDITION!", 7.92)]),
 ("c4", "habibo-3", 10.61, 12.84, 2.20, 1.05, [("La…", 10.65), ("la la la la!", 11.14), ("Not de SHIBSHIB!", 11.82)]),
 ("c5", "habibo-3", 13.56, 15.80, 0.72, 1.12, [("YALLA!", 13.60), ("YALLA!", 14.24), ("YALLAAA!", 14.84)]),
 ("c6", "habibo-3", 16.49, 20.14, 1.05, 1.08, [("HA HA!", 16.53), ("You missed!", 17.20), ("I am too FAST,\nya Mama!", 18.38)]),
 # --- Klatsch
 ("mah3", "mahmoud-flat", 2.85, 3.84, 2.02, .95, [("Salam.", 2.88)]),
 ("c7", "habibo-3", 20.97, 22.56, 0.42, 1.0, [("Ahhh… khalas.", 21.01)]),
 ("c8", "habibo-3", 23.42, 26.22, 0.40, 1.1, [("Tomorrow…", 23.46), ("I take de\nHELICOBTER!", 24.64)]),
]
def fade(x, a=.006, b=.03):
    n, m = int(a * SR), int(b * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 6) * 1 / (1 + (f / hi) ** 6); return np.fft.irfft(X, len(x)).astype(np.float32)
def norm(x, target):
    r = np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) if np.any(np.abs(x) > .02) else 1; return x * target / r
t, rows = 0.0, []; vo = np.zeros(SR * 110, np.float32); X = {}
for (i, f, a, b, gap, vol, caps) in L:
    hab = f.startswith("habibo"); k = TEMPO if hab else 1.0
    x = norm(fade(V[f][int(a / k * SR):int(b / k * SR)]), .17) * vol
    if f == "mahmoud": x = librosa.effects.pitch_shift(x, sr=SR, n_steps=-2.5).astype(np.float32)
    if f == "mahmoud-flat": x = band(librosa.effects.pitch_shift(x, sr=SR, n_steps=3.5).astype(np.float32), 420, 4200) * 1.7      # platt = dünne Stimme
    if i in ("mama1", "mama2"): x = band(x, 200, 3800); y = np.zeros(len(x) + 5200, np.float32); y[:len(x)] += x; y[2600:2600 + len(x)] += x * .22; y[5200:5200 + len(x)] += x * .12; x = y   # aus dem Nebenzimmer
    x = np.tanh(x * 1.5) / 1.25
    t += gap; s = int(t * SR); vo[s:s + len(x)] += x; d = len(x) / SR
    env = librosa.feature.rms(y=np.pad(x, (0, 1600)), frame_length=2048, hop_length=SR // 60, center=True)[0]; env = np.clip((env / (np.percentile(env, 92) + 1e-6)) ** .8, 0, 1.1)
    rows.append(dict(id=i, who=f.split("-")[0] + ("-flat" if f.endswith("flat") else ""), t0=round(t, 3), t1=round(t + d, 3), env=[round(float(v), 2) for v in env[:int(d * 60) + 1]], caps=[[c, round(t + max(0, (ct - a)) / k, 3)] for c, ct in caps])); t += d
T = {r["id"]: r for r in rows}; g = lambda k, e="t0": T[k][e]; cp = lambda k, i: T[k]["caps"][i][1]
X["drop"] = g("a9", "t1") + .30; X["splat"] = g("mah1", "t1") + .10; X["jump"] = g("b7", "t1") + .06; X["twang"] = g("b8") - .62; X["snap"] = g("b9", "t1") + .10; X["crash"] = X["snap"] + .62
X["hole"] = g("mama3") - .95; X["slip"] = g("c4") - 1.75; X["throw"] = g("c5") - .34; X["miss"] = g("c6") - .52; X["whack"] = g("c6", "t1") + .42; X["line"] = X["whack"] + 1.0; X["heli"] = cp("c8", 1) + .42; END = round(g("c8", "t1") + 2.55, 2)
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
W, imp, pop = sfx("whoosh-short"), sfx("impact-bass-2"), sfx("pop")
def engine(d, f0, f1, g=.1, gears=0):       # Rennmotor aus dem Staubsauger: Säge + Heulen, mit Gangwechseln
    n = int(d * SR); u = np.linspace(0, 1, n); f = f0 + (f1 - f0) * (u if not gears else ((u * gears) % 1) * .55 + np.floor(u * gears) / gears * .45); f = f * (1 + .015 * np.sin(np.arange(n) / SR * 60)); ph = np.cumsum(f) / SR
    y = (2 * (ph % 1) - 1) * .5 + (2 * ((ph * .5) % 1) - 1) * .4 + .25 * np.sin(2 * np.pi * ph * 9) + .15 * rs.normal(0, 1, n); return (band(y.astype(np.float32), 70, 2600) * g * np.minimum(1, np.minimum(u * 30, (1 - u) * 20))).astype(np.float32)
def screech(d, g=.12, f=1250):
    n = int(d * SR); tt = np.arange(n) / SR; u = tt / d; fr = f * (1 + .10 * np.sin(2 * np.pi * 5 * tt) - .18 * u) + 60 * np.sin(2 * np.pi * 43 * tt); ph = 2 * np.pi * np.cumsum(fr) / SR
    return ((np.sin(ph) + .6 * np.sin(2.01 * ph) + .3 * np.sin(3.02 * ph) + .5 * band(rs.normal(0, 1, n).astype(np.float32), 900, 5000)) * g * .5 * np.minimum(1, np.minimum(u * 12, (1 - u) * 6))).astype(np.float32)
def horn(d=.22, g=.2): return tone(415, d, g, a=.01, kind="sq") + tone(523, d, g, a=.01, kind="sq")
def chime(at, notes, dt=.11, gg=.12, d=.5): [put(tone(f, d, gg, dec=.16) + tone(f * 2, d, gg * .3, dec=.1), at + i * dt) for i, f in enumerate(notes)]
def music(src, at, d, vol=1.0, tempo=1.0, fi=.01, fo=.04):
    m = (beat if tempo == 1 else load(M3 / "assets/beat.mp3", tempo))[int(src / tempo * SR):int((src / tempo + d) * SR)].copy(); n = int(fi * SR); m[:n] *= np.linspace(0, 1, n); n = int(fo * SR); m[-n:] *= np.linspace(1, 0, n); put(m, at, vol, mu)
def scratch(at): tt = np.arange(int(.26 * SR)) / SR; put(noise(.26, 500, 3800, .3) * (1 + np.sin(2 * np.pi * (40 - 90 * tt) * tt)), at)
def zagh(at, d=1.0, gg=.05): tt = np.arange(int(d * SR)) / SR; put((tone(980 + 120 * np.sin(2 * np.pi * 11 * tt), d, gg, a=.05) + tone(1960 + 240 * np.sin(2 * np.pi * 11 * tt), d, gg * .5, a=.05)) * (1 + .6 * np.sin(2 * np.pi * 11 * tt + 1)), at)   # Zaghrouta
def steam(d, g=.3, a=14): return noise(d, 2200, 10500, g, lambda u: np.minimum(1, u * a) * (1 - u) ** .8)
def sizzle(d, g=.05):
    n = int(d * SR); x = np.zeros(n, np.float32); k = rs.integers(0, n, int(d * 900)); x[k] = rs.normal(0, 1, len(k)); u = np.arange(n) / n; return (band(x, 1800, 9000) * g * 9 + band(rs.normal(0, 1, n).astype(np.float32), 3500, 9500) * g * .5) * np.minimum(1, np.minimum(u * 12, (1 - u) * 8))
def twang(f=92, d=1.1, g=.4):
    n = int(d * SR); tt = np.arange(n) / SR; ph = np.cumsum(f * (1 + .35 * np.exp(-tt * 9) + .05 * np.sin(2 * np.pi * 13 * tt) * np.exp(-tt * 3))) / SR; return ((2 * (ph % 1) - 1) * .6 + np.sin(2 * np.pi * ph * 2) * .5) * np.exp(-tt * 4.2) * g
def whistle(notes, at, dt=.30, gg=.10):
    for i, f in enumerate(notes):
        n = int(dt * 1.9 * SR); tt = np.arange(n) / SR; put(np.sin(2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 6 * tt))) / SR) * np.minimum(1, tt * 30) * np.exp(-tt * 3.2) * gg + noise(dt * 1.9, f * .9, f * 1.2, .02)[:n], at + i * dt)
def rotor(d, r0, r1, g=.3):
    n = int(d * SR); u = np.linspace(0, 1, n); ph = np.cumsum(r0 + (r1 - r0) * u) / SR; c = np.exp(-((ph % 1) * 5.5)) ; return band(rs.normal(0, 1, n).astype(np.float32), 60, 1500) * c * g * 1.6 + np.sin(2 * np.pi * 55 * np.arange(n) / SR) * c * g * .8
def flame(d, g=.25): return noise(d, 90, 900, g, lambda u: np.minimum(1, u * 9) * (1 - u) ** .5) * (1 + .4 * np.sin(np.arange(int(d * SR)) / SR * 70))
# A | Gestern … HEUTE
[put(tone(f, 1.5, .03, a=.2), .02) for f in (146.8, 220, 293.7)]; put(sfx("glitch-1"), g("a2") - .20, .35); scratch(g("a2") - .14); put(imp, g("a2") - .02, .9); put(W, g("a2") - .1, .7)
m0 = cp("a2", 1) - .03; put(noise(.42, 600, 6000, .16, lambda u: u ** 2), m0 - .40); put(imp, m0, 1.0); put(sfx("sparkle"), m0 + .1, .7); put(sfx("sparkle"), g("a2", "t1") + .1, .45); put(steam(.55, .26), g("a2", "t1") + .02); put(engine(.7, 80, 360, .13, 2), g("a2", "t1") - .05)
music(B0 - .02, m0, cp("a4", 0) - .16 - m0, 1.2, fo=.06)
for k in range(3): put(W, cp("a3", k) - .1, .45)
put(boing(330, .4, .16), cp("a3", 1) + .12)
for k in range(3): put(sfx("click"), cp("a4", k) - .10, 1.2); put(tek(.16), cp("a4", k) - .10); put(tone([392, 466, 523][k], .16, .07, kind="tri"), cp("a4", k) - .08)
put(W, cp("a4", 3) - .1, .6); zagh(cp("a4", 3) + .55, .8, .03); [put(tek(.13), g("a5") - .26 + q * .035) for q in range(6)]; put(sfx("click"), g("a5") - .03, 1.4); put(imp, g("a5") - .02, .8); put(tone(698, .35, .10, kind="sq"), g("a5") - .02); put(engine(1.0, 90, 250, .10, 2), cp("a5", 1) + .15)
oud = load(O / "assets/sfx/oud.mp3"); fa, fb = g("a6") - .12, g("a7") - .42; ob = oud[:int((fb - fa) * SR)].copy(); q_ = int(.2 * SR); ob[:q_] *= np.linspace(0, 1, q_); put(norm(ob, .065), fa, 1, mu); put(tone(110, fb - fa, .02, a=.2), fa); put(sfx("sparkle"), cp("a6", 1) + .2, .3)
rl = g("a7") - .52; put(sfx("click"), rl, 1.1); put(tone(880, .12, .10, kind="sq"), rl); scratch(fb - .06); put(sizzle(g("a9") - rl + .1, .05), rl); [put(doum(.35 + .06 * q), rl + .35 + q * .46) for q in range(int((g("a9") - rl) / .46))]
put(tone(np.linspace(300, 1400, int((g("a9") - g("a8", "t1")) * SR)), g("a9") - g("a8", "t1"), .08, kind="tri"), g("a8", "t1")); put(sizzle(1.6, .11), g("a9") - .05); put(imp, g("a9") - .02, .9); put(flame(1.3, .26), g("a9") - .02)
# B | Drop
dr, sp = X["drop"], X["splat"]; put(boing(200, .35, .2), dr - .32); put(steam(1.1, .42, 40), dr); put(imp, dr, 1.1); put(W, dr, 1.0); put(screech(.6, .16), dr + .05)
music(DROP_SRC + 32 * BEAT, dr, sp - dr, .92, fo=.015); put(engine(sp - dr, 190, 420, .06, 8), dr); put(flame(sp - dr, .05), dr)
for k in (1, 2): put(steam(.5, .30, 40), cp("b1", k) - .02); put(W, cp("b1", k) - .06, .6)
put(screech(1.0, .16, 1500), g("b2") - .1); [put(horn(.13, .2), cp("b3", k) + .28) for k in (1, 2)]; put(horn(.55, .24), cp("b3", 3) + .3); put(sfx("sparkle"), g("mah1") - .04, .4)
put(thud(1.3), sp); put(noise(.32, 150, 1800, .55, lambda u: (1 - u) ** 3), sp); put(boing(120, .4, .25), sp + .03); put(steam(1.35, .40, 40), sp + .10); put(screech(.55, .12, 900), sp + .30)
pl = g("mah2") - .78; put(noise(.62, 1200, 7000, .13, lambda u: np.sin(np.pi * u) * (1 + .8 * np.sin(u * 95))), pl); put(boing(420, .45, .20), pl + .52); put(pop, g("mah2") - .1, .8)
put(sfx("sparkle"), cp("b5", 1) + .15, .8); put(W, cp("b5", 1) - .1, .6); zagh(g("b6", "t1") - .1, .7, .035)
j, tw, sn, cr = X["jump"], X["twang"], X["snap"], X["crash"]; put(engine(cp("b7", 1) - g("b7") + .5, 90, 330, .10, 3), g("b7")); put(steam(.6, .34, 40), cp("b7", 1) - .1); m1 = cp("b7", 1) - .04; music(DROP_SRC + 64 * BEAT, m1, tw - m1, .95, fo=.012); put(imp, m1, .7); put(engine(tw - m1, 200, 480, .09), m1); put(W, j, .9); put(tone(np.linspace(500, 1100, int((tw - j) * SR)), tw - j, .05, kind="tri"), j)
scratch(tw); put(twang(92, 1.2, .5), tw); put(thud(.8), tw); [put(noise(.09, 700, 2600, .10, lambda u: np.sin(np.pi * u)), tw + .42 + q * .30) for q in range(3)]
put(tone(np.linspace(140, 330, int((sn - g("b9")) * SR)), sn - g("b9"), .10, kind="tri"), g("b9")); put(twang(140, .7, .42), sn); put(W, sn, 1.0); put(tone(np.linspace(1300, 260, int((cr - sn) * SR)), cr - sn, .12, kind="tri"), sn + .02)
put(thud(1.3), cr); put(imp, cr, 1.3); put(noise(.5, 200, 3000, .4, lambda u: (1 - u) ** 2.5), cr); put(steam(1.0, .22), cr + .12); [put(thud(.35), cr + .55 + q * .22) for q in range(2)]
# C | Kebab
put(sizzle(X["hole"] - cr - .3, .085), cr + .35); put(norm(oud[int(4 * SR):int(4 * SR) + int((g("mama1") - g("c1") - .2) * SR)].copy(), .05), g("c1") - .05, 1, mu); put(thud(.6), g("mama1") - .10); scratch(g("mama1") - .16)
ho = X["hole"]; put(W, ho, .7); put(tone(np.linspace(520, 130, int(.7 * SR)), .7, .11, kind="tri"), ho + .15); put(imp, g("mama3") - .04, 1.0); put(thud(1.0), g("mama3") - .04); put(tone(65, 1.6, .13, a=.2), g("mama3", "t1") - .1)
[put(tek(.10), g("mama3", "t1") + .10 + q * .22) for q in range(3)]; put(noise(1.7, 300, 1800, .045, lambda u: np.sin(np.pi * u)), cp("c3", 1)); put(sfx("sparkle"), cp("c3", 1) + .75, .35)
s0 = X["slip"]; put(tone(55, 2.6, .12, a=.4), g("c3", "t1") + .2); put(doum(1.0), g("c3", "t1") + .28); put(doum(1.0), g("c3", "t1") + .64); whistle((587, 622, 740, 622), s0 - .32, .27); put(tone(np.linspace(1800, 3600, int(.5 * SR)), .5, .07), s0 + .85); put(imp, s0 + .85, .9); put(sfx("sparkle"), s0 + .92, .7); [put(doum(.6 + q * .1), s0 + 1.15 + q * .3) for q in range(2)]
th, mi, wh = X["throw"], X["miss"], X["whack"]; put(W, th, 1.2); put(noise(.5, 300, 4000, .3, lambda u: np.sin(np.pi * u) ** 2), th); put(imp, th + .06, .7)
music(DROP_SRC + 72 * BEAT * 1.0, th + .06, g("c6", "t1") + .12 - th - .06, .95, tempo=1.09, fo=.02); put(engine(mi - th, 230, 470, .08, 5), th); [put(tone(1318, .055, .09, kind="sq"), th + .25 + q * (.20 - .012 * q)) for q in range(12)]; put(flame(mi - th, .10), th); [put(steam(.35, .24, 40), cp("c5", k)) for k in range(3)]
put(W, mi - .05, 1.3); put(noise(.6, 200, 5000, .4, lambda u: np.sin(np.pi * u) ** 3), mi - .15); put(tone(np.linspace(1500, 500, int(.6 * SR)), .6, .07, kind="tri"), mi)
uu = cp("c6", 2) + .1; put(tone(np.linspace(420, 1500, int((wh - uu) * SR)), wh - uu, .06, kind="tri"), uu); put(flame(wh - uu, .12), uu); [put(tone(1568, .05, .09, kind="sq"), wh - .62 + q * .085) for q in range(7)]; put(W, wh - .16, 1.2)
put(thud(1.5), wh); put(imp, wh, 1.3); put(noise(.28, 200, 5200, .8, lambda u: (1 - u) ** 4), wh); scratch(wh + .05)
ln = X["line"]; put(noise(END - ln - 3, 200, 900, .02, lambda u: .6 + .4 * np.sin(u * 30)), ln); [put(noise(.13, 1300, 3000, .06, lambda u: np.sin(np.pi * u)), ln + .15 + q * .62) for q in range(int((cp("c8", 1) - ln) / .62))]; [put(tone(f, .09, .05), ln + .25 + q * .11) for q, f in enumerate((2600, 3100, 2800))]; [put(tone(f, .09, .04), ln + 2.1 + q * .1) for q, f in enumerate((2900, 2500, 3200, 2700))]
# Finale: der „Helikopter“
he = X["heli"]; put(doum(.8), cp("c8", 0) - .02); put(noise(.6, 500, 6000, .16, lambda u: u ** 2), he - .6); put(imp, he, 1.1); put(sfx("sparkle"), he + .1, .7); music(56.831 + BEAT * 2 - (END - he), he, END - he, .85, fo=.12); put(rotor(END - he, 9, 17, .34), he); put(sfx("click"), he - .02, 1.0)
# ---------- Mischung ----------
n = int(END * SR); vo, fx, mu = vo[:n], fx[:n], mu[:n]
duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(3600) / 3600, "same"); duck = np.clip(duck * 2, 0, 1)
mix = vo * 1.05 + fx * .8 * (1 - .35 * duck) + mu * .8 * (1 - .55 * duck); mix = np.tanh(mix * 1.15); mix[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))
sf.write(H / "assets/mix-raw.wav", np.stack([mix, mix], 1), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(H / "assets/mix-raw.wav"), "-af", "loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", "48000", str(H / "assets/mix.wav")], check=True); (H / "assets/mix-raw.wav").unlink()
json.dump(dict(end=END, beat=BEAT, **{k: v if isinstance(v, list) else round(float(v), 3) for k, v in X.items()}, lines=rows), open(H / "src/timing.json", "w"), ensure_ascii=False)
print("Länge", END, {k: round(float(v), 2) for k, v in X.items()}, flush=True); print("  ".join(f"{r['id']} {r['t0']:.2f}-{r['t1']:.2f}" for r in rows))
