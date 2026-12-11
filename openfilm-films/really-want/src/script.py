# Writes src/scenes.json and src/lines.json for "Is This the Life You Really Want?" (video 19), from src/narration.txt
# (the owner's approved script, text under the headings only). "# ..." lines are chapter labels ("partN. title.",
# flow style); "#! end" marks the call to action (narrated, no label); "#> Sxxx a b" lines are speech clips (their own
# picture and sound from a to b seconds, not narrated). Each line gets its scene (the owner's clips for it, src/scenes.md)
# and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
# scene for each line, in order of the story; first match within the chapter wins, else the chapter's default
RULES = {
 1: [(r"Sunday evening|weekend|weight", "sunday"),
     (r"Tomorrow is Monday|commute|meetings|eight hours", "monday"),
     (r"On paper|steady job|salary|apartment|car he's|proud", "paper"),
     (r"why does every Sunday|holiday", "holiday"),
     (r"sofa|scrolling|dodging|life I really want|why can't I leave", "sofa")],
 2: [(r"answer that|how he got here", "back"),
     (r"degree|father|safe|respectable", "degree"),
     (r"job\?|paid more|friends|winning", "job"),
     (r"apartment|online|kind of man", "apartment"),
     (r"chose every part|wants were his", "chose"),
     (r"Girard|mimetic|rarely want|copy desire|children|pick a goal|someone else wanting|want it too", "girard"),
     (r"didn't build|everyone around him|living inside", "inside")],
 3: [(r"doubt|cure|next thing|raise|phone|watch|few weeks|faded", "nextthing"),
     (r"Psychologists|nineteen seventy eight|Brickman|lottery|thrilled|much happier|less pleasure", "lottery"),
     (r"used to almost anything|new car|bigger salary", "used"),
     (r"Fight Club|things you own|upgrade|payment|car loan|rent|lifestyle|chose anymore|afford to lose", "owning"),
     (r"hundred and fifty|Thoreau|quiet desperation|Quiet|on fire|going out", "thoreau")],
 4: [(r"has a plan|next level|works harder|Late nights|Weekends|says yes", "works"),
     (r"two years|it happens|promotion|bigger title|bigger office", "promotion"),
     (r"parents to dinner|proud|lies awake|never comes|Sunday dread|more to lose", "dinner"),
     (r"retirement party|thirty five|speech|workshop|Maybe now|own future", "retirement"),
     (r"worst part|doesn't leave|lease|easier|safe|people say", "lease"),
     (r"Economists|status quo|unsure|stick with|changing feels|staying isn't nothing|choice too", "statusquo")],
 5: [(r"real risk|Gilovich|regret|surprising|short term|mistake|bad decision|lifetime|never did|chances|didn't try", "regret"),
     (r"retirement party wasn't|never existed", "workshop0"),
     (r"stranger study|Levitt|website|flip a coin|twenty thousand|Heads|Tails|Six months|happier", "coin"),
     (r"every leap|far too long|feels safe|clicks|whether leaving|riskier", "clicks")],
 6: [(r"storm out|burn it all|fear decide|four things|First|traces|writes down|Where did I get|Some came|keeps the ones", "trace"),
     (r"Second|tries the life|carpenter|Saturdays|ideas die|feel shorter", "tries"),
     (r"Third|handcuffs|sells the car|cuts his costs|saves|survive|Freedom|bank account", "loosen"),
     (r"fourth|sets a date|deadline|always wins|picks a day|someday|A date", "date")],
 7: [(r"year and a half|Sunday evening again|not rich|parents|earns less|smaller place", "again"),
     (r"weight on his chest|own workshop|hands|weeks are hard|scary|first time", "ownshop"),
     (r"thinks about the man|His does", "hisdoes"),
     (r"life you really want|escape", "real")],
 8: [(r".", "real")],
}
# [DATA] beats (script header): the line that starts the graphic -> graphic id (graphics/)
DATA = [(r"^But a while later, they weren't much happier", "lottery"), (r"^But over a lifetime, it flips", "regret"),
        (r"^The people who'd made the change were, on average, happier", "coin")]
# [LIST] beats: numbered white cards (flow style) shown before the line that starts the item
LIST = [(r"^The degree\?", "Want 1.", "the degree: his father's"),
        (r"^The job\?", "Want 2.", "the salary: his friends'"),
        (r"^The apartment\?", "Want 3.", "the apartment: the internet's"),
        (r"^First, he traces every want", "Step 1.", "trace every want"),
        (r"^Second, he tries the life", "Step 2.", "try the life before you jump"),
        (r"^Third, he loosens the handcuffs", "Step 3.", "loosen the handcuffs"),
        (r"^And fourth, he sets a date", "Step 4.", "set a date")]
# accent captions in yellow (flow style: key phrases)
KEYS = ["is this the life i really want", "none of the wants were his", "mimetic desire", "the next thing",
        "the things you own end up owning you", "quiet desperation", "it never comes", "sees his own future",
        "staying is a choice too", "what they never did", "whether staying is riskier", "freedom isn't a feeling",
        "not someday", "the wants are his", "his does", "escape from on a sunday night", "starting now"]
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
