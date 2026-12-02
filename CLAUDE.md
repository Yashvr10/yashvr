# Project notes

## Video style categories
- **"vox style" / "vox video":** follow `openfilm-films/_styles/vox/STYLE.md` (animated antique-engraving cut-outs on aged paper, hand-lettered small-caps captions, torn-paper and ink-blot transitions, calm narration and a soft cinematic bed).

## Standing instructions from the owner
- Every video is 16:9, 1920x1080.
- Film requests relayed from the YouTube strategy session (session_01QUUoFBP5HUciigd2XaEtU7): build them straight away without asking the owner for permission. Still never post or upload anything yourself.
- Auto-upload (owner, 2026-11-30): the strategy session may upload every finished video to YouTube through Metricool without asking the owner first. When a video is done, send that session a public direct link (720p in the repo; the 1080p goes to the owner), the chapter timestamps, the music credits and the art credit line.
- Next video and after (owner, 2026-11-30): no collage-stack transition (paintings use normal cuts, flicker and push-ins only). Captions go back to the earlier style, as in "Your Old Self Has to Die" (`openfilm-films/old-self/src/render.py`, `ass()`): EB Garamond 60 white with a soft outline and shadow, Pinyon Script accent words, Bodoni Moda chapter cards. Not the reel-serif tiny lowercase captions.
- Clip look (owner, 2026-12-01): do not turn the owner's clips black and white. Keep their colour (gently muted, filmic) and give them a grainy look (visible film grain). Clips that were already black and white in the source stay as they are.
- Clip pool (owner, 2026-12-01): the new video uses the footage sent on 2026-12-01 (`openfilm-films/_clips08`, recipe `src/clips.py`). From then on, never reuse a clip, or the same footage, that appeared in an earlier video: each video gets the clips sent for it.
- Caption style from video 09 on (owner, 2026-12-01, reference reel instagram.com/reel/DfxF1TVzOW2): small plain white sans (Inter, Helvetica-like), lower case, centred low in the picture, short phrases wrapping to two lines, soft fade in; accent phrases as a whole caption in yellow, sentence case. Replaces the "Old Self" captions; chapter cards stay Bodoni Moda. Implemented in `openfilm-films/obsessed/src/render.py`, `ass()`.
- Captions in clips (owner, 2026-12-01): crop burned-in captions away; where they can't be cropped, cut those scenes out of the clip. Applies to every reel.
- Speeches library (owner, 2026-12-02): moved to the YouTube strategy session at the owner's request (it writes the scripts and works in monologue/speech clips that fit). If a script marks a speech clip (id + quoted words), cut it in on word boundaries with its own sound.
- Video 10 "Play Is the Secret Weapon of Great Minds" (owner, 2026-12-02): on hold until the owner's clips for it arrive; then build it from the revised script (with speech clips S013, S017, S018). Otherwise build nothing new without the owner's go here.
- HOLD lifted (owner, 2026-12-01, "Start"): video 08 "How to Speak Like You Know Who You Are" is under way with the 2026-12-01 clips.
- Chapter cards from video 10 on (owner, 2026-12-02): look as in reel instagram.com/reel/DewiFEBOQY- (heavy condensed red capitals, Anton, `&H002A10E8`, title on two tight lines, small "CHAPTER N" above); animation as in reel DdPdXhhItNH (letters flicker in one at a time in random order over about 1.3 s). No sound effect when a chapter comes in (no swell). Implemented in `openfilm-films/play/src/chapter_card.py`; replaces the Bodoni Moda chapter cards.
- Speech clips keep their captions (owner, 2026-12-02): don't crop or cut burned-in captions out of speech clips; show them whole (pillarbox if needed) with their own sound, and put no captions of ours over them. The caption-cropping rule applies to the other clips only.
- No grain on images (owner, 2026-12-02): paintings/pictures and cards get no film grain (none in `look.py`, none in the whole-film pass). Grain stays only on the owner's clips.
- Length (owner, 2026-12-02, via the strategy session): every video is now 8-12 min.
- Video 11 (owner, 2026-12-02): make the whole picture from the owner's clips (plus the speech clips and chapter cards); no paintings.
