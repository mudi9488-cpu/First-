# Musik-Profil

Quelle: `analysis/music/audio-ref-*.json` (librosa: Tempo, Chroma-Key, Spektrum), Spektrogramme.

## Gemessen
- **Tonart:** D-Moll in 5/9 Referenzen. Sonst B-Moll (2), D-Dur (1), C#-Dur (1).
- **Tempo:** 162–167 BPM in 7/9. Das ist ein Achtelpuls auf Halbzeit **≈ 82 BPM**.
- **Spektrum (Mix):** Bass 60–250 Hz trägt 31–54 %. Luft > 8 kHz unter 3 %. Der Mix ist sehr dunkel und warm.
- **Stereo:** Side/Mid 0,004–0,034, also nahezu mono.
- **Charakter (beobachtet):** getragene Fläche und Orgel-/Streicherlinie über gleichmäßigem Puls, Sub-Drone. Bei Wendepunkten ein Drop auf Stille, danach ein Swell. Am Ende der Folge ein Schlusshit.
- **Identifikation:** Das konkrete Musikstück ist nicht bestimmbar (kein Abgleich mit Fingerprint-Datenbanken möglich bzw. erlaubt). Es wird **nicht** kopiert.

## Umsetzung (`scripts/music.py`, lizenzfrei, prozedural)
- Sektionen: intro, pulse, main, drop, silence, swell, outro, dazu Cue `outro_hit`. Im Plan per `"music": "<sektion>"` am Shot.
- Gemessen am Demo: 161,5 BPM, D-Moll (Konfidenz 0,88), −17,2 LUFS roh, Side/Mid 0,002. Liegt im Referenzkorridor.
- Mix: Musik −21 LUFS roh. Ducking −7 dB unter Sprache. Ziel: Musik ≈ 10 dB unter dem Dialog.

## Prompt für externe Musikmodelle (optional, nur mit Freigabe)
> Dark cinematic underscore, D minor, 82 BPM half-time with steady 164 BPM eighth-note pulse, warm sustained pad, low organ/string line, sub drone, sparse ticking percussion, near-mono, heavy low end, no vocals, builds tension, drops to silence before a reveal, ends with one low impact hit.
