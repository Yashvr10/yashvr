# Reel "why bother?" (owner, 2026-12-29)

- **Style:** follows reel instagram.com/reel/DgtnE4iteCL. A 9:16 frame (1080x1920) with a square picture (920x920, rounded corners) on black. Captions build word by word in Inter Display Bold lower case, with Bodoni Moda Italic for soft words and big capitals for the key words. The first line ("why bother?") shows on black, and a white card sits in the middle.
- **Audio:** the owner's reel 1 (DTpsu1mD1xM), whole and captioned; its words are in `src/words.json` (Whisper medium.en).
- **Picture:** reels 2-4, muted, each used once as one unbroken stretch:
  - DZjHEA6RuDw: Lee vs Gaara, 2.1-8.7 s;
  - DgimZLcKkar: young Lee raises his hand, then Guy, 11.9-15.0 s;
  - DhejkBRvMpP: training, 15.0-20.9 s.
- **Cleanup:** the watermarks and caption bars are cropped off.
- **Build:** `python3 src/build.py RAW_DIR video/why-bother-reel.mp4`, with r1-r4.mp4 in RAW_DIR. Loudness is -14 LUFS.
