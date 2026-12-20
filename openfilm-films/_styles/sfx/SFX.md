# Sound effects (from video 21 on)

Reference: owner, 2026-12-20, reel instagram.com/reel/Dg1JFLrqPym (an SFX tutorial over a travel montage, 23 s,
the same 11.5 s sequence twice, with the effect in use highlighted on screen).

## What the reel does (measured from the on-screen highlight, first pass)

| t (s) | effect | on screen |
|---|---|---|
| 0.2 | wind | opening road shots, under everything |
| 1.0 | whoosh | fast pan |
| 1.2 | sparkles | a handwritten title appears |
| 1.7 | whoosh | pan |
| 2.4 → 3.0 | riser → impact | mirror shot builds, hit on the football kick / motorbike |
| 5.0 | whoosh | move |
| 5.6 | crunchy texture | stylised orange flash shot |
| 6.1 | whoosh | jeep / water |
| 7.0 | water splash | jeep splashes through water |
| 9.4 → 9.9 | impact → boom | truck / mountain reveal (the biggest moment) |
| 11.0 | whoosh | leaf, out |

The patterns behind it:
- Wind sits under the opening as an air bed.
- A whoosh goes on every fast move or cut, about every 0.5-1.5 s in the reel.
- Sparkles go on text and titles appearing.
- A short riser (~0.6 s) leads into each hit. The bed thins out just before the hit, a near-silent breath of 0.3-0.5 s.
- An impact goes on action beats; a boom on the one big reveal of the sequence.
- A crunchy texture goes on stylised or flash shots.
- The SFX are literal: water splash on water.

## How we use it

Our videos are 8-12 min of narration, not a 23 s showcase, so the same grammar is used more sparingly: at least 2.5 s between effects, all clearly under the voice. `sfx.py` does it automatically from the plan:

| moment in our films | effect |
|---|---|
| first seconds of the film | wind, -40 LUFS, 6 s, fades |
| negative-flash cuts (every other clip change) | whoosh; every third one a crunch instead |
| into a 3D graphic or a numbered card | riser (1.8 s, cuts off on the frame) + impact |
| first and last graphic or card (the big reveals) | riser + boom, with the bed dipping ~6 dB for 0.35 s before it (a beat, so the continuous-music rule holds) |
| serif key words (the big caption words) | sparkle, at most one every 25 s |
| water on screen | splash (`kit/water.mp3`) by hand, only when the footage shows water |

Levels, as each sound's own integrated loudness (the narration is at -17 LUFS):

| sound | level |
|---|---|
| boom | -26 |
| impact | -27 |
| whoosh | -31 |
| crunch | -32 |
| splash | -32 |
| riser | -33 |
| sparkle | -35 |
| wind | -40 |

The music bed is unchanged: continuous, 18-22 dB under the voice.

## Kit (`kit/`)

All licensed for use, reused from earlier films:

| file | role | source |
|---|---|---|
| `wind.mp3` | wind | "winter wind in trees.wav" by lwdickens, CC0 (Freesound via Openverse), 24 s cut |
| `whoosh.mp3` | whoosh | Pixabay Content License |
| `whoosh-big.mp3` | whoosh-big | Pixabay Content License |
| `sparkle.mp3` | sparkles | Pixabay Content License |
| `riser.mp3` | riser | Pixabay Content License |
| `impact.mp3` | impact | Pixabay Content License |
| `crunch.mp3` | crunchy texture (`glitch-1`) | Pixabay Content License |
| `boom.mp3` | boom (deep boom with long tail) | OpenFilm library, CC0 |
| `water.mp3` | water | OpenFilm library, CC0 |

There is no dedicated splash file yet (Openverse and Mixkit were rate-limiting on 2026-12-20). Add one to `kit/` the first time a film shows water.

Credit line for the package: "Sound effects: Pixabay, Freesound (CC0), OpenFilm library."
