# Writes src/scenes.json and src/lines.json for "The Man You Are When No One Is Watching" (video 18), from src/narration.txt
# (the owner's approved script, text under the headings only). "# ..." lines are chapter labels ("partN. title.",
# flow style); "#! end" marks the call to action (narrated, no label); "#> Sxxx a b" lines are speech clips (their own
# picture and sound from a to b seconds, not narrated). Each line gets its scene (the owner's clips for it, src/scenes.md)
# and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
# scene for each line, in order of the story; first match within the chapter wins, else the chapter's default
RULES = {
 1: [(r"self-checkout|scans", "checkout"),
     (r"halfway to the door|never scanned|in his bag|Nobody saw|cashier|camera|ever know|small thing|keeps walking", "unscanned"),
     (r"not really the story|on purpose|tiny moment|version of him", "window"),
     (r"here's the question|Who is he|even matter", "question")],
 2: [(r"From the outside|trust|handshake|job|gym|business|disciplined", "public"),
     (r"second life|trainer|snooze|working late|small promises", "private"),
     (r"Nothing dramatic|steady gap|gap doesn't matter|what people see", "gap")],
 3: [(r"exact question|Republic|Glaucon tells|Gyges|ring|invisible|No one can|what does he do|take everything", "ring"),
     (r"challenge|anyone with|afraid", "fear"),
     (r"Modern psychology|two thousand six|Newcastle|honesty box|flowers|eyes|three times|being watched", "eyes"),
     (r"another study|die|sixes|fives|twist|lie as much|never lied|same man in the dark|partly right", "dice")],
 4: [(r"never thought|steal|cheat|catches up|dinner|marathon|cheers|posts it|likes|halfway", "announce"),
     (r"private part|training runs|Cold mornings|Rain|alone|run tomorrow|weekend|one good run", "training"),
     (r"Race day|crowd|photos are there|kilometre|wasn't decided|hundred mornings|walks off", "race"),
     (r"worst part|train home|You knew|always knew|fooled", "trainhome")],
 5: [(r"missed all along|one witness|never really no one", "witness"),
     (r"Bem|know ourselves|just know who|learn who we are|By watching", "bem"),
     (r"snoozed|taking notes|taught himself|says things", "notes"),
     (r"private gap matters|Not because|always find out", "always"),
     (r"Aristotle|just acts|brave acts|Character isn't|build", "aristotle"),
     (r"Wooden|true test", "wooden"),
     (r"integrity|Latin|Whole|perfect man|one man", "integrity")],
 6: [(r"close the gap|four things|First|small promises|Tiny|six|ten pages|evidence|trust himself", "promises"),
     (r"Second|nobody will ever know|extra rep|kind word|Ten minutes|credit|same man in the dark", "secret"),
     (r"Third|stops announcing|applause|results speak", "announcing"),
     (r"fourth|camera test|tempted|filmed|watch it back", "camera")],
 7: [(r"year later|freezing|No photos|marathon|announce|find out", "run"),
     (r"self-checkout|stops|turns around|Nobody sees|Pocket change|he sees", "return"),
     (r"man you are|real self|every moment", "real")],
 8: [(r".", "real")],
}
# [DATA] beats (script header): the line that starts the graphic -> graphic id (graphics/)
DATA = [(r"^When the eyes were there, people paid nearly three times", "eyes"), (r"^Far too many people reported fives", "dice")]
# [LIST] beats: numbered white cards (flow style) shown before the line that starts the item
LIST = [(r"^From the outside, our man has a good life", "Life 1.", "the one everyone sees"),
        (r"^But there's a second life", "Life 2.", "the one nobody sees"),
        (r"^First, he keeps the small promises", "Step 1.", "keep the small promises"),
        (r"^Second, he does one thing every day", "Step 2.", "do one thing nobody will know"),
        (r"^Third, he stops announcing", "Step 3.", "stop announcing"),
        (r"^And fourth, he uses the camera test", "Step 4.", "the camera test")]
# accent captions in yellow (flow style: key phrases)
KEYS = ["nobody will ever know", "who is he when no one is watching", "a steady gap", "afraid of getting caught",
        "nearly three times as much", "same man in the dark", "except the one person", "always one witness",
        "you always find out", "something you build", "when no one is watching", "one man, not two",
        "has to watch it back", "but he sees", "he's your real self", "i'll know"]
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
