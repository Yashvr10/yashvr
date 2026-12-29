#!/bin/sh
# Video 20 thumbnail (owner, 20 Dec): triple split, Eren Yeager in the middle; house lighting + centred glow text.
cd "$(dirname "$0")"
python3 ../../../thumbnails/inset-glow/make_thumb.py ../thumbnail.jpg "The Shadow" --plain --shadow=0.45 --y=0.5 naruto.jpg:0.5 eren.jpg:0.5 obito.jpg:0.55
