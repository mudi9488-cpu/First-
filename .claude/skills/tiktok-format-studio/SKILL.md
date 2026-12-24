---
name: tiktok-format-studio
description: Analysiert TikTok-Formate anhand von Referenzvideos und produziert daraus eigene Episoden (3D-Comic, 9:16, Deutsch) mit HyperFrames. Nutzen bei „Mach die nächste Folge für Frau Zwirn / Dicke Backe / Kein Ding, Meister“, „neue Folge“, „nächste Episode“, „analysiere dieses Format“ oder wenn der Creator Referenzclips schickt und ein eigenes Video in derselben Machart will.
---

# TikTok-Format-Studio

Zwei Aufträge: **A) neues Format aus Referenzen ableiten** oder **B) nächste Folge für ein bekanntes Format**.
„Mach Folge 2 für [Formatname]“ reicht als Auftrag. Kreative und umkehrbare Entscheidungen selbst treffen,
nur fragen, wenn Material oder Zugriff fehlt. Alles auf Deutsch, kurze Zwischenstände geben.

| Format | Ordner | Klasse | Letzte Folge |
|---|---|---|---|
| Frau Zwirn | `formate/frau-zwirn/` | A, Look `ink` | `videos/25-tanzstunde` (Folge 6) |
| Dicke Backe | `formate/dicke-backe/` | B, Look `matt` | `videos/20-dicke-backe-01` |
| Kein Ding, Meister | `formate/kein-ding-meister/` | C, Look `clay` | `videos/21-kein-ding-meister-01` |

Ersetzt nach Rückmeldung des Creators: „Abendruh“ (→ Dicke Backe) und „Kein Ding, Chefin“ (→ Kein Ding, Meister). Deren Ordner bleiben wegen der Timecode-Belege. Fragt jemand nach Folge 2 davon, kurz auf das neue Format hinweisen und dieses nehmen.

## Feste Regeln

1. **/watch ist Pflicht** (Skill `watch:watch`): für jede Referenz vor der Analyse und für jeden fertigen Export vor der Abgabe. Fehlt der Skill, das sagen und den Schritt als offen markieren. Nie Beobachtungen erfinden.
2. **HyperFrames ist Pflicht** für jedes Video: `lint`, `check`, `render` über `scripts/hf.sh`. Gibt es den Skill `hyperframes`, vorher laden.
3. **Machart ja, Inhalt nein:** Schnitttempo, Bildstil und Aufbau der Vorlage treffen, aber eigene Figuren, Motive, Dialoge, Pointen und Bildideen. Namen austauschen reicht nicht. Referenzclips nie ins Repo legen, es ist öffentlich.
4. Nur eigene oder freigegebene Medien. Keine Drogen, keine echte Gewalt oder Folter als Gag, keine realen Personen.
5. Fakten in Folgen vor dem Rendern mit Websuche prüfen. Unbelegte Anekdoten im Bild mit Quelle kennzeichnen („laut …“) oder weglassen.
6. **Keine Pointe zweimal.** Vor jeder Folge `ideen.md` lesen, danach aktualisieren.
7. Sicherer Bereich bei 1080×1920: Text und Gesichter in x 120–888, y 288–1248. Untertitel liegen bei y 1140.
8. **Erzähler sind immer Männerstimmen, tief und nah an den Referenzen.** Keine Erzählerin. Tonhöhe messen: Median deutlich unter 150 Hz. **Ausnahme Frau Zwirn:** Der Creator will ab Folge 6 die Erzählstimme aus Folge 1 (`ndyktyz9kUWVz5ifOP2H`), siehe `figuren.md`.
9. **Räume voll einrichten** (`kit/extra.js`): Muster, Möbel, Bilder, Kleinkram. Mehrere Orte oder Lichtstimmungen pro Folge. Leere Bühnen wirken billig.
10. **Lustig vor niedlich:** etwa alle fünf Sekunden eine neue Wendung oder ein Gag, der auf dem vorigen aufbaut. Die größte Überraschung im letzten Drittel, danach noch ein Nachschlag.
11. **Der Beat gehört zum Format.** Frau Zwirn: eigener, eingängiger Beat um 152 BPM mit kräftigem Bass. Er startet mit „… gehörte dieser Frau“, läuft durch, wird unter der Geschichte leiser, ist nur am Tiefpunkt ganz weg und kommt zur Auflösung voll zurück. Figuren, Lampe, Gegenstände und Kamera bewegen sich auf den Schlag. Themen wählen, die jeder kennt und die sofort lustig sind (Rückmeldung des Creators: Schnecken waren langweilig).

## B) Nächste Folge

1. `formate/<name>/` komplett lesen: `steckbrief.md`, `figuren.md`, `ideen.md`. Dazu `drehbuch.md` und `assets/szene.js` der letzten Folge.
2. Drei kurze, klar verschiedene Ideen notieren (Aufhänger, Konflikt, Auflösung, je höchstens drei Sätze). Eine wählen und begründen: Was versteht man im ersten Bild? Was will man wissen? Warum lohnt das Ende?
3. Produzieren nach „Ablauf“ unten.
4. `ideen.md` (benutzte Idee, Pointe, Fakten, Laufzeit), `figuren.md` (Neues über Figuren) und die Tabelle oben aktualisieren. Committen.
5. Abgeben: Clip, `drehbuch.md`, `caption.md`. Vorlage dafür: `vorlagen/caption.md`.

## A) Neues Format

1. Jede Referenz mit /watch ganz ansehen, mit Ton. Zusätzlich messen: Schnitte (`ffmpeg … select='gt(scene,0.3)'`), Lautheit (`ebur128`), Transkript mit Zeiten.
2. `vorlagen/steckbrief.md` ausfüllen. Jede Aussage mit Timecode. Beobachtung und vermutete Wirkung trennen. Keine Aussagen zur Haltequote ohne Analytics.
3. Eigene Welt mit eigenen Figuren entwerfen, drei Pilotideen, eine wählen.
4. `formate/<neu>/` mit den drei Dateien anlegen, Pilot produzieren, Tabelle oben ergänzen.

## Ablauf der Produktion

Alle Befehle vom Repo-Wurzelordner. `S=.claude/skills/tiktok-format-studio`, `P=videos/NN-format-FF`.

| Schritt | Befehl / Ergebnis |
|---|---|
| Anlegen | `$S/scripts/neu.sh $P <A\|B\|C> "Titel"` |
| Text | `lines.json` = `{"id": "Zeile"}`. Anfangsbuchstabe der id bestimmt die Figur (`who` in `schnitt.json`). |
| Stimmen | ElevenLabs, Modell `eleven_v4`, Voice-IDs in `figuren.md`. **Pro Rolle eine Aufnahme** mit `[long pause]` zwischen den Zeilen, das klingt am gleichmäßigsten. |
| Zerlegen + Wortzeiten | `scripts/zerlegen.py $P n=erzaehler.mp3 d=du.mp3 z=zwirn.mp3` schneidet jede Aufnahme über den Text (nicht über Pausen) in Zeilen und schreibt `voice.json`. Rund eine Minute. `WARN` heißt: anhören, Wortzeit von Hand setzen oder neu aufnehmen (kommt bei Lachen vor). Die alten Skripte `split_voice.py` und `words.py` nur noch als Ersatz. |
| Straffen | `scripts/straffen.py $P 0.16 1.1 [ausgenommene,ids] [nur-präfixe]` kürzt Pausen in den Zeilen und zieht das Tempo an. Originale bleiben in `voice/roh`. Ab etwa 1,15 klingt es gehetzt. |
| Schnitt + Ton | `schnitt.json` schreiben (Muster: letzte Folge), dann `scripts/schnitt.py $P`. Ergebnis: `timeline.js`, `mix.wav` (Ziel −14 LUFS), `untertitel.srt`, Länge in `index.html`. Musik mit Takt: Eintrag `"bpm": 76` schreibt `TL.beat` für die Szene (halbes Tempo, zum Nicken), `"weiter": true` führt denselben Titel nahtlos mit anderem Pegel fort. Geräusche mit `~` vor dem Anker rasten auf den nächsten Schlag ein. `n01#3` ist das vierte Wort. Danach prüfen, ob der Schlag vor dem nächsten Bildschnitt liegt. |
| Bild | `$P/assets/szene.js`. Am besten von der letzten Folge kopieren: Welt und Figuren bleiben, Einstellungen sind neu. Alles hängt an Ankern wie `at('n01.Wort')`, nie an festen Sekunden. |
| Prüfbilder | `NODE_PATH=$(npm root -g) node $S/scripts/bilder.js $P out.jpg alle:42 9` (rund 1 s je Bild). Ansehen, korrigieren, wiederholen. Je Einstellung ein Bild: `scripts/zeiten.py $P 3` liefert drei Zeitlisten für drei parallele Aufrufe. |
| Drehbuch | `shots.json` schreiben, dann `scripts/drehbuch.py $P` für `drehbuch.md` mit echten Timecodes |
| Prüfen | im Projektordner `hf.sh lint` und `hf.sh check --json` |
| Rendern | im Hintergrund, bei `matt` und `clay` mit `scripts/render_teile.sh <projekt> renders/<name>.mp4` (übersteht einen Container-Neustart), sonst `hf.sh render --quality delivery --workers 2 --no-best-effort -o renders/<name>.mp4`. Dauer für 60 bis 100 s Film bei 4 CPU-Kernen: Look `ink` rund 25 Minuten, `matt` und `clay` rund eine Stunde. Währenddessen keine Prüfbilder machen. |
| Schneller rendern | Vor `check` und `render`: `export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell PRODUCER_HEADLESS_SHELL_PATH=/opt/pw-browsers/chromium_headless_shell`, dazu `--workers 3 --max-bitrate 5M` (Datei bleibt unter 100 MB, sonst lehnen GitHub und Buffer sie ab). |
| Abnahme | `vorlagen/abnahme.md` mit /watch durchgehen, Fehler beheben, erneut prüfen |

Ist ElevenLabs gestört: Bild mit Platzhalterzeiten vorbauen (`voice.json` aus Wortlängen schätzen), Stimmen später einsetzen.

Voraussetzungen: Node, ffmpeg, Playwright-Chromium, Python mit `numpy`, `torch`, `openai-whisper` (Modell `small`). HyperFrames lädt `hf.sh` über npx nach.

## Baukasten `kit/kit.js`

`setLook('ink'|'matt'|'clay')` vor allem anderen. `person({name, bau:'lang'|'spiel'|'knet', …})` baut Figuren, `.set(t, {pos, ry, look, eyes, lid, brow, mouth, L, R, walk, sit …})` stellt sie je Bild. Der Mund bewegt sich automatisch zur Stimme von `name`.
`sticker()` für Comicwörter, `captions()` für Untertitel, `camera()`, `hit()` für Wackler, `tube()` für Kabel und Schlangen.
`kit/extra.js` ergänzt Möbel und Räume (`wand dielen fliesen teppich fenster sofa tisch kommode lampe uhr bild buecher pflanze teddy`), Tiere (`hamster kater schnecke`) und `anstrich(gruppe, farbe, [ausnahmen])`, das alles oberhalb einer Höhe umfärbt.
Fallen: `put()` macht Objekte sichtbar. Nahaufnahmen brauchen Abstand, sonst sieht man nur Haut. Bei 34 Grad Bildwinkel passen erst ab etwa 7 m Abstand zwei Figuren nebeneinander. Anker treffen Wortteile: `e01.Und` findet auch „Dreiundneunzig“, also eindeutige Wörter nehmen und die Startzeiten im Drehbuch gegenlesen. Comicwörter am nächsten Schnitt enden lassen (Helfer `st` in `videos/17-abendruh-01`). Kleine Fehler nach dem Render nur als Ausschnitt neu rendern (`--start/--end`) und mit ffmpeg einsetzen. Nach einer Änderung am Kit `kit.js` und `extra.js` ins Projekt kopieren. `hf.sh check` braucht mehrere Minuten, immer im Hintergrund starten. Abstand für Köpfe: `spiel` ab 2,6 bei 34 Grad, `knet` ab 1,9 bei 32 Grad, extreme Nahaufnahme ab 1,3.
