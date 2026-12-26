# Writes src/scenes.json and src/lines.json for "You Could Be Brilliant (But You're a Coward)" (video 26, script v3, Nextcore
# storytelling), from src/narration.txt (text under the headings only). "# ..." lines start a chapter: the four parts get
# numbered cream chapter cards, the intro and close get none. Each line gets its scene (the owner's clips for
# it, src/scenes.md) and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
# scenes numbered as the strategy session's 61-scene list the owner labels clips by (scenes-for-clips.md, 26 Dec)
RULES = {
 1: [(r"You could be brilliant", "n01"),
     (r"That's a line|if you're honest", "n02"),
     (r"year is ending", "n03"),
     (r"All those things", "n04"),
     (r"Where are they", "n05"),
     (r"hard part", "n06"),
     (r"nerve to start", "n07"),
     (r"what this video is about", "n08")],
 2: [(r"fair to you", "n09"),
     (r"researching", "n10"),
     (r"feels like progress", "n11"),
     (r"perfect explanation", "n12"),
     (r"^It doesn't exist", "n13"),
     (r"later always", "n14"),
     (r"you're not resting", "n15"),
     (r"follows you", "n16"),
     (r"burning more", "n17"),
     (r"business idea", "n18"),
     (r"conversation you need", "n19"),
     (r"doesn't make things easier", "n20")],
 3: [(r"not laziness", "n21"),
     (r"afraid of finding out", "n22"),
     (r"in your head, you could", "n23"),
     (r"Psychologists have a name", "n24"),
     (r"classic experiment", "n25"),
     (r"A lot of the unsure", "n26"),
     (r"^Why\?", "n27"),
     (r"still planning", "n28"),
     (r"all that research", "n29"),
     (r"More options", "n30"),
     (r"Every extra course", "n31"),
     (r"somewhere to hide", "n32")],
 4: [(r"part that stings", "n33"),
     (r"someone dumber", "n34"),
     (r"website looks cheap", "n35"),
     (r"have customers", "n36"),
     (r"know someone like this", "n37"),
     (r"one day you're scrolling", "n38"),
     (r"hits you in the chest", "n39"),
     (r"ahead of you", "n40"),
     (r"Not because they're better", "n41"),
     (r"isn't just a feeling", "n42"),
     (r"starting line", "n43"),
     (r"first step\?", "n44"),
     (r"second step", "n45"),
     (r"never get to step two", "n46"),
     (r"standing at the start line", "n47")],
 5: [(r"get off the start line", "n48"),
     (r"^One\.", "n49"),
     (r"^Two\.", "n50"),
     (r"^Three\.", "n51"),
     (r"^Four\.", "n52"),
     (r"more confidence", "n53"),
     (r"nobody tells you", "n54")],
 6: [(r"almost over", "n55"),
     (r"That's okay", "n56"),
     (r"next December", "n57"),
     (r"business is real", "n58"),
     (r"None of it happened", "n59"),
     (r"only question", "n60"),
     (r"Because you could be brilliant", "n61")],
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
