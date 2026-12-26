#!/bin/sh
# Video 21 thumbnail (owner, 20 Dec): "Side by side and fitting the screen complete":
# two panels edge to edge, house lighting, no added text.
cd "$(dirname "$0")"
python3 ../../../thumbnails/inset-glow/make_thumb.py ../thumbnail.jpg "" --plain --shadow=0.45 split-face.jpg:0.69 phone-trim.jpg:0.03
