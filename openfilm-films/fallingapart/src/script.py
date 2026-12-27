# Writes src/scenes.json and src/lines.json for "How to Live While Falling Apart" (video 28, Nextcore house style), from src/narration.txt (text under the headings only). "# ..." lines start a chapter: the four parts get
# numbered cream chapter cards, the intro and close get none. Each line gets its scene (the owner's clips for
# it, src/scenes.md) and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
# scenes numbered as the strategy session's 63-scene list the owner labels clips by (scenes-for-clips.md, 27 Dec)
RULES = {
 1: [(r"^Everything is falling apart at once", "n01"),
     (r"Maybe it's the job", "n02"),
     (r"Maybe it's your family", "n03"),
     (r"show up on Monday", "n04"),
     (r"answer emails", "n05"),
     (r"Then you get home", "n07"),
     (r"So you do what most people do", "n08"),
     (r"Here's the twist", "n09"),
     (r"^And you don't have to wait", "n10"),
     (r"You can learn to live", "n11"),
     (r"So in this video", "n12")],
 2: [(r"your mind does something cruel", "n13"),
     (r"It takes this moment", "n14"),
     (r"The breakup becomes", "n15"),
     (r"The job loss", "n16"),
     (r"bad diagnosis", "n17"),
     (r"doesn't feel like a chapter", "n18"),
     (r"when you look around", "n19"),
     (r"And you're just trying", "n20"),
     (r"So you start to believe", "n21"),
     (r"what the research actually says", "n22"),
     (r"George Bonanno", "n23"),
     (r"The most common response", "n24"),
     (r"^Not feeling nothing", "n25"),
     (r"^Still going to work", "n26"),
     (r"That's not rare", "n27"),
     (r"Which means the voice", "n28"),
     (r"^It feels permanent\.", "n29")],
 3: [(r"what do most of us do", "n30"),
     (r"^No gym", "n31"),
     (r"It sounds sensible", "n32"),
     (r"here's the problem", "n33"),
     (r"the longer you wait", "n34"),
     (r"The friends who used to call", "n35"),
     (r"The gym habit", "n36"),
     (r"The small things", "n37"),
     (r"here's the cruel part", "n38"),
     (r"You cut off your support", "n39"),
     (r"Pema", "n40"),
     (r"Things don't really get solved", "n41"),
     (r"Read that twice", "n42"),
     (r"Because if life", "n43"),
     (r"^This is real life", "n44"),
     (r"So waiting for things", "n45")],
 4: [(r"So how do you actually do it", "n46"),
     (r"^Move one", "n47"),
     (r"^Move two", "n48"),
     (r"Getting it out of your head", "n49"),
     (r"^Move three", "n50"),
     (r"Researchers who study", "n51"),
     (r"^Move four", "n52"),
     (r"An anchor doesn't stop", "n53"),
     (r"too heavy to carry", "n54"),
     (r"It's how strong people", "n55")],
 5: [(r"come back to where", "n56"),
     (r"Viktor Frankl", "n57"),
     (r"You can't always choose", "n58"),
     (r"So don't wait", "n59"),
     (r"A month from now", "n60"),
     (r"That's not nothing", "n61"),
     (r"Things will come together again", "n62"),
     (r"And you'll still be here", "n63")],
}
# [DATA] beats: the line that starts the graphic -> graphic id (graphics/)
DATA = [(r"^The most common response wasn't collapse", "resilience")]
# [LIST] beats: numbered cards shown before the line that starts the item (the four moves)
LIST = [(r"^Move one\.", "Move 1.", "shrink the day"),
        (r"^Move two\.", "Move 2.", "write it out"),
        (r"^Move three\.", "Move 3.", "talk to yourself like a friend"),
        (r"^Move four\.", "Move 4.", "keep one anchor")]
# accent lines: big stacked words (up to 4 words) or pale lime
KEYS = ["it was resilience", "it's freeing", "that's living", "keep one anchor", "is lying"]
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
            if re.search(p, t) and not any(x.get("id") == f"list-{title}" for x in S): S.append(dict(id=f"list-{title}", card="list", title=title, sub=sub, chap=ch, len=1.4))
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
