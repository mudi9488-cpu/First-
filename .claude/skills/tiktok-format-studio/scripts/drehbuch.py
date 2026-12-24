#!/usr/bin/env python3
"""Drehbuch mit echten Timecodes: drehbuch.py <projekt>
Liest shots.json ([[anker, versatz, "Bild + Aktion", "Text im Bild"], ...]), schnitt.json und assets/timeline.js
und schreibt drehbuch.md. Sprechtext und Geräusche werden je Einstellung automatisch zugeordnet."""
import json, math, re, sys
from pathlib import Path
P = Path(sys.argv[1]); C = json.load(open(P / "schnitt.json")); D = json.load(open(P / "shots.json"))
TL = json.loads(re.match(r"window\.TL=(.*?);?\s*$", (P / "assets/timeline.js").read_text(), re.S).group(1)); V = TL["v"]
def at(r):
    if not isinstance(r, str): return r
    if r in TL.get("m", {}): return TL["m"][r]
    if r.startswith("~"): return at(r[1:])
    if "#" in r: k, _, i = r.partition("#"); return V[k]["s"] + V[k]["w"][int(i)][1]
    if r.endswith(">"): return V[r[:-1]]["e"]
    k, _, w = r.partition("."); v = V[k]
    return v["s"] + (next(x[1] for x in v["w"] if w.lower() in x[0].lower()) if w else 0)
def schlag(t):
    b = next((b for b in TL.get("beat", []) if b[0] - .01 <= t < b[1]), None)
    if not b: return t
    p = 60 / b[2]; return b[0] + math.ceil((t - b[0]) / p - .02) * p
S = sorted([(max(0, at(a) + o), b, t) for a, o, b, t in D["shots"]], key=lambda x: x[0]); names = D.get("namen", {})
f = lambda t: f"{int(t//60)}:{t%60:05.2f}"
words = [(v["s"] + w[1], names.get(v["who"], v["who"]), w[0]) for v in V.values() for w in v["w"]]; words.sort()
sfx = sorted((schlag(at(x[1]) + x[2]) if str(x[1]).startswith("~") else at(x[1]) + x[2], x[0]) for x in C["sfx"]); mus = [(at(m["from"]), at(m["to"]) if m.get("to") is not None else TL["dur"]) for m in C["music"]]
out = [f"# {D['titel']}\n", D.get("kopf", ""), "\nJede Zeile ist eine Einstellung; der nächste Startzeitpunkt ist der Schnittpunkt.\n", "| # | Start–Schnitt | Bild und Aktion | Sprechtext | Text im Bild | Ton |", "|---|---|---|---|---|---|"]
for i, (t, b, txt) in enumerate(S):
    e = S[i + 1][0] if i + 1 < len(S) else TL["dur"]; say, last = [], None
    for w, who, x in words:
        if t - .06 <= w < e - .06: say.append((f"**{who}:** " if who != last else "") + x); last = who
    ton = [n.replace("_a", "").replace("_b", "") for q, n in sfx if max(0, t - .3) <= max(q, 0) < e - .3] ; m = any(a < e - .2 and z > t + .2 for a, z in mus)
    out.append(f"| {i+1} | {f(t)}–{f(e)} | {b} | {' '.join(say) or '–'} | {txt or 'Untertitel' if say else txt or '–'} | {'Musik' if m else 'keine Musik'}{'; ' + ', '.join(ton) if ton else ''} |")
(P / "drehbuch.md").write_text("\n".join(out) + "\n" + (D.get("fuss", "") + "\n" if D.get("fuss") else "")); print(len(S), "Einstellungen,", f(TL["dur"]))
