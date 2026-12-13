# Vergleich neue Produktion vs. Referenz

Gemessen mit denselben Analyzern. 15/20 Metriken im Referenzbereich bzw. besser.

| Metrik | Neu | Referenz-Median | Referenz min–max | Urteil |
|---|---|---|---|---|
| Ø Shot-Länge (s) | **3.4** | 3.1 | 1.5–4.3 | ✅ im Referenzbereich |
| Median Shot-Länge (s) | **2.4** | 2.3 | 1.2–3.5 | ✅ im Referenzbereich |
| Schnitte pro Minute | **17.1** | 18.9 | 13.3–36.2 | ✅ im Referenzbereich |
| Anteil Shots < 1 s | **0.038** | 0.154 | 0.045–0.429 | ⚠️ knapp außerhalb |
| Luma-Mittel (0–255) | **42.3** | 35.6 | 22.5–89.2 | ✅ im Referenzbereich |
| Schwarzwert p1 | **0.323** | 1.4 | 0.000–3.5 | ✅ im Referenzbereich |
| Weißwert p99 | **208.1** | 226.2 | 202.1–240.5 | ✅ im Referenzbereich |
| Kontrast (Luma-Std) | **46.9** | 54.3 | 46.2–73.3 | ✅ im Referenzbereich |
| Sättigung Ø | **116.8** | 123.1 | 97.0–204.2 | ✅ im Referenzbereich |
| Blau−Rot (Kühle) | **12.2** | 5.8 | -13.4–18.0 | ✅ im Referenzbereich |
| Clipping-Anteil | **0.000** | 0.013 | 0.003–0.030 | ✅ besser (weniger) |
| Schärfe (Laplace-Var.) | **240.8** | 573.5 | 367.3–669.3 | ⚠️ weicher |
| Kamera statisch (Zeitanteil) | **0.634** | 0.556 | 0.401–0.860 | ✅ im Referenzbereich |
| Kamera Push-in (Zeitanteil) | **0.321** | 0.251 | 0.028–0.385 | ✅ im Referenzbereich |
| Lautheit (LUFS) | **-14.1** | -19.0 | -20.6–-17.3 | ℹ️ bewusst (Plattform-Norm −14 LUFS) |
| Sprachanteil | **0.665** | 0.542 | 0.393–0.609 | ❌ außerhalb |
| Wörter/min (in Sprache) | **160.0** | 149.0 | 131.0–172.0 | ✅ im Referenzbereich |
| Musik-Tempo (BPM-Schätzer) | **184.6** | 161.5 | 99.4–166.7 | ❌ außerhalb |
| Bass 60–250 Hz Anteil | **0.512** | 0.483 | 0.314–0.543 | ✅ im Referenzbereich |
| Stereo Seite/Mitte | **0.005** | 0.011 | 0.004–0.034 | ✅ im Referenzbereich |

![Side by side](side_by_side.jpg)

![Charts](charts.png)

Hinweis: Referenzen liegen nur als 576×1024-TikTok-Encodes vor; Schärfe/Clipping sind daher Qualitäts-, keine Stilmetriken.