# Style "halftone" (owner, 2026-12-19; from video 20 "The Shadow" on)

Reference: instagram.com/reel/DhBwrr3tqGv (1080x1350, 104 s, 30 fps), analysed frame by frame on 2026-12-19.
Request: "Analyse this reel and copy its style in making video. Captioning, colour grading, transitions (keep the BGM same as
the earlier videos)". It replaces the flow-style captions, grade and transitions (`_styles/flow/STYLE.md`). These stay:
16:9 1920x1080, narration only, no on-screen chapter labels or pauses, no underlines, each clip once as one unbroken
stretch, burned-in captions cropped or cut, the continuous Kevin MacLeod funk/jazz bed (Funky Chunk, Smooth Lovin, Bossa
Antigua, Covert Affair, Hackbeat) 18-22 dB under the voice, data graphics and numbered cards.

## Captions (what the reel does)
- Every word is captioned, ONE word at a time (now and then a short phrase of 2-3 words that belong together:
  "roll your eyes", "15 gaming stations", "the undisputed"). The word switches on the spoken word with a hard cut: no fade,
  pop, slide or build-up. Nothing stays on screen between sentences.
- Exactly in the centre of the frame (horizontally and vertically), always the same place, over the picture.
- Small and CRISP (no blur on the letters; owner, 2026-12-20: "the captions are blurry, it should be exactly like the reel").
  Plain words: a Times-like serif (Liberation Serif), lower case, about 60 px on 1080.
- Key words (names, numbers, some long nouns): the same serif about 104 px, in their own case ("Gabe Newell", "364ft").
- Some words in a bold Helvetica-like sans (Inter Bold, ~58 px: "gaming", "billions", "employees").
- Some words in a semibold italic sans ("the *fuel*", "*floating*", "*lab*"): we use it for the last strong word of a
  sentence.
- White, no outline, a slight hard dark shadow. No boxes, no underline, no yellow. The film's dot screen and a 2 px
  red/blue colour fringe lie OVER the captions too, as in the reel (captions are burned in before the texture pass).
  (The reel has one coloured serif gag, a blue "Lord Gaben": not used.)

## Colour grade
- Warm, soft, slightly faded "film-still" look: a gentle warm push in mids and highs (red up, blue down), contrast barely
  raised, saturation a touch up, blacks lifted a little (black level ~16-25, never crushed).
- Bloom/halation: highlights glow softly (blurred highlights screened over the picture, ~30 %).
- A fine halftone dot screen over everything (6 px pitch at 1080, rotated 45 degrees, multiplied at ~10 %): the reel's
  "printed" texture. It replaces film grain (no grain).
- A soft vignette (PI/5).
- Full frame, no rounded corners and no inset on a dark ground (the reel fills the frame). Implemented in
  `test_render.py` (GRADE + halftone) and to be used in each film's `render.py`.

## Transitions and pace
- Hard cuts, very fast: the reel cuts every 0.5-0.6 s on average (189 cuts in 104 s). For us the pace comes from the
  owner's fast-cut reels; a clip is never chopped up or revisited (standing rule), so shots stay as long as the scene
  needs, but scenes are fed with several short clips where possible.
- A 2-frame colour-negative flash on some cuts (about every other clip change), with the caption staying white.
- Every shot drifts in slowly (a push-in of ~5 % over the shot).
- Now and then a shot starts as a smaller picture on black and grows to full frame (inset push-in). Used sparingly for
  archive/photo shots.
- No whips, no light leaks, no speed ramps, no letterbox.

## Sound
The music bed is ours, unchanged (owner). Narration as before (Yash Voice). A soft click or tick may sit on the negative
flashes; no whooshes.

## Test
`test_render.py RAW_DIR OUT.mp4` renders 14 s of video 19's opening in this style: `test-14s.mp4`, stills in
`stills.jpg` and `flash.jpg`.
