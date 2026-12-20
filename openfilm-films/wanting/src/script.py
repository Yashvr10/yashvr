# Writes src/scenes.json and src/lines.json for "Why Wanting It Too Badly Ruins Everything" (video 21), from src/narration.txt
# (the owner's approved script, text under the headings only). "# ..." lines start a chapter (no label on screen: chapters
# are YouTube timestamps only); "#! end" marks the call to action (narrated). Each line gets its scene (the owner's clips for
# it, src/scenes.md) and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
RULES = {
 1: [(r"Picture a man sitting|wanted to work|read every|rehearsed|new shirt", "lobby"),
     (r"palms|heart is pounding|repeating|Please", "nerves"),
     (r"door opens|calls his name", "door"),
     (r"twenty minutes|Stiff|blank", "worst"),
     (r"How can wanting", "question")],
 2: [(r"not just interviews|always been like|matters, the worse|likes|penalty|presentation", "everywhere"),
     (r"doesn't matter|relaxed|turns into", "relaxed"),
     (r"always thought|Push harder|Care more", "harder"),
     (r"two thousand|Zhuangzi described", "zhuangzi"),
     (r"archer|brass|gold|blind", "archer"),
     (r"skill hasn't|divides|thinks more|drains", "divided")],
 3: [(r"Modern psychology|nineteen-oh-eight|Yerkes|pressure rises|little pressure|Past that", "curve"),
     (r"Picture it as a hill|bottom|top, you|far right", "hill"),
     (r"where our man lives|straight over", "overtop"),
     (r"body treats|heart races|muscles|attention shrinks", "threat"),
     (r"mind busy", "busy"),
     (r"stairs|foot goes|knee|stumble|desperation does|on their own", "stairs")],
 4: [(r"done\. He tries harder|always done", "tries"),
     (r"Three months|second chance|different team|Another interview", "second"),
     (r"twice as much|word for word|mirror|tells everyone|last shot", "prepares"),
     (r"walks in|sits down|within two minutes|listening|Checking|hands|Wondering", "slipping"),
     (r"chokes|^Again", "chokes"),
     (r"email arrives|Thank you|decided|five times", "email"),
     (r"train home|window|wonders|Maybe the problem", "train")],
 5: [(r"Alan Watts|reversed effort|surface|sink|float", "watts"),
     (r"learned to swim|Panic|Relax", "swim"),
     (r"research backs|Beilock|golfers|simply putted|mechanics", "golf"),
     (r"skill was still|out of its way", "skill"),
     (r"exactly what happened|conversation|watching himself|control every", "watching"),
     (r"another story|cook|Ding|king|ox|blade|bone|spaces|Nineteen", "cook"),
     (r"best work|trust", "letgo")],
 6: [(r"stops trying harder|Four things", "differently"),
     (r"^First|shoots for nothing|job the point|projects|Getting better", "step1"),
     (r"^Second|second door|Desperation comes|sugarcane|Scarcity|applies|options", "step2"),
     (r"^Third|practises under|mock|ordinary|hundred times", "step3"),
     (r"fourth|looks outward|watching them|asking|need\?|useful", "step4")],
 7: [(r"year later|another glass|Same company|strange|still wants|two other offers", "lobby2"),
     (r"door opens|calls his name|breathes", "breathe"),
     (r"forgets to perform|asks them|disagrees|laugh", "room"),
     (r"gets the job", "yes"),
     (r"walking out|realises|Even if|exactly why|Not because|wanted it less|right thing", "street"),
     (r"whole heart|open hand", "heart")],
 8: [(r".", "end")],
}
# [DATA] beats: the line that starts the graphic -> graphic id (graphics/)
DATA = [(r"^Picture it as a hill", "curve"), (r"^But when she asked them", "golf"), (r"^Researchers studying sugarcane", "farmers")]
# [LIST] beats: numbered cards shown before the line that starts the item
LIST = [(r"^First, he shoots for nothing", "Step 1.", "shoot for nothing"),
        (r"^Second, he builds a second door", "Step 2.", "build a second door"),
        (r"^Third, he practises under pressure", "Step 3.", "practise under pressure"),
        (r"^And fourth, he looks outward", "Step 4.", "look outward")]
# accent lines (amber, script header)
KEYS = ["he goes blind", "he chokes", "when you try to sink, you float", "he shoots for nothing", "a man with options can think",
        "hold it with an open hand"]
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
