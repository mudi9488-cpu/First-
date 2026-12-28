#!/usr/bin/env python3
"""Tonspur + Timing für „Habibo – De Mercedes“ (gleiches Prinzip wie ../17-habibo-door/audio.py).
  python3 audio.py            (braucht: numpy, librosa, soundfile, ffmpeg)
Der Beat (assets/beat.mp3, 152 BPM) hat seinen Drop genau auf dem Ende von „YALLA YALLA!“, Tanzschnitte liegen auf dem Takt.
"""
import json, subprocess
from pathlib import Path
import numpy as np, librosa, soundfile as sf
H = Path(__file__).resolve().parent; O = H.parent / "16-habibo-turtle"; SR = 48000; TEMPO = 1.06
def load(p, tempo=1.0):
    af = ["-af", f"rubberband=tempo={tempo}"] if tempo != 1 else []
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), *af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
V = {k: load(H / f"assets/voice/{k}.mp3", TEMPO) for k in ["habibo-1", "habibo-2", "habibo-3"]}
V |= {k: load(H / f"assets/voice/{k}.mp3") for k in ["robo", "mama", "mahmoud-dust"]}; V["mahmoud"] = load(O / "assets/voice/mahmoud.mp3")
BEAT, B0, DROPN = 0.39433, 0.836, None      # Taktraster im Musikstück
beat = load(H / "assets/beat.mp3")
lo = librosa.feature.melspectrogram(y=beat[int(11 * SR):int(14.5 * SR)], sr=SR, n_mels=24, fmax=160, hop_length=256).sum(0); DROP_SRC = 11 + int(np.argmax(lo > lo.max() * .25)) * 256 / SR
DROP_SRC = B0 + round((DROP_SRC - B0) / BEAT) * BEAT
# id, Datei, von, bis (Sekunden im Original), Pause davor, Lautstärke, [Untertitel, Startzeit im Original]
L = [
 ("a1", "habibo-1", 0.06, 2.04, 0.04, 1.1, [("YA SHABAB!", .1), ("STOB\nEVERYTHING!", .96)]),
 ("a2", "habibo-1", 2.60, 4.78, 0.30, 1.05, [("Mama buy me…", 2.64), ("a MERRRCEDES!", 3.60)]),
 ("a3", "habibo-1", 5.80, 8.84, 0.55, 1.0, [("Shoof! Shoof!", 5.84), ("So shiny!", 6.80), ("Ya salaam!", 7.68)]),
 ("a4", "habibo-1", 9.80, 13.15, 0.32, 1.0, [("Where is de key?", 9.84), ("No key!", 11.40), ("BERRRFECT!", 12.24)]),
 ("a5", "habibo-1", 13.80, 15.02, 0.45, 1.0, [("Bismillah!", 13.84)]),
 ("r1", "robo", 0.20, 2.36, 0.62, .8, [("Starting.", .24), ("Cleaning.", 1.36)]),
 ("a6", "habibo-1", 15.78, 20.22, 0.30, 1.08, [("Cleaning…?", 15.82), ("YES!", 17.20), ("We clean\nde STREETS!", 17.76), ("YALLA YALLA!", 19.28)]),
 # --- Drop
 ("b1", "habibo-2", 0.12, 2.90, 1.15, 1.08, [("WAAAH!", .16), ("Wallah, she is\nFLYING!", 1.04)]),
 ("b2", "habibo-2", 3.97, 6.26, 0.30, 1.1, [("DRIFT!", 4.0), ("DRIFT!", 4.747), ("DRRRIFT!", 5.28)]),
 ("b3", "habibo-2", 7.08, 9.06, 0.75, 1.05, [("Mahmoud!", 7.11), ("Get in, ya habibi!", 7.92)]),
 ("mah1", "mahmoud", 0.12, 1.06, 0.72, 1.1, [("Salam.", .15)]),
 ("b4", "habibo-2", 10.04, 12.32, 0.18, 1.08, [("Yalla, ya shabab!", 10.08), ("DANCE! DANCE!", 11.04)]),
 ("b5", "habibo-2", 13.00, 15.17, "tanz", 1.1, [("Hey! YA HMAR!", 13.04), ("Move de camel!", 14.32)]),
 ("r2", "robo", 3.80, 5.12, 0.28, .85, [("Obstacle detected.", 3.84)]),
 ("b6", "habibo-2", 16.07, 17.88, 0.22, 1.08, [("YES!", 16.1), ("HE is de\nobstacle!", 16.64)]),
 # --- Aufprall, Musik weg
 ("b7", "habibo-2", 18.76, 20.52, 2.05, 1.05, [("Who BARK\nde sofa here?!", 18.8)]),
 ("r3", "robo", 6.04, 8.76, 0.75, .85, [("Battery low.", 6.08), ("Returning home.", 7.52)]),
 ("c1", "habibo-3", 0.05, 2.60, 0.22, 1.08, [("Home?!", .084), ("La la la la!", .724), ("We go to DUBAI!", 1.604)]),
 ("c2", "habibo-3", 4.12, 5.72, 0.40, 1.08, [("Turn around,\nya MAJNOON!", 4.15)]),
 ("r4", "robo", 9.40, 10.18, 1.30, .8, [("Charging.", 9.44)]),
 ("c3", "habibo-3", 7.10, 10.54, 0.40, 1.0, [("Ahhh…", 7.124), ("betrol station.", 7.924), ("Full tank, ya basha.", 9.284)]),
 ("mama1", "mama", 0.13, 1.08, 0.75, .9, [("Habibo…?", .16)]),
 ("mama2", "mama", 2.77, 4.68, 0.50, 1.05, [("Why you sit\non my VACUUM?", 2.8)]),
 ("c4", "habibo-3", 11.56, 12.34, 0.75, 1.0, [("…Vacuum?", 11.6)]),
 ("r5", "robo", 10.84, 12.24, 0.70, .85, [("Dust bin full.", 10.88)]),
 ("c5", "habibo-3", 13.48, 15.15, 0.45, 1.0, [("Wait…", 13.52), ("wain Mahmoud?", 14.40)]),
 ("kh", "mahmoud-dust", 0.02, 0.92, 0.95, .8, [("*cough*", .05)]),
 ("mah2", "mahmoud-dust", 2.85, 3.84, 0.30, 1.05, [("Salam.", 2.88)]),
 ("c6", "habibo-3", 16.20, 18.60, 0.45, 1.05, [("Ya Allah…", 16.244), ("my cousin\nis DUST.", 17.444)]),
 ("c7", "habibo-3", 19.55, 23.36, 0.55, 1.08, [("Khalas.", 19.604), ("Tomorrow…", 20.788), ("I take de\nLAMBORGHINI!", 22.084)]),
]
def fade(x, a=.006, b=.03):
    n, m = int(a * SR), int(b * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 6) * 1 / (1 + (f / hi) ** 6); return np.fft.irfft(X, len(x)).astype(np.float32)
def norm(x, target):
    r = np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) if np.any(np.abs(x) > .02) else 1; return x * target / r
t, rows = 0.0, []; vo = np.zeros(SR * 100, np.float32); X = {}
for (i, f, a, b, gap, vol, caps) in L:
    hab = f.startswith("habibo"); k = TEMPO if hab else 1.0
    x = norm(fade(V[f][int(a / k * SR):int(b / k * SR)]), .17) * vol
    if f == "robo": x = np.tanh(band(x, 260, 5200) * 2.0) * .6; y = np.zeros(len(x) + 900, np.float32); y[:len(x)] += x * .75; y[620:620 + len(x)] += x * .35; x = y
    if f.startswith("mahmoud"): x = librosa.effects.pitch_shift(x, sr=SR, n_steps=-2.5).astype(np.float32)
    x = np.tanh(x * 1.5) / 1.25
    if gap == "tanz":                       # 8 Schläge Tanz auf dem Raster, dann weiter
        n = np.ceil((t + .06 - X["drop"]) / BEAT); X["dance"] = [round(X["drop"] + (n + 2 * q) * BEAT, 3) for q in range(5)]; gap = X["dance"][-1] + .10 - t
    t += gap; s = int(t * SR); vo[s:s + len(x)] += x; d = len(x) / SR
    env = librosa.feature.rms(y=np.pad(x, (0, 1600)), frame_length=2048, hop_length=SR // 60, center=True)[0]; env = np.clip((env / (np.percentile(env, 92) + 1e-6)) ** .8, 0, 1.1)
    rows.append(dict(id=i, who=f.split("-")[0], t0=round(t, 3), t1=round(t + d, 3), env=[round(float(v), 2) for v in env[:int(d * 60) + 1]], caps=[[c, round(t + max(0, (ct - a)) / k, 3)] for c, ct in caps])); t += d
    if i == "a6": X["drop"] = t + .04
    if i == "b6": X["crash"] = t + .78
T = {r["id"]: r for r in rows}; g = lambda k, e="t0": T[k][e]; cp = lambda k, i: T[k]["caps"][i][1]
X["iron"] = cp("c7", 2) + .36; END = round(g("c7", "t1") + 2.75, 2)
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
    m = (beat if tempo == 1 else load(H / "assets/beat.mp3", tempo))[int(src / tempo * SR):int((src / tempo + d) * SR)].copy(); n = int(fi * SR); m[:n] *= np.linspace(0, 1, n); n = int(fo * SR); m[-n:] *= np.linspace(1, 0, n); put(m, at, vol, mu)
def scratch(at): tt = np.arange(int(.26 * SR)) / SR; put(noise(.26, 500, 3800, .3) * (1 + np.sin(2 * np.pi * (40 - 90 * tt) * tt)), at)
# Auftakt
put(imp, .02, .55); put(W, .0, .7); put(W, cp("a1", 1) - .16, .6); put(thud(1.0), cp("a1", 1) - .02); put(imp, cp("a1", 1) - .02, .5); scratch(cp("a1", 1) + .05)
put(tone(np.linspace(180, 520, int(.75 * SR)), .75, .10, kind="tri"), cp("a2", 0) + .05); put(noise(.8, 600, 6000, .14, lambda u: u ** 2), cp("a2", 1) - .82)
m0 = cp("a2", 1) - .02; put(imp, m0, .8); put(sfx("sparkle"), m0 + .1, .7); put(sfx("sparkle"), m0 + .75, .45)
music(B0 - .02, m0, g("a5") - .28 - m0, 1.25, fo=.05)                                                   # Intro des Beats unter der Bewunderung
for k in (0, 1, 2): put(W, cp("a3", k) - .1, .45)
put(tone(np.linspace(700, 1500, int(.35 * SR)), .35, .10, kind="tri"), cp("a3", 1) + .1)                                 # Quietschen auf Lack
put(boing(260, .35, .2), cp("a4", 1) - .1); put(W, cp("a4", 2) - .1, .6); put(thud(.9), cp("a4", 2) + .32); scratch(g("a5") - .36)
[put(tone(f, 1.7, .03, a=.3), g("a5") - .1) for f in (146.8, 220, 293.7)]
put(sfx("click"), g("a5", "t1") + .12, 1.2); chime(g("a5", "t1") + .24, (523, 659, 784, 1046), .085)
put(engine(g("a6", "t1") - g("r1"), 60, 95, .05), g("r1")); put(thud(.8), cp("a6", 1) - .03); put(imp, cp("a6", 1) - .03, .5)
put(engine(cp("a6", 3) - cp("a6", 1), 90, 330, .10, 3), cp("a6", 1) + .1); put(engine(.42, 160, 420, .16), cp("a6", 3)); put(engine(.42, 170, 460, .18), cp("a6", 3) + .40)
# Drop + Fahrt
dr, cr = X["drop"], X["crash"]; music(DROP_SRC, dr, cr - dr, .92, fo=.02); put(imp, dr, 1.0); put(W, dr, 1.0); put(screech(.75, .20), dr)
put(engine(cr - dr, 170, 330, .055, 9), dr)
put(W, g("b1") - .25, .8); put(boing(150, .5, .16), cp("b1", 1) + .25); put(noise(g("b1", "t1") - g("b1"), 300, 1700, .06), g("b1")); put(thud(.9), g("b1", "t1") + .1)
for k in range(3): put(screech([.62, .48, 1.05][k], .17, [1300, 1500, 1150][k]), cp("b2", k)); put(W, cp("b2", k) - .08, .55)
put(horn(.12), g("b3") - .42); put(horn(.2), g("b3") - .24); put(screech(.5, .15), g("b3", "t1") - .15); put(boing(180, .4, .22), g("mah1") - .55); put(thud(.7), g("mah1") - .16); put(sfx("sparkle"), g("mah1") - .05, .35)
def zagh(at, d=1.0, gg=.05): tt = np.arange(int(d * SR)) / SR; put((tone(980 + 120 * np.sin(2 * np.pi * 11 * tt), d, gg, a=.05) + tone(1960 + 240 * np.sin(2 * np.pi * 11 * tt), d, gg * .5, a=.05)) * (1 + .6 * np.sin(2 * np.pi * 11 * tt + 1)), at)   # Zaghrouta
zagh(X["dance"][0], 1.5); zagh(X["dance"][2], 1.4, .04)
for q in range(8): put(noise(.07, 900, 5000, .26, lambda u: (1 - u) ** 3), X["dance"][0] + (q + .5) * BEAT)              # Klatschen auf der Zwei
for q in X["dance"]: put(W, q - .06, .4)
put(screech(.55, .20), g("b5") - .28); put(horn(.16, .26), g("b5", "t1") + .02); put(horn(.16, .24), g("r2", "t1") - .05); put(load(O / "assets/sfx/camel.mp3"), g("r2") - .1, .5)
put(tone(880, .1, .12, kind="sq"), g("r2") - .14); put(engine(.75, 180, 480, .14), g("b6", "t1") - .02); put(screech(.62, .2, 1500), g("b6", "t1") + .12)
put(thud(1.3), cr); put(imp, cr, 1.3); put(noise(.5, 200, 3000, .4, lambda u: (1 - u) ** 2.5), cr); scratch(cr + .05); put(boing(300, .5, .22), cr + .14); [put(thud(.45), cr + .62 + q * .26) for q in range(3)]
put(tone(np.linspace(1500, 420, int(.95 * SR)), .95, .07, kind="tri"), cr + .25)                                          # Mahmoud fliegt davon …
sl = g("b7", "t1") + .16; put(tone(np.linspace(260, 1500, int(.34 * SR)) * (1 + .1 * np.sin(np.arange(int(.34 * SR)) / SR * 190)), .34, .20, kind="tri"), sl); put(noise(.34, 500, 5000, .2, lambda u: u ** 1.5), sl); put(pop, sl + .33, 1.0)   # … und wird eingesaugt
chime(g("r3") - .3, (784, 622, 466), .1)
# Heimfahrt in Panik
p0, p1 = g("c1") - .05, g("r4") - .62; music(B0 + 112 * BEAT, p0, p1 - p0, .85, tempo=1.1); put(engine(p1 - p0, 120, 190, .06), p0); put(W, cp("c1", 2) - .1, .6); put(screech(1.25, .10, 900), g("c2") + .1)
put(tone(np.linspace(400, 60, int(.5 * SR)), .5, .16, kind="tri"), p1 - .08); put(thud(.9), p1 + .05); put(sfx("click"), p1 + .12, .9); chime(p1 + .22, (659, 988), .13)
oud = load(O / "assets/sfx/oud.mp3"); fa, fb = g("c3") - .1, g("mama1") - .25; ob = oud[:int((fb - fa) * SR)].copy(); n = int(.25 * SR); ob[:n] *= np.linspace(0, 1, n); put(norm(ob, .06), fa, 1, mu); put(tone(118, fb - fa, .02, a=.2), fa)
scratch(fb - .06); put(thud(1.0), g("mama1") - .34); put(thud(.9), g("mama1") - .10); put(tone(70, 1.4, .12, a=.3), g("mama1", "t1")); put(W, g("mama2") - .3, .6)
put(tone(1046, .1, .1, kind="sq"), g("r5") - .22); put(tone(1046, .1, .1, kind="sq"), g("r5") - .08); [put(tek(.10), g("c4", "t1") + .12 + q * .2) for q in range(3)]
put(W, cp("c5", 1) - .05, .3); put(sfx("click"), g("kh") - .5, 1.0); put(tone(np.linspace(300, 760, int(.4 * SR)), .4, .08, kind="tri"), g("kh") - .46); put(noise(1.2, 300, 3500, .16, lambda u: np.minimum(1, u * 20) * (1 - u) ** 2), g("kh") - .12); put(pop, g("kh") - .1, .8)
put(thud(.8), g("c6") - .05)
# Finale: der „Lamborghini“
put(doum(.8), g("c7") - .02); ir = X["iron"]; put(noise(.75, 500, 6000, .16, lambda u: u ** 2), ir - .75); put(imp, ir, 1.1); put(sfx("sparkle"), ir + .1, .7)
music(56.831 + BEAT * 2 - (END - ir), ir, END - ir, .9, fo=.12); put(engine(1.0, 90, 420, .14, 2), ir + .25)
for q, (a_, d_) in enumerate([(1.05, .22), (1.4, .75)]): put(noise(d_, 2200, 10000, .34, lambda u: np.minimum(1, u * 14) * (1 - u) ** .8), ir + a_)   # Dampf
# ---------- Mischung ----------
n = int(END * SR); vo, fx, mu = vo[:n], fx[:n], mu[:n]
duck = np.convolve((np.abs(vo) > .02).astype(np.float32), np.ones(3600) / 3600, "same"); duck = np.clip(duck * 2, 0, 1)
mix = vo * 1.05 + fx * .8 * (1 - .35 * duck) + mu * .8 * (1 - .55 * duck); mix = np.tanh(mix * 1.15); mix[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))
sf.write(H / "assets/mix-raw.wav", np.stack([mix, mix], 1), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(H / "assets/mix-raw.wav"), "-af", "loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", "48000", str(H / "assets/mix.wav")], check=True); (H / "assets/mix-raw.wav").unlink()
json.dump(dict(end=END, beat=BEAT, **{k: v if isinstance(v, list) else round(float(v), 3) for k, v in X.items()}, lines=rows), open(H / "src/timing.json", "w"), ensure_ascii=False)
print("Länge", END, "Drop-Quelle", round(DROP_SRC, 3), X, flush=True); print("  ".join(f"{r['id']} {r['t0']:.2f}-{r['t1']:.2f}" for r in rows))
