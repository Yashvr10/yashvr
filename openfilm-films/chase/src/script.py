# Writes src/scenes.json and src/lines.json for "The Privilege of Chasing Your Dreams" (video 30, Nextcore house style), from src/narration.txt (text under the headings only). "# ..." lines start a chapter: the five parts get
# numbered cream chapter cards, the intro and close get none. Each line gets its scene (the owner's clips for
# it, src/scenes.md) and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
# scenes numbered as the strategy session's 78-scene list the owner labels clips by (scenes-for-clips.md, 27 Dec)
RULES = {
 1: [(r"^You think the chase is the pain", "n01"), (r"^The early mornings", "n02"), (r"^The money you don't have", "n03"),
     (r"^The years where nothing", "n04"), (r"^You tell yourself", "n05"), (r"^The day you make it", "n06"),
     (r"^Here's the twist", "n07"), (r"^What if the chase is the prize", "n08"), (r"^And you're living", "n09"),
     (r"^So in this video", "n10")],
 2: [(r"^In July 1969", "n11"), (r"^Think about that", "n12"), (r"^The biggest goal", "n13"),
     (r"^And when he got home", "n14"), (r"^He fell apart", "n15"), (r"^He wrote about it", "n16"),
     (r"^The feeling that he'd done", "n17"), (r"^He'd reached the top", "n18"), (r"^A Harvard lecturer", "n19"),
     (r"^It's the belief", "n20"), (r"^And you will be happy", "n21"), (r"^Then it fades", "n22"),
     (r"^And then what", "n23"), (r"^That's the lie", "n24"), (r"^It doesn't live at the finish", "n25"),
     (r"^In having something", "n26"), (r"^In being the guy", "n27")],
 3: [(r"^So if the chase is the good part", "n28"), (r"^Because the middle", "n29"), (r"^At the start", "n30"),
     (r"^At the end", "n31"), (r"^But the middle\?", "n32"), (r"^It's just you", "n33"),
     (r"^And the middle is where", "n34"), (r"^And it gets worse", "n35"), (r"^Of course yours looks small", "n36"),
     (r"^Researchers at Columbia", "n37"), (r"^Buy ten coffees", "n38"), (r"^What they found", "n39"),
     (r"^But here's the clever part", "n40"), (r"^Those people finished faster", "n41"),
     (r"^Nothing about the task", "n42"), (r"^That's the problem with your chase", "n43")],
 4: [(r"^Now here's what we forget", "n44"), (r"^Not because they're lazy", "n45"), (r"^To have a dream at all", "n46"),
     (r"^To have the time", "n47"), (r"^Think about the version", "n48"), (r"^That's not peace", "n49"),
     (r"^The ache you feel", "n50"), (r"^The writer Albert Camus", "n51"), (r"^Every time he reached", "n52"),
     (r"^It sounds like the worst", "n53"), (r"^But Camus ended it", "n54"), (r"^Not because the boulder", "n55"),
     (r"^That's your chase", "n56")],
 5: [(r"^So how do you actually", "n57"), (r"^Move one", "n58"), (r"^You're further along", "n59"),
     (r"^Move two", "n60"), (r"^A good day, repeated", "n61"), (r"^Move three", "n62"),
     (r"^So before you arrive", "n63"), (r"^Move four", "n64"), (r"^Your tired mornings", "n65"),
     (r"^That isn't guilt", "n66")],
 6: [(r"^So let's come back", "n67"), (r"^But one day", "n68"), (r"^The small room", "n69"),
     (r"^And you'll realise", "n70"), (r"^Not the day you arrived", "n71"), (r"^So as this year ends", "n72"),
     (r"^The chase isn't the price", "n73"), (r"^The chase is the part you get to keep", "n74")],
}
# [DATA] beats: the line that starts the graphic -> graphic id (graphics/)
DATA = [(r"^They gave some people a card with twelve", "stamps"), (r"^Nothing about the task", "stamps2")]
# [LIST] beats: numbered cards shown before the line that starts the item (the four moves)
LIST = [(r"^Move one\.", "Move 1.", "count the stamps"),
        (r"^Move two\.", "Move 2.", "win the day"),
        (r"^Move three\.", "Move 3.", "find the next mountain early"),
        (r"^Move four\.", "Move 4.", "remember who'd trade places")]
# accent lines: big stacked words (up to 4 words) or pale lime
KEYS = ["he fell apart", "the arrival fallacy", "they are your life", "is a privilege", "it was the good part"]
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
