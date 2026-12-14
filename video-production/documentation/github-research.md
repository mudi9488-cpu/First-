# GitHub-Recherche: Open-Source-Tools für die Krimi/Heist-Shorts-Pipeline

Stand: 2026-12-13. Ziel: 9:16, 1080x1920, 30 fps, deutsche animierte Mini-Serie (Nacht-Stadt im 3D-Game-Engine-Look, HUD-Overlays, deutsche Stimmen, dunkle Musik, Whooshes/Impacts).
Umgebung: Linux, 4 CPU, 15 GB RAM, **keine GPU**, Netz nur Allowlist (GitHub, PyPI, npm, *.googleapis.com, openaipublic.azureedge.net, *.ubuntu.com, ghcr.io, Docker Hub). huggingface.co **nicht** erreichbar.

## Methode und Grenzen
- `gh api repos/...` wird für nicht an die Session angehängte Repos mit **403** abgelehnt. Metadaten kamen daher über `search/repositories` (Sterne, letzter Push, Lizenz), Inhalte über `raw.githubusercontent.com` (README, LICENSE, Code-Dateien).
- Nichts wurde geklont, installiert oder ausgeführt. **Verifiziert** heißt hier nur: Datei/URL gelesen bzw. HTTP-HEAD = 200. Ob etwas tatsächlich läuft, ist **nicht** verifiziert.
- Sterne sind nur ein Signal. Mehrere neue Repos (z. B. OpenMontage 87k, ffmpeg-skill 16k, video-shotcraft 27k) haben auffällig hohe Zahlen für ihr Alter: **unverifiziert/mit Vorsicht**.
- Erreichbarkeits-Checks (HEAD): GitHub-Release-Downloads 200, openaipublic.azureedge.net 200, files.pythonhosted.org (bpy-Wheel) 200, packages.ubuntu.com 200. Geblockt (Proxy 403): huggingface.co, download.blender.org, dl.fbaipublicfiles.com.

## 1. Kernwerkzeuge (explizit angefragt)

| Projekt | Sterne | Letzter Push | Lizenz | Was | CPU-only | Modelle von erreichbarem Host? | Kommerziell | Aufwand | Urteil |
|---|---|---|---|---|---|---|---|---|---|
| [remotion-dev/remotion](https://github.com/remotion-dev/remotion) | 79k | 2026-12-13 | Remotion License (source-available) | Videos mit React rendern | ja (Chrome headless) | npm ja; Chrome-Headless-Shell wird laut Doku von storage.googleapis.com geladen (*unverifiziert*) | frei für Einzelpersonen / Firmen ≤3 MA; sonst Company-License | mittel | **USE NOW** – Rückgrat für Titelkarten, Untertitel, HUD, A/B-Karten, Schnitt |
| [remotion-dev/skills](https://github.com/remotion-dev/skills) | 9k | 2026-12-07 | keine Lizenzdatei gefunden | Offizielle Agent-Skills (`/remotion-best-practices`, `-create`, `-render`, `-studio`, `-elements`, `-maps`, `-markup`) | – | npm/GitHub | Lizenz unklar (nur eigene Nutzung) | gering | **USE NOW** – `npx remotion skills add` |
| [anthropics/skills](https://github.com/anthropics/skills) | 208k | 2026-12-04 | Apache-2.0 (laut README, je Skill) | Beispiel-Skills; kein Video-Skill (nur algorithmic-art, slack-gif-creator, skill-creator …) | – | – | ja | gering | **SKIP** für Video; nur `skill-creator` als Vorlage nützlich |
| [ahujasid/blender-mcp](https://github.com/ahujasid/mcp-for-blender) (jetzt `mcp-for-blender`) | 39k | 2026-12-08 | GPL-3.0 | MCP-Server + Blender-Addon, LLM steuert Blender | Addon startet beim Öffnen der Blender-GUI; Headless-Betrieb nicht dokumentiert | PyPI ja; Poly Haven/Hyper3D/Sketchfab-Assets nicht auf Allowlist | ja (GPL) | hoch | **USE LATER** – für Batch-Pipeline ist direktes `bpy`-Skript einfacher |
| [Breakthrough/PySceneDetect](https://github.com/Breakthrough/PySceneDetect) | 5.8k | 2026-12-05 | BSD-3 | Schnitt-/Szenenerkennung (OpenCV) | ja | PyPI `scenedetect` 0.7.4, keine Modelle | ja | gering | **USE NOW** – Referenzvideos in Shots zerlegen, Schnitt-Rhythmus messen |
| [openai/whisper](https://github.com/openai/whisper) | 115k | 2026-08-31 | MIT | ASR inkl. Deutsch, Wort-Timestamps | ja (small/base ok, large langsam) | ja: openaipublic.azureedge.net (base.pt HEAD 200) | ja | gering | **USE NOW** – Untertitel-Timing / QA der TTS |
| [m-bain/whisperX](https://github.com/m-bain/whisperX) | 27k | 2026-11-21 | BSD-2 | Whisper + Alignment + Diarisierung | ja (`--device cpu --compute_type int8`) | **nein**: faster-whisper-Modelle + pyannote von HF; DE-Alignment über torchaudio-Pipelines (Host nicht auf Allowlist) | ja (Modelle je eigene Lizenz) | mittel | **SKIP** hier – openai/whisper reicht |
| [facebookresearch/demucs](https://github.com/facebookresearch/demucs) | 10k | 2024-04 (**archiviert**) | MIT | Stem-Trennung | ja, langsam | **nein**: Gewichte auf dl.fbaipublicfiles.com (geblockt) | ja | mittel | **SKIP** |
| [adefossez/demucs](https://github.com/adefossez/demucs) | ? (nicht in Suche) | ? | MIT | „offiziell gepflegter“ Fork, laut README kaum aktiv | ja | gleiche Gewichts-Hosts (*unverifiziert*) | ja | mittel | **SKIP** – nur nötig, wenn Fremdmusik zerlegt werden soll |
| [librosa/librosa](https://github.com/librosa/librosa) | 10k | 2026-12-12 | ISC | Audio-Analyse: Beats, Onsets, RMS | ja | PyPI 1.0.1, keine Modelle | ja | gering | **USE NOW** – Schnitte auf Beats, Ducking, Pegel |
| [hexgrad/kokoro](https://github.com/hexgrad/kokoro) | 11k | 2025-08-06 | Apache-2.0 | 82M-TTS | ja | **nein**: Gewichte auf HF | ja | – | **SKIP** – **kein Deutsch** (LANG_CODES in `pipeline.py`: en-US/GB, es, fr, hi, it, pt-br, ja, zh) |
| [resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox) | 29k | 2026-11-04 | MIT | TTS + Voice-Cloning; Multilingual V3 (500M) mit **Deutsch** | Nano (110M, nur Englisch) läuft laut README auf CPU; Multilingual auf CPU sehr langsam (*unverifiziert*) | **nein**: Gewichte auf HF | ja, aber jede Ausgabe trägt PerTh-Wasserzeichen | mittel | **USE LATER WITH GPU** – beste offene Option für ausdrucksstarke DE-Figurenstimmen |
| [rhasspy/piper](https://github.com/rhasspy/piper) | 11k | 2025-08 (**archiviert**) | MIT | Altes Piper | ja | GitHub-Release `v0.0.2` hat DE-Stimmen (siehe 3b) | je Stimme | gering | nur als **Quelle für Stimm-Dateien** |
| [OHF-Voice/piper1-gpl](https://github.com/OHF-Voice/piper1-gpl) | 6.6k | 2026-12-12 | GPL-3.0 | Aktuelles Piper, `pip install piper-tts` (1.9.1) | ja, schneller als Echtzeit | Engine via PyPI ja; offizieller Stimmen-Download aber **HF** | Engine GPL; Stimmen je MODEL_CARD | gering | **USE NOW** – Erzähler-/Sprecher-TTS (Qualität mittel, wenig Emotion) |
| [coqui-ai/TTS](https://github.com/coqui-ai/TTS) | 46k | 2024-08-16 (verwaist) | MPL-2.0 | TTS-Toolkit | – | – | – | – | **SKIP** – Fork nutzen |
| [idiap/coqui-ai-TTS](https://github.com/idiap/coqui-ai-TTS) | ? (Suche lieferte nichts) | PyPI `coqui-tts` 0.28.0 vom 2026-10-19 | MPL-2.0 | gepflegter Coqui-Fork | ja (VITS) | **teilweise**: `de/thorsten/vits`, `de/thorsten/tacotron2-DDC`, `de/css10/vits-neon` laut `.models.json` auf GitHub-Releases; XTTS-v2 auf HF | thorsten: Apache-2.0; css10: BSD-3; **XTTS: CPML (nicht kommerziell)** | mittel | **USE NOW (Option)** – zweite DE-Stimme (Thorsten VITS) |
| [xinntao/Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) | 38k | 2024-08-06 | BSD-3 | Upscaling | technisch ja, für 1080x1920-Video auf CPU sehr langsam | ja: `RealESRGAN_x4plus.pth` GitHub-Release (HEAD 200) | ja | mittel | **USE LATER WITH GPU** – lieber direkt in Zielauflösung rendern |
| [hzwer/Practical-RIFE](https://github.com/hzwer/Practical-RIFE) | 1.1k | 2026-08-27 | MIT | Frame-Interpolation | langsam auf CPU | **nein**: Gewichte auf Google Drive | ja | mittel | **SKIP** – 30 fps direkt rendern |
| [Zulko/moviepy](https://github.com/Zulko/moviepy) | 15k | 2026-08-26 | MIT | Python-Videoschnitt | ja | PyPI 2.2.1 | ja | gering | **USE LATER** – ffmpeg direkt + Remotion decken das ab |

## 2. Weitere Funde (Suche)

| Projekt | Sterne | Push | Lizenz | Was | Urteil |
|---|---|---|---|---|---|
| [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) | 6.9k | 2026-11-01 | MIT | Claude-Skill: vertikale 3D-Story-Shorts mit **three.js in Remotion**, Lens-Blur, Grade, synthetisierte SFX/Musik, Frame-QA | **USE NOW als Referenz** – genau die Architektur, die ohne Blender/GPU funktioniert; Stil (bunt, 2D-Figuren) muss angepasst werden |
| [kajisho5/ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | 16k (?) | 2026-12-12 | MIT | 41 FFmpeg-Tools als Skill/MCP, nur Python-Stdlib | **USE LATER** – vor Nutzung Code prüfen; ffmpeg ist lokal vorhanden |
| [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | 87k (?) | 2026-12-11 | **AGPL-3.0** | Agentische Video-Pipeline (Remotion + Piper ohne Keys; Kling/Veo/fal.ai mit Keys) | **USE LATER** als Ideenquelle; AGPL beachten |
| [arjun988/blender-skills](https://github.com/arjun988/blender-skills), [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills) | 7k / 6k | 2026-12 | MIT | Blender-Agent-Skills | **SKIP** – Session hat bereits Blender-Skills |
| [artokun/comfyui-mcp](https://github.com/artokun/comfyui-mcp) | 1k | 2026-12-12 | MIT | MCP für ComfyUI | **USE LATER WITH GPU** – ComfyUI-Modelle meist HF |
| [ATH-MaaS/Pixelle-MCP](https://github.com/ATH-MaaS/Pixelle-MCP) | 1.1k | 2025-12-17 | MIT | ComfyUI+MCP-Lösung | **SKIP** (alt, GPU) |
| [HITsz-TMG/VideoClaw](https://github.com/HITsz-TMG/VideoClaw), [AustinZ21/cinematic-skills](https://github.com/AustinZ21/cinematic-skills), [kangarooking/director-skills](https://github.com/kangarooking/director-skills) | 2k / 0.3k / 0.4k | 2026 | MIT | KI-Filmmaking-Agenten/Regie-Skills (nutzen Video-APIs) | **USE LATER WITH API** – Shot-Planung als Ideen |
| [Vincentwei1021/video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | 27k (?) | 2026-12-13 | Apache-2.0 | Remotion-Promo-Skill | **SKIP** (Produkt-Promos) |
| [agmmnn/awesome-blender](https://github.com/agmmnn/awesome-blender) | 8k | 2026-12-11 | CC0 | Linkliste Blender/MCP | Nachschlagewerk |

## 3. Kernfragen

### (a) Blender headless installierbar?
| Weg | Befund | Status |
|---|---|---|
| PyPI `bpy` | Version **5.3.1**, Wheel `manylinux_2_28_x86_64`, 427 MB, nur **cp313**; Python 3.13.18 ist im Container vorhanden; Wheel-URL auf files.pythonhosted.org HEAD 200; Lizenz GPL-3.0 | **sehr wahrscheinlich ja** (Download erreichbar, Installation/Render **nicht getestet**) |
| Ubuntu apt (noble/universe) | `blender 4.0.2+dfsg-1ubuntu8` | verfügbar (Paketseite gelesen, Installation **nicht getestet**); älter |
| download.blender.org | Proxy 403 | nein |

Einschränkungen (unverifiziert, Erfahrungswerte): Ohne GPU nur **Cycles-CPU** realistisch; EEVEE braucht OpenGL/EGL. Cycles bei 1080x1920 mit Bloom/DoF/nassem Asphalt auf 4 Kernen: grob Sekunden bis Minuten **pro Frame** → 90 s × 30 fps = 2700 Frames ist ohne Tricks (niedrige Samples, Denoiser, Teil-Renders, Standbilder + 2.5D-Kamerafahrten) zu langsam. Alternative ohne Blender: **three.js via `@remotion/three`** (npm, MIT) im Headless-Chrome mit Software-WebGL – Machbarkeit/Tempo **unverifiziert**, aber vom Skill `claude-animated-shorts` so praktiziert.

### (b) Deutsche TTS CPU-only, Gewichte von GitHub/PyPI
| Option | Gewichte-Quelle | Lizenz/kommerziell | Qualität | Status |
|---|---|---|---|---|
| Piper, alte DE-Stimmen aus GitHub-Release `rhasspy/piper` `v0.0.2`: `voice-de-thorsten-low`, `de-kerstin-low`, `de-eva_k-x-low`, `de-karlsson-low`, `de-pavoque-low`, `de-ramona-low` | GitHub-Release (alle HEAD 200) | je Stimme prüfen; nur `low`-Qualität; Kompatibilität mit piper-tts 1.9 **unverifiziert** | einfach | **USE NOW (Test nötig)** |
| Piper neue Stimmen `de_DE-thorsten-medium` (CC0), `de_DE-kerstin-medium` (CC0), `de_DE-mls-medium` (CC BY 4.0) – laut `COMMERCIAL_USE.md` kommerziell sauber | **nur HF** | ja | mittel | erst wenn HF freigegeben oder Datei manuell geliefert |
| Coqui-Fork `coqui-tts`: `de/thorsten/vits` (Apache-2.0), `de/css10/vits-neon` (BSD-3) | GitHub-Releases (laut `.models.json`, Download nicht getestet) | ja | mittel | **USE NOW (Test nötig)** |
| Kokoro | HF | – | – | **kein Deutsch** |
| Chatterbox Multilingual V3 / XTTS-v2 | HF | Chatterbox MIT + Wasserzeichen; XTTS CPML nicht kommerziell | hoch | **später mit GPU/HF** |
Fazit: Für unterscheidbare Figurenstimmen reicht CPU-TTS nur bedingt (wenig Emotion). Ausdrucksstarke Stimmen → API (z. B. ElevenLabs) oder Chatterbox mit GPU.

### (c) Musikgenerierung CPU-only ohne HF
- **Kein** brauchbares KI-Musikmodell gefunden: MusicGen (audiocraft) – Gewichte nur HF, Gewichtslizenz **CC BY-NC 4.0** (nicht kommerziell). Stable Audio, YuE, HeartMuLa: HF/GPU.
- **Machbar:** prozedural/algorithmisch – MIDI per Python erzeugen (dunkle Drones, Pulse, Ostinati) und mit `fluidsynth` + `fluid-soundfont-gm` (beide Ubuntu noble/universe, Paketseiten gelesen) oder CC0-Samples (`facebookincubator/Meta-open-sound`: Piano/Gitarre CC0) rendern; Synth-Pads direkt mit numpy/sox. Qualität: einfach, aber für Tension-Beds geeignet (**unverifiziert**).
- Alternativ API (Musik-Generator mit kommerzieller Lizenz) → USE LATER WITH API.

### (d) Lizenzfreie SFX auf GitHub mit klarer CC0-Lizenz
| Repo | LICENSE gelesen | Inhalt | Urteil |
|---|---|---|---|
| [wyzowl/sfx-kit](https://github.com/wyzowl/sfx-kit) | **CC0 1.0** | 320 synthetisierte SFX, u. a. 9 Whooshes, 6 Reverse-Whooshes, 12 Impacts | **USE NOW** |
| [maximilianfeix/plinkfx](https://github.com/maximilianfeix/plinkfx) | MIT (Code), Sounds laut README **CC0** | 300 Game-SFX als Code → WAV/OGG via CLI (whoosh, glass-break, engine-idle …) | **USE NOW** (ergänzend) |
| [facebookincubator/Meta-open-sound](https://github.com/facebookincubator/Meta-open-sound) | CC0 (Instrumente); Oculus Audio Pack **CC BY 4.0** (Nennung nötig) | Instrument-Samples + Game-SFX | **USE NOW** – Lizenz je Ordner beachten |
| [sfxmint/sfxmint-mcp](https://github.com/sfxmint/sfxmint-mcp) | CC0 | MCP für CC0-SFX (lädt evtl. von externem Host, **unverifiziert**) | **USE LATER** |
Hinweis: Sternzahlen dieser Repos sind klein bis mittel; Herkunft der Klänge (synthetisiert) laut README, nicht geprüft.

## 4. Empfohlener CPU-Stack (jetzt)
Remotion (+ offizielle Skills) für Komposition/HUD/Untertitel/Titelkarten · Szenen: `bpy` 5.3 (Cycles-CPU, Standbilder/kurze Shots) **oder** three.js in Remotion · Stimmen: Piper/Coqui-Thorsten (Test) bzw. TTS-API · Untertitel-Timing: openai/whisper · Audio: librosa (Beats/Ducking) + ffmpeg · SFX: wyzowl/sfx-kit, plinkfx · Musik: prozedural (MIDI + fluidsynth) · Analyse von Referenzen: PySceneDetect.

## 4. Tatsächlich installiert und getestet (Stand 2026-12-13)

Alles projektlokal bzw. im Python-Userspace des Containers. Kein Fremdcode lief mit erhöhten Rechten, kein Installationsskript aus einem Repo wurde ausgeführt. Nur PyPI-Wheels, `apt` und Release-Archive.

| Name | Quelle / Version | Lizenz | Ort | Zweck | Test (Ergebnis) |
|---|---|---|---|---|---|
| ffmpeg | Ubuntu 6.1.1-3ubuntu5 (libass) | LGPL/GPL | System | Decode, Encode, Untertitel einbrennen | Shots und Concat gerendert, `ass`-Filter vorhanden |
| PySceneDetect | PyPI 0.7.4 | BSD-3 | pip | Shot-Erkennung | 9 Referenzen → 14–45 Shots, Kontaktbögen visuell geprüft |
| OpenCV | PyPI 5.1.0.95 | Apache-2.0 | pip | Farbe, Bewegung (KLT), Post | Bewegungsklassen plausibel gegen Sichtprüfung |
| librosa | PyPI 1.0.1 | ISC | pip | Tempo, Tonart, Spektrum | Referenzen: D-Moll / 162–167 BPM; eigener Score 161,5 BPM, D-Moll |
| pyloudnorm | PyPI 0.2.0 | MIT | pip | LUFS | Mix −14,08 LUFS |
| openai-whisper | PyPI 20250625, Modelle small/medium (openaipublic.azureedge.net) | MIT | pip, ~/.cache/whisper | Transkripte, Wortzeiten, WER-QA | 9 Transkripte; WER-Prüfung der TTS-Zeilen |
| pedalboard | PyPI 0.9.26 | GPL-3.0 | pip | Stimm-FX, Hall | Masken-Kette v2: WER 0,75 → 0,00 |
| piper-tts | PyPI 1.9.1 (OHF-Voice/piper1-gpl); Stimmen aus rhasspy/piper Release v0.0.2 | GPL-3.0 / Stimmen je Modellkarte | pip, ~/.cache/piper-voices | Erzähler (pavoque-low), SOL (karlsson-low) | Benchmark: pavoque f0 124 Hz, 173 WPM, WER 0 |
| coqui-tts | PyPI 0.28.0 (idiap-Fork); Modelle von GitHub-Releases | MPL-2.0; thorsten Apache-2.0, css10 BSD-3 | pip | KUNO, MARA | Zeilen erzeugt, WER geprüft |
| bpy | PyPI 5.3.1 (+ libegl1, OpenEXR) | GPL-3.0 | pip | 3D-Plates (Cycles CPU, headless) | 1296×2304 / 40 spp ≈ 2,5–5 min pro Plate |
| scikit-learn | PyPI 1.10.0 | BSD-3 | pip | k-means-Paletten | Style-Bible-Paletten |
| wyzowl/sfx-kit | GitHub @92780e7ab0cd | CC0-1.0 | assets/sound-effects/sfx-kit | Impacts, Whooshes, Türen | 24 Dateien vorgehört bzw. analysiert |
| glTF-Sample-Assets (CarConcept) | GitHub KhronosGroup, main | CC-BY 4.0 | assets/models/third-party | Hero-Auto | importiert, Plates gerendert |
| Google Fonts (Cinzel, Lato, Rajdhani, Share Tech Mono u. a.) | GitHub google/fonts | OFL | assets/fonts | Typografie | Glyphen-IoU gegen Referenz-Crops (`match_font.py`) |

**Bewusst nicht installiert** (Begründung siehe Abschnitte 1–3):
- Gesperrte Modell-Hosts: WhisperX, Demucs, Kokoro (zudem kein Deutsch), Chatterbox (HF-Gewichte).
- Ohne GPU nicht sinnvoll: Real-ESRGAN, RIFE.
- Remotion: Das Overlay- und Schnittsystem wurde in Python (PIL + ffmpeg/libass) gebaut. So gibt es eine Sprache, keinen Headless-Chrome, und Remotion-Lizenzfragen entfallen.
- Fremde Claude-Skills (claude-animated-shorts, ffmpeg-skill u. a.) nur als Ideenquelle gelesen. Ihr Code wurde **nicht** ausgeführt.

## Nachtrag: HyperFrames (installiert 2026-12-14)
| Feld | Wert |
|---|---|
| Repo | https://github.com/heygen-com/hyperframes, Commit `fb5002c8319a74858971c3a4f3c1989df4294f74` |
| Version | Plugin 0.10.43. Die CLI lädt `hyperframes@0.10.43` per npx von npm. |
| Lizenz | Apache-2.0 |
| Installation | `claude plugin marketplace add heygen-com/hyperframes` + `claude plugin install hyperframes@hyperframes --scope project`, eingetragen in `.claude/settings.json` |
| Sicherheitsprüfung | Keine Hooks und keine MCP-Server im Plugin. Die CLI ruft nur `npx` mit fester Version auf und verweigert unsichere npm-Cache-Rechte. Telemetrie-Beacon (`hyperframes events`) nicht gesendet, er ist optional und bräuchte die Zustimmung des Nutzers. |
| Test | `doctor` besteht die Pflichtprüfungen (Chrome, FFmpeg, Fonts). Test-Endkarte 1080×1920, 4 s: `check` ohne Fehler, `render` in 10 s. |
| Zweck | Animierte Grafiken: A/B-Endkarte, Cover und Einblendungen ab Episode 002. Der `check` prüft auch die Safe-Zones für TikTok, Reels und Shorts. |
| Stolperstein | Das Template lädt GSAP von `cdn.jsdelivr.net`, das im Container nicht erreichbar ist. Deshalb GSAP per `npm pack gsap@3.15.0` lokal nach `assets/` kopieren und relativ einbinden. |
