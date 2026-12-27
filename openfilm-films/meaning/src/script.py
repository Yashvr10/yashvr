# Writes src/scenes.json and src/lines.json for "Stop Doing Things That Mean Nothing to You" (video 27, Nextcore house style), from src/narration.txt (text under the headings only). "# ..." lines start a chapter: the four parts get
# numbered cream chapter cards, the intro and close get none. Each line gets its scene (the owner's clips for
# it, src/scenes.md) and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
# scenes: filled in from the strategy session's scene list (shared numbering with the owner's clips); until then one per chapter
RULES = {c: [(r".", f"c{c}")] for c in range(1, 6)}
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
