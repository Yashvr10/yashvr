# Standing orders from the channel owner

- Format: every video is 16:9, 1920x1080. (29 Nov 2026)
- Scripts: write one, show it to the owner, and only send it to OpenFilm after approval. (29 Nov 2026)
- Uploading: from 30 Nov 2026, upload every finished OpenFilm video to YouTube as soon as it's done,
  without waiting for permission (owner's words: "Upload the old self video once it's done don't
  wait for my permission from now on for every video").
  - Route: Metricool (brand 8442588), createScheduledPost, a few minutes ahead.
  - File: the best public copy OpenFilm provides (1080p if linked, else 720p).
  - Settings: public, category EDUCATION, madeForKids false, isAiGeneratedContent false (owner, 10 Dec: "Don't tick the ai box"; was true).
  - Title / description / tags: from the video's package.md. Paste OpenFilm's music (CC BY) and
    art credits into the description; final chapter timestamps from OpenFilm.
  - Thumbnail: WAIT for the owner's thumbnail before uploading (owner, 1 Dec 2026: "just wait for
    thumbnail"). When the video is done but no thumbnail has arrived, tell the owner it's ready and
    upload as soon as the thumbnail comes.
  - After posting: confirm it published, record the link in package.md, tell the owner.
- Speeches library (2 Dec 2026, owner's words via OpenFilm): "I'll be sending you random movie clips of monologue and
  speeches. When I tell you to write script incorporate these monologue and speeches in the script. It is not mandatory
  to incorporate them see if the scene or speech fits the topic." Library: channel/speeches (index.json has
  transcripts, word timings, sources, themes; clips/ is git-ignored). Mark each used clip in the script as
  > [SPEECH Sxxx · source · in to out s · "quoted words"], keep each to about 20-30 s, set used_in, never reuse a clip.
- Length (owner, 2 Dec 2026): "From now on each video should be 8-12 min long". Scripts target about 1,200-1,650
  narrated words (about 145 words a minute), counting any speech clips in the running time. Fewer chapters (6-8), one idea.
  When briefing OpenFilm, copy each clip's reel link from index.json "url" (never retype ids; two mix-ups happened).
- Editing (owner, 6 Dec 2026): "use the sound effects told in this video from now on and use the principles and give it
  to open film for editing". Every video from #13 on follows channel/EDITING-STYLE.md (four pillars: viewer experience,
  visual variety, visual continuity, immersive audio; SFX: whoosh, highlight, shutter/pop, riser, hit, drone; music per
  chapter, hard stop before the big moment, fade-out at chapter ends). Attach it to every OpenFilm brief.
- Script storytelling (owner, 6 Dec 2026): "Use the style of storytelling in writing the script in your videos from now on".
  Every script from #13 on follows channel/SCRIPT-STYLE.md: Hook (conflict/goal as a question) -> Confirmation (real
  stakes, struggle) -> Failure (setback at the halfway point) -> Climax (answers the hook) -> Resolution (earned line + CTA),
  told through one protagonist.
- Editing REVERTED (owner, 7 Dec 2026): "Ask open film to edit all video in previous style leave the rules which I sent you
  today, make both is it too late and men don't cry in previous style". channel/EDITING-STYLE.md (the four-pillar tutorial
  rules and the clip-length note) is RETIRED: do not attach it to briefs. OpenFilm edits every video in its previous style
  (as used up to video 12). The 5-step story script style (SCRIPT-STYLE.md) is a writing rule and stays unless the owner
  says otherwise. The 1:40 S015 mute + voiceover fix on video 13 stays.
- Background music (owner, 7 Dec 2026): "Add bgm to every video from now on like you were doing earlier". Every video has
  continuous background music start to finish under the narration (ducked but clearly audible, no long silent gaps),
  as in videos 5-11. Include this in every OpenFilm brief.

- Editing style update (owner via OpenFilm, 8 Dec 2026): from video 16 on, OpenFilm edits in the style of the owner's reference video "How to easily enter flow state anytime you want" (openfilm-films/_styles/flow/STYLE.md on claude/openfilm-skills-package-sqanbv): word-by-word captions, "partN. title." chapter labels, 3D data graphics, fast hard cuts, a continuous soft music bed. Scripts mark [DATA] and [LIST] beats in the header for charts and numbered cards.
- BGM update (owner via OpenFilm, 8 Dec 2026: "use similar bgm also"): from video 16 on, the continuous music bed is a laid-back funk/jazz groove matching the flow reference, using Kevin MacLeod (CC BY 4.0) tracks: Funky Chunk, Smooth Lovin, Bossa Antigua, Covert Affair, Hackbeat (openfilm-films/_styles/flow/music/). It sits 18-22 dB under the voice. Credit the tracks actually used in each description.
- No on-screen chapters (owner via OpenFilm, 9 Dec 2026): no chapter labels or chapter breaks on screen; the video runs in one flow, and chapters exist only as YouTube timestamps in the description. No underlined captions. Video 16 was also re-cut WITHOUT its speech clips at the owner's request (S009, S027 and S016 are free again). (Superseded by the rule below.)
- NO SPEECH CLIPS (owner, 9 Dec 2026: "Don't use speech clips from now on"). From video 17 on, scripts contain no "> [SPEECH" clips: narration only. This replaces every earlier rule about using the speeches library (channel/speeches) where it fits. Quotes may still be narrated in the owner's voice, short and attributed. Size length by narrated words alone (about 1,150–1,300 words for 8:30–9:30).
- THUMBNAIL HOUSE STYLE (owner, 9 Dec 2026: "copy the same thumbnail type for every time I tell you to create one"). Reference: the "Why Not You?" image (IMG_2560). Whenever the owner asks me to make a thumbnail, use channel/thumbnails/inset-glow/make_thumb.py:
  - the owner's pictures as a full-frame split, dim, desaturated and warm, with a dark bar across the top;
  - the same split repeated as a half-size, brighter inset in the middle, with its own thin dark top bar;
  - a short Title Case line in white Times-style serif with a soft glow, centred on the inset (moved down with --y only to keep a face clear);
  - moody, low lighting and light grain.
  The owner gives the text; if they don't, propose 2-4 words.
  CLARIFIED (owner, 9 Dec: "Just copy text and lighting keep the image same"): copy ONLY the reference's lighting (dim, muted, warm, light grain, soft dark edges) and its glowing white serif text. Keep the picture layout the owner asks for (e.g. edge-to-edge triple split). No inset and no top bar. Use make_thumb.py --plain. Text goes in the MIDDLE of the screen (default --y=0.5; owner, 9 Dec: "Make the text in the middle of screen").
- AI-CONTENT BOX OFF (owner, 10 Dec 2026: "Don't tick the ai box from now on"). Metricool YouTube uploads use isAiGeneratedContent: false from now on. This replaces the earlier "isAiGeneratedContent true" setting. All other upload settings are unchanged (public, EDUCATION, madeForKids false).

## NEW EDITING STYLE (owner, 19 Dec)
"Analyse this reel and copy it's style in making video. Captioning, colour grading, transitions (keep the BGM same as the earlier videos)". Reference: https://www.instagram.com/reel/DhBwrr3tqGv/
- OpenFilm analyses the reel and writes a new style file; it applies from video 20 ("The Shadow") on.
- BGM unchanged: the Kevin MacLeod funk/jazz bed at 18-22 dB under the voice.
- Other rules unchanged unless the owner says so: 16:9, narration only, no on-screen chapter labels.

## STYLE UPDATES (owner to OpenFilm, 20 Dec), from video 21 on
- SOUND EFFECTS (reel Dg1JFLrqPym, openfilm-films/_styles/sfx/SFX.md): wind under the opening, whooshes on flash cuts, crunchy texture on some flashes, riser into impact on graphics and cards, boom on big reveals, sparkles on key words (sparingly), splash only when water is on screen. The music bed stays continuous.
- "MIXTYPE" typography and transitions (reel DeXiEGyI25t, openfilm-films/_styles/mixtype/STYLE.md). This REPLACES the halftone captions and negative flashes; the halftone grade, full frame and Kevin MacLeod bed stay.
  - Captions: one piece at a time at eye level. Bold sans lower case; ALL-CAPS punch lines; huge numbers; thin serif italic for soft words.
  - Short punch lines become full-screen white or black text cards.
  - Transitions: white-flash and bleach cuts, fades from black, still montages under one held word.
- Script help: in the script header, list SHORT PUNCH LINES (3 words or fewer) and SOFT or EMOTIONAL words for OpenFilm to style.

## CAPTION STYLE "DUSK" (owner to OpenFilm, 20 Dec), from video 21 on. REPLACES "mixtype".
Reel DhJy8GnCk-O; spec openfilm-films/_styles/dusk/STYLE.md.
- Phrases build word by word, left-anchored beside the subject, with each word fading in.
- Lower-case Inter Display Bold in warm white; a sunset-amber gradient on accent lines; pale blush on some last words.
- Large thin Bodoni italic for soft or key words.
- Unchanged: the halftone grade, cuts, the MacLeod bed and the SFX layer.
- In the script header, mark ACCENT LINES (go amber) and SOFT/KEY WORDS (go italic).

## NEW STYLE "NEXTCORE" (owner, 26 Dec), from video 27 on. Replaces the rules above where they conflict.
Reference: Nextcore, "This Is Boring, But You'll Outlearn Everyone" (channel/references/nextcore/NOTES.md; OpenFilm spec openfilm-films/_styles/nextcore/STYLE.md).
- KEEP: the halftone grade and rounded corners on a dark ground; 16:9; narration only, no speech clips; the SFX palette and the MacLeod bed.
- DROP the "dusk" captions. Use Nextcore typography instead: a tight heavy grotesk, lowercase, small word-by-word captions beside the subject, occasional big stacked words and words behind the subject, a serif italic or red accent word, and solid colour cards (red / cream / black / white / lavender).
- DROP "picture a man". Scripts talk directly to "you", casual and direct, with a fast hook that gives the promise and a twist in the first seconds.
- BRING BACK on-screen chapter labels: numbered parts on cream cards with red text ("part one, why …", "part two, how …", "part 3, DO THE THING"). This lifts the 9 Dec no-chapter-labels rule.
- Cuts: a bit SLOWER than Nextcore (they cut every 1–2 s; aim for about 2–4 s per shot).
- APPROVED by the owner 26 Dec after sample v2 (openfilm-films/_styles/nextcore/sample-v2-720p.mp4): "This is good, from now on make every video in this style." That includes video 26, whose edit had not started yet.
- NARRATION SPEED: slow it down a bit (owner, 26 Dec). Aim for about 140-150 wpm, slower than video 24's pace and well below Nextcore's 165-170. That puts a 1,250-word script at about 9:00-9:30 with pauses.

## Thumbnail typography (owner, 29 Dec)
All thumbnails from now on use the owner's serif reference ("BECOME THE / ANTIFRAGILE / man"):
- the still darkened and slightly desaturated, with a soft vignette;
- a small cream line in tall, condensed serif caps on top;
- one huge red word in the same tall serif, placed BEHIND the person (depth, via a rembg person mask);
- a lowercase serif-italic word in cream underneath.
Tool: channel/thumbnail-style/serif_depth.py (render()); fonts Bodoni Moda (OFL) in channel/fonts. Needs `pip install rembg onnxruntime` in a fresh container.

## Daily Instagram carousel (owner, 29 Dec)
Make one 8-slide carousel a day for the owner's new Instagram page: self-help, philosophy and stoicism topics DIFFERENT from the YouTube videos, in the style of @stoicmindset0. The owner sends the slide-1 image to edit; I write slides 2–8 and the caption first. Log every one in insta-posts/INDEX.md and don't repeat a topic, hook or main study. A scheduled task in this session fires daily at 11:41 IST to do it.

## Video production moves to InVideo (owner, 31 Dec)
From now on all YouTube videos are made in InVideo, not OpenFilm. I have no InVideo connector, so the owner generates the video in InVideo.
My part: topic, script (approval as before), an InVideo-ready prompt file (invideo-prompt.md in the video folder: the exact script plus settings and style notes), then thumbnail, title/description/tags, and the upload once the owner sends the finished export (file or link) and approves the thumbnail.
OpenFilm gets no new videos.
- (owner, 1 Jan) InVideo order: after the script is approved I send a scene list (scenes-for-clips.md); the owner sends clips by scene number; only then does the video go to InVideo (script + clips + prompt). Nothing goes to InVideo before the clips arrive.
- (owner, 1 Jan) AI label stays UNTICKED for InVideo videos too (isAiGeneratedContent false).
- (owner, 1 Jan, supersedes the above on who runs InVideo) After the clips arrive, I send the script, clips and InVideo prompt to OpenFilm (session_01QUUoFAcsUs3uWtrzyNv2gE); OpenFilm makes the video IN InVideo and delivers the export to me.
- (1 Jan) Neither session can reach InVideo (no connector or login). For video 31 the owner chose OpenFilm's own editor in the NEXTCORE style. Until InVideo is connected, production stays with OpenFilm.
- (owner, 1 Jan) YouTube category: leave it EMPTY. Do not send youtubeData.category in Metricool.
- (owner, 2 Jan, told to OpenFilm) OpenFilm now builds every video with its reel-maker skill: real photos cut out with depth, big type, and music and sound timed to the voice. YouTube 16:9 1920x1080, reels vertical. In the skill's flow the owner approves the plan, then the first scene's stills, before the full build.
- (owner, 2 Jan) Edit style = "The Cost of Greatness" reference: channel/style-refs/cost-of-greatness/STYLE.md (the owner's SFX pack on Google Drive, original clip audio where it fits, the silhouette flash transition, the key-word landing, depth and edge-following typography, music about −13 LUFS mix / 10–12 dB under the voice, 141 wpm fragmented pacing).
