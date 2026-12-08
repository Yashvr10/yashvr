# Reference style "flow" (owner, 2026-12-08)

Reference: "How to easily enter flow state anytime you want" (8:01, 16:9), sent by the owner on 2026-12-08 with the words
"I want the same kind of captioning in my videos, use the same kind of graph and charts to show data, and copy the
visuals and style of editing in this video". Contact sheets were made every 4 s (scratchpad); the measurements below
are taken from the file.

This copies the *style* (captions, charts, pacing, look). It does not copy the reference's footage, graphics or words.
Our own standing rules still apply: 16:9 1920x1080, the owner's clips once each, speech clips whole with their own sound,
no captions of ours over speech clips, crop burned-in captions from other clips, continuous music bed, -15 LUFS.

## 1. Captions (the main thing)
- **Every spoken line is captioned**, building **word by word** as it is spoken: "this" → "this magical" →
  "this magical thing" → "this magical thing called". Each word appears on its own spoken frame (hard cut, no fade).
  A caption holds 1-6 words (one short phrase); the next phrase replaces it.
- **Font:** a heavy, tightly tracked display grotesque: **Inter Display Bold**, letter-spacing about -4 px at 1080p,
  **lower case**, **no outline and no shadow** (owner, 2026-12-08: "make it exactly like the video I sent").
- **Size:** big. About 92-100 px at 1080p, and **one line**: the whole phrase sits on a single line. It wraps to two
  tight lines only when it would run past about 1500 px. Rarely, a smaller aside line of about 64 px.
- **Colour:** white on dark pictures and **near-black (#111) on light pictures** (decided per caption from the
  picture's brightness where the caption sits). **Acid yellow `#F6FD00`** (ASS `&H0000FDF6`) marks key lines.
  Now and then **red** (`&H001A1AE8`) marks a negative line ("but that", "never", "don't").
- **Placement:** mostly centred horizontally (middle, upper third, top, lower third), sometimes upper-left or left;
  never the same spot twice in a row. While a chapter label is up, the caption drops to the lower third.
- **Emphasis:** an underline on one key word of an accent line, and occasionally elsewhere ("this <u>magical</u> thing"), quoted lines in “curly quotes”,
  stage directions in square brackets in yellow: "[curiosity]", "[making a cup of coffee]".
- Implementation: `openfilm-films/voice/src/render.py` (subs step). Word timings come from Whisper alignment, with one
  ASS event per word step. A `POS` list gives the placements, and `lum_at()` picks the colour from the picture's
  brightness.

## 2. Chapters and list items
- **Chapter label:** lower-case Inter Display Bold, about 76 px, centred over footage, ending with a full stop:
  "part3. the flow trigger ritual." (no space after "part"). It's white, or black on light pictures, and held about 2 s.
  No card, no sound swell.
- **Numbered list items** (when the script counts steps): a **plain white card**, "*Ingredient 1.*" in italic black
  (about 60 px) with the item's title under it in bold ("eliminate distractions"), held about 1.5 s, hard cut in and
  out. Use our own word for the list (step, rule, lesson …) from the script.

## 3. Graphs, charts and data graphics
The reference never uses flat spreadsheet charts. Data and ideas are shown as **clean 3D-look objects** with soft
studio light and a shadow on a seamless floor, usually animating (growing, rotating, rising), with the caption beside
them. The kinds used:
- **Rising arrow over glossy blocks:** a red tube arrow curving up over two or three cyan rounded cubes of growing
  height on a light grey tiled floor (growth, progress, "it adds up").
- **3D bar / pie chart:** glowing bars of bright colours rising out of a pie, with small figures standing on them
  (shares of people, comparisons). For real numbers, label each bar with the number in the caption font.
- **Venn diagram:** three flat saturated circles (green, magenta, cyan, multiplied where they overlap) on white, the
  "sweet spot" word in the middle in yellow.
- **Icons as objects:** an analogue clock or alarm clock (time), a calendar page being crossed off (days), a light bulb
  (an idea), a battery draining (energy), a red 3D X (no / wrong), a cycle of two black arrows on white (repeat),
  puzzle pieces, gears, a brain, a glowing body or head x-ray (the brain or body), a blue wire grid, soft purple
  spheres clustering (many small things becoming one).
- **Backgrounds:** pure black with the object lit, white seamless, light grey studio floor, or a deep blue gradient.
- How we make them: HyperFrames (three.js/CSS 3D) or Blender renders at 1920x1080, 2-4 s each, a slow camera push or
  the object animating in. Our own designs and numbers from the script's sources; no copied graphics.

## 4. Visuals and editing
- **Very fast cutting:** 332 shots in 481 s, **about 1.4 s a shot** on average; a new picture for almost every phrase.
  Hard cuts only, no transitions, no flicker bursts. Each clip still appears once (owner rule), so the planner uses
  short stretches of many clips plus the graphics above.
- **Literal illustration:** each phrase gets the most literal picture: "time disappears" → a pocket watch, "laser
  focused" → an extreme close-up of an eye, "chess player" → chess pieces, "studied" → an open book.
- **Mix of sources:** film and series scenes, sports moments, stock-style b-roll (eyes, hands typing, landscapes,
  people walking alone), animation, 3D renders and the data graphics, alternating so no two neighbouring shots look alike.
- **Full frame**, clean and saturated, no grain, no vignette, no rounded frame, no borders (the video-15 rounded corners
  and the clip grain do not carry over to this style unless the owner asks).
- Slow push-ins on stills and renders; footage at normal speed.

## 5. Sound
- Calm, even narration, close and dry.
- **Music bed: a laid-back, "confident and cool" funk/jazz groove** (clean bass guitar, light drums, a little brass,
  playful but never busy), measured from the speech gaps in the reference (earshot: funk z +3.3, jazz z +3.0, mood
  "confident and cool" z +2.8, instruments brass / bass guitar). It plays **continuously** under the whole video (no
  silences over 0.6 s at -45 dB in the reference). In the reference it sits only about 9-10 dB under the voice; we keep
  the owner's standing level (18-22 dB under the voice, still clearly audible on phone speakers) unless the owner says otherwise.
- **Our palette** (Kevin MacLeod, incompetech.com, CC BY 4.0; the nearest matches to the reference bed by earshot
  `compare`), in `music/`:
  - "Funky Chunk" (best overall match): the default opening bed.
  - "Smooth Lovin": smoother, for reflective chapters.
  - "Bossa Antigua": the nearest in timbre; light and warm.
  - "Covert Affair": cool and a bit mysterious, for "the problem" chapters.
  - "Hackbeat": punchier, for the "how to / do it now" chapters and the call to action.
  Change tracks between parts with 2 s crossfades; list the credits on delivery.
- Sound effects are sparse and soft: a light whoosh or tick on some graphics, nothing on the captions.
- The reference sits at -21.5 LUFS; ours stays at -15 LUFS (owner standard).

## Applies to
Every new video from the owner's next go on, replacing the video-12 "lost" captions, chapter labels and editing style
(`_styles/lost/STYLE.md`) where they differ. Rules not named here (clip handling, speech clips, music credits,
delivery) stay as in CLAUDE.md.
