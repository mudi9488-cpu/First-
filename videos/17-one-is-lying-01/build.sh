#!/usr/bin/env bash
# ONE IS LYING · Part 1 (English version of EINE LÜGT · Teil 1) – full build from project sources. No credentials needed.
# Voices in assets/voice_en/ (ElevenLabs eleven_v4); word timings in assets/voice_en/words.json (from ElevenLabs word timestamps).
set -euo pipefail
cd "$(dirname "$0")"
python3 -c "import json;d=json.load(open('assets/voice_en/words.json'));open('assets/voice_en/words.js','w').write('window.WORDS = '+json.dumps(d,ensure_ascii=False)+';\n')"
python3 scripts/sfx.py .
python3 scripts/mix.py .
I=$(ffmpeg -hide_banner -i renders/mix.wav -af ebur128=framelog=quiet -f null - 2>&1 | grep -E "^\s+I:" | awk '{print $2}')
G=$(python3 -c "print(-14.5-($I))")
ffmpeg -v error -y -i renders/mix.wav -af "volume=${G}dB,alimiter=limit=0.8:attack=3:release=80:level=false" renders/mix_master.wav
node scripts/render.js 3
