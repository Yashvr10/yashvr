# Writes src/scenes.json and src/lines.json for "Why You Can Never Forget Your First Love" (video 32, "greatness" edit style), from src/narration.txt (text under the headings only). "# ..." lines start a chapter: the five parts get
# numbered cream chapter cards, the intro and close get none. Each line gets its scene (the owner's clips for
# it, src/scenes.md) and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
# scenes numbered as the strategy session's 78-scene list the owner labels clips by (scenes-for-clips.md, 27 Dec)
# each paragraph of narration.txt is tagged <NN>: its scene in the strategy session's 65-scene list (scenes-for-clips.md, 1 Jan)
# [DATA] beats: the line that starts the graphic -> graphic id (graphics/)
DATA = [(r"^A few years ago, a team of scientists", "fisher"), (r"^Memory researchers have found", "bump"), (r"^Scientists who study memory", "reconsolidation")]
# [LIST] beats: numbered cards shown before the line that starts the item (the four moves)
LIST = [(r"^First, stop trying to forget", "1.", "stop trying to forget"),
        (r"^Second, cut the cues", "2.", "cut the cues"),
        (r"^Third, write down the whole story", "3.", "write the whole story"),
        (r"^Fourth, ask what you're actually missing", "4.", "what are you missing?")]
# accent lines: big stacked words (up to 4 words) or pale lime
KEYS = ["withdrawal", "it's wiring", "in ink", "in pencil", "doesn't exist anymore", "a memory you've been editing", "who you were"]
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
    tag = re.match(r"<(\d+)>\s*", para); scene = f"n{int(tag.group(1)):02d}"; para = para[tag.end():]
    sents = re.split(r'(?<!J\.K\.)(?:(?<=[.?!]["”\'])|(?<=[.?!]))\s+(?=["“\'A-Z])', para)
    m = []
    for t in (x.strip() for x in sents):
        if not t: continue
        if m and m[-1].count('"') % 2: m[-1] += " " + t
        else: m.append(t)
    for i, t in enumerate(m):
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
