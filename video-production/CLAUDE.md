# video-production – Projektgedächtnis

**Ziel:** Vertikale deutsche Kurzfilme (9:16, 80–95 s) im Stil einer analysierten TikTok-Nacht-Heist-Serie, mit eigenen, besseren Geschichten und höherer Produktionsqualität.
Die Referenzserie ist eine Mitmach-Serie: Maskierte Crew, Auto-Fakten, A/B-Wahl der Zuschauer in den Kommentaren.
**Werkzeug:** Skill `.claude/skills/cinematic-video-director/` (Einstieg `SKILL.md`, Kurzanleitung `README.md`).

## Zuerst lesen
1. `style-bible/STYLE-BIBLE.md`: verbindlicher Look (Paletten, Typo, Kamera, Schnitt, Ton)
2. `analysis/storytelling/storytelling-analyse.md`: Formel, Hooks, 12 Regeln
3. `analysis/reports/VERGLEICH-ALLE-REFERENZEN.md`: gemessene Serienkonstanten und Korridore
4. `knowledge-base/LESSONS.md`: Fehler, die nicht wiederholt werden dürfen
5. `characters/CHARACTER-BIBLE.md`: Crew KUNO, SOL, MARA und Gegenspieler VANTEK

## Referenzen in einem Satz
- 9 Videos (8 Teile + Trailer), 576×1024, 30 fps, 75–95 s.
- 14–45 harte Schnitte (Median 26), statische Kamera plus langsame Push-ins, Nacht mit nassem Asphalt.
- Gesprochener Erzähler (≈ 149 WPM, Sprachanteil ≈ 54 %), dunkler D-Moll-Puls (≈ 162 BPM).
- Karaoke-Untertitel, A/B-Karte am Ende.

## Feste Entscheidungen
- **Kein Kopieren:** keine Referenzfiguren, Masken, Namen, Musik oder Stimmen. Unsere Serie heißt „PROTOTYP“ und spielt bei VANTEK.
- **Lokale Produktion:**
  - Bild: Blender Cycles CPU (`bpy`) → 2,5D-Post (`post.py`) → ffmpeg
  - Stimmen: Piper/Coqui
  - **Musik (Nutzer-Standard für jede Folge):** `assets/music/audio_music_4.mp3`, direkt danach `audio_music_5.mp3`, auf Videolänge geschnitten. Die Dateien stellt der Nutzer bereit, sie sind gitignored. Preset `audio-mixing.json → music.default_playlist`, Musik ≈ 10 dB unter der Sprache plus Ducking. Fehlen die Dateien, greift der prozedurale Fallback `music.py`.
  - SFX: prozedural, plus CC0
  - Bezahldienste (ElevenLabs, Higgsfield, Nixly, Video-KI) nur mit ausdrücklicher Freigabe des Nutzers.
- **Export:** 1080×1920, 30 fps, −14 LUFS / −1 dBTP. Die Referenz liegt bei −19 LUFS, wir mastern bewusst plattformgerecht.
- **Repo ist öffentlich:**
  - Referenzvideos, Frames und Audio sind gitignored und liegen unverändert in `references/original-videos/`. Sie sind nur lokal im Container und nicht im Repo.
  - Arbeitsdateien `**/work/` sind ebenfalls ausgeschlossen.
- **Stimmen:** Erzähler Piper `pavoque-low` (speed 0,93, `narrator_v3`). Masken: Coqui/Piper plus `mask_deep`/`mask_chrome`. Abnahme: Whisper-WER ≤ 0,10.

## Produktion starten
```bash
S=.claude/skills/cinematic-video-director/scripts; P=video-production/productions/episode-001
python3 $S/pipeline.py status $P
python3 $S/pipeline.py produce $P
```

## Stand
Der aktuelle Stand steht in `productions/*/quality-control/qa_report.md` und im Abschnitt „Offen“ unten.
- ✅ Referenzanalyse (technisch, Bild, Kamera, Audio, Stimmen, Story), Querschnitt, Style Bible, Presets
- ✅ GitHub-Recherche, installierte und getestete Tools (`documentation/github-research.md`, Abschnitt 4)
- ✅ Skill und Pipeline (15 Phasen, Caches), Selbsttests `tests/` (22 grün)
- ✅ 10 Ideen → 3 Konzepte → PROTOTYP (`stories/01-story-ideen.md`), Drehbuch, Storyboard, Prompts
- ✅ Episode 001 veröffentlicht (Umfrage: A 67 %)
- ✅ Episode 002 exportiert (Erzähler Phil, Namens-Labels, Endkarte mit Marke, Cover über `branding/cover/make_cover.py`)
- ✅ Episode 003 = neue Serie „DAS COLLIER“ Teil 1 (Gentleman-Dieb-Heist, gleiche Crew; Szenen `episode-003/scenes/ep3.py`; Cover mit Serientitel: `make_cover.py … "DAS COLLIER"`)

## Offen
- **Branding (seit Episode 002, aktiv):** Marken-Endkarte (`plan.json → final_choice.brand`), Cover (`branding/cover/make_cover.py`) und Upload-Paket in `branding/local/` (gitignored). Das Markenwort ist bewusst nicht im öffentlichen Repo, es steht im Claude-Code-Memory (Notiz „branding-ab-folge2“).
- DAS COLLIER Teil 2: Wahl aus den Kommentaren (A Panzerwagen überfallen / B im Tresor warten) abwarten. Schauplätze Tresor/Panzerwagen neu bauen, Rest aus `ep3.py` wiederverwenden.
- Offen aus Folge 2: Kontrast/Spitzlichter, weniger Push-ins (siehe LESSONS).
- Optional mit Freigabe: Bild→Video-KI auf unseren Plates.
