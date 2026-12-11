# EINE LÜGT · Folge 1 – Die Babysitterin

Format: 1080 × 1920, 30 fps, H.264 High + AAC 48 kHz Stereo · Länge 52,0 s · Lautheit ca. −15 LUFS

## Dateien
| Datei | Inhalt |
|---|---|
| `renders/eine-luegt-01.mp4` | fertiges Video (Untertitel eingebrannt) |
| `renders/eine-luegt-01.srt` | Untertitel separat |
| `index.html` + `timeline.js` | editierbare Bildquelle; `window.seek(t)` zeigt jede Sekunde, Vorschau: `index.html?play` oder `?t=12.5` |
| `timeline.js` | **eine** Quelle für alle Zeiten: Szenen, Nachrichten, Stimmen, Untertitel, Geräusche |
| `scripts/sfx.py` | synthetisiert alle Geräusche lokal (keine fremden Samples) |
| `scripts/mix.py` | Mischung + SRT aus `timeline.js` |
| `scripts/render.js` | Bild-für-Bild-Render (Playwright) + ffmpeg-Mux |
| `build.sh` | alles in einem Durchlauf |
| `assets/voice/` | gewählte Takes (ElevenLabs eleven_v4); `takes/` enthält alle Varianten |

Stimmen: Merle = „Elena – Young, female narrator voice“, Sandra hinter der Tür = „Sabine – Warm and Relaxed“.

## Story-Logik (für Folge-Autoren)
- Sandras Tasche mit Handy **und Schlüssel** wurde im Kino gestohlen.
- Der gespeicherte Kontakt „Sandra 🏠“ ist ab 21:49 der Dieb. Er hält Merle davon ab, der echten Sandra (unbekannte Nummer) zu öffnen, und kommt mit dem Schlüssel durch die Hintertür.
- Hinweis 1, fair ab 6,9 s: Zettel „ERDNUSS-ALLERGIE!!“ (18:04, echte Sandra).
- Hinweis 2, ab 17,2 s: „Mach ihm ein Erdnussbutter-Toast“ (21:49, falsche Sandra).
- Bonus beim zweiten Ansehen: Die echte Sandra schreibt mit ❤️ (18:04 und unbekannte Nummer), die falsche mit 🙂.
- Die Auflösung behauptet nur, was das Bild belegt: „Das hat nicht Sandra geschrieben.“ Wer stattdessen schrieb, bleibt offen.

## Timeline
| Zeit | Bild | Ton |
|---|---|---|
| 0,0–5,2 | Sperrbildschirm 21:52, beide Nachrichten sichtbar ab Frame 0 | Vibration, Klingel, „Ich pass auf Mats auf. Seine Mama ist im Kino.“ |
| 5,2–6,6 | Entsperren, Label „◀◀ 3 MINUTEN VORHER“, Chat „Sandra 🏠“ | Tap, Whoosh |
| 6,6–11,3 | Foto des Kühlschrankzettels im Vollbild, langsamer Zoom | nur Raumton + Uhr-Ticken |
| 11,6–21,0 | drei Nachrichten von „Sandra 🏠“ (21:49); bei 18,6 hebt sich der Blick, Silhouette hinter dem Milchglas | Pops, „Okay. Nicht aufmachen.“, Klingel 18,6, Klopfen 19,9 |
| 21,0–25,0 | Wechsel zur unbekannten Nummer, drei Nachrichten | Whoosh, Pops, Klopfen |
| 25,0–30,3 | Handy sinkt, Tür wird scharf, Silhouette | Sandra gedämpft durch die Tür: „Merle? Bitte … mach auf. Ich bin's!“ |
| 30,0–33,0 | zurück zum Chat | „Durch eine Tür klingt jeder wie sie.“ |
| 33,0–35,0 | Banner „Sandra 🏠: Bin in 2 Min da. NICHT aufmachen!!“ = zurück in der Gegenwart | Vibration, danach Stille |
| 35,0–39,0 | Karte „WEM GLAUBST DU?“ ZU / AUF, Countdown 3-2-1 | Herzschlag ×3, Spannungsfläche |
| 39,0–47,4 | Auflösung: Zettel-Ausschnitt eingekreist, Toast-Nachricht unterstrichen, „Sandra weiß, dass Mats allergisch ist.“, groß: „Das hat nicht Sandra geschrieben.“ | Schlag, „Erdnussbutter. … Für Mats. … Das hat nicht Sandra geschrieben.“ |
| 47,4–49,6 | Sperrbildschirm 21:53: „Sandra 🏠: Bin drin.“ + „Merle??? Warum machst du nicht auf“ | Vibration, Schlüssel im Schloss |
| 49,6–52,0 | Handy sinkt: Flur, Silhouette noch vor der Haustür, Schatten im Licht des Kinderzimmers | Tür knarrt, Diele knarrt, Stille; harter Schnitt bei 52,0 |
