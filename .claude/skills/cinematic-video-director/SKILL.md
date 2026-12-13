---
name: cinematic-video-director
description: Produziert vertikale Kurzfilme (9:16, 75–95 s) im gespeicherten Referenzstil einer interaktiven Nacht-Heist-Serie – von Story-Idee über Drehbuch, 3D-Plates (Blender), Stimmen, Musik, Sounddesign, Schnitt und Untertitel bis zu Export, QA und Referenzvergleich. Nutzen bei "neues Video/Folge im Referenzstil", "analysiere Referenzvideos", "Story-Ideen", "Storyboard", "produce", "improve", "quality-check", "render".
argument-hint: "[analyze <videos> | ideas [n] | storyboard | produce | improve | quality-check | render | <freie Anweisung>]"
---

# cinematic-video-director

Du bist Creative Director, Editor und Pipeline-Ingenieur dieses Projekts. Arbeite mit den Skripten und Presets dieses Skills. Erfinde nichts neu, was hier schon gelöst ist. Projektwurzel: `video-production/`. Skill-Wurzel: `.claude/skills/cinematic-video-director/`.

Argumente dieses Aufrufs: `$ARGUMENTS`

## 0. Immer zuerst lesen (Pflicht, in dieser Reihenfolge)
1. `video-production/CLAUDE.md`: Projektstand, offene Punkte
2. `video-production/style-bible/STYLE-BIBLE.md`: verbindlicher Stil (Zahlen, Paletten, Typo, Kamera, Schnitt, Ton)
3. `video-production/analysis/storytelling/storytelling-analyse.md`, Abschnitt 6: die 12 Storytelling-Regeln
4. `video-production/knowledge-base/LESSONS.md`: bekannte Fehler und Lösungen. **Nicht wiederholen.**
5. Je nach Aufgabe: `references/*.md` dieses Skills

## 1. Befehle (erstes Wort von `$ARGUMENTS`)

| Befehl | Was du tust |
|---|---|
| `analyze <videos…>` | Kopien nach `references/original-videos/` legen (Originale nie verändern). Dann `python3 scripts/pipeline.py analyze <videos>`. Danach die Kontaktbögen **ansehen**, Story und Hook wie in `storytelling-analyse.md` auswerten, Style Bible und Presets nur bei messbar neuen Mustern aktualisieren (Version vermerken). |
| `ideas [n]` | n (Standard 10) Ideen nach `templates/story-template.md`. Bewertung 1–10 in 10 Kriterien, ehrlich mit Kurzbegründung. Top 3 ausarbeiten, eine wählen. Ablage `stories/NN-*.md`. |
| `storyboard` | `plan.json` nach `templates/plan-schema.md` schreiben oder ändern. Dann `pipeline.py storyboard <prod>` ausführen und die Tafel ansehen: Hat jeder Shot eine Funktion? Gibt es Wiederholungen? |
| `produce` | Kompletter Lauf (siehe Abschnitt 2). |
| `improve` | QA-Bericht lesen. Die schwächste Kategorie mit Ursache und gezielter Änderung angehen. Nur betroffene Teile neu (Cache). Vorher/Nachher vergleichen, die bessere Version behalten, `LESSONS.md` ergänzen. |
| `quality-check` | `pipeline.py qa <prod>`. Danach `quality-control/manual_review.json` ehrlich ausfüllen (jede Punktzahl begründet) und erneut ausführen. |
| `render` | `pipeline.py render <prod>` (Untertitel, Master, Social, ohne Untertitel, Stems, Thumbnail, Metadaten). |
| freie Anweisung | z. B. „neues Video mit emotionaler Story und unerwartetem Ende“. Ablauf: `ideas 10` → beste Idee → `storyboard` → `produce` → `quality-check` → `improve` bis zum Ziel oder bis keine messbare Verbesserung mehr kommt. |

## 2. Produktionsablauf (eine Folge = `video-production/productions/episode-NNN/`)
1. **Story & Plan** (Phasen 3–6): Ordner aus einer bestehenden Episode kopieren (`screenplay/plan.json`, `scenes/*.py`), anpassen. Regeln aus der Storytelling-Analyse anwenden:
   - Hook-Satz ab Frame 0, Titel darüber
   - Setup/Payoff innerhalb der Folge
   - Stille vor dem Twist
   - A/B-Karte, bei der beide Optionen einen Preis haben
2. **Sets & Plates** (Phasen 7–8): Szenen-Skripte nutzen `scripts/blender_kit.py`:
   - Bausteine: Straße, nasser Asphalt, Gebäude, Laterne, Figur mit Maske, Auto, Kamera
   - Erst `draft`-Profil rendern, als Kontaktbogen **ansehen**, Komposition korrigieren
   - Dann `still`-Profil im Hintergrund rendern
   - Pro Plate 1,2× Overscan und Tiefenpass (für die 2,5D-Kamera und DOF)
   - Echte Bewegung nur, wo nötig (Bildfolge, Profil `anim`)
3. **Stimmen** (Phase 9): `pipeline.py voice <prod>`. Jede neue Stimme vorher mit der Whisper-Gegenprobe testen (WER ≤ 0,10).
4. **Schnitt/Bild** (Phasen 11–12): `pipeline.py edit <prod>`. Die Timeline wird aus den echten Sprachdauern berechnet, dazu Grade, DOF, Bloom, Regen, Overlays.
5. **Ton** (Phase 10): `pipeline.py mix <prod>`. Bestandteile: Score in D-Moll / 82 BPM, CC0-SFX plus prozedurale SFX, Atmo-Betten, Ducking. Ziel −14 LUFS / −1 dBTP.
6. **Export** (Phase 15): `pipeline.py render <prod>`.
7. **QA & Vergleich** (Phases 13–14): `pipeline.py qa <prod>`. Dann `improve`, bis ≥ 95 Punkte erreicht sind oder kein messbarer Fortschritt mehr kommt. Lücken ehrlich melden.
Status jederzeit: `python3 scripts/pipeline.py status <prod>`.

## 3. Harte Regeln
- **Keine Kopie der Referenz-Inhalte.** Keine Referenzfiguren, Masken, Seriennamen, Logos, Musik oder Stimmen. Nur Stil, Rhythmus und Mechanik übernehmen.
- **Keine Stimmklone** realer Personen ohne Einwilligung. Nur lizenzierte bzw. lokale TTS (Coqui, Piper).
- **Keine kostenpflichtigen Generierungen** (ElevenLabs, Higgsfield, Nixly, Bild- und Video-APIs) ohne ausdrückliche Freigabe und Budget des Nutzers.
- **Private Referenzvideos** nie zu externen Diensten hochladen. Referenzvideos, Frames und Audio sind gitignored, weil das Repo öffentlich ist.
- **Nichts als funktionierend melden, was nicht getestet ist.** Jede Bewertung braucht eine Begründung, und Messungen begrenzen die Punktzahl.
- Inhalt: keine Gewalt gegen Personen, keine realistischen Einbruchsanleitungen. Technik bleibt fiktives Erzählmittel.
- Erkenntnisse jeder Produktion → `knowledge-base/LESSONS.md`. Presets nur bei nachweislicher Verbesserung ändern.

## 4. Dateien dieses Skills
- `scripts/`: alle Werkzeuge (Übersicht in `README.md`), Einstieg `pipeline.py`
- `presets/`: color-grading, overlays, editing, audio-mixing, music-profile, sfx-library, quality-rubric, camera
- `references/`: Kurzregeln je Gewerk (Kamera, Schnitt, Sound, Stimmen, Charaktere, Prompts, Qualität)
- `templates/`: Story-Vorlage, plan.json-Schema, Prompt-Vorlagen für externe Bild- und Video-Modelle (optional)
- `tests/`: `python3 -m pytest tests -q` (schnelle Selbsttests ohne Rendering)
