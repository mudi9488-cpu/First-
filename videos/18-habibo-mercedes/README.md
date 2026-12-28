# Habibo, Folge 3: „De Mercedes“

81 Sekunden, 1080×1920, 30 fps. Habibo hält Mamas Saugroboter für einen Mercedes, driftet durchs Wohnzimmer, tanzt mit Mahmoud Dabke auf dem Dach und parkt im Sofa. Am Ende sitzt Mahmoud im Staubbehälter.

- `renders/habibo-mercedes.mp4`: fertiges Video
- `audio.py`: Tonspur und `src/timing.json` (Untertitel, Lippen, Drop, Tanzschläge)
- `src/garage.js`: Saugroboter, Ladestation „Tankstelle“, Bügeleisen „Lamborghini“, Rauch, Reifenspuren
- `src/film.js`: Regie, eine Funktion pro Einstellung, Zeiten hängen an den Satz-IDs
- Figuren, Engine und Wohnzimmer kommen aus `../16-habibo-turtle` und `../17-habibo-door`

## Akzent
Die Sätze wurden mit eleven_v4 in Lautschrift aufgenommen: englische Wörter als IPA mit arabischer Aussprache (b statt p, gerolltes r, „de“ statt „the“), Slang in arabischer Schrift. In der Messung per Spracherkennung war das deutlich arabischer als normale Schreibweise mit Akzent-Tag.

## Bauen
```
python3 audio.py
node render.cjs stills /tmp/bilder 432 shots
node render.cjs seg teil.mp4 1080 0 99999
ffmpeg -i teil.mp4 -i assets/mix.wav -c:v libx264 -crf 23 -c:a aac -b:a 192k -shortest renders/habibo-mercedes.mp4
```
