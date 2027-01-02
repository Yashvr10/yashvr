#!/bin/bash
# Checks what this computer has and prepares the rest in ~/.cache/reel-maker. Nothing else on the computer is changed.
#   bash setup.sh          only look and report
#   bash setup.sh install  download the missing parts
set -e
H="$HOME/.cache/reel-maker"; ok=1; say(){ printf '%-14s %s\n' "$1" "$2"; }
command -v ffmpeg >/dev/null && say ffmpeg ready || { say ffmpeg "missing: joins pictures and sound (Mac: brew install ffmpeg)"; ok=0; }
command -v node >/dev/null && say node ready || { say node "missing: draws the pictures (get it from nodejs.org)"; ok=0; }
# the word timing tool needs Python 3.10 to 3.13 (a new Mac often has 3.9 or 3.14)
PY=; for p in python3.13 python3.12 python3.11 python3.10 python3 python; do
  command -v $p >/dev/null 2>&1 && $p -c 'import sys;sys.exit(not (3,10)<=sys.version_info[:2]<=(3,13))' 2>/dev/null && { PY=$p; break; }; done
[ -n "$PY" ] && say python "ready ($PY)" || { say python "missing: version 3.10 to 3.13 cuts out photos and mixes sound (Mac: brew install python@3.12, or python.org)"; ok=0; }
if [ "$1" = install ]; then
  [ $ok = 1 ] || { echo "Install the missing tools above first."; exit 1; }
  mkdir -p "$H"; [ -d "$H/venv" ] || "$PY" -m venv "$H/venv"
  "$H/venv/bin/pip" install -q --upgrade pip
  "$H/venv/bin/pip" install -q numpy scipy pillow opencv-python-headless onnxruntime rembg pymatting pocketsphinx
  (cd "$H" && { [ -f package.json ] || echo '{"private":true}' > package.json; } && npm install --silent playwright && { npx playwright install chromium >/dev/null 2>&1 || echo "No separate browser downloaded, using Google Chrome if it is there."; })
fi
[ -x "$H/venv/bin/python" ] && "$H/venv/bin/python" -c "import numpy,scipy,PIL,cv2,onnxruntime,rembg,pymatting,pocketsphinx" 2>/dev/null && say "photo+sound" ready || say "photo+sound" "missing: run  bash setup.sh install"
[ -d "$H/node_modules/playwright" ] && (cd "$H" && node -e "const p=require('playwright').chromium;(async()=>{for(const o of [{},{channel:'chrome'},{channel:'msedge'},{executablePath:'/usr/bin/chromium'}])try{const b=await p.launch(o);await b.close();process.exit(0)}catch{}process.exit(1)})()") && say browser ready || say browser "missing: run  bash setup.sh install"
echo "Python to use: $H/venv/bin/python"
