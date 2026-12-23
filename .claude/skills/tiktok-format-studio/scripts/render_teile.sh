#!/bin/bash
# Rendert ein Projekt in Abschnitten von 420 Bildern und setzt sie mit assets/mix.wav zusammen.
# HyperFrames rendert immer nur ein Video gleichzeitig (Sperre), daher Abschnitte nacheinander, aber mit WORKERS Browsern (Standard 2; 4 waren bei 4 Kernen nicht schneller).
# Nach einem Abbruch einfach erneut starten: fertige Abschnitte werden übersprungen.
# Nach Änderungen an der Szene den Ordner renders/teile vorher löschen.
# Aufruf: render_teile.sh <projektordner> <ausgabe.mp4 relativ zum Projekt>
set -e
export HF="$(cd "$(dirname "$0")" && pwd)/hf.sh"; cd "$1"; AUS="$2"; export T=renders/teile; mkdir -p $T
export N=$(python3 -c "import json,re;print(int(json.loads(re.match(r'window\.TL=(.*?);?\s*$',open('assets/timeline.js').read(),re.S)[1])['dur']*30))")
: > $T/liste.txt
for ((a=0; a<N; a+=420)); do echo "file '$(printf 't%05d.mp4' $a)'" >> $T/liste.txt; done
teil() {
  a=$1; b=$((a+420 < N ? a+420 : N)); f=$(printf 't%05d.mp4' $a); neu=$T/neu_$a.mp4
  [ -s $T/$f ] && return 0
  "$HF" render --quality delivery --workers ${WORKERS:-2} --no-best-effort --start $(python3 -c "print($a/30)") --end $(python3 -c "print($b/30)") -o $neu > $T/log_$a.txt 2>&1 || { echo "Abschnitt $a: Abbruch"; tail -5 $T/log_$a.txt; return 1; }
  n=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 $neu)
  [ "$n" = $((b-a)) ] || { echo "Abschnitt $a: $n statt $((b-a)) Bilder"; return 1; }
  mv $neu $T/$f; echo "$a bis $b von $N Bildern"
}
export -f teil
seq 0 420 $((N-1)) | xargs -I{} bash -c 'teil {}'
ffmpeg -v error -y -f concat -safe 0 -i $T/liste.txt -i assets/mix.wav -map 0:v -map 1:a -vf "setpts=N/30/TB" -r 30 -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$AUS"
echo "fertig: $AUS"
