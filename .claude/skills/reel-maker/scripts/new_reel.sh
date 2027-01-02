#!/bin/bash
# bash new_reel.sh <folder> [tall|wide]   makes an empty reel folder. Existing files are kept.
set -e
S="$(cd "$(dirname "$0")/.." && pwd)"; D="${1:?Give a folder name}"; mkdir -p "$D"/{photos,voice,img,out}
cp -R "$S/engine" "$D/"; mv "$D/engine/index.html" "$D/index.html"
[ -f "$D/settings.js" ] || { [ "$2" = wide ] && echo 'window.SIZE={W:1920,H:1080};' || echo 'window.SIZE={W:1080,H:1920};'; } > "$D/settings.js"
[ -f "$D/words.js" ] || echo 'window.WORDS={};' > "$D/words.js"
[ -f "$D/script.txt" ] || : > "$D/script.txt"
echo "Ready: $D"
