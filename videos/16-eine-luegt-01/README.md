# EINE LÜGT · Teil 1 – Die Babysitterin (POV-Toon-Look)

Format: 1080 × 1920, 30 fps, H.264 + AAC · Länge 97 s · Look nach den Referenzen: gezeichnete 3D-Welt mit Konturen aus der Ich-Perspektive,
Hand mit Handy, rotes Titelschild, Puls-HUD (wie der Tacho), schwarze Nachrichtenkarten mit gelbem Tag, umrandete Untertitel,
Umfrage-Wegweiser **ganz am Ende**.

Die erste Fassung im Messenger-Look (52 s) liegt unverändert in `v1/`.

## Dateien
| Datei | Inhalt |
|---|---|
| `renders/eine-luegt-01.mp4` | fertiges Video, Untertitel eingebrannt |
| `renders/eine-luegt-01.srt` | Untertitel separat |
| `index.html` | Three.js-Wohnung + Overlays; `window.seek(t)` zeigt jede Sekunde. Vorschau: `node scripts/serve.js`, dann `http://127.0.0.1:8123/?t=40` oder `?play` |
| `timeline.js` | Stimmen-Einsätze, Nachrichten, Puls-Kurve, Geräusche |
| `assets/voice2/` | gewählte Takes; `takes/` alle Varianten; `words.json` Wort-Zeiten für Untertitel |
| `scripts/` | `sfx.py` Geräusche, `words.py` Wort-Zeiten, `mix.py` Mischung + SRT, `render.js` Render, `stills.js` Kontrollbilder |
| `build.sh` | alles in einem Durchlauf |

Stimmen (ElevenLabs eleven_v4): Merle „Elena“, Sandra „Sabine“, Mats „Quirky – animated characters“.

## Story-Logik
- Sandras Tasche mit Handy und Schlüssel wurde im Kino geklaut. „Sandra 🏠“ schreibt ab 21:49 der Dieb.
- Hinweis (fair, 6–11,6 s groß im Bild und gesprochen): Zettel „ERDNUSS-ALLERGIE!!“. Nachricht 3 rät zum Erdnussbutter-Toast.
- Die Kuscheltier-Frage beweist nichts: „grüner Dino“ steht auf dem Zettel, und dessen Foto ist auf Sandras (geklautem) Handy.
- Cliffhanger: Mats sieht jemanden im Garten. Die Gestalt an der Gartentür hält einen Schlüssel.
- Auflösung für Teil 2: Die Frau vor der Haustür ist die echte Sandra. Teil 2 beginnt mit „IHR HABT GEWÄHLT“.

## Ablauf
| Zeit | Bild | Ton |
|---|---|---|
| 0–4,6 | Flur POV, Titelschild „EINE LÜGT / TEIL 1“, Hook-Text, Puls 72 | „Ich pass auf Mats auf. Seine Mama ist im Kino.“ |
| 4,6–11,7 | Gang in die Küche, Zettel am Kühlschrank groß | „Erdnussallergie. Notfallspritze, Schublade links. Okay.“ |
| 11,8–19,3 | Whip-Pan zu Mats in der Kinderzimmertür | Mats / Merle Dialog |
| 19,4–32,6 | Nachrichten 1–3 von „Sandra 🏠“ als Karten | Merle liest vor |
| 32,4–36,9 | Mats: „Toast? Ich hab Hunger!“, Blick zum Kühlschrank | – |
| 37,0–63,5 | Klingel, Silhouette hinter Milchglas, Dialog durch die Tür, Puls bis 134 | Sandra gedämpft |
| 64–78 | Kuscheltier-Frage, Foto des Zettels auf dem Handy | „Das steht auf dem Zettel …“ |
| 78–84 | Nachricht 4 „Bin in 2 Min da. NICHT aufmachen!!“ | „… Eine von euch lügt.“ |
| 84–89,9 | Mats: „da ist jemand im Garten“, Whip-Pan 180°, Zoom auf Gestalt mit Schlüssel | Schlag |
| 90–97 | Umfrage: „WAS WÜRDEST DU TUN?“ TÜR AUFMACHEN / ZU LASSEN, „Schreib AUF oder ZU 👇“, „TEIL 1“ | Herzschlag |
