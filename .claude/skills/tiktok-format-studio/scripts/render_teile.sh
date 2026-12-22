#!/bin/bash
# Rendert ein Projekt in Abschnitten von 420 Bildern und setzt sie mit assets/mix.wav zusammen.
# Nach einem Abbruch einfach erneut starten: fertige Abschnitte werden übersprungen.
# Nach Änderungen an der Szene den Ordner renders/teile vorher löschen.
# Aufruf: render_teile.sh <projektordner> <ausgabe.mp4 relativ zum Projekt>
set -e
HF="$(cd "$(dirname "$0")" && pwd)/hf.sh"; cd "$1"; AUS="$2"; T=renders/teile; mkdir -p $T
N=$(python3 -c "import json,re;print(int(json.loads(re.match(r'window\.TL=(.*?);?\s*$',open('assets/timeline.js').read(),re.S)[1])['dur']*30))")
: > $T/liste.txt
for ((a=0; a<N; a+=420)); do
  b=$((a+420 < N ? a+420 : N)); f=$(printf 't%05d.mp4' $a); echo "file '$f'" >> $T/liste.txt
  [ -s $T/$f ] && continue
  "$HF" render --quality delivery --workers 2 --no-best-effort --start $(python3 -c "print($a/30)") --end $(python3 -c "print($b/30)") -o $T/neu.mp4 > $T/log.txt 2>&1
  n=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 $T/neu.mp4)
  [ "$n" = $((b-a)) ] || { echo "Abschnitt $a: $n statt $((b-a)) Bilder"; exit 1; }
  mv $T/neu.mp4 $T/$f; echo "$b von $N Bildern"
done
ffmpeg -v error -y -f concat -safe 0 -i $T/liste.txt -i assets/mix.wav -map 0:v -map 1:a -vf "setpts=N/30/TB" -r 30 -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$AUS"
echo "fertig: $AUS"
