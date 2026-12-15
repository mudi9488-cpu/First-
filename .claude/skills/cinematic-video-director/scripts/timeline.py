#!/usr/bin/env python3
"""PHASE 11a – Timeline: Shot-Längen aus den echten Sprachdauern, Wort-Timings, Ereignisse.

Eingabe:  <prod>/screenplay/plan.json, <prod>/audio/voice/lines.json (+ <shot>_<k>.wav)
Ausgabe:  <prod>/edit/timeline.json  und  <prod>/edit/words.json (Cache, Whisper)

Regeln (presets/editing.json, aus der Referenzmessung):
- Sprache läuft fast lückenlos über Schnitte (Referenz: Pausen-Median 0,0 s) -> lead/gap/trail klein
- Shot-Länge = lead + Σ Zeilen + Lücken + trail, mindestens min_dur; Schnitte auf Frame-Raster
- 'silence_after' fügt bewusst Stille ein (Referenz: Stille vor der Pointe)
- Wort-Timings: Whisper (word_timestamps) je Zeile; Skript-Schreibweise bleibt maßgeblich
  -> zugleich Verständlichkeits-QA (WER je Zeile, besonders der verzerrten Masken-Stimmen)
Usage: python3 timeline.py <prod_dir> [--no-whisper]
"""
import argparse
import json
import re
import sys
from pathlib import Path

import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_json, save_json  # noqa: E402

SKILL = Path(__file__).resolve().parents[1]
ED = json.loads((SKILL / "presets/editing.json").read_text())


def norm_words(s):
    return [w for w in re.sub(r"[^\wäöüÄÖÜß\- ]", " ", s.lower()).split() if w and w != "-"]


NUM_STEM = re.compile(r"(null|eins?|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|zwanzig|ßig|hundert|tausend|komma)")


def _num_equal(r, h):
    """Whisper schreibt Zahlen als Ziffern ('12', '1400'), das Skript als Wort ('zwölf', 'vierzehnhundert')."""
    return h.replace(",", "").replace(".", "").isdigit() and bool(NUM_STEM.search(r))


def wer(ref, hyp):
    r, h = norm_words(ref), norm_words(hyp)
    d = [[0] * (len(h) + 1) for _ in range(len(r) + 1)]
    for i in range(len(r) + 1):
        d[i][0] = i
    for j in range(len(h) + 1):
        d[0][j] = j
    for i in range(1, len(r) + 1):
        for j in range(1, len(h) + 1):
            sub = 0 if (r[i - 1] == h[j - 1] or _num_equal(r[i - 1], h[j - 1])) else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + sub)
    return d[-1][-1] / max(1, len(r))


def speech_span(wav):
    import numpy as np
    x, sr = sf.read(wav, dtype="float32", always_2d=True)
    x = x.mean(1)
    hop = int(sr * 0.01)
    e = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    thr = max(e) * 0.06
    idx = np.where(e > thr)[0]
    if not len(idx):
        return 0.0, len(x) / sr
    return idx[0] * 0.01, (idx[-1] + 1) * 0.01


def proportional(tokens, t0, t1):
    w = [max(1, len(re.sub(r"\W", "", t))) + 1.5 for t in tokens]
    tot = sum(w)
    out, t = [], t0
    for tok, ww in zip(tokens, w):
        d = (t1 - t0) * ww / tot
        out.append([tok, round(t, 3), round(t + d, 3)])
        t += d
    return out


def word_timings(lines, voice_dir, cache_path, use_whisper=True):
    cache = load_json(cache_path) if Path(cache_path).exists() else {}
    model = None
    for key, ln in lines.items():
        if key.startswith("_"):
            continue
        if key in cache and cache[key].get("hash") == ln["hash"] and \
                (not use_whisper or (cache[key].get("method", "").startswith("whisper")
                                     and cache[key].get("model") == ED.get("whisper_model", "small"))):
            if cache[key].get("heard") is not None:  # WER mit aktueller Normalisierung neu rechnen (kein neuer Whisper-Lauf)
                cache[key]["wer"] = round(wer(ln["text"], cache[key]["heard"]), 3)
            continue  # proportionale Einträge werden bei Whisper-Lauf nachgeprüft
        wav = Path(voice_dir) / f"{key}.wav"
        tokens = ln["text"].split()
        a, b = speech_span(wav)
        entry = {"hash": ln["hash"], "method": "proportional", "wer": None, "heard": None}
        words = proportional(tokens, a, b)
        if use_whisper:
            if model is None:
                import whisper
                model = whisper.load_model(ED.get("whisper_model", "small"))
            # deterministisch (temperature 0, Beam 5): kurze Clips schwanken sonst von Lauf zu Lauf
            r = model.transcribe(str(wav), language="de", word_timestamps=True, fp16=False, temperature=0.0,
                                 beam_size=5, initial_prompt=None, condition_on_previous_text=False)
            entry["model"] = ED.get("whisper_model", "small")
            hw = [w for s in r["segments"] for w in s.get("words", [])]
            entry["heard"] = r["text"].strip()
            entry["wer"] = round(wer(ln["text"], r["text"]), 3)
            if len(hw) == len(tokens):
                words = [[tok, round(w["start"], 3), round(w["end"], 3)] for tok, w in zip(tokens, hw)]
                entry["method"] = "whisper"
            elif hw:
                words = proportional(tokens, hw[0]["start"], hw[-1]["end"])
                entry["method"] = "whisper_span"
        entry["words"] = words
        cache[key] = entry
        save_json(cache, cache_path)
    return cache


def resolve_at(at, line_starts, shot_start):
    if isinstance(at, str) and at.startswith("line:"):
        k = int(at.split(":")[1])
        return line_starts[min(k, len(line_starts) - 1)] if line_starts else shot_start
    return shot_start + float(at)


def build(prod, use_whisper=True):
    prod = Path(prod)
    plan = load_json(prod / "screenplay/plan.json")
    lines = load_json(prod / "audio/voice/lines.json")
    fps = plan.get("fps", 30)
    words = word_timings(lines, prod / "audio/voice", prod / "edit/words.json", use_whisper)
    t = 0.0
    shots, events = [], {"lines": [], "sfx": [], "music": [], "overlays": []}
    lead, gap, trail = ED["lead"], ED["gap"], ED["trail"]
    for s in plan["shots"]:
        ls = []
        cur = t + (lead if s.get("lines") else 0)
        for k, ln in enumerate(s.get("lines", [])):
            key = f"{s['id']}_{k}"
            dur = lines[key]["dur"]
            ls.append({"key": key, "who": ln["who"], "text": ln["text"], "start": round(cur, 3), "dur": dur,
                       "words": [[w, round(cur + a, 3), round(cur + b, 3)] for w, a, b in words[key]["words"]]})
            cur += dur + gap
        speech_end = (cur - gap + trail) if ls else t
        d = max(speech_end - t, s.get("min_dur", ED["min_shot"])) + s.get("tail", 0) + s.get("silence_after", 0)
        d = round(round(d * fps) / fps, 4)
        shot = {"id": s["id"], "start": round(t, 4), "dur": d, "frames": int(round(d * fps)), "spec": s}
        shots.append(shot)
        events["lines"] += ls
        starts = [x["start"] for x in ls]
        for e in s.get("sfx", []):
            events["sfx"].append({"id": e["id"], "t": round(resolve_at(e.get("at", 0), starts, t), 3), "shot": s["id"]})
        if s.get("music"):
            events["music"].append([round(t, 3), s["music"]])
        for o in s.get("overlays", []):
            o2 = dict(o)
            o2["t"] = round(resolve_at(o.get("at", 0), starts, t), 3)
            o2["shot"] = s["id"]
            o2["shot_end"] = round(t + d, 3)
            events["overlays"].append(o2)
        t += d
    total = round(t, 3)
    # Outro-Schlag auf das letzte Wort ("Entscheide.")
    if events["lines"]:
        last = events["lines"][-1]
        events["music"].append([round(last["start"] + last["dur"] + 0.05, 3), "outro_hit"])
    tl = {"fps": fps, "size": plan.get("size", [1080, 1920]), "duration": total, "shots": shots, "events": events,
          "name_labels": {k: c.get("name", k) for k, c in plan.get("cast", {}).items() if k != "N"} if plan.get("name_labels") else {},
          "qa": {"lines": {k: {"wer": v["wer"], "heard": v["heard"], "method": v["method"]} for k, v in words.items()
                           if k in lines}}}
    save_json(tl, prod / "edit/timeline.json")
    return tl


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("prod")
    ap.add_argument("--no-whisper", action="store_true")
    a = ap.parse_args()
    tl = build(a.prod, not a.no_whisper)
    n = len(tl["shots"])
    durs = [s["dur"] for s in tl["shots"]]
    bad = {k: v for k, v in tl["qa"]["lines"].items() if v["wer"] and v["wer"] > 0.2}
    print(f"Dauer {tl['duration']:.1f}s · {n} Shots · Ø {sum(durs) / n:.2f}s · min {min(durs):.2f} · max {max(durs):.2f} · "
          f"{60 * (n - 1) / tl['duration']:.1f} Schnitte/min")
    print("Zeilen mit WER>0.2:", json.dumps(bad, ensure_ascii=False, indent=0) if bad else "keine")
