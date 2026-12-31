# Habibo – „De Lamborghini“ (Folge 4)

Habibo nimmt Mamas Dampfbügeleisen als „Lamborghini“: Bügelbrett = Autobahn, LINEN = Turbogang, Sitzheizung = Problem.
85 Sekunden, 1080×1920, Englisch mit arabischem Akzent, Untertitel im Bild.

- `audio.py` – Sprachaufnahmen schneiden, Effekte synthetisieren, Beat aus Folge 3 einsetzen, mischen; schreibt `assets/mix.wav` und `src/timing.json`
- `src/laundry.js` – Kulisse: Bügelbrett, Regler, Kleid mit Brandloch, Shibshib, Wäscheleine, Deckenventilator (baut auf `../18-habibo-mercedes/src/garage.js` auf)
- `src/film.js` – Regie: 67 Einstellungen, alle an Zeilen-IDs aus `timing.json` gebunden
- `render.cjs` – Standbilder oder Videosegmente rendern

Rendern: `python3 audio.py`, dann `node render.cjs seg teil.mp4 1080 0 99999` und mit `ffmpeg` Bild und `assets/mix.wav` zusammenführen.
Fertiges Video: `renders/habibo-lamborghini.mp4`
