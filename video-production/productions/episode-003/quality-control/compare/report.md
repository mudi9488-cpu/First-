# Vergleich neue Produktion vs. Referenz

Gemessen mit denselben Analyzern. 15/20 Metriken im Referenzbereich bzw. besser.

| Metrik | Neu | Referenz-Median | Referenz min–max | Urteil |
|---|---|---|---|---|
| Ø Shot-Länge (s) | **3.1** | 3.1 | 1.5–4.3 | ✅ im Referenzbereich |
| Median Shot-Länge (s) | **3.4** | 2.3 | 1.2–3.5 | ✅ im Referenzbereich |
| Schnitte pro Minute | **18.4** | 18.9 | 13.3–36.2 | ✅ im Referenzbereich |
| Anteil Shots < 1 s | **0.259** | 0.154 | 0.045–0.429 | ✅ im Referenzbereich |
| Luma-Mittel (0–255) | **34.6** | 35.6 | 22.5–89.2 | ✅ im Referenzbereich |
| Schwarzwert p1 | **1.1** | 1.4 | 0.000–3.5 | ✅ im Referenzbereich |
| Weißwert p99 | **187.3** | 226.2 | 202.1–240.5 | ❌ außerhalb |
| Kontrast (Luma-Std) | **37.0** | 54.3 | 46.2–73.3 | ❌ außerhalb |
| Sättigung Ø | **111.2** | 123.1 | 97.0–204.2 | ✅ im Referenzbereich |
| Blau−Rot (Kühle) | **11.6** | 5.8 | -13.4–18.0 | ✅ im Referenzbereich |
| Clipping-Anteil | **0.000** | 0.013 | 0.003–0.030 | ✅ besser (weniger) |
| Schärfe (Laplace-Var.) | **167.7** | 573.5 | 367.3–669.3 | ⚠️ weicher |
| Kamera statisch (Zeitanteil) | **0.592** | 0.556 | 0.401–0.860 | ✅ im Referenzbereich |
| Kamera Push-in (Zeitanteil) | **0.380** | 0.251 | 0.028–0.385 | ✅ im Referenzbereich |
| Lautheit (LUFS) | **-14.1** | -19.0 | -20.6–-17.3 | ℹ️ bewusst (Plattform-Norm −14 LUFS) |
| Sprachanteil | **0.646** | 0.542 | 0.393–0.609 | ❌ außerhalb |
| Wörter/min (in Sprache) | **150.0** | 149.0 | 131.0–172.0 | ✅ im Referenzbereich |
| Musik-Tempo (BPM-Schätzer) | **161.5** | 161.5 | 99.4–166.7 | ✅ im Referenzbereich |
| Bass 60–250 Hz Anteil | **0.382** | 0.483 | 0.314–0.543 | ✅ im Referenzbereich |
| Stereo Seite/Mitte | **0.005** | 0.011 | 0.004–0.034 | ✅ im Referenzbereich |

![Side by side](side_by_side.jpg)

![Charts](charts.png)

Hinweis: Referenzen liegen nur als 576×1024-TikTok-Encodes vor; Schärfe/Clipping sind daher Qualitäts-, keine Stilmetriken.