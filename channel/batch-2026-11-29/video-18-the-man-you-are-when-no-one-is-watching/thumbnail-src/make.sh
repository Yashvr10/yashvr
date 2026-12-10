#!/bin/sh
# Video 18 thumbnail: the owner's three images as a triple split (drummer in the middle, owner 10 Dec), house lighting, NO added text (owner, 10 Dec).
cd "$(dirname "$0")"
python3 ../../../thumbnails/inset-glow/make_thumb.py ../thumbnail.jpg "" --plain --shadow=0.45 theatre.jpg:0.5 drummer-padded.jpg:0.40 phone.jpg:0.62
