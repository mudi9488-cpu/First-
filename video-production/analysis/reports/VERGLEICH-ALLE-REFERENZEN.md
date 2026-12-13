# Vergleichende Analyse aller Referenzvideos

> Automatisch erzeugt aus 9 Referenzen (`compare_references.py`). Alle Werte **gemessen**.
> Spalte *Konstanz* = Variationskoeffizient (σ/Ø): < 15 % → Serienkonstante (Stilregel), > 40 % → videospezifisch.


## Technik

| Metrik | ref-01 | ref-02 | ref-03 | ref-04 | ref-05 | ref-06 | ref-07 | ref-08 | ref-09 | Median | Spanne | Konstanz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Dauer s | 90.7 | 79.6 | 84.4 | 94.8 | 75.2 | 21.6 | 85.7 | 84.2 | 85.5 | **84.4** | 21.6–94.8 | mittel (26%) |
| Höhe px | 1024 | 1024 | 1024 | 1024 | 1024 | 1024 | 1024 | 1024 | 1024 | **1024** | 1024–1024 | Konstante (0%) |
| fps | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 30 | 30 | **30** | 30–30 | Konstante (0%) |

## Schnitt

| Metrik | ref-01 | ref-02 | ref-03 | ref-04 | ref-05 | ref-06 | ref-07 | ref-08 | ref-09 | Median | Spanne | Konstanz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Shots | 45 | 26 | 29 | 22 | 21 | 14 | 28 | 24 | 42 | **26** | 14–45 | mittel (34%) |
| Shot-Median s | 1.67 | 2.10 | 2.30 | 3.17 | 2.40 | 1.17 | 2.52 | 3.50 | 1.83 | **2.30** | 1.17–3.50 | mittel (30%) |
| Shot-Ø s | 2.02 | 3.06 | 2.91 | 4.31 | 3.58 | 1.54 | 3.06 | 3.51 | 2.04 | **3.06** | 1.54–4.31 | mittel (29%) |
| längster Shot s | 7.3 | 13.2 | 12.6 | 16.0 | 16.7 | 4.0 | 10.1 | 8.1 | 6.5 | **10.1** | 4.0–16.7 | mittel (39%) |
| Schnitte/min | 29.1 | 18.8 | 19.9 | 13.3 | 16.0 | 36.2 | 18.9 | 16.4 | 28.8 | **18.9** | 13.3–36.2 | mittel (33%) |
| Anteil <1 s | 42% | 15% | 28% | 4% | 10% | 43% | 11% | 8% | 24% | **15%** | 4%–43% | variabel (67%) |

## Bild

| Metrik | ref-01 | ref-02 | ref-03 | ref-04 | ref-05 | ref-06 | ref-07 | ref-08 | ref-09 | Median | Spanne | Konstanz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Luma Ø | 69 | 82 | 89 | 25 | 23 | 36 | 34 | 30 | 61 | **36** | 23–89 | variabel (49%) |
| Schwarz p1 | 3.5 | 1.9 | 1.3 | 1.4 | 1.1 | 0.0 | 1.6 | 1.1 | 2.6 | **1.4** | 0.0–3.5 | variabel (58%) |
| Weiß p99 | 202 | 237 | 229 | 235 | 226 | 205 | 217 | 240 | 205 | **226** | 202–240 | Konstante (6%) |
| Kontrast σ | 58 | 73 | 68 | 50 | 47 | 46 | 50 | 55 | 54 | **54** | 46–73 | mittel (16%) |
| Sättigung Ø | 123 | 109 | 97 | 204 | 195 | 104 | 152 | 180 | 105 | **123** | 97–204 | mittel (29%) |
| Kühle (B−R) | -3.5 | 3.4 | -11.1 | 18.0 | 17.1 | 5.8 | 5.8 | 10.3 | -13.4 | **5.8** | -13.4–18.0 | variabel (292%) |

## Kamera

| Metrik | ref-01 | ref-02 | ref-03 | ref-04 | ref-05 | ref-06 | ref-07 | ref-08 | ref-09 | Median | Spanne | Konstanz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| statisch | 46% | 73% | 56% | 58% | 86% | 40% | 61% | 55% | 53% | **56%** | 40%–86% | mittel (22%) |
| Push-in | 25% | 14% | 32% | 38% | 3% | 34% | 18% | 20% | 37% | **25%** | 3%–38% | variabel (46%) |
| Tracking | 21% | 8% | 4% | – | 6% | 16% | 16% | 5% | 9% | **9%** | 4%–21% | variabel (54%) |
| Handheld | 1% | 1% | – | – | – | – | – | – | – | **1%** | 1%–1% | mittel (17%) |

## Audio

| Metrik | ref-01 | ref-02 | ref-03 | ref-04 | ref-05 | ref-06 | ref-07 | ref-08 | ref-09 | Median | Spanne | Konstanz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LUFS | -17.3 | -20.1 | -19.4 | -18.8 | -19.0 | -20.6 | -20.2 | -18.9 | -17.8 | **-19.0** | -20.6–-17.3 | Konstante (5%) |
| Sprachanteil | 52% | 47% | 60% | 57% | 61% | 48% | 54% | 56% | 39% | **54%** | 39%–61% | Konstante (12%) |
| WPM (in Sprache) | 143 | 165 | 149 | 131 | 149 | 172 | 162 | 144 | 143 | **149** | 131–172 | Konstante (8%) |
| Pausen >1 s | 9 | 9 | 7 | 8 | 7 | 2 | 9 | 6 | 2 | **7** | 2–9 | variabel (40%) |
| Tempo BPM | 129 | 129 | 167 | 162 | 162 | 162 | 167 | 162 | 99 | **162** | 99–167 | mittel (15%) |
| Side/Mid | 0.008 | 0.007 | 0.011 | 0.004 | 0.034 | 0.034 | 0.018 | 0.007 | 0.033 | **0.011** | 0.004–0.034 | variabel (71%) |

## Tonart (Score-Schätzung)

ref-01: D Moll · ref-02: C# Dur · ref-03: D Moll · ref-04: D Moll · ref-05: B Moll · ref-06: D Moll · ref-07: B Moll · ref-08: D Moll · ref-09: D Dur

## Ableitung

- **Serienkonstanten (verbindlich in jeder neuen Folge):** Höhe px, fps, Weiß p99, LUFS, Sprachanteil, WPM (in Sprache)
- **Videospezifisch (frei je Story):** Anteil <1 s, Luma Ø, Schwarz p1, Kühle (B−R), Push-in, Tracking, Pausen >1 s, Side/Mid
- Zielkorridor für neue Folgen = Spanne der Referenzen; `quality_check.py`/`compare_reference.py` prüfen dagegen.
