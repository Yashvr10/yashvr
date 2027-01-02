#!/bin/bash
# Turn a green-screen effect into PNG frames with transparency for a reel.
# Usage: bash key.sh <effect.mp4> <out_dir> [fps=30] [width=1920] [seconds] [key colour]
# Then in reel.js load the frames like the clip layer (vid), pointing at .png.
set -e
IN=$1; OUT=$2; FPS=${3:-30}; W=${4:-1920}; DUR=${5:-600}; C=$6   # optional: seconds to keep, key colour (hex, default sampled from the top-left corner)
mkdir -p "$OUT"
# sample the key colour from the top-left corner (all these effects have plain green there)
[ -n "$C" ] || C=$(ffmpeg -v error -i "$IN" -vf "crop=8:8:4:4,scale=1:1" -frames:v 1 -f rawvideo -pix_fmt rgb24 - | od -An -tx1 | tr -d ' \n')
ffmpeg -v error -y -t "$DUR" -i "$IN" -vf "fps=$FPS,scale=$W:-2,chromakey=0x$C:0.16:0.06,despill=type=green" -pix_fmt rgba "$OUT/f%04d.png"
echo "key 0x$C, $(ls "$OUT" | wc -l) frames in $OUT"
