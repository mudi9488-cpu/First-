# Sounddesign

Quelle: `analysis/music/audio-ref-*.json` (`impacts` = Tiefbass-Onsets, `whoosh_candidates`, `silences`) und Abhören der Referenzen.

## Gemessen und beobachtet
- 3–8 Sub-Impacts pro Folge, immer auf Reveals oder Wendepunkten.
- Whooshes auf Masken- und Titel-Schnitten. Durchgehende leise Atmo (Regen, Raumton), nie absolute Digital-Stille.
- Stille-Fenster 0,3–1 s vor der Pointe.

## Bibliothek (`presets/sfx-library.json`, `scripts/sound_design.py`)
- **CC0:** `assets/sound-effects/sfx-kit/`. Quelle wyzowl/sfx-kit, Commit 92780e7, Lizenz liegt bei.
- **Prozedural (eigener Code, frei):**
  - Atmo: `room_tone`, `rain`
  - Bewegung: `steps` (wet | hall)
  - Technik: `laser_hum`, `gate_motor`
  - Signal: `siren_de` (440/587 Hz im 1,3-s-Wechsel)
  - Körper: `heartbeat`
- Vorhören: `python3 scripts/sound_design.py preview <id> out.wav`.

## Mix (`scripts/mix_audio.py`, `presets/audio-mixing.json`)
- **Busse:**
  - Dialog: EQ und Kompression schon in der Stimme; Innenräume bekommen Hall (wet 0,07).
  - Musik: Ducking per Sprach-Hüllkurve, −7 dB.
  - SFX: −5 dB relativ.
  - Atmo: Bett je Plate-Gruppe mit Crossfades.
- **Master:** iterativ auf −14 LUFS, eigener Lookahead-Limiter auf −1 dBTP.
  - `pedalboard.Limiter` nicht verwenden: Er fügt Makeup-Gain hinzu.
- **Exporte:** Stems dialog/music/sfx/ambience als WAV 24 bit und `mix_report.json`.
- **Prüfung:** Dialog mindestens 6 dB über Musik (in `quality_check.py`). SFX `align: next_cut` legt Riser exakt auf den nächsten Schnitt.
