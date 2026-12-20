# "Mixtype" typography and transitions (from video 21 on)

Reference: owner, 2026-12-20, reel instagram.com/reel/DeXiEGyI25t (57 s talking-head reel with film inserts).
`ref-sheet.jpg` shows one frame per second, `font-match.png` the font match, and `test-20s.mp4` a demo on video 20 footage.

This replaces the halftone captions (serif one word at a time) and the negative flashes. The halftone grade (warm, bloom, dot screen, vignette), full frame, the music bed and the SFX layer (`_styles/sfx/`) stay.

## Typography: what the reel does

- **One piece at a time, dead centre, at eye level** (about 46% down the frame).
  - A piece is one word, or a short function word riding with the next ("in the", "for a second", "are taking").
  - At most 3 words and about 14 characters.
  - Hard switches, with no animation, blur or underline.
- **Main face: tight, heavy Helvetica-style bold, lower case.** We use Inter Display Bold, tracking -2.5, white, with a faint soft shadow.
  - 76 px for content words.
  - 60 px for pieces made only of function words ("said", "to do is").
- **ALL CAPS punch phrases** in the same bold, built word by word on the spot: "IN" → "IN THE" → "IN THE MAKING."
  - Used for short lines (4 words or fewer) and accent lines.
  - 70 px, with a closing full stop when the sentence ends.
- **Huge bold** for numbers, names and key words ("one", "BILLIONS", "about", "raised"): 138 px.
- **Thin high-contrast serif italic** for soft or emotional words and some line endings ("some of y'all", "support", "in the making", "closest"). We use Instrument Serif Italic, 96 px, lower case.
- **Tints:** now and then a plain word is tinted (lavender `#E3A6FB`, pale sky `#9FD3F0`, peach `#FFC8B4`) and slightly see-through, so it picks up the picture. In the reel, "BILLIONS" and "friends" take on the colour of the shot.
- **Full-screen text cards** for a short punch line (3 words or fewer), roughly one every 45 s, built word by word. Three kinds, rotating:
  - white card with black caps ("THINK ABOUT IT", "I'M SO", "but"), 104 px;
  - black card with white caps ("HOLY SH*T", "F*CKING LEGEND");
  - white card with black serif italic ("he's right"), 130 px.

## Transitions: what the reel does

- **White flash:** one pure white frame on the cut, then the new shot comes in bleached and overexposed for about 2 frames before it settles. Used on about every other cut.
- **Fade up from black** (~0.35 s) into a shot: after a card and at turns in the story. The caption stays readable over it.
- **Still montage under one held word:** 3-frame stills changing under a word that stays put ("BILLIONS" over a run of banknotes). Use it for lists, money, time or repetition, where the film has stills or several short takes. It is built per film in the plan.
- **Letterbox strip / picture-in-picture inserts:** occasional (a thin strip shot with "WORKING ON"; a small inset of another shot). Optional, by hand.
- The rest are hard cuts, with a slow push-in kept from the halftone style.

## Code

`mixtype.py`:

| function | what it does |
|---|---|
| `ass(lines, T0, holes, card_every, keys)` | the whole caption track (styles above) plus the list of card spans |
| `pre_eq(fades)` | fade-ups from black, applied before the captions |
| `post_eq(flashes)` | white frame plus bleach, applied after the captions, so the white frame is blank as in the reel |

Video graph: `concat → halftone blend → pre_eq → subtitles (fontsdir=_styles/mixtype/fonts) → post_eq`.

The captions now go over the dot screen, clean, as in the reel; there is no rgbashift on the captions.

Pick flashes on every other clip change, never into or out of a graphic. Pick fades on the other changes at turns in the story and right after each card.

SFX (`_styles/sfx`):

| moment | effect |
|---|---|
| white-flash cut | whoosh |
| card | impact |
| first card | riser + impact |
| still montage | crunch |

Fonts are in `fonts/`: InterDisplay-Bold.otf and InstrumentSerif-Italic.ttf.
