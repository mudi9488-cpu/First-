#!/usr/bin/env python3
"""Lokale Transkription mit Wort-Zeitstempeln (openai-whisper, CPU).

Usage: python3 transcribe_audio.py <audio|video> <out.json> [--model small] [--lang de]

Modelle lädt whisper von openaipublic.azureedge.net (in dieser Umgebung erlaubt).
Keine Daten verlassen den Rechner.
"""
import argparse
import json
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--model", default="small")
    ap.add_argument("--lang", default="de")
    a = ap.parse_args()
    import whisper  # lazy: schwerer Import
    m = whisper.load_model(a.model, device="cpu")
    r = m.transcribe(a.src, language=a.lang, word_timestamps=True, fp16=False,
                     condition_on_previous_text=False)
    segs = [{
        "start": round(s["start"], 2), "end": round(s["end"], 2), "text": s["text"].strip(),
        "words": [{"w": w["word"].strip(), "s": round(w["start"], 2), "e": round(w["end"], 2),
                   "p": round(w.get("probability", 0), 2)} for w in s.get("words", [])],
    } for s in r["segments"]]
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps({"model": a.model, "language": a.lang, "segments": segs},
                                      ensure_ascii=False, indent=1))
    n = sum(len(s["words"]) for s in segs)
    print(f"{a.out}: {len(segs)} Segmente, {n} Wörter")


if __name__ == "__main__":
    main()
