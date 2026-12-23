# Writes src/scenes.json and src/lines.json for "The Cost of Becoming Who You're Meant to Be" (video 23), from src/narration.txt
# (the owner's approved script, text under the headings only). "# ..." lines start a chapter (no label on screen: chapters
# are YouTube timestamps only); "#! end" marks the call to action (narrated). Each line gets its scene (the owner's clips for
# it, src/scenes.md) and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
RULES = {
 1: [(r"Picture a man looking", "phone"),
     (r"group chat is full|old friends|Laughing", "photos"),
     (r"wasn't there|said no|third weekend", "noagain"),
     (r"been in, working|bed early|before the sun|Saving money", "building"),
     (r"Under the photos|Remember when", "comment"),
     (r"cruelly|it lands", "lands"),
     (r"misses that table|can't sit", "table"),
     (r"So what does it actually cost|worth the price", "question")],
 2: [(r"Nobody tells you|about the reward|better body|put down", "reward"),
     (r"started small|stopped drinking|stopped joining|reading on the train", "small"),
     (r"slowly, the people", "notice"),
     (r"cousin|leaving him out|family asked", "cousin"),
     (r"Every one of them|You've changed|they were right|That's the point|nobody warned", "changed"),
     (r"comfort goes first|some of the people|hardest one|old version|easy, familiar|likes the new", "comfort"),
     (r"price of becoming|almost nobody", "price")],
 3: [(r"why the cost feels|nineteen seventy nine|Kahneman|losses hit|put a number|roughly twice", "kahneman"),
     (r"trades a night out|feels the loss", "swap"),
     (r"something else|twenty eighteen|Hall|answer was time|fifty hours|ninety|two hundred", "hall"),
     (r"made of hours|spending his hours", "hours"),
     (r"of course some|bad friend|only currency|^Time", "fading"),
     (r"cost is real|imagining", "real"),
     (r"doesn't see yet|one side|empty seat|quietly turning", "scale")],
 4: [(r"one Friday|goes to the bar|Orders|old jokes|couple of hours|cheer|old guy", "givesin"),
     (r"again the next weekend|one after", "again"),
     (r"work slows|mornings slip|savings|isn't lonely", "slip"),
     (r"Except he is|doesn't fit", "lonely"),
     (r"stories are the same|complaints|table goes quiet", "stories"),
     (r"squeeze back|uncomfortable|feels wrong", "squeeze"),
     (r"end of the month|old life anymore", "both"),
     (r"the trap|Going back|for nothing", "trap")],
 5: [(r"story the rabbi|Twerski used", "twerski"),
     (r"soft animal|shell doesn't grow|gets tight|starts to press|It hurts", "lobster"),
     (r"hides under a rock|soft and exposed|Vulnerable|hardens", "shed"),
     (r"signal to grow", "signal"),
     (r"felt at the bar|chosen wrong|shell was tight", "bar2"),
     (r"other side|eighteen forty nine|Kierkegaard|Lose an arm|Lose yourself", "kierkegaard"),
     (r"becoming is loud", "loud"),
     (r"not becoming is silent|far bigger", "silent")],
 6: [(r"stops trying to avoid|Four things", "stops"),
     (r"^First|writes down|Some nights|on paper", "step1"),
     (r"^Second|Not every friendship|picks the two|call every", "step2"),
     (r"^Third|Instead of disappearing|building something, and|honesty|silence", "step3"),
     (r"fourth|building things too|gym at six|class|explain himself", "step4"),
     (r"None of it|paying it for something|changes how|loss you choose", "choose")],
 7: [(r"year later|old friends\. Not|Just him|Hey|smiles|same friend", "buzz"),
     (r"smaller in some|Fewer|left are real|window of the train", "smaller"),
     (r"He paid|lost things|The table, the jokes", "paid"),
     (r"Kierkegaard warned|goes so quietly", "kierk2"),
     (r"Becoming who you're meant|Not becoming costs|never sends", "final")],
 8: [(r".", "end")],
}
# [DATA] beats: the line that starts the graphic -> graphic id (graphics/)
DATA = [(r"^A loss feels roughly twice", "scale"), (r"^Around fifty hours", "hall")]
# [LIST] beats: numbered cards shown before the line that starts the item
LIST = [(r"^First, he names the price", "Step 1.", "name the price"),
        (r"^Second, he keeps the few", "Step 2.", "keep the few"),
        (r"^Third, he tells them the truth", "Step 3.", "tell them the truth"),
        (r"^And fourth, he finds new rooms", "Step 4.", "find new rooms")]
# accent lines (amber, script header)
KEYS = ["you've changed", "the price of becoming", "the shell gets tight", "losing the self", "pay it on purpose",
        "worth the price"]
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
