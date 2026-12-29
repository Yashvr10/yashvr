---
name: documentary-essay
description: Make a documentary-style video essay about a person or an idea, cut from archive clips, film shots and stills, with stacked white words, red word cards, rough red chapter titles, cut-out flash transitions, old TVs, film burns and quiet piano. Read it when someone asks for a documentary essay, a biography or motivational essay, or for this look on their clips. Not for interface demos, charts or logo films.
---

# Documentary essay

A voice tells one person's story, and every phrase gets its own shot. Type is small, white and set beside the subject,
where the shot leaves room. Red means the film itself is speaking. A quiet bed runs under everything.

The numbers below were measured on an eight-minute reference (854x480, 30 fps). Sounds were measured under a voice, so
their levels are starting points. The fonts here are the closest free ones, not the reference's own.

## Start

Copy `pages/`, `fonts/` and `sounds/` from this folder into the project. Each page in `pages/` is one device, and its
top lines hold everything to change: words, times, places, picture. For every use, copy the page under the shot's name
(`pages/12-his-plan.html`) and edit that copy.

Stack the tracks in this order, top first: words and transitions, quotes and film gate, shots, effects, bed, voice.

In an upright film every page fits itself, but `y` is a part of the height: bring a stack's lines closer together (about
0.045 apart), and for `tv.html` give the footage the box of the open screen there.

If the project has no voice, the words carry the story: fewer of them, each held long enough to read twice.

## Type

| Voice | Font | How |
|---|---|---|
| The narrator's words | Archivo 900, width 104%, tracking -0.05em | lower case, white, no shadow, no box |
| A name, once, when the person is introduced | the same, in capitals, 62 px | written on letter by letter |
| A chapter | Syne 800, thickened, rough edge, `#d3101f` | capitals, two lines, 80% of the width |
| Someone else's words | EB Garamond 400, `#e8c80f` | lower case, centered at 86% of the height |
| A year under an object | EB Garamond 400, white, 62 px | centered below it |

Sizes are px on a 1920 wide frame: 72 for the small words, 96 to 112 for the word the line is about, 150 for a year.

- Two to four lines in a stack, almost touching, each starting left or right of the one above. Never align them.
- Put the stack in the empty side of the shot, level with the subject's head or chest. Keep it off faces.
- Show only the words that carry the line. Many shots have none.
- A word appears on the frame it is said, and stays until the shot ends.

## Devices

| Page | What it is | When |
|---|---|---|
| `words.html` | words over a shot, each at its own moment: `cut`, `rise` (0.2 s up from below) or `pop` (three small frames, one blurred, then full size) | the default. `pop` for a year or number. A staircase down the frame for one slow sentence |
| `line.html` | a line written on, 0.045 s a letter, the last three fading in | a full sentence on red or black, or a name over a shot |
| `card.html` | one word at a time on `#bf1020` | a phrase that has to land. Marching left to right for a list of three |
| `chapter.html` | the chapter title; the second line comes 0.45 s after the first | a wide, calm shot, for 2.1 s with no voice |
| `reveal.html` | an object opens from a slit on black in about 1 s, then its year | a book, an article, a record |
| `row.html` | objects laid on red one after another, tilted by turns | several works or examples |
| `tv.html` | an old television with an open screen | archive of someone speaking |
| `wall.html` | six screens lit one by one | fame, noise, everyone at once |
| `quote.html` | yellow serif lines | only for archive voices |
| `flash.html` | the cut-out flash, 7 frames | see below |
| `burn.html` | a film roll running out, 13 frames | between home-movie shots |
| `gate.html` | the film frame, sprocket hole, dust and weave | over a run of home-movie shots |

`tv.html`: put the footage on a track under it, at `left: 490px; top: 236px; width: 680px; height: 524px;
object-fit: cover` on a 1920x1080 stage.

`wall.html`: a screen without a `src` is open, for a video on the track under it.

## Cuts

- Shot lengths: 1.6 s is the middle one. One in ten is under 0.6 s, one in ten over 3.2 s. The opening runs faster.
- Nearly every change is a plain cut, on a word. Cut on the phrase, not in the middle of it.
- Go in on the same still (wide, then close) for two halves of one thought.
- Three or four shots of different people walking away, held at the same place in the frame, about 0.8 s each.
- Once or twice in a film, a burst: 0.3 to 1 s shots, with no words over them.
- Stills are never still. Push in about 4.5% over the shot:
  an animation of `scale` from 1 to 1.045, as long as the clip.
- Sit archive in its own 4:3 with black sides. Do not stretch or crop it to fill.
- Grade everything a little down so it sits together: `filter: contrast(1.08) saturate(.88) brightness(.94)`.

### The cut-out flash

This is the signature. The next shot's subject lands on the end of this shot as a white shape, shows, blows out, shows
twice more, then two white frames and the next shot.

1. Cut out the subject of the next shot's first frame, at the stage's size: `openfilm media get cutout`, or any
   cut-out tool. Save it as `assets/cutout.png`. A still is easiest, since its first frame is the picture itself.
2. Set `SRC` in `flash.html`. Its clip lasts 7 frames (0.2333 s) and leads into the cut.
   Start it 7.5 frames before the cut (cut at 11.5: `at="11.25"`). On the exact frame it can lose its first picture,
   the white shape. Start `burn.html` half a frame early too.
3. Put `sounds/flash.mp3` on the clip's first frame.

Use it to bring in a new person or turn the story, about once every 30 to 60 s. It flashes, so never place two within a
second of each other.

## Sound

| File | Where | Volume |
|---|---|---|
| `flash.mp3` | first frame of a cut-out flash | 0.5 |
| `whoosh.mp3` | under an object opening; its peak is at 0.26 s | 0.25 |
| `tick.mp3` | a word that pops or cuts in, on a few of them, not all; its peak is at 0.30 s | 1 |
| `card.mp3` | each object laid on red; its peak is at 0.21 s | 0.4 |
| `tv-switch.mp3` | the television coming on | 0.4 |
| `projector.mp3` | under a run of home-movie shots; it loops | 0.2 |

Start a sound early by its peak, so the peak meets the picture. Leave most cuts silent. Chapter titles have no hit.

## Music

A bed that is felt more than heard: slow piano and soft pads, no drums. In the reference the voice sits near -23 dBFS
and the gaps between phrases near -45, so the bed is about 20 dB under the voice.

- `music-piano.mp3` for the opening and the quiet parts; `music-pads.mp3` where the story widens.
- Change the bed at a chapter. Let the title sit over the bed alone.
- Let the last word land, then hold black for several seconds while the bed dies away.
- Do not cut to its beat. The voice sets the cuts.
- Without a voice, raise the bed to about 0.8 and still leave the effects under it.
- For more: `openfilm media get music-search --prompt "sparse felt piano, ambient, documentary"`.

## Order of a film

1. **Opening, up to 90 s.** Ordinary lives in quick cuts, then the question the film asks.
2. **Name.** The person, the name written on, a year that pops, their work as an object on black.
3. **Chapters, two to four.** A title, the story in slower shots, one archive quote, one red card with the point.
4. **End.** The idea turned back to the viewer. A last line on black.

## Check

- `openfilm look` at the middle of every worded shot: no word over a face, none cut by the frame.
- Look at each of a flash's 7 frames and at the frame after it: the cut-out must sit exactly where the next shot's
  subject is.
- Use footage, stills and music the person has the right to use.
