#!/usr/bin/env python3
"""PHASE 13 – Qualitätskontrolle: automatische Prüfungen + 100-Punkte-Bewertung (presets/quality-rubric.json).

Ehrlichkeitsprinzip:
- Messbares wird gemessen (Technik, Lautheit, Verständlichkeit, Stil-Metriken, Untertitel-Lesbarkeit, Schnitt).
- Subjektives (Story, Emotion, Animation …) kommt aus <prod>/quality-control/manual_review.json – jede Punktzahl
  braucht eine Begründung. Automatische Befunde setzen OBERGRENZEN (z. B. WER > 0,2 -> Stimmen max. 3/5);
  sie können eine Bewertung nie nach oben treiben.
Ausgabe: <prod>/quality-control/qa_report.md + qa.json
Usage: python3 quality_check.py <prod_dir> <master.mp4>
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import overlays as O  # noqa: E402
from common import load_json, probe, save_json  # noqa: E402

SKILL = Path(__file__).resolve().parents[1]
RUB = json.loads((SKILL / "presets/quality-rubric.json").read_text())


def ffdetect(video, filt, pattern):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-vf", filt, "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    return re.findall(pattern, r.stderr)


def main(prod, master):
    prod = Path(prod)
    qc = prod / "quality-control"
    qc.mkdir(exist_ok=True)
    plan = load_json(prod / "screenplay/plan.json")
    tl = load_json(prod / "edit/timeline.json")
    mixr = load_json(prod / "audio/mix/mix_report.json")
    words = load_json(prod / "edit/timeline.json")["qa"]["lines"]  # nur aktive Zeilen, aktuelles Modell
    cmp_ = load_json(qc / "compare/metrics.json") if (qc / "compare/metrics.json").exists() else {"rows": []}
    manual = load_json(qc / "manual_review.json") if (qc / "manual_review.json").exists() else {}
    checks, caps = [], {}

    def chk(name, ok, detail, cat=None, cap=None):
        checks.append({"check": name, "ok": bool(ok), "detail": detail, "category": cat})
        if not ok and cat and cap is not None:
            caps[cat] = min(caps.get(cat, 99), cap)

    # ---------------- Technik
    p = probe(master)
    chk("Auflösung 1080×1920", (p["width"], p["height"]) == (1080, 1920), f"{p['width']}×{p['height']}", "technik", 2)
    chk("30 fps", abs((p["fps"] or 0) - 30) < 0.01, f"{p['fps']}", "technik", 2)
    lo, hi = plan.get("target_duration", [75, 95])
    chk("Länge im Ziel", lo - 3 <= p["duration"] <= hi + 3, f"{p['duration']:.1f}s (Ziel {lo}–{hi})", "schnitt", 5)
    blacks = ffdetect(master, "blackdetect=d=0.15:pix_th=0.04", r"black_start:([\d.]+) black_end:([\d.]+)")
    chk("Keine Schwarzbilder", not blacks, f"{len(blacks)} Bereiche {blacks[:3]}", "technik", 2)
    freezes = ffdetect(master, "freezedetect=n=0.0008:d=0.6", r"freeze_start: ([\d.]+)")
    chk("Keine eingefrorenen Bilder (> 0,6 s)", not freezes, f"{len(freezes)} {freezes[:3]}", "technik", 3)
    chk("Lautheit −14 ±1 LUFS", abs(mixr["lufs"] + 14) <= 1.0, f"{mixr['lufs']} LUFS", "sound", 3)
    chk("True Peak ≤ −1 dBTP", mixr["true_peak_db"] <= -0.95, f"{mixr['true_peak_db']} dBTP", "technik", 2)
    gap = mixr["dialog_lufs"] - mixr["music_lufs"]
    chk("Sprache ≥ 6 dB über Musik", gap >= 6, f"Dialog {mixr['dialog_lufs']} / Musik {mixr['music_lufs']} LUFS (Δ {gap:.1f} dB)", "musik", 3)
    # ---------------- Verständlichkeit
    wers = {k: v["wer"] for k, v in words.items() if v.get("wer") is not None}
    mean_wer = sum(wers.values()) / max(1, len(wers))
    bad = {k: (v, words[k]["heard"]) for k, v in wers.items() if v > 0.25}
    chk("Verständlichkeit Ø WER ≤ 0,10 (Whisper-Gegenprobe)", mean_wer <= 0.10, f"Ø WER {mean_wer:.3f}", "stimmen", 3)
    chk("Keine Zeile mit WER > 0,25", not bad, json.dumps(bad, ensure_ascii=False)[:300], "stimmen", 4)
    # ---------------- Untertitel
    import render_final as RF
    phr = RF.phrases(tl)
    maxc = max(len(" ".join(w for w, _, _ in ph)) for ph, _, _ in phr)
    cps = max(len(" ".join(w for w, _, _ in ph)) / max(0.3, t1 - t0) for ph, t0, t1 in phr)
    chk(f"Untertitel ≤ {O.CFG['subtitle']['max_chars'] + 6} Zeichen/Phrase", maxc <= O.CFG["subtitle"]["max_chars"] + 6, f"max {maxc}", "technik", 3)
    chk("Lesetempo ≤ 22 Zeichen/s", cps <= 22, f"max {cps:.1f} Z/s", "schnitt", 6)
    chk("Untertitel im Safe-Bereich (y 1300–1700)", 1300 <= O.CFG["subtitle"]["y"] <= 1700, f"y={O.CFG['subtitle']['y']}", "technik", 3)
    # ---------------- Schnitt
    durs = [s["dur"] for s in tl["shots"]]
    cpm = 60 * (len(durs) - 1) / tl["duration"]
    chk("Schnittfrequenz 13–36/min (Referenz)", 13 <= cpm <= 36, f"{cpm:.1f}/min, Ø {sum(durs) / len(durs):.2f}s", "schnitt", 5)
    # ---------------- Stil (Vergleichsmetriken)
    rows = cmp_["rows"]
    if rows:
        inr = sum(1 for r in rows if str(r[5]).startswith("✅")) / len(rows)
        chk("≥ 75 % der Stil-Metriken im Referenzbereich", inr >= 0.75, f"{inr * 100:.0f} %", "stil", 12)
    # ---------------- Bewertung
    cats = RUB["categories"]
    score, lines = 0.0, []
    for key, c in cats.items():
        m = manual.get(key, {})
        val = float(m.get("score", 0))
        why = m.get("why", "– keine manuelle Bewertung –")
        capped = min(val, caps.get(key, 99), c["max"])
        note = f" (gedeckelt durch Messung auf {caps[key]})" if capped < val else ""
        score += capped
        lines.append(f"| {c['label']} | {capped:g} / {c['max']}{note} | {why} |")
    res = {"score": round(score, 1), "checks": checks, "caps": caps, "mean_wer": round(mean_wer, 3)}
    save_json(res, qc / "qa.json")
    md = [f"# QA-Bericht – {plan['series']} Teil {plan['part']}", "", f"**Gesamt: {score:.1f} / 100** (Ziel ≥ {RUB['target']})", "",
          "## Automatische Prüfungen", "", "| Prüfung | Ergebnis | Detail |", "|---|---|---|"]
    md += [f"| {c['check']} | {'✅' if c['ok'] else '❌'} | {c['detail']} |" for c in checks]
    md += ["", "## Bewertung (100-Punkte-Raster)", "", "| Kategorie | Punkte | Begründung |", "|---|---|---|"] + lines
    md += ["", "Messbare Punkte sind gemessen; subjektive Punkte sind begründete Einschätzungen (manual_review.json). "
           "Automatische Befunde können Punkte nur begrenzen, nie erhöhen."]
    (qc / "qa_report.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
