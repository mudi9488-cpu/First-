# Schnitt-Regeln

Quelle: `analysis/technical/scenes-ref-*.json`, `VERGLEICH-ALLE-REFERENZEN.md`, Preset `presets/editing.json`.

## Gemessen
- Shots pro Folge 14–45 (Median 26). Ø Shot 1,5–4,3 s (Median 3,1 s), Median-Shot 2,3 s.
- **13–36 Schnitte/min** (Median 18,9). Längster Shot 4–17 s (Erklärung, Fahrt, Finale).
- Anteil Shots < 1 s: 4–43 %. Hoch in Action-Folgen und im Trailer.
- 0 Blenden. Ausschließlich **harte Schnitte**. Akzente setzen Whoosh und Sub-Impact.
- Sprache läuft fast lückenlos (Pausen-Median 0 s). Pausen > 1 s: 2–9 pro Folge, gezielt gesetzt.

## Automatik (`timeline.py`)
- Shot-Länge = Vorlauf 0,12 s + Zeilen + Lücke 0,14 s + Nachlauf 0,22 s. Untergrenze `min_dur`.
- Zusätzlich `tail` und `silence_after`, auf Frames quantisiert.
- **Der Schnitt folgt der Sprache, nicht dem Takt.** Musik-Cues werden auf Shot-Grenzen gelegt.
- Events `"at": "line:k"` hängen SFX und Overlays an den Beginn von Zeile k.

## Dramaturgische Schnittregeln
1. Hook: Ab Frame 0 läuft Sprache, und der Titel steht. Kein Logo, kein Vorspann.
2. Figuren-Vorstellung: Stakkato aus drei Masken-Close-ups, je 0,8–1,3 s, jeweils mit Whoosh.
3. Fakten-Block: 3–5 Shots à 1,5–2,5 s mit Overlay-Karten. Die Overlay-Zahlen **nicht** zusätzlich sprechen.
4. Twist: Stille 0,4–0,8 s vor dem Satz. Danach der erste Impact der Folge mit voller Wucht.
5. Finale: längster Shot (8–13 s), A/B-Karte und Kommentar-CTA. Musik läuft aus und endet mit dem Schlussakzent.
6. Keine Szene ohne Funktion. Wiederholte Plates höchstens 2×, mit anderer Kamera oder anderem Ausschnitt.
