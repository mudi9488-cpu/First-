# cinematic-video-director – Kurzanleitung

Projektlokaler Claude-Code-Skill. Er produziert vertikale Kurzfilme im Stil der analysierten Referenzserie: Nacht-Heist, Masken-Crew, Auto-Fakten, A/B-Mitmach-Ende.
Alles läuft **lokal und kostenlos**: Blender/Cycles auf der CPU, Piper/Coqui-TTS, prozedurale Musik und SFX, ffmpeg.

## Starten (in Claude Code)

```
/cinematic-video-director Erstelle ein neues Video mit einer emotionalen Story und überraschendem Ende.
/cinematic-video-director analyze pfad/zu/neuen-referenzen/*.mp4
/cinematic-video-director ideas 10
/cinematic-video-director storyboard
/cinematic-video-director produce
/cinematic-video-director quality-check
/cinematic-video-director improve
/cinematic-video-director render
```

## Direkt per Kommandozeile

```bash
S=.claude/skills/cinematic-video-director/scripts
P=video-production/productions/episode-001
python3 $S/pipeline.py status  $P      # was ist fertig / veraltet
python3 $S/pipeline.py plates  $P      # 3D-Plates (lange: ~3–5 min je Plate auf 4 CPU)
python3 $S/pipeline.py produce $P      # Stimmen → Timeline+Bild → Storyboard → Mix → Export → Vergleich+QA
python3 $S/pipeline.py prompts $P --model kling   # optionale Prompts für externe Video-KI
python3 -m pytest .claude/skills/cinematic-video-director/tests -q
```

## Architektur (15 Phasen)

| Phase | Werkzeug | Ergebnis |
|---|---|---|
| 1 Referenzanalyse | `detect_scenes`, `extract_frames`, `analyze_colors`, `analyze_motion`, `transcribe_audio`, `analyze_audio`, `analyze_voices`, `report_reference` | `analysis/**` |
| 2 Stildefinition | `style_palettes`, `compare_references`, `match_font` | Style Bible, Paletten, Querschnitt |
| 3–4 Story + Drehbuch | Claude + `templates/story-template.md`, `generate_storyboard` | `stories/`, `screenplay/drehbuch.md` |
| 5 Charaktere | `blender_kit.figure`, `characters/character_sheet.py` | Character Bible + Sheets |
| 6 Storyboard | `generate_storyboard` | `storyboard/storyboard.jpg` |
| 7–8 Bild/Animation | `scenes/*.py` + `blender_kit` (Cycles), `post.py` (2,5D-Kamera, DOF, Bloom, Grain) | `scenes/plates/` |
| 9 Sprache | `generate_voice` (+ Whisper-WER in `timeline`) | `audio/voice/` |
| 10 Musik + Sound | `music.py`, `sound_design.py`, `mix_audio.py` | Stems, `mix.wav` |
| 11 Schnitt | `timeline.py`, `render_video.py` | `edit/timeline.json`, `edit/picture.mp4` |
| 12 Farbe | `presets/color-grading.json` in `render_video` | – |
| 13 QA | `compare_reference.py`, `quality_check.py` | `quality-control/` |
| 14 Verbesserung | Befehl `improve` + Hash-Caches (nur Geändertes wird neu gebaut) | `knowledge-base/LESSONS.md` |
| 15 Export | `render_final.py` | Master, Social, ohne Untertitel, SRT, Stems, Thumbnail, Metadaten |

**Caching und Wiederaufnahme:**
- Stimmen werden per Hash aus Text, Stimme und FX gecacht.
- Shots werden per Hash aus Spec, Kamera, Plate-mtime und Code-Version gecacht (`edit/shots/cache.json`).
- Whisper-Ergebnisse werden per Hash gecacht (`edit/words.json`).
- Jede Phase ist einzeln wiederholbar. Das Log liegt in `<prod>/logs/pipeline.log`.

## Externe Dienste
Optional, nur mit Freigabe. Schlüssel kommen in `.env` (siehe `.env.example`), nie in den Code.
Mögliche Upgrade-Pfade:
- ElevenLabs-Stimmen
- Bild→Video-Modelle mit unseren Plates als Start-Frame (`generate_prompts.py`)
- Musikmodelle (`templates/music-prompt.md`)

## Lizenzen der Assets
- Auto „CarConcept“: CC-BY 4.0 (Eric Chadwick / Darmstadt Graphics Group). Namensnennung in den Export-Metadaten.
- SFX: wyzowl/sfx-kit, CC0.
- Schriften: Cinzel, Lato, Rajdhani, Share Tech Mono (SIL OFL).
- TTS: Piper-Stimmen pavoque/karlsson, Coqui thorsten/css10 (Lizenzen siehe Modellkarten). Keine Stimmklone realer Personen.
