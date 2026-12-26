# Reference style "nextcore"

## House style (owner's decision, 2026-12-26; from video 27 on)
"Keep the rounded corners halftone grade don't keep dusk caption. Don't keep picture A man bring in the chapter labels. Keep cuts a bit
slower than the next core." Relayed by the strategy session, with the answers on bed level and length:
- **Keep:** the halftone grade (warm soft grade with bloom and vignette, plus the 6 px dot screen multiplied at 0.10); rounded corners
  (1792x1008, radius 40, on `#0B0B0C`); the SFX palette; the continuous MacLeod bed at **18-22 dB under the voice**; 16:9; narration only.
- **From Nextcore:** the typography (section 2) and the colour cards (red, cream, black, white, lavender).
- **Chapters:** on screen again, as numbered cream `#EDF4D2` cards with red text ("part one,\Nthe man who reacts"), about 1.9 s,
  with a one-beat dip in the bed.
- **Cuts:** about **2-4 s a shot** (the reference cuts every 1-1.5 s). Shorter lines carry the same shot on; cards stay short.
- **Scripts:** talk to "you"; no "picture a man" (the strategy session writes them). Length 8-10 min.
- Sample v2 (`sample.py` -> `sample-v2-720p.mp4`) is this mix. v1 (`sample-720p.mp4`, `sample-round-720p.mp4`) predates the decision.


Reference: "This Is Boring, But You'll Outlearn Everyone" by Nextcore (@your.nextcore), youtube.com/watch?v=HK3ijv1Q9Ow
(2:32, 1920x1080, 30 fps). The owner asked for it on 2026-12-26: "I want same kind of videos the way of storytelling (hook, narration),
the fonts, the typography etc. Copy everything." The analysis comes from its frames (1 per second, plus closer stills) and a
word-timed transcript. Nothing from the video itself is reused.

Sample: `sample.py` makes a 1-minute cut of video 24 "Why Calm Men Win" (its recorded lines and the owner's clips) in this style:
`sample-720p.mp4` (full frame, as in the reference) and `sample-round-720p.mp4` (the standing rounded-corner frame).

**Settled by the house style above.** Earlier open questions: these three things in the reference go against standing rules in CLAUDE.md:
1. On-screen "part one, ..." chapter cards. The standing rule since video 16 is no on-screen chapters.
2. Full frame with no rounded corners. The standing rule since video 22 is rounded corners on every video.
3. The music bed sits about 10-14 dB under the voice. The standing rule is 18-22 dB.

The sample follows the reference on 1 and 3, and comes in both versions for 2.

---

## 1. Storytelling

### Voice and person
- The narrator speaks to **you**, second person, all the way through ("If you want to outlearn almost everyone around you…",
  "You want something new.", "you're going to hit walls"). There's no protagonist and no "picture a man". The viewer is the
  example. "I" turns up once, late, to concede a point ("I know, going back over an idea you already touched feels slow."),
  and a few "we/us" lines bring the viewer close ("Most of us chase novelty…").
- The tone is a calm, flat, slightly dry older-friend voice: confident and unhurried, with no drama and no music swells.
  It sometimes uses conversational asides: "And honestly, that's good. Hear me out." / "Look, if you can handle ten minutes…"
- The pace is about **165-170 words a minute**, quicker than our ~147. There are almost no pauses: a breath between sentences,
  and half a second at each "Part N".

### Length and shape
- **Short.** About 2:30 and 420 words. A thesis, three parts and a close, with no runway and no filler.
- Structure:
  1. **Hook (0:00-0:20).** One sentence holds the promise, a condition and the hard truth: "If you want to [result] without
     [the usual price], you have to get comfortable with [the unsexy thing]." Then it names the enemy and why most people fail:
     "Most people refuse to do it because it feels slow and stupid, which is exactly why they stay stuck…"
     There's no story, no scene and no question. The whole idea of the video is in the first 10 seconds.
  2. **Part 1: why the trap feels good** (0:20-1:00). It describes the viewer's own behaviour back to them ("When you read a
     good explanation… your brain recognizes the words and thinks you've locked it in"), then the cost ("A week later… it's gone").
  3. **Part 2: how it actually works and what to do** (1:00-1:50). A simple mental model ("Think about how a system works.
     You put an input in, and you get an output out."), then a short concrete routine given as plain imperatives
     ("Write down the core idea yourself. Close the tab… Give it some time… grab a blank sheet of paper.").
  4. **Part 3: what it'll feel like** (1:50-2:30). The honest catch ("you're going to notice something annoying"), reframed as
     the edge ("that's good… you're already doing something most people won't stick with").
  5. **Close (last 10 s).** It restates the hook's promise in the same words ("So, if you want to outlearn everyone…"), then gives a
     two-part aphorism: "the person who learns the most isn't necessarily the person who consumes the most. It's the person who
     remembers enough to do something with it." There's no call to action, no "comment below" and no outro.
- Chapters are numbered and named on screen, in lower case: "part one, why moving on feels good" / "part two, how repetition
  actually works" / "part 3, run the reps". The narration says only "Part 1." / "Part 2." / "Part 3."

### Sentences
- They're short and declarative, often fragments in threes: "You want something new. A new video. A new trick."
- Contrast pairs carry the argument: recognising vs recalling, input vs output, novelty vs repetition, consumes vs remembers.
- It uses everyday, concrete verbs and objects (highlighting, nodding along, close the tab, a blank sheet of paper) and no jargon.
  Research is folded in as plain mechanism ("your brain has to rebuild the link and make it stronger"). It names **no studies,
  no researchers and no years**, and gives no numbers beyond the everyday ("10 minutes", "five videos in one sitting").
- Some lines push gently against the viewer ("which is exactly why they stay stuck").

### What our scripts would need to change
- **Person.** Write to "you" instead of "picture a man". Our composite man would become the viewer's own day.
- **Hook.** Open on the promise and the hard truth in one sentence, not on a scene. Fold the stakes into the first 10-15 s.
- **Length.** The reference runs 2:30. Our standing length is 8-12 min, so a long video in this mould would have 5-7 parts, each
  with the same rhythm (the trap, the mechanism, what to do, what it feels like). The owner should confirm the length.
- **Research.** The reference names no studies. Our scripts name researchers and years; they could keep one short mention per part
  or turn the research into plain mechanism, as the reference does.
- **Ending.** End on the hook's promise repeated, then a two-part aphorism. Drop the comment call to action (the reference has none).
- **Delivery.** VoiceStudio would read it a little quicker and flatter (about 165 wpm), conversational, with tight pauses.
  Asides like "Hear me out." and "Look," are part of it.
- The sample keeps video 24's third-person lines (the voice can't be changed for a sample). It's recut to open on the question,
  the nearest thing it has to a thesis hook.

---

## 2. Picture

### Footage
- Film, series, anime and cartoon clips (Good Will Hunting, Whiplash, The Social Network, Bruce Almighty, Kung Fu Panda,
  The Croods, 500 Days of Summer, Rocky III, Ratatouille, Steve Jobs footage, among others), with archival scans, a brain MRI and
  low-poly grey 3D figures. Each shot illustrates the phrase literally ("a week later" → a white card; "six hours" → a cube timer).
- Shots change on **almost every phrase, about every 1.0-1.5 s**, with some 3-4 s holds on a face while a sentence builds.
- **Full frame**, natural film colour, light contrast. No halftone, no grain, no vignette.
- Simple 2D motion graphics: flat icons orbiting a person silhouette on white, a small YouTube-player icon on a red card, a
  hand-drawn skeleton line drawing on white, a spotlight cone.

### Cards (flat colour, full screen)
| card | colour | text |
|---|---|---|
| red | `#EA0627` | small white lower-case phrase, centre or left-centre, sometimes a small icon beside it |
| cream (chapters) | `#EDF4D2` | "part one," / "why moving on feels good" in red `#E60C2E`, small, centred, two lines |
| black | `#000000` | tiny white text (single words: "or six", "gone.", "REPETITION.") |
| white | `#FFFFFF` | small black "a week later"-style time phrases |
| lavender | `#968CD5` | huge cream (`#EDF2D2`) stacked words right-aligned ("and / honestly / that's good"), a tiny italic aside ("hear me") |

### Typography
- **One heavy grotesk** (Helvetica Neue / Neue Haas Bold style) with very tight tracking (about -0.07 em), so the letters nearly
  touch. **Lower case** throughout. Our match is **Inter Display Bold** at -0.07 em (Inter Display Black for caps words,
  Inter Display Light Italic for the thin italic).
- **Body captions:** white, about 100-110 px at 1080p (x-height about 45 px), no box, a faint soft shadow. Two lines at most, 2-4 words
  a line, building **word by word in time with the voice** (hard pop, no fade). A new phrase replaces the old one.
- **Placement moves shot by shot**, into the empty part of the frame: left-middle, right-middle, centre, or beside a face.
  Some stretches drop to **small subtitle-style text, bottom-centre** (about 50 px).
- **Accents, one or two words in a phrase:**
  - pale lime `#F2FFAA` (the same weight): "highlighting", "chase novelty";
  - red `#E60C2E` bold italic: "look if you can handle 10 minutes";
  - thin grey italic inside a bold word: "with the m*ost* *unsexy*", "the next *day*";
  - ALL CAPS small (Black weight): "TEST", "AND ACTUALLY USE THEM", "REPETITION.";
  - blue `#2B4CF0` caps over a light shot: "ONCE YOU'VE RECALLED".
- **Big stacked words:** 3-4 words, one per line, about 160-190 px, right- or left-aligned in the top corner, building word by word
  ("feels / like a / waste", "like / highlighting / or nodding"). About every 20-30 s.
- **Fun captions:** now and then a cartoon title card is cut in as a joke ("ONE WEEK LATER…" in a SpongeBob-style card).

### Transitions
- Hard cuts. No push transitions or flashes, apart from a quick blur-in on a few shots. Cards cut in and out hard.
- Slow push-ins on some holds.

## 3. Sound
- **Music:** one soft, steady bed under everything, low and unobtrusive (lo-fi/ambient). In the pauses it sits about 4-6 dB under
  the speech level, about 10-14 dB under the voice peaks. It **dips to near silence for about half a second at each "Part N"** card.
  It stays the same all through (no mood changes). The track isn't credited; for us the MacLeod palette's calmer tracks
  (Smooth Lovin, Bossa Antigua) are the nearest match.
- **SFX:** light. Soft whooshes and pops on some cuts and cards, a click on big stacked text. No booms, no risers.
- Loudness about -25.6 LUFS integrated (quiet by YouTube standards). We keep our -15 LUFS master.

## 4. Build notes (sample.py)
- Timeline: voice lines back to back with 0.18 s gaps (tighter than our usual 0.22-0.55 s); a part card holds 1.9 s.
- Captions: ASS with `\fsp` tracking; chunks of up to 4 words, split 2+2 over two lines, each word a new event (hard pop).
- Card text: the cream part card in red; a white "time card" phrase; a lavender card with big cream stacked words.
- Picture: natural colour (`eq=contrast=1.05`), a slow push-in, no grade overlay.
