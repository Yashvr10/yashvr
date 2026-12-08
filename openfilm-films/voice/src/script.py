# Writes src/scenes.json and src/lines.json for "The Voice in Your Head Isn't You" (video 16), from src/narration.txt
# (the owner's approved script, text under the headings only). "# ..." lines are chapter labels ("partN. title.",
# flow style); "#! end" marks the call to action (narrated, no label); "#> Sxxx a b" lines are speech clips (their own
# picture and sound from a to b seconds, not narrated). Each line gets its scene (the owner's clips for it, src/scenes.md)
# and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
# scene for each line, in order of the story; first match within the chapter wins, else the chapter's default
RULES = {
 1: [(r"reading these words|didn't ask|never really stops", "voice"),
     (r"mirror|five years ago|raise your hand|send the message|not to try", "voice"),
     (r"assumed", "voice"),
     (r"Picture a man|twenty-seven|decision", "man"),
     (r"question|who is it|listening", "man")],
 2: [(r"ordinary day", "mirror"), (r"Seven a\.m\.|Look at you|Same as yesterday", "mirror"),
     (r"Nine thirty|good idea|gets there first|Don't\. They'll|stupid|ten minutes later|loves it", "meeting"),
     (r"One p\.m\.|woman|types|mocking|sends nothing", "phone"),
     (r"Midnight|review of the day|wasted", "midnight"),
     (r"disaster|ten years|never lived|one small moment", "years")],
 3: [(r"where did this voice", "child"), (r"Vygotsky|children|out loud|adults|Careful|touch|Bad boy|turns inward", "child"),
     (r"built from other|father|teacher|laughed|heard their words|never yours", "echoes"),
     (r"bad is stronger|criticism|harshest", "harsh"),
     (r"Hurlburt|random moments|all day|quarter|almost no inner", "minds"),
     (r"law of nature|habit|unlearned", "habit")],
 4: [(r"declares war|affirmations|confident|out loud|I am", "affirm"),
     (r"gets worse", "affirm"),
     (r"reason for that|Wood|lovable|felt worse|don't believe|argues back|won another", "affirm"),
     (r"shut it out|Wegner|white bear", "bear"),
     (r"day that matters|manager offers|promotions", "offer"),
     (r"goes to work|freeze|forget everything|fraud", "dread"),
     (r"He says no|Someone else presents|that night|cruellest|who you are", "sayno"),
     (r"fought the voice|arguing harder", "sayno")],
 5: [(r"few weeks later|lying in bed|usual review|notices something|hear it|can't be it|someone listening", "bed"),
     (r"Singer|roommate|stranger|panicked|believed every word", "roommate"),
     (r"what are you|Brian Tracy", "roommate"),
     (r"Not what you say|Only what you do", "act")],
 6: [(r"stops fighting|four things", "steps"),
     (r"First|names it|stupid|defusion|fact about the world", "name"),
     (r"Second|whose voice|who do you think|tone|someone he can name|disagree", "whose"),
     (r"Third|by name|prepared|Kross|coached|anxious|performed", "byname"),
     (r"Fourth|acts while|go quiet first", "act2"),
     (r"supposed to be scared|doesn't mean stop|matters", "act2")],
 7: [(r"Six months later|another presentation|right on time|see right through", "second"),
     (r"old radio|Thanks|Noted", "radio"),
     (r"stands up|anyway|heart pounding|whole way", "stand"),
     (r"stumbles|Nobody cares|shakes his hand", "stand"),
     (r"That night|got lucky|laughs|in charge", "night2"),
     (r"never go quiet|doesn't have to|not the voice|decides", "answer")],
 8: [(r".", "answer")],
}
# [DATA] beats (script header): the line that starts the graphic -> graphic id (src/graphics/)
DATA = [(r"we hold on to criticism", "scale"), (r"only about a quarter", "quarter"),
        (r"They felt worse", "wood"), (r"thought about it more than ever", "bear"),
        (r"felt less anxious", "kross")]
# [LIST] beats: numbered white cards (flow style) shown before the line that starts the item
LIST = [(r"^Seven a\.m\., the mirror", "7 a.m.", "the mirror"), (r"^Nine thirty, a meeting", "9:30", "the meeting"),
        (r"^One p\.m\., his phone", "1 p.m.", "the phone"), (r"^Midnight\.", "midnight.", "the review"),
        (r"^First, he notices", "Step 1.", "name it"), (r"^Second, he asks", "Step 2.", "whose voice is it?"),
        (r"^Third, he talks back", "Step 3.", "talk to yourself by name"),
        (r"^Fourth, and most important", "Step 4.", "act while it's still talking")]
# accent captions in yellow (flow style: key phrases)
KEYS = ["isn't you", "who's the one listening", "a voice he never chose", "you wasted it again", "never yours",
        "it's a habit", "and it gets worse", "white bear", "see? this is who you are", "he can hear it",
        "you're the one who notices", "i'm having the thought", "it's never going to go quiet first",
        "the fear doesn't mean stop", "thanks. noted.", "it isn't the one in charge", "you decide"]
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
