# Qualitätsstandards

Rubrik: `presets/quality-rubric.json` (100 Punkte, Ziel 95). Werkzeug: `scripts/quality_check.py`.

## Ablauf
1. **Automatische Messungen** begrenzen die Punktzahl je Kategorie, z. B. Technik 0 bei Schwarzbild oder Freeze.
   Gemessen werden: Auflösung, fps, Dauer, blackdetect/freezedetect, LUFS/dBTP, Dialog-über-Musik-Abstand, WER, Untertitel (Zeichen, CPS, Safe-Area), Schnitte/min und der Anteil der Stilmetriken im Referenzkorridor.
2. **Manuelle Bewertung** in `quality-control/manual_review.json` als `{key: {score, why}}`.
   Jede Zahl braucht eine konkrete Begründung mit Zeitstempel oder Shot. Keine Wohlfühlpunkte.
3. **Referenzvergleich** `compare_reference.py`: Metriktabelle, Side-by-Side an 8 dramaturgischen Momenten, Histogramme, Shot-Längen, RMS-Kurve.
4. **Unter 95:** schwächste Kategorie → Ursache → gezielte Änderung → nur betroffene Shots neu (Cache) → vorher/nachher vergleichen → bessere Version behalten → LESSONS.md.

## Harte Abnahmekriterien
- 1080×1920, 30 fps, keine schwarzen Balken, keine Freeze-Frames außer gewollten.
- −14 LUFS ±0,5, True Peak ≤ −1 dBTP.
- WER aller Zeilen ≤ 0,10. Untertitel ≤ 30 Zeichen pro Phrase, im Safe-Bereich.
- Kein Wasserzeichen, kein Fremdlogo, keine Referenzfiguren oder -namen.
