# Writes src/scenes.json and src/lines.json for "Why You Don't Feel Like Yourself Anymore" (video 17), from src/narration.txt
# (the owner's approved script, text under the headings only). "# ..." lines are chapter labels ("partN. title.",
# flow style); "#! end" marks the call to action (narrated, no label); "#> Sxxx a b" lines are speech clips (their own
# picture and sound from a to b seconds, not narrated). Each line gets its scene (the owner's clips for it, src/scenes.md)
# and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
# scene for each line, in order of the story; first match within the chapter wins, else the chapter's default
RULES = {
 1: [(r"favourite song|shop|every drive|could do anything|waits for the feeling|just a song", "song"),
     (r"isn't only the song|jokes|hobbies|oldest friends", "fading"),
     (r"how he is|stranger than that|sad, exactly|like himself|question|Where did he go|ever coming back", "fine")],
 2: [(r"sneaks up|old photos|old messages|who talks|playlists", "photos"),
     (r"own room|posters|sticky note", "room"),
     (r"worry|broken|everyone else|simplest question|actually like", "worry"),
     (r"scariest part|gap", "gap")],
 3: [(r"nobody tells you|finished changing", "finished"),
     (r"two thousand thirteen|ten years|every age|end of history|finished version", "survey"),
     (r"gets stranger|Hershfield|future self|finally become|waking up", "brain"),
     (r"happened to our man|didn't lose himself|from the inside", "changed")],
 4: [(r"doesn't know any of that|tries to go back|old group|old spots|hobby|playlist|almost works", "goback"),
     (r"reunion|whole night|Same jokes|Same complaints|old roles|lonelier", "reunion"),
     (r"drive home|Nothing|hits him|door|who is he|sits in the car|lowest", "drive")],
 5: [(r"has a name|van Gennep|Boys becoming|Strangers becoming|three stages|First, you leave|Last, you enter|neither|Turner|betwixt", "rites"),
     (r"Bridges|begins with an ending|neutral zone|Empty|Nothing feels right|something new begin|isn't broken", "neutral"),
     (r"reason it feels|chrysalis|breaks down|caterpillar nor", "chrysalis"),
     (r"stays the same|Strohminger|memories|tastes|moral character|Kindness|songs changed|core of him", "core")],
 6: [(r"stops trying to go back|four things", "letgo"), (r"First, he lets|grieved|old songs and the old nights|grateful|stops trying to be him", "letgo"),
     (r"Second|fifteen|favourite things|values|treats people|nobody's watching|hasn't changed|That's him", "stayed"),
     (r"Third|Ibarra|thinking|trying things|says yes|Most don't stick", "experiments"),
     (r"fourth|nostalgia|erase the past|move back in", "thread")],
 7: [(r"year later|still doesn't hit|smiles|remembers the kid|future now|But his", "again"),
     (r"new songs", "new"),
     (r"Heraclitus|same river", "river"),
     (r"you're not\\.|becoming someone", "becoming")],
 8: [(r".", "becoming")],
}
# [DATA] beats (script header): the line that starts the graphic -> graphic id (graphics/)
DATA = [(r"^At every age, people said", "history"), (r"^Thinking about their future self", "future"),
        (r"^What mattered most was moral character", "moral")]
# [LIST] beats: numbered white cards (flow style) shown before the line that starts the item
LIST = [(r"^Every transition, he said, begins with an ending", "Stage 1.", "an ending"),
        (r"^Then comes what he called the neutral zone", "Stage 2.", "the neutral zone"),
        (r"^And only after that does something new begin", "Stage 3.", "a new beginning"),
        (r"^First, he lets the old self go", "Step 1.", "stop trying to go back"),
        (r"^Second, he finds what stayed", "Step 2.", "find what stayed"),
        (r"^Third, he runs small experiments", "Step 3.", "run small experiments"),
        (r"^And fourth, he keeps the thread", "Step 4.", "keep the thread")]
# accent captions in yellow (flow style: key phrases)
KEYS = ["feels nothing", "doesn't feel like himself anymore", "a gap where he used to be", "end of history illusion",
        "like waking up as a stranger", "he didn't lose himself", "he can't go back", "betwixt and between",
        "our man isn't broken", "moral character", "that's him", "they found out by trying things",
        "doesn't move back in", "you're becoming someone you haven't met yet", "still becoming"]
S, ch, rule_i = [], 0, 0
for para in open("src/narration.txt").read().strip().split("\n"):
    para = para.strip()
    if not para: continue
    if para == "#! end": ch += 1; rule_i = 0; continue
    if para.startswith("#>"):
        _, k, a_, b_ = para.split(); S.append(dict(id=f"sp{k}-{a_}", speech=k, a=float(a_), b=float(b_), chap=ch)); continue
    if para.startswith("#"):
        ch += 1; rule_i = 0
        S.append(dict(id=f"ch{ch}", card="part", num=ch, title=para.lstrip("# ").strip().lower(), len=0.0)); continue
    sents = re.split(r'(?:(?<=[.?!]["”\'])|(?<=[.?!]))\s+(?=["“\'A-Z])', para)
    m = []
    for t in (x.strip() for x in sents):
        if not t: continue
        if m and m[-1].count('"') % 2: m[-1] += " " + t
        else: m.append(t)
    for i, t in enumerate(m):
        rules = RULES[ch]
        for j in range(rule_i, len(rules)):            # scenes move forward only (the story's order)
            if re.search(rules[j][0], t, re.I): rule_i = j; break
        scene = rules[rule_i][1]
        for p, title, sub in LIST:
            if re.search(p, t): S.append(dict(id=f"list-{title}", card="list", title=title, sub=sub, chap=ch, len=1.4))
        data = next((g for p, g in DATA if re.search(p, t, re.I)), None)
        acc = next((k for k in KEYS if k in t.lower()), None)
        S.append(dict(id="c" + hashlib.sha1(t.encode()).hexdigest()[:10], text=t, scene=scene, data=data, acc=acc,
                      chap=ch, gap=0.55 if i == len(m) - 1 else 0.22))
json.dump(dict(scenes=S), open("src/scenes.json", "w"), indent=1, ensure_ascii=False)
lines = {x["id"]: x["text"] for x in S if "text" in x}
json.dump(lines, open("src/lines.json", "w"), indent=1, ensure_ascii=False)
words = collections.Counter(); order = []
for x in S:
    if "text" in x:
        if x["scene"] not in words: order.append((x["chap"], x["scene"]))
        words[x["scene"]] += len(x["text"].split())
print(len(lines), "lines,", sum(len(t.split()) for t in lines.values()), "words")
for c, sc in order: print(c, sc, round(words[sc] / 2.45), "s")
print("data:", [x["data"] for x in S if x.get("data")], "accents:", sum(1 for x in S if x.get("acc")))
