# Writes src/scenes.json and src/lines.json for "The Shadow: What Makes a Good Man Do Evil" (video 20), from src/narration.txt
# (the owner's approved script, text under the headings only). "# ..." lines are chapter labels ("partN. title.",
# flow style); "#! end" marks the call to action (narrated, no label); "#> Sxxx a b" lines are speech clips (their own
# picture and sound from a to b seconds, not narrated). Each line gets its scene (the owner's clips for it, src/scenes.md)
# and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
# scene for each line, in order of the story; first match within the chapter wins, else the chapter's default
RULES = {
 1: [(r"Picture a man sitting|project failed|Millions|whose decision|boss's", "room"),
     (r"boss is looking|youngest|junior colleague, two|rewritten", "blame"),
     (r"knows the truth|emails|one sentence", "emails"),
     (r"looks down|silence stretches|coughs|says nothing", "silence"),
     (r"week later|gone|good person|frightens|How did a good man", "gone")],
 2: [(r"asked anyone|nicest|raised his voice|argued|favour|angry, he smiled|jealous|whole life", "niceguy"),
     (r"being good, for him|pushing away|The anger|envy|selfishness|urge to fight", "bury"),
     (r"Jung had a name|called it the shadow|unacceptable|pretend", "jung"),
     (r"here's what Jung|Burying|acting without|coming", "acting"),
     (r"dark side|take control", "control")],
 3: [(r"nineteen sixty one|Yale|haunted|ordinary people|terrible", "yale"),
     (r"ran an experiment|Volunteers|learning|electric|voltage|Fifteen|screamed", "shocks"),
     (r"weren't real|actor|didn't know", "actor"),
     (r"experts|predicted|twenty six|Four hundred|grey coat", "dial"),
     (r"weren't monsters|sweating|kept going", "sweating"),
     (r"Arendt|trial|devil|dull|banality", "arendt"),
     (r"turns out|villain|following orders|staying quiet|keep his job", "orders")],
 4: [(r"tells himself|wasn't his fault|fire anyone|didn't speak|doesn't stay", "excuse"),
     (r"few weeks later|at home|partner|snaps|shouts|slams|cruel|hallway|Who was that", "snap"),
     (r"Every bit|smiled when|building up|deserved|loved him", "building"),
     (r"That night|worse than|same place|decided for him", "realise"),
     (r"always thought|now he knows|tested", "tested")],
 5: [(r"Solzhenitsyn|labour camps|cruelty|conclusion|line dividing|heart of every|Including", "solzh"),
     (r"part of Milgram|nobody talks|one version|beside two|stood up", "refuse"),
     (r"obedience collapsed|sixty five|one in ten|One or two", "collapse"),
     (r"clicks|no darkness|capable|out loud", "clicks"),
     (r"Jung put it|enlightened|conscious", "light")],
 6: [(r"four things|First|meets his shadow|irritates|writes it down|hates|stranger", "step1"),
     (r"Second|breaking point|honestly|stay quiet|promotion|losing my job|liked|price", "step2"),
     (r"Third|small refusals|favour|Disagreeing|terrifying|muscle", "step3"),
     (r"fourth|first no|waiting|someone will be him", "step4")],
 7: [(r"Months later|another meeting|Different project|at the top|pin it|fight back", "again"),
     (r"heart is pounding|old silence|says it|not what happened|goes still|across the table|He's right|fired", "speaks"),
     (r"nicer man|still gets angry|dark side|in charge", "charge"),
     (r"most dangerous|sure he doesn't", "end")],
 8: [(r".", "end")],
}
# [DATA] beats (script header): the line that starts the graphic -> graphic id (graphics/)
DATA = [(r"^Instead, twenty six out of forty", "dial"), (r"^When that happened, obedience collapsed", "peers")]
# [LIST] beats: numbered white cards (flow style) shown before the line that starts the item
LIST = [(r"^The anger\.", "Shadow 1.", "anger"),
        (r"^The envy\.", "Shadow 2.", "envy"),
        (r"^The selfishness\.", "Shadow 3.", "selfishness"),
        (r"^The urge to fight back", "Shadow 4.", "the urge to fight back"),
        (r"^First, he meets his shadow", "Step 1.", "meet your shadow"),
        (r"^Second, he finds his breaking point", "Step 2.", "know your breaking point"),
        (r"^Third, he practises small refusals", "Step 3.", "practise small refusals"),
        (r"^And fourth, he decides to be the first no", "Step 4.", "be the first no")]
# accent captions in yellow (flow style: key phrases)
KEYS = ["how did a good man just do something so wrong", "he called it the shadow", "it starts acting without you",
        "the banality of evil", "following orders", "who was that", "he'd just never been tested",
        "cuts through the heart of every human being", "obedience collapsed", "choosing, out loud, not to do it",
        "making the darkness conscious", "once he knows his price", "courage is a muscle", "be the first no",
        "that's not what happened", "he's the one in charge of it", "sure he doesn't have any", "never again"]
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
