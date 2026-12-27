# Habibo the Turtle – „De Door Is Oben“

Zweite Folge mit Habibo (9:16, 1080×1920, 30 fps, rund 75 Sekunden). Er will durch die offene Haustür abhauen,
hält sich für rasend schnell und steht am Ende immer noch auf der Fußmatte.

## Aufbau
1. **Nachbau:** Beleidigt, Push-in, Tür von hinten, Blick links/rechts, Lauf von der Seite, frontal, Panzer, „FREEDOM!“,
   Stille, Ruf, Kamerafahrt nach oben auf die Fußmatte. Reihenfolge, Kamera und Pausen folgen der Vorlage.
2. **Einbildung:** Kamel überholt, Palmen, Sonne, „3 HOURS LATER“, Dubai.
3. **Auflösung:** Spielzeugkamel, Topfpflanze, Lampe, Mamas Parfüm, danach Mama und Mahmoud auf dem Kamel.

## Dateien
- `src/film.js` Regie (Einstellungen, Schauspiel, Untertitel), `src/door.js` Kulisse
- Figuren, Engine, Schrift und Effekte kommen aus `../16-habibo-turtle`
- `audio.py` schneidet die Aufnahmen, mischt Musik und Effekte, schreibt `src/timing.json`
- `assets/voice` Aufnahmen: Habibo = Rami, Mama = Hoda (ElevenLabs). Slang steht im Prompt in arabischer Schrift,
  damit er echt ausgesprochen wird
- `src/lalezar-arabic.woff2` Schrift der Fußmatte (OFL, siehe `Lalezar-OFL.txt`)

## Bauen
```
python3 audio.py
node render.cjs stills /tmp/bilder 432 shots        # Kontaktbilder
node render.cjs seg teil.mp4 1080 0 99999           # Bildspur
ffmpeg -i teil.mp4 -i assets/mix.wav -c:v libx264 -crf 21 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest renders/habibo-door.mp4
```
