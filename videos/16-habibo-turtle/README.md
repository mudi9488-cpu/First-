# 16 – Habibo the Turtle: „Same Brice“

Hochformat 1080×1920, 30 fps, ca. 52 s. Low-Poly-3D-Comedy: Schildkröte Habibo (Schemagh, Agal, Schnurrbart) spricht Englisch mit arabischem Akzent und verhandelt mit einer Selbstbedienungskasse.

| Datei | Inhalt |
|---|---|
| `audio.py` | Zeilen, Pausen, Effekte, Mischung → `assets/mix.wav` + `src/timing.json` |
| `src/turtle.js` | Figur mit Gesichts-Rig (Mienen in `FACE`, Mund, Brauen, Schnurrbart, Kopftuch) |
| `src/sets.js` | Majlis, Dorf mit Kamel, Supermarkt mit Kasse, Requisiten |
| `src/film.js` | Regie: 41 Einstellungen, Schauspiel, Kamera, Untertitel |
| `src/engine.js` | Renderer mit Tiefenunschärfe |
| `render.cjs` | Einzelbilder oder Videosegmente über Headless-Chromium |

## Bauen

```bash
python3 audio.py                                   # numpy, librosa, soundfile, ffmpeg mit rubberband
node render.cjs stills /tmp/bilder 432 shots       # ein Testbild pro Einstellung
node render.cjs seg teil.mp4 1080 0 99999          # ganzer Film ohne Ton
ffmpeg -i teil.mp4 -i assets/mix.wav -c:v libx264 -crf 18 -c:a aac -b:a 192k -shortest renders/habibo-same-brice.mp4
```

Neue Folge: Zeilen in `audio.py` (`L`) und Einstellungen in `src/film.js` (`SHOTS`) austauschen; Figur und Kulissen bleiben.

Stimmen (ElevenLabs, Modell `eleven_v4`, Regieanweisung `[strong Arabic accent]`): Habibo = „Habibo - Grumpy Bazaar Uncle“ (eigens entworfen, liegt in der Stimmbibliothek des ElevenLabs-Kontos), Mahmoud = „Adil“, Kasse = „Carolyn“. Schrift: Montserrat (OFL). three.js 0.180 (MIT).
