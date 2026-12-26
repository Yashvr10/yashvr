#!/bin/sh
# Video 17 thumbnail in the house inset-glow style (channel/thumbnails/inset-glow).
cd "$(dirname "$0")"
python3 ../../../thumbnails/inset-glow/make_thumb.py ../thumbnail.jpg "It Isn't You" --plain --y=0.82 desk.jpg:0.70 wojak.jpg:0.5 painting.jpg:0.58
