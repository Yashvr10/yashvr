#!/bin/bash
# Frames for the owner's backgrounds and effects used in this reel (from ../_assets); run from the reel folder.
set -e; A=../_assets
bg(){ mkdir -p bg/$1; ffmpeg -v error -y -t ${3:-8} -i $A/paper/$2 -vf "fps=15,scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720" -q:v 3 bg/$1/f%04d.jpg; }
bg wavy wavy-grid-black.mp4; bg topo topo-lines-black.mp4; bg gridw grid-white.mp4; bg gridd grid-dark.mp4
mkdir -p bg/paper; ffmpeg -v error -y -ss 1 -i $A/paper/crumpled-paper.mp4 -vf "crop=720:405,scale=1920:1080:flags=lanczos" -frames:v 1 -q:v 2 bg/paper/f0001.jpg
python3 $A/key_light.py $A/fx/rain.mp4 fx/rain 15 960 2.5
bash $A/key.sh $A/fx/speed-lines.mp4 fx/speed 15 960 3 13b41d
bash $A/key.sh $A/fx/old-tv.mp4 fx/tv 1 1280 1 02c112
for d in bg/*; do echo "$d $(ls $d | wc -l)"; done
