#!/bin/bash
# Neue Episode anlegen: neu.sh <projektordner> <A|B|C> "<Titel>"   (englische Folge: SPRACHE=en davor)
set -e; S="$(cd "$(dirname "$0")/.." && pwd)"; R="$(cd "$S/../../.." && pwd)"; P="$1"; mkdir -p "$P"/{voice,assets/fonts,assets/ton,renders}
cp "$S/kit/kit.js" "$S/kit/extra.js" "$R/tools/vendor/gsap-3.14.2.min.js" "$P/assets/"; mv "$P/assets/gsap-3.14.2.min.js" "$P/assets/gsap.min.js"; cp "$R/tools/vendor/three-0.160.0.module.min.js" "$P/assets/three.module.min.js"; cp "$S"/kit/fonts/* "$P/assets/fonts/"
[ -f "$P/index.html" ] || sed -e "s|%TITEL%|$3|;s|%LOOK%|$2|;s|%CSS%||;s|<html lang=\"de\"|<html lang=\"${SPRACHE:-de}\"|" "$S/kit/index.vorlage.html" > "$P/index.html"
[ -f "$P/hyperframes.json" ] || echo '{"$schema":"https://hyperframes.heygen.com/schema/hyperframes.json","paths":{"assets":"assets"}}' > "$P/hyperframes.json"
echo "Angelegt: $P"
