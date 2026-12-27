# Writes src/scenes.json and src/lines.json for "Why You Feel Like a Fraud" (video 29, Nextcore house style), from src/narration.txt (text under the headings only). "# ..." lines start a chapter: the five parts get
# numbered cream chapter cards, the intro and close get none. Each line gets its scene (the owner's clips for
# it, src/scenes.md) and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
# scenes numbered as the strategy session's 78-scene list the owner labels clips by (scenes-for-clips.md, 27 Dec)
RULES = {
 1: [(r"^Find a photo", "n01"),
     (r"^Look at it properly", "n02"),
     (r"If you've done any real work", "n03"),
     (r"He looks like a stranger", "n04"),
     (r"nobody warns you", "n05"),
     (r"^You're in a room full", "n06"),
     (r"for half a second", "n07"),
     (r"You don't actually belong here", "n08"),
     (r"People call that imposter", "n09"),
     (r"Here's the twist", "n10"),
     (r"So in this video", "n11")],
 2: [(r"There's something nobody tells you", "n12"),
     (r"^It doesn't die clean", "n13"),
     (r"wave goodbye", "n14"),
     (r"Maybe your old version", "n15"),
     (r"They weren't laughing", "n16"),
     (r"Here's the truth", "n17"),
     (r"Every big moment", "n18"),
     (r"they're all still in there", "n19"),
     (r"growth is addition", "n20"),
     (r"doesn't work like that", "n21"),
     (r"^It means going into the dark", "n22")],
 3: [(r"In 1978", "n23"),
     (r"^Capable\.", "n24"),
     (r"They called it", "n25"),
     (r"here's how I want you", "n26"),
     (r"It's what happens when", "n27"),
     (r"You've decided you're the disciplined", "n28"),
     (r"standing in the gap", "n29"),
     (r"Inside your head", "n30"),
     (r"hold two things", "n31"),
     (r"^Both true", "n32"),
     (r"Most men can't hold", "n33"),
     (r"Or they fake it", "n34"),
     (r"The only way through the gap", "n35")],
 4: [(r"worst enemy", "n36"),
     (r"doesn't attack", "n37"),
     (r"learns your schedule", "n38"),
     (r"^Quiet\.", "n39"),
     (r"building a case file", "n40"),
     (r"opens that file", "n41"),
     (r"honest about what's in that file", "n42"),
     (r"That means your whole life", "n43"),
     (r"here's the trap", "n44"),
     (r"You start to understand", "n45"),
     (r"you still don't move", "n46"),
     (r"Psychologists who study rumination", "n47"),
     (r"Self-awareness can be", "n48"),
     (r"A smart man", "n49"),
     (r"So stop asking", "n50"),
     (r"And the voice", "n51")],
 5: [(r"where most people get it wrong", "n52"),
     (r"^It isn't\.", "n53"),
     (r"leave the exit open", "n54"),
     (r"Which means part of everything", "n55"),
     (r"Two researchers", "n56"),
     (r"backup plan wasn't", "n57"),
     (r"So close the door", "n58"),
     (r"whoever you become", "n59"),
     (r"Prioritise the gym", "n60"),
     (r"And stillness", "n61")],
 6: [(r"price tag", "n62"),
     (r"people who don't understand", "n63"),
     (r"old versions of yourself", "n64"),
     (r"specific loneliness", "n65"),
     (r"Pay in effort", "n66"),
     (r"the question that keeps", "n67"),
     (r"^It's this", "n68"),
     (r"doesn't just add", "n69"),
     (r"you will fall", "n70"),
     (r"^Climbing tells", "n71"),
     (r"don't fear the drop", "n72")],
 7: [(r"back to that photo", "n73"),
     (r"Two years ago", "n74"),
     (r"fraud feeling will still visit", "n75"),
     (r"watched this far", "n76"),
     (r"question isn't whether", "n77"),
     (r"don't run from the gap", "n78")],
}
# [DATA] beats: the line that starts the graphic -> graphic id (graphics/)
DATA = []
# [LIST] beats: numbered cards shown before the line that starts the item (the four moves)
LIST = []
# accent lines: big stacked words (up to 4 words) or pale lime
KEYS = ["it doesn't die clean", "growth is excavation", "it waits", "surgical", "it was a leak", "in full"]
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
