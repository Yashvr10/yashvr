# Think in Loops

The user's script for the next video was pasted in chat on 28 Nov 2026. It is about 5,000 words: the Wright brothers
versus Langley, goals versus loops, loops for work and for life, how to build a loop, the weekly review, and Groundhog Day.
Wait for the user's go-ahead before making it.

Open points to settle when they ask:
- Its source. It reads like a published essay (first person, "one-person studio", book citations with the titles missing).
  If it isn't the user's own writing, rewrite it in our own words rather than narrate it verbatim.
- Length. Read verbatim, it is about 33 minutes of narration.
- Style. Default to the same pipeline as the last films (My Voice, the grain and old-TV look, public-domain art, Kevin
  MacLeod music). Groundhog Day is mentioned only in words: no film clips or stills.

## Visual reference (29 Nov)
The user wants visuals like the Instagram reel https://www.instagram.com/reel/DbLEz7-IpKJ/ (Jack Gordon, 41 s, on
Spengler). I downloaded and watched it frame by frame (a local copy is in the scratchpad, not committed):
- Footage: 1970s colour documentary film (Kodachrome-like). Warm and faded, with deep crushed blacks, rich reds and ambers,
  soft focus, a slight vignette, 4:3. The subjects are Greek ruins and temples, marble statues and reliefs, vase
  paintings, and nature (poppies, olives, grapes, trees, sea, storm clouds), with slow pans and push-ins.
- Pace: fast. A new shot every 1 to 1.5 s, hard cuts, about 30 shots in 41 s.
- Captions: one short phrase at a time, in small white bold condensed sans-serif lowercase, on a black strip at the bottom
  centre.
- It ends on the creator talking to camera.
- Its footage carries a "GW" watermark from a copyrighted documentary, so none of it can be reused.

Plan, once the user says go: public-domain archival footage with the same look. That means Prelinger Archives and Library
of Congress films (1940s–70s Kodachrome industrial and educational films: workshops, craftsmen, bicycles, kitchens,
offices, athletes, nature, seasons, clocks), the Wright brothers' 1908–09 flight films, and NASA. Grade it warm and faded
with crushed blacks, grain and a vignette, and cut every 1 to 2 s. Ask whether the captions should follow the reel's style.

## How it was made (29 Nov)
The user chose the reel's style and the full length, retold in our own words (`src/narration.txt`, 9 chapters, about 4,500 words).
- Voice: My Voice, from the VoiceStudio session (462 lines, 18 of them re-recorded after a transcription check), loudness-matched into `assets/vo`.
  Caption timings come from `src/align_whisper.py`.
- Footage: `src/footage.py` collected 532 colour clips from Prelinger Archives films. Each film's saturation is measured,
  because archive.org's colour flag is often wrong. `src/wright.py` adds 29 clips of real Wright brothers flight film
  (1909, Public Domain Mark; DoD CC0). Every clip was checked on contact sheets, and 76 were rejected (`src/rejected-clips.json`)
  for on-screen text, brand logos, dark frames or people talking to camera.
- Render: `src/render.py plan | audio | shots | video OUT`, using ffmpeg directly. It makes a hard cut about every 1.9 s on word starts,
  adds reel-style lower-case captions (Oswald SemiBold on a black box), grades every shot warm, faded and grainy with a vignette,
  and mixes seven Kevin MacLeod tracks (CC BY 4.0) to -14 LUFS.
- Result: 31:16, with 968 shots from 458 clips (none used more than 3 times). `thumbnail.html` → `thumbnail.jpg` uses the 1909 flight over the haystack.
  `description.md` has the title, chapters, music credits, tags and the full footage list. The 720p copy is in `video/`.
