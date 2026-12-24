#!/usr/bin/env python3
"""Schnittplan -> Zeitachse + fertige Tonmischung.   schnitt.py <projektordner>
Liest schnitt.json + voice.json, schreibt assets/timeline.js, assets/mix.wav, untertitel.srt.
schnitt.json: order [[zeile, pause_davor, db?]], tail, who {präfix:figur}, fx {zeile/präfix:"telefon"}, keys [Schlüsselwörter],
 sfx [[datei, anker, versatz, db, (max_dauer)]], music [{file, from, to, db, offset, duck}], cap {max, gross}
Anker: "n01" Start, "n01>" Ende, "n01.Wort" Wortstart, "n01#3" Start des 4. Worts, Zahl = Sekunden.
Takt: music-Einträge mit "bpm" landen als TL.beat in timeline.js (Bild kann mitwippen). "weiter": true spielt die vorige Musik nahtlos weiter (anderer Pegel).
 "marken": {"drop": ["n09>", 0.5]} legt eigene Anker fest (at("drop") im Bild), "ende": 60 in music: diese Stelle der Datei liegt genau auf "auf" (sonst "to") (Aufbau trifft den Drop).
 Zweite Tonfassung ohne neuen Schnitt: schnitt.py <projekt> lied_=eigen_ mix_eigen.wav
 Anker "~n01" rundet auf den nächsten Schlag des laufenden Takts, damit Geräusche auf dem Beat sitzen."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
SR = 44100; P = Path(sys.argv[1]); C = json.load(open(P / "schnitt.json")); VO = json.load(open(P / "voice.json"))
norm = lambda s: re.sub(r"[^a-zäöüß0-9]", "", s.lower())
def load(f, af=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), *(["-af", af] if af else []), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()
def pick(d, k):
    return d.get(k, d.get(re.sub(r"\d.*", "", k)))
FX = {"telefon": "highpass=f=380,lowpass=f=3300,acompressor=threshold=-22dB:ratio=5:makeup=2,acrusher=level_in=1:level_out=1:bits=11:mode=log:aa=1"}
db = lambda x: 10 ** (x / 20)
V, t = {}, 0.0
for it in C["order"]:
    k, gap, g = it[0], it[1], (it[2] if len(it) > 2 else 0)
    x = load(P / "voice" / f"{k}.mp3", FX.get(pick(C.get("fx", {}), k)))
    b = int(.03 * SR); r = np.sqrt([(x[i:i + b] ** 2).mean() for i in range(0, max(len(x) - b, 1), b)]); a = r[r > r.max() * .2]
    x *= min(db(-19 + g) / (np.sqrt((a ** 2).mean()) + 1e-9), db(16)); x = np.tanh(x * 1.15) / 1.15
    t += gap; n = int(len(x) / SR * 30) + 2; e = np.array([np.sqrt((x[int(i * SR / 30):int((i + 1.4) * SR / 30)] ** 2).mean() + 1e-12) if i * SR / 30 < len(x) else 0 for i in range(n)])
    e = np.clip((e / (np.percentile(e, 95) + 1e-9) - .12) * 1.15, 0, 1)
    V[k] = dict(s=round(t, 3), e=round(t + len(x) / SR, 3), who=pick(C["who"], k), w=VO[k]["words"], env=[round(float(q), 2) for q in e]); V[k]["_x"] = x; t += len(x) / SR
dur = round(t + C["tail"], 2)
MK = {}; TAUSCH = sys.argv[2].split("=") if len(sys.argv) > 2 else None; AUS = sys.argv[3] if TAUSCH else "mix.wav"
def at(a):
    if isinstance(a, (int, float)): return a
    if a in MK: return MK[a]
    if a.startswith("~"): return schlag(at(a[1:]))
    if "#" in a: k, _, i = a.partition("#"); return V[k]["s"] + V[k]["w"][int(i)][1]
    if a.endswith(">"): return V[a[:-1]]["e"]
    k, _, w = a.partition(".")
    return V[k]["s"] + (next(q[1] for q in V[k]["w"] if w.lower() in q[0].lower()) if w else 0)
for k, (a, d) in C.get("marken", {}).items(): MK[k] = round(at(a) + d, 3)
beat = [[round(at(m["from"]), 3), round(min(at(m["to"]) if "to" in m else dur, dur), 3), m["bpm"]] for m in C.get("music", []) if "bpm" in m]
for i, m in enumerate(C.get("music", [])):
    if TAUSCH: m["file"] = m["file"].replace(*TAUSCH)
    if "ende" in m: m["offset"] = m["ende"] - (at(m.get("auf", m.get("to"))) - at(m["from"]))
    if m.get("weiter"): v = C["music"][i - 1]; m["offset"] = v.get("offset", 0) + at(m["from"]) - at(v["from"])
b2 = []
for b, m in zip(beat, [m for m in C.get("music", []) if "bpm" in m]):
    if m.get("weiter"): b2[-1][1] = b[1]
    else: b2.append(b)
beat = b2
def schlag(t):
    for a, b, bpm in beat:
        if a - .01 <= t < b: p = 60 / bpm; return round(a + np.ceil((t - a) / p - .02) * p, 3)
    return t
N = int(dur * SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N)
def put(buf, x, t0):
    i = int(t0 * SR); 
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N - i)]; buf[i:i + len(x)] += x
for v in V.values(): put(voice, v["_x"], v["s"])
for s in C.get("sfx", []):
    x = load(P / "assets/ton" / f"{s[0]}.mp3")
    on = np.flatnonzero(np.abs(x) > np.abs(x).max() * .12); x = x[max(0, on[0] - 200):]
    if len(s) > 4: x = x[:int(s[4] * SR)]
    f = min(len(x), int(.05 * SR)); x[-f:] *= np.linspace(1, 0, f); put(fx, x / np.abs(x).max() * db(s[3]), (schlag(at(s[1][1:]) + s[2]) if str(s[1]).startswith("~") else at(s[1]) + s[2]))
def glatt(x, sek):   # gleitender Mittelwert über Summenfeld (schnell)
    k = int(sek * SR); c = np.cumsum(np.concatenate([np.zeros(k // 2 + 1), x, np.zeros(k - k // 2)])); return (c[k:k + len(x)] - c[:len(x)]) / k
talk = glatt((glatt(np.abs(voice), .12) > .012).astype(float), .3)
for m in C.get("music", []):
    a, b = at(m["from"]), min(at(m["to"]) if "to" in m else dur, dur); x = load(P / "assets/ton" / m["file"], m.get("af"))[int(m.get("offset", 0) * SR):]
    n = int((b - a) * SR); x = np.tile(x, n // len(x) + 1)[:n]; x *= db(m["db"]) / (np.sqrt((x ** 2).mean()) + 1e-9)
    f = min(int(m.get("fade", .08) * SR), n // 2); x[:200] *= np.linspace(0, 1, 200); x[-f:] *= np.linspace(1, 0, f); i = int(a * SR); x = x[:N - i]
    mus[i:i + len(x)] += x * (1 - (1 - db(-m.get("duck", 7))) * talk[i:i + len(x)])
(P / "assets").mkdir(exist_ok=True); raw = (voice + fx + mus).astype(np.float32)
flt = "acompressor=threshold=-14dB:ratio=2.2:attack=8:release=120,"
j = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", flt + "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], input=raw.tobytes(), capture_output=True).stderr.decode()
q = json.loads(j[j.rindex("{"):j.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", flt + f"volume={-14 - float(q['input_i']):.2f}dB,alimiter=limit=0.82:level=0:attack=3:release=60", "-ar", "48000", "-ac", "2", str(P / "assets" / AUS)], input=raw.tobytes(), check=True)
if TAUSCH: sys.exit(f"{AUS} geschrieben, vor Pegel {q['input_i']} LUFS")
# Untertitel: 2-4 Wörter, Umbruch an Satzzeichen, Pausen und Zeilenlänge
keys = {norm(k) for k in C.get("keys", [])}; mx = C.get("cap", {}).get("max", 17); cap = []; srt = []
for k, v in V.items():
    if k in C.get("stumm", []): continue
    g = []
    for i, (w, a, b) in enumerate(v["w"]):
        g.append((w, a, b)); nxt = v["w"][i + 1] if i + 1 < len(v["w"]) else None
        if nxt is None or re.search(r"[.!?:,]$", w) or len(" ".join(q[0] for q in g)) + 1 + len(nxt[0]) > mx or len(g) >= 4:
            cap.append(dict(s=round(v["s"] + g[0][1] - .03, 3), e=0, who=v["who"], w=[[q[0], int(norm(q[0]) in keys or (q[0].isupper() and len(norm(q[0])) > 2 and not C.get("cap", {}).get("gross")))] for q in g], _e=v["s"] + g[-1][2])); g = []
for i, c in enumerate(cap):
    n = cap[i + 1]["s"] if i + 1 < len(cap) else dur; c["e"] = round(min(max(c.pop("_e") + .28, c["s"] + .5), n), 3)
    c["s"] = max(c["s"], 0)
    f = lambda x: "%02d:%02d:%02d,%03d" % (x // 3600, x // 60 % 60, x % 60, round(x % 1 * 1000) % 1000)
    srt.append(f"{i + 1}\n{f(c['s'])} --> {f(c['e'])}\n{' '.join(w[0] for w in c['w'])}\n")
(P / "untertitel.srt").write_text("\n".join(srt))
for v in V.values(): v.pop("_x")
(P / "assets/timeline.js").write_text("window.TL=" + json.dumps(dict(dur=dur, v=V, cap=cap, **({"beat": beat} if beat else {}), **({"m": MK} if MK else {})), ensure_ascii=False) + ";")
h = P / "index.html"
if h.exists(): h.write_text(re.sub(r'data-duration="[\d.]+"', f'data-duration="{dur}"', h.read_text()))
print(f"Dauer {dur}s | vor Pegel {q['input_i']} LUFS"); print("  ".join(f"{k}@{v['s']:.1f}-{v['e']:.1f}" for k, v in V.items()))
