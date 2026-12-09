#!/bin/sh
# Video 17 thumbnail v3: the owner's three film stills, house style (--plain: reference lighting + glow text).
cd "$(dirname "$0")"
python3 ../../../thumbnails/inset-glow/make_thumb.py ../thumbnail.jpg "Not Me Anymore" --plain --y=0.82 rust.jpg:0.23 norton.jpg:0.46 deniro.jpg:0.57
