# Writes src/scenes.json and src/lines.json for "Stop Doing Things That Mean Nothing to You" (video 27, Nextcore house style), from src/narration.txt (text under the headings only). "# ..." lines start a chapter: the four parts get
# numbered cream chapter cards, the intro and close get none. Each line gets its scene (the owner's clips for
# it, src/scenes.md) and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
# scenes numbered as the strategy session's 61-scene list the owner labels clips by (scenes-for-clips.md, 27 Dec)
RULES = {
 1: [(r"You're not lazy", "n01"),
     (r"busiest people", "n02"),
     (r"You wake up", "n03"),
     (r"^Messages\.", "n04"),
     (r"And still, at the end", "n05"),
     (r"Here's the twist", "n06"),
     (r"^Not to you\.", "n07"),
     (r"So in this video", "n08")],
 2: [(r"uncomfortable question", "n09"),
     (r"Not the official answer", "n10"),
     (r"Part of it is status", "n11"),
     (r"When people hear", "n12"),
     (r"isn't a complaint", "n13"),
     (r"You say it, and people nod", "n14"),
     (r"second reason", "n15"),
     (r"Busy keeps you", "n16"),
     (r"In one experiment", "n17"),
     (r"There was one thing in the room", "n18"),
     (r"They had all felt", "n19"),
     (r"And still, about two thirds", "n20"),
     (r"Let that sink in", "n21"),
     (r"don't need a lab", "n22"),
     (r"Thirty seconds", "n23"),
     (r"That's what busy really is", "n24"),
     (r"if it ever got quiet", "n25")],
 3: [(r"look at what fills", "n26"),
     (r"The meetings you don't", "n27"),
     (r"hours of scrolling", "n28"),
     (r"The gym routine", "n29"),
     (r"None of it is evil", "n30"),
     (r"But none of it is yours", "n31"),
     (r"here's why that matters", "n32"),
     (r"in your twenties", "n33"),
     (r"And every week you spend", "n34"),
     (r"The cost isn't just time", "n35"),
     (r"you are what you repeatedly", "n36"),
     (r"That's the emptiness", "n37"),
     (r"the longer it goes on", "n38"),
     (r"^They don't\.", "n39")],
 4: [(r"So how do you stop", "n40"),
     (r"^One\.$", "n41"),
     (r"^Two\.$", "n42"),
     (r"^Three\.$", "n43"),
     (r"If the answer to all three", "n44"),
     (r"if you're thinking", "n45"),
     (r"look for clues", "n46"),
     (r"What would you keep", "n47"),
     (r"Whose life", "n48"),
     (r"Envy is a terrible", "n49"),
     (r"Now the moves", "n50"),
     (r"^Move two", "n51"),
     (r"^Move three", "n52"),
     (r"^That's it\.$", "n53"),
     (r"At first it will", "n54"),
     (r"in that quiet", "n55"),
     (r"other people's lives", "n56")],
 5: [(r"come back to where", "n57"),
     (r"You only get about four thousand", "n58"),
     (r"Not next year", "n59"),
     (r"Do less", "n60"),
     (r"full calendar", "n61")],
}
# [DATA] beats: the line that starts the graphic -> graphic id (graphics/)
DATA = [(r"^In one experiment, psychologists", "think"), (r"^If you live to eighty", "weeks")]
# [LIST] beats: numbered cards shown before the line that starts the item (three questions, then three moves)
LIST = [(r"^One\.$", "Question 1.", "did I choose this?"),
        (r"^Two\.$", "Question 2.", "would I do it if nobody saw?"),
        (r"^Three\.$", "Question 3.", "will it matter in a year?"),
        (r"^Move one\.", "Move 1.", "the audit"),
        (r"^Move two\.", "Move 2.", "quit one thing"),
        (r"^Move three\.", "Move 3.", "protect one thing")]
# accent lines: big stacked words (up to 4 words) or pale lime
KEYS = ["means nothing to you", "it's a flex", "not ambition", "is any of this actually mine", "but none of it is yours",
        "a very honest compass", "but make it yours"]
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
