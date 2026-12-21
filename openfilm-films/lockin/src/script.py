# Writes src/scenes.json and src/lines.json for "How to Lock In When You Feel Nothing" (video 22), from src/narration.txt
# (the owner's approved script, text under the headings only). "# ..." lines start a chapter (no label on screen: chapters
# are YouTube timestamps only); "#! end" marks the call to action (narrated). Each line gets its scene (the owner's clips for
# it, src/scenes.md) and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
RULES = {
 1: [(r"Picture a man whose alarm", "alarm"),
     (r"gym bag|plan for the week|goals are clear|knows exactly", "ready"),
     (r"feels nothing|No fire|flatness", "flat"),
     (r"lies there|For the feeling|doesn't come", "waits"),
     (r"turns the alarm off", "phone"),
     (r"So how do you lock in", "question")],
 2: [(r"like this for months|doesn't care|the body|hundred videos|knows what", "months"),
     (r"every day, he waits|feeling doesn't arrive", "waiting"),
     (r"tells himself|Someday|someday became", "someday"),
     (r"honest note|depression|everyday flatness|stuck in bed", "care"),
     (r"lie hiding|motivation comes first|backwards", "lie")],
 3: [(r"fills his days|scrolls|cooks|falls asleep", "scroll"),
     (r"Endless|swipe|Maybe", "maybes"),
     (r"nineteen-nineties|Schultz|reward itself|The maybe", "dopamine"),
     (r"Berridge|wanting and its liking|barely enjoy", "berridge"),
     (r"That's his phone|drip|slow and hard|shrugs|easy one", "machine"),
     (r"real goals|slower|body takes|business takes|soaked", "slower"),
     (r"because he's broken|every spark", "spent")],
 4: [(r"makes a plan|Monday, everything|wake at five|Cold shower|notebook", "bigplan"),
     (r"Monday comes|unstoppable", "works"),
     (r"Thursday|skips the gym|By Sunday", "crash"),
     (r"next fresh start|first of the month|birthday", "calendar"),
     (r"Every time, the same|burst", "cycle"),
     (r"failed restart|trust|broken promise|less belief", "trust"),
     (r"the trap|runs on motivation|three days", "trap")],
 5: [(r"changes everything|Psychologists|behavioural activation|act first|major trial", "therapy"),
     (r"^Action first|^Feeling later", "actionfirst"),
     (r"Zeigarnik|Unfinished|start something|pull", "zeigarnik"),
     (r"researchers in Britain|One group|Another was|third got", "britain"),
     (r"Thirty five|Thirty eight|ninety one", "milne"),
     (r"barely moved|decision did", "decision")],
 6: [(r"stops waiting|Four things", "stops"),
     (r"^First|phone sleeps|scrolling before|slow rewards", "step1"),
     (r"^Second|tiny|shoes|document|keeps going", "step2"),
     (r"^Third|six fifteen|Not someday|decision is made", "step3"),
     (r"fourth|flat days|bad session|skipped", "step4")],
 7: [(r"Six months later|honest part|still doesn't", "alarm2"),
     (r"doesn't matter|shoes are by|plan was made|moving before", "moving"),
     (r"middle of the workout|spark shows|During", "workout"),
     (r"documentary|Jiro|decades|inspired|inspiration", "jiro"),
     (r"thinks about all|backwards the whole|act like that man|feeling followed", "reflect"),
     (r"fired up|reliable|To himself", "reliable"),
     (r"Locking in isn't", "final")],
 8: [(r".", "end")],
}
# [DATA] beats: the line that starts the graphic -> graphic id (graphics/)
DATA = [(r"^Not just the reward itself", "dopamine"), (r"^Thirty five percent", "milne")]
# [LIST] beats: numbered cards shown before the line that starts the item
LIST = [(r"^First, he starves", "Step 1.", "starve the cheap hits"),
        (r"^Second, he makes the start tiny", "Step 2.", "make the start tiny"),
        (r"^Third, he decides when and where", "Step 3.", "decide when and where"),
        (r"^And fourth, he does it badly", "Step 4.", "do it badly")]
# accent lines (amber, script header)
KEYS = ["he feels nothing", "action first", "feeling later", "the feeling gets a vote", "he does it badly",
        "before your feelings get a vote"]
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
        acc = next((k for k in KEYS if k in t.lower()), None) or ("again" if t == "Again." else None)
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
