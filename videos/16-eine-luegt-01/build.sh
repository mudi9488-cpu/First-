#!/usr/bin/env bash
# EINE LÜGT · Teil 1 (POV-Toon-Look) – kompletter Build aus den Projektquellen. Keine Zugangsdaten nötig.
# Stimmen liegen in assets/voice2/ (ElevenLabs eleven_v4), Wort-Zeiten in assets/voice2/words.json (scripts/words.py, lokales Whisper).
set -euo pipefail
cd "$(dirname "$0")"
python3 -c "import json;d=json.load(open('assets/voice2/words.json'));open('assets/voice2/words.js','w').write('window.WORDS = '+json.dumps(d,ensure_ascii=False)+';\n')"
python3 scripts/sfx.py .
python3 scripts/mix.py .
I=$(ffmpeg -hide_banner -i renders/mix.wav -af ebur128=framelog=quiet -f null - 2>&1 | grep -E "^\s+I:" | awk '{print $2}')
G=$(python3 -c "print(-14.5-($I))")
ffmpeg -v error -y -i renders/mix.wav -af "volume=${G}dB,alimiter=limit=0.8:attack=3:release=80:level=false" renders/mix_master.wav
node scripts/render.js 3
