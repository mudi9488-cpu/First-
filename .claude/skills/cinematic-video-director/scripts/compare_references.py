#!/usr/bin/env python3
"""Vergleichende Analyse ALLER Referenzen (Querschnitt): Median / Spanne je Metrik + Ausreißer.

Liest die Analyse-JSONs (technical/visual/cinematic/music) aller ref-XX und schreibt
  analysis/reports/VERGLEICH-ALLE-REFERENZEN.md   (Tabelle je Referenz + Serien-Konstanten)
  analysis/reports/reference_stats.json            (Median/Min/Max – Zielkorridor für compare_reference/quality_check)

Aufruf: python3 compare_references.py <video-production>/analysis
"""
import argparse
import statistics as st
from pathlib import Path

from common import load_json, save_json

METRICS = [  # (Gruppe, Datei-Präfix, Pfad, Label, Format)
    ("Technik", "technical/scenes", ("tech", "duration"), "Dauer s", "{:.1f}"),
    ("Technik", "technical/scenes", ("tech", "height"), "Höhe px", "{:.0f}"),
    ("Technik", "technical/scenes", ("tech", "fps"), "fps", "{:.0f}"),
    ("Schnitt", "technical/scenes", ("stats", "n_shots"), "Shots", "{:.0f}"),
    ("Schnitt", "technical/scenes", ("stats", "median"), "Shot-Median s", "{:.2f}"),
    ("Schnitt", "technical/scenes", ("stats", "mean"), "Shot-Ø s", "{:.2f}"),
    ("Schnitt", "technical/scenes", ("stats", "max"), "längster Shot s", "{:.1f}"),
    ("Schnitt", "technical/scenes", ("stats", "cuts_per_min"), "Schnitte/min", "{:.1f}"),
    ("Schnitt", "technical/scenes", ("stats", "share_under_1s"), "Anteil <1 s", "{:.0%}"),
    ("Bild", "visual/colors", ("summary", "luma_mean"), "Luma Ø", "{:.0f}"),
    ("Bild", "visual/colors", ("summary", "black_p1"), "Schwarz p1", "{:.1f}"),
    ("Bild", "visual/colors", ("summary", "white_p99"), "Weiß p99", "{:.0f}"),
    ("Bild", "visual/colors", ("summary", "contrast_std"), "Kontrast σ", "{:.0f}"),
    ("Bild", "visual/colors", ("summary", "sat_mean"), "Sättigung Ø", "{:.0f}"),
    ("Bild", "visual/colors", ("summary", "warmth_b_minus_r"), "Kühle (B−R)", "{:.1f}"),
    ("Kamera", "cinematic/motion", ("class_time_share", "static"), "statisch", "{:.0%}"),
    ("Kamera", "cinematic/motion", ("class_time_share", "push_in"), "Push-in", "{:.0%}"),
    ("Kamera", "cinematic/motion", ("class_time_share", "tracking_3d"), "Tracking", "{:.0%}"),
    ("Kamera", "cinematic/motion", ("class_time_share", "handheld"), "Handheld", "{:.0%}"),
    ("Audio", "music/audio", ("lufs_integrated",), "LUFS", "{:.1f}"),
    ("Audio", "music/audio", ("speech_share",), "Sprachanteil", "{:.0%}"),
    ("Audio", "music/audio", ("wpm_in_speech",), "WPM (in Sprache)", "{:.0f}"),
    ("Audio", "music/audio", ("pauses_over_1s",), "Pausen >1 s", "{:.0f}"),
    ("Audio", "music/audio", ("music_tempo_bpm",), "Tempo BPM", "{:.0f}"),
    ("Audio", "music/audio", ("stereo_side_mid_ratio",), "Side/Mid", "{:.3f}"),
]


def get(d, path):
    for k in path:
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("analysis")
    a = ap.parse_args()
    A = Path(a.analysis)
    refs = sorted(p.name.split("scenes-")[1][:-5] for p in (A / "technical").glob("scenes-ref-*.json"))
    data = {}
    for r in refs:
        cache = {}
        for g, pre, path, lab, fmt in METRICS:
            f = A / f"{pre}-{r}.json"
            if f not in cache:
                cache[f] = load_json(f) if f.exists() else {}
            v = get(cache[f], path)
            data.setdefault(lab, {})[r] = float(v) if isinstance(v, (int, float)) and v is not None else None
        au = cache.get(A / f"music/audio-{r}.json", {})
        data.setdefault("Tonart", {})[r] = au.get("music_key")
    stats, lines = {}, []
    lines += ["# Vergleichende Analyse aller Referenzvideos", "",
              f"> Automatisch erzeugt aus {len(refs)} Referenzen (`compare_references.py`). Alle Werte **gemessen**.",
              "> Spalte *Konstanz* = Variationskoeffizient (σ/Ø): < 15 % → Serienkonstante (Stilregel), > 40 % → videospezifisch.", ""]
    cur = None
    for g, pre, path, lab, fmt in METRICS:
        if g != cur:
            cur = g
            lines += ["", f"## {g}", "", "| Metrik | " + " | ".join(refs) + " | Median | Spanne | Konstanz |",
                      "|---|" + "---|" * (len(refs) + 3)]
        vals = [v for v in data[lab].values() if v is not None]
        if not vals:
            continue
        med, lo, hi = st.median(vals), min(vals), max(vals)
        mean = st.mean(vals)
        cv = (st.pstdev(vals) / abs(mean)) if mean else 0.0
        kind = "Konstante" if cv < 0.15 else ("variabel" if cv > 0.4 else "mittel")
        stats[lab] = {"median": med, "min": lo, "max": hi, "cv": round(cv, 3), "kind": kind}
        cells = [fmt.format(data[lab][r]) if data[lab][r] is not None else "–" for r in refs]
        lines.append(f"| {lab} | " + " | ".join(cells) + f" | **{fmt.format(med)}** | {fmt.format(lo)}–{fmt.format(hi)} | {kind} ({cv:.0%}) |")
    lines += ["", "## Tonart (Score-Schätzung)", "", " · ".join(f"{r}: {data['Tonart'][r]}" for r in refs), ""]
    const = [k for k, v in stats.items() if v["kind"] == "Konstante"]
    var = [k for k, v in stats.items() if v["kind"] == "variabel"]
    lines += ["## Ableitung", "",
              f"- **Serienkonstanten (verbindlich in jeder neuen Folge):** {', '.join(const)}",
              f"- **Videospezifisch (frei je Story):** {', '.join(var)}",
              "- Zielkorridor für neue Folgen = Spanne der Referenzen; `quality_check.py`/`compare_reference.py` prüfen dagegen."]
    out = A / "reports"
    out.mkdir(parents=True, exist_ok=True)
    (out / "VERGLEICH-ALLE-REFERENZEN.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    save_json({"refs": refs, "stats": stats, "per_ref": data}, out / "reference_stats.json")
    print(f"{len(refs)} Referenzen · Konstanten: {const}")


if __name__ == "__main__":
    main()
