# Writes src/scenes.json and src/lines.json for "You Could Be Brilliant (But You're a Coward)" (video 26), from src/narration.txt
# (the owner's approved script, text under the headings only). "# ..." lines start a chapter (no label on screen: chapters
# are YouTube timestamps only); "#! end" marks the call to action (narrated). Each line gets its scene (the owner's clips for
# it, src/scenes.md) and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
RULES = {
 1: [(r"Black Swan|You could be brilliant", "swan"),
     (r"picture a man|scrolling back", "phone"),
     (r"finds the list|Start the business|reads it slowly", "list"),
     (r"not that he forgot|every single week", "thought"),
     (r"talked about it with friends", "friends"),
     (r"watched videos|planned it|never actually", "videos"),
     (r"Twelve months|Same job", "same"),
     (r"Everyone always said|could be brilliant", "praise"),
     (r"So why is he", "question")],
 2: [(r"If you'd asked him", "working"),
     (r"In February", "research"),
     (r"In April", "gyms"),
     (r"In June", "flats"),
     (r"In September", "work"),
     (r"Always busy", "busy"),
     (r"has the vision|can see exactly|knows exactly|won't make the move", "vision"),
     (r"perfect explanation|right time\. When|saved a bit|feels ready", "waiting"),
     (r"never comes|only now|later has a way", "clock"),
     (r"strange thing|carries that list|wakes up|goes to bed", "bed"),
     (r"burning more energy", "burning")],
 3: [(r"really stopping him|laziness", "stopping"),
     (r"It's fear|Fear of finding", "fear"),
     (r"nineteen seventy eight|Berglas|choice of two drugs|One, they were told|The other would", "lab"),
     (r"Many of the people|Why would anyone|excuse|self-handicapping", "excuse"),
     (r"still planning|never truly starts|own head", "inhead"),
     (r"all that research|makes things worse|jam study|six flavours", "jam"),
     (r"more options", "options")],
 4: [(r"In October", "decide"),
     (r"gets ready|buys a course|branding|spreadsheet", "courses"),
     (r"preparing to prepare", "prepare"),
     (r"one evening|barely passed|less clever", "scroll"),
     (r"launched the exact|rough|looks cheap|logo is terrible", "launched"),
     (r"customers|learning faster", "customers"),
     (r"hits hard|wasn't smarter|more talented|more prepared|just started", "hits"),
     (r"now he's ahead|braver", "ahead"),
     (r"closes the app|in theory all year", "dark")],
 5: [(r"That night|always believed|More talent", "sees"),
     (r"two thousand seven|West Point|academy had", "cadets"),
     (r"What predicted|grit|Passion|keep going when", "grit"),
     (r"starting line", "startline"),
     (r"thing about steps|first one|second is|tenth|step two", "steps"),
     (r"whole year standing|race had started", "race")],
 6: [(r"stops waiting|Four moves", "moves"),
     (r"^First|translates it|I'm scared|disguise", "step1"),
     (r"^Second|No more courses|picks one", "step2"),
     (r"^Third|Not this week|registers|eleven minutes", "step3"),
     (r"fourth|embarrassing", "step4"),
     (r"None of these moves|few seconds", "seconds"),
     (r"picks up the phone|big conversation|Just a call|Step one", "call")],
 7: [(r"Picture him again|new list", "nextdec"),
     (r"scrolls back|business is real", "real"),
     (r"fitter", "fitter"),
     (r"move cities|visited two", "travel"),
     (r"every Sunday", "sunday"),
     (r"None of it happened|started before", "before"),
     (r"film was right|You could be brilliant", "film"),
     (r"in theory is worth|world only", "theory"),
     (r"only question|twenty twenty seven", "newyear"),
     (r"Or are you", "final")],
 8: [(r".", "end")],
}
# [DATA] beats: the line that starts the graphic -> graphic id (graphics/)
DATA = [(r"^Start the business", "january"), (r"famous jam study", "jam")]
# [LIST] beats: numbered cards shown before the line that starts the item
LIST = [(r"^First, he calls it", "Step 1.", "call it fear"),
        (r"^Second, he cuts the options", "Step 2.", "cut the options"),
        (r"^Third, he takes step one today", "Step 3.", "take step one today"),
        (r"^And fourth, he keeps going", "Step 4.", "keep going badly")]
# accent lines (amber, script header; "waiting is fear in disguise" and "braver, not better" aren't spoken word for word, so the
# lines that say them are used)
KEYS = ["you could be brilliant", "but you're a coward", "still planning", "its disguise", "step one.", "because he was braver"]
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
