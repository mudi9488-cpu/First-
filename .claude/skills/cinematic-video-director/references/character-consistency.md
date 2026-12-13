# Charakter-Konsistenz

Vollständige Bibel: `video-production/characters/CHARACTER-BIBLE.md`. Turnaround- und Emotions-Sheets: `characters/character_sheet.py`.

## Warum 3D statt Bild- oder Video-KI
Figuren sind **parametrische Blender-Modelle** (`blender_kit.figure()`): Hoodie, Maske und Proportionen kommen aus Code.
Damit ist jede Einstellung per Konstruktion identisch. Kein Gesichts-Morphing, keine Extra-Finger, keine wechselnde Kleidung.
Die typischen KI-Fehler aus dem Auftrag (Abschnitt 7/8) treten so gar nicht auf.

## Regeln
1. Maske = einziges Erkennungsmerkmal. Silhouette und Farbe müssen auch in 0,8-s-Close-ups lesbar sein.
   - Außen-Close-ups immer mit Key-Light (warm, 26 W) und Rim-Light (kühl, 30 W).
2. Hoodies schwarz (Albedo ≤ 0,04). Zu warmes Key-Light lässt sie braun wirken.
3. Größen: Kuno 1,82 m, Sol 1,74 m, Mara 1,68 m. Im Code fest, nie pro Shot skalieren.
4. **Prüfung:** Kontaktbogen aller Plates einer Figur (`pipeline.py storyboard`) ansehen. Maske, Farbe und Größe vergleichen.
5. **Falls externe Bild- oder Video-Modelle genutzt werden** (Freigabe nötig):
   - Ein Character-Sheet-Render dient als Referenzbild (Image Reference / IP-Adapter).
   - Feste Seeds verwenden.
   - Start-Frame = unser Plate.
   - Negative Prompts siehe `prompt-engineering.md`.
