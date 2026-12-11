#!/usr/bin/env bash
# EINE LÜGT · Folge 1 – kompletter Build aus den Projektquellen (keine Zugangsdaten nötig).
# Stimmen liegen bereits in assets/voice/ (ElevenLabs, eleven_v4); Geräusche werden lokal synthetisiert.
set -euo pipefail
cd "$(dirname "$0")"
python3 scripts/sfx.py .                 # Geräusche -> assets/sfx/*.wav
python3 scripts/mix.py .                 # Mischung -> renders/mix.wav + renders/eine-luegt-01.srt
I=$(ffmpeg -hide_banner -i renders/mix.wav -af ebur128=framelog=quiet -f null - 2>&1 | grep -E "^\s+I:" | awk '{print $2}')
G=$(python3 -c "print(-14.5-($I))")
ffmpeg -v error -y -i renders/mix.wav -af "volume=${G}dB,alimiter=limit=0.84:attack=3:release=80:level=false" renders/mix_master.wav
node scripts/render.js                   # Bild (30 fps) + Ton -> renders/eine-luegt-01.mp4
