# "Dusk" typography (from video 21 on)

Reference: owner, 2026-12-20, reel instagram.com/reel/DhJy8GnCk-O (14 s, silhouettes at sunset).
Reference files:
- `ref-sheet.jpg`: one frame per second;
- `ref-anim1.png`, `ref-anim2.png`: 8 fps strips of the text animation;
- `font-match.png`: the italic font comparison;
- `test-20s.mp4`: a demo on video 20 footage.

The owner said "forget the old style": this replaces the mixtype captions and cards (and every earlier caption style).

## Font styles

- **Sans:** a tight, heavy Helvetica-style bold, always lower case. We use **Inter Display Bold**, 64 px, tracking -1.5.
- **Italic:** a thin, wide, high-contrast swash serif italic, about 1.75x the sans size ("yourself", "sucks", "alternative?"). We use **Bodoni Moda Italic** (font family "Bodoni Moda 11pt"), 112 px, lower case.
  - Stacked under the sans words: tucked up to 0.8 of a line below them and shifted right by about 35% of their width.
  - Or standing alone ("alternative?").
  - It carries the soft or key word at the end of a phrase.
- Shadow: a small soft drop shadow for legibility, with no outline and no blur on the letters.

## Font colours

| colour | hex | used for |
|---|---|---|
| warm white | `#FBF6F4` | most phrases |
| sunset amber gradient | `#FACC88` at the top to `#EAA664` at the bottom | accent lines and about 1 phrase in 4 ("fakin' it till you make it", "the alternative") |
| pale blush | `#F3D3D6` | the last word of some white phrases ("a little **bit**", "what **else**") |
| grey to white | | the italic fades up from grey to white |

## Animation

- A phrase (up to ~5 words or ~26 characters, broken at punctuation and pauses) **builds word by word on one line**.
- The phrase is **left-anchored**: the first word stays put and the rest extends to the right.
- **Each new word fades in** over ~130 ms; earlier words stay solid.
- The italic word fades in more slowly (~260 ms) and rises from grey to white.
- The phrase holds until the next one starts, then clears with a hard switch. When nobody speaks, the screen is clean.
- **Placement:** beside the subject, in the empty half of the shot (left or right; centre when both halves are equally busy), a little above the middle. The position is fixed for the phrase and may jump on the next shot.

## Code

`dusk.py`:

| function | what it does |
|---|---|
| `ass(lines, spot, T0, holes, keys)` | the caption track. `keys` are words that always go in the italic when they end a phrase |
| `free_side(frame.png)` | `'L'` / `'R'` / `'C'`, the emptier half of a frame; use the middle frame of each shot for `spot` |

Burn the captions after the grade and texture (`subtitles=...:fontsdir=_styles/dusk/fonts`). The video 20 halftone grade, full frame, cuts, music bed and SFX layer are unchanged.
