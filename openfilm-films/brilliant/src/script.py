# Writes src/scenes.json and src/lines.json for "You Could Be Brilliant (But You're a Coward)" (video 26, script v3, Nextcore
# storytelling), from src/narration.txt (text under the headings only). "# ..." lines start a chapter: the four parts get
# numbered cream chapter cards, the intro and close get none. Each line gets its scene (the owner's clips for
# it, src/scenes.md) and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
RULES = {
 1: [(r"You could be brilliant|Black Swan", "swan"),
     (r"year is ending", "yearend"),
     (r"All those things", "list"),
     (r"Where are they|Still in your head", "head"),
     (r"hard part|never talent|enough of that", "talent"),
     (r"nerve to start", "nerve"),
     (r"what this video is about", "promise")],
 2: [(r"fair to you", "fair"),
     (r"researching", "research"),
     (r"feels like progress|isn't progress", "progress"),
     (r"perfect explanation|saved a bit|know a bit|calm down", "waiting"),
     (r"right time\. It|only now", "clock"),
     (r"later always", "clock"),
     (r"you're not resting|Every morning|Every night", "weight"),
     (r"follows you", "follows"),
     (r"burning more energy", "burning"),
     (r"business idea", "idea"),
     (r"conversation you need", "talk"),
     (r"doesn't make things easier", "bigger")],
 3: [(r"not laziness", "notlazy"),
     (r"It's fear|afraid of the work", "fear"),
     (r"in your head, you could|never really try", "inhead"),
     (r"Psychologists|classic experiment|One, they were told|The other would", "lab"),
     (r"A lot of the unsure", "worse"),
     (r"Why\? Because|still planning", "excuse"),
     (r"all that research|jam study|six flavours", "jam"),
     (r"More options", "options"),
     (r"Every extra course|somewhere to hide", "tabs")],
 4: [(r"part that stings|someone dumber|just started", "stings"),
     (r"website looks cheap", "cheap"),
     (r"have customers", "customers"),
     (r"know someone like this", "school"),
     (r"one day you're scrolling", "scroll"),
     (r"hits you in the chest|could doesn't count", "chest"),
     (r"ahead of you|Not because|braver", "ahead"),
     (r"isn't just a feeling|West Point|Grit was|keep going when", "cadets"),
     (r"starting line", "startline"),
     (r"first step\?|terrifying|second step", "steps"),
     (r"never get to step two", "steptwo"),
     (r"standing at the start line", "stretch"),
     (r"race already", "race")],
 5: [(r"get off the start line", "moves"),
     (r"^One\.", "step1"),
     (r"^Two\.", "step2"),
     (r"^Three\.", "step3"),
     (r"^Four\.", "step4"),
     (r"more confidence", "seconds"),
     (r"nobody tells you|Courage doesn't", "courage")],
 6: [(r"almost over", "over"),
     (r"could have started|too busy being afraid", "couldhave"),
     (r"That's okay", "okay"),
     (r"next December|scroll back to the list", "nextdec"),
     (r"business is real", "real"),
     (r"fitter", "fitter"),
     (r"never felt ready|started anyway", "anyway"),
     (r"only question", "newyear"),
     (r"Because you could be brilliant|in theory|world only", "final")],
}
# [DATA] beats: the line that starts the graphic -> graphic id (graphics/)
DATA = [(r"^All those things", "january"), (r"famous jam study", "jam")]
# [LIST] beats: numbered cards shown before the line that starts the item
LIST = [(r"^One\. Call it", "Step 1.", "call it fear"),
        (r"^Two\. Cut the options", "Step 2.", "cut the options"),
        (r"^Three\. Take step one", "Step 3.", "take step one today"),
        (r"^Four\. Keep going", "Step 4.", "keep going badly")]
# accent lines: big stacked words (up to 4 words) or pale lime
KEYS = ["you could be brilliant", "could doesn't count", "somewhere to hide", "you started anyway", "you actually do"]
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
