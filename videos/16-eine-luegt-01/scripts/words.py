"""Wort-Zeitstempel der Sprachaufnahmen (lokales Whisper), Text aus dem Skript.
Usage: <whisper-python> -I scripts/words.py <projekt>  -> assets/voice2/words.json"""
import json, sys, whisper
from pathlib import Path
ROOT = Path(sys.argv[1]).resolve()
TXT = {
 "m1": "Ich pass auf Mats auf. Seine Mama ist im Kino.",
 "a0": "Erdnussallergie. Notfallspritze, Schublade links. Okay.",
 "k1": "Merle? Ich kann nicht schlafen.",
 "a1": "Ab ins Bett, kleiner Dino. Mama kommt gleich.",
 "a2": "„Bin gleich da. Hab meinen Schlüssel. Mach NICHT auf. Egal wer klingelt.“",
 "a4": "„Und wenn Mats wach ist: Mach ihm ein Erdnussbutter-Toast. Das beruhigt ihn.“",
 "k3": "Toast? Ich hab Hunger!",
 "k2": "Ist das Mama?",
 "a8": "Mats, bleib in deinem Zimmer!",
 "s1": "Merle? Bitte … mach auf. Ich bin's!",
 "a5": "Sandra?! Du hast mir doch gerade geschrieben, ich soll nicht aufmachen!",
 "s2": "Was?! Meine Tasche wurde im Kino geklaut! Handy, Schlüssel, alles! Merle, bitte! Das war nicht ich!",
 "m3": "Durch eine Tür klingt jeder wie sie.",
 "a9": "Wenn du Sandra bist: Wie heißt Mats' Kuscheltier?",
 "s3": "Dino! Der grüne Dino! Merle, bitte!",
 "a10": "Das steht auf dem Zettel. Und das Foto davon ist auf ihrem Handy.",
 "a6": "„Bin in zwei Minuten da. NICHT aufmachen!“ … Eine von euch lügt.",
 "k4": "Merle … da ist jemand im Garten.",
}
m = whisper.load_model("small")
out = {}
for k, text in TXT.items():
    r = m.transcribe(str(ROOT / "assets/voice2" / f"{k}.mp3"), language="de", fp16=False, word_timestamps=True)
    ww = [w for s in r["segments"] for w in s["words"]]
    toks = [t for t in text.replace("…", " … ").split() if t != "…"]
    if text.startswith("„Bin gleich"):  # Absender wird mitgelesen
        ww = ww[1:]
    if len(ww) == len(toks):
        out[k] = [[t, round(w["start"], 3), round(w["end"], 3)] for t, w in zip(toks, ww)]
    else:
        a, b = ww[0]["start"], ww[-1]["end"]
        n = len(toks)
        out[k] = [[t, round(a + (b - a) * i / n, 3), round(a + (b - a) * (i + 1) / n, 3)] for i, t in enumerate(toks)]
        print("proportional:", k, len(ww), n)
(ROOT / "assets/voice2/words.json").write_text(json.dumps(out, ensure_ascii=False, indent=0))
print("ok")
