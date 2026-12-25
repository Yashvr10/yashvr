# Writes src/scenes.json and src/lines.json for "Why Calm Men Win" (video 24), from src/narration.txt
# (the owner's approved script, text under the headings only). "# ..." lines start a chapter (no label on screen: chapters
# are YouTube timestamps only); "#! end" marks the call to action (narrated). Each line gets its scene (the owner's clips for
# it, src/scenes.md) and, where the script header marks one, a [DATA] graphic or a [LIST] card.
#   python3 src/script.py
import json, hashlib, re, collections
RULES = {
 1: [(r"Picture a man stopped", "redlight"),
     (r"Out of nowhere|swerves|missing his bumper|look back", "swerve"),
     (r"something in him snaps|grip the wheel|face goes hot|horn|windscreen", "snap"),
     (r"light turns green|three streets|tailgating", "chase"),
     (r"car turns off|left alone|heart pounding|late for work|shaking", "alone"),
     (r"He lost it|Ten minutes later|remember why", "lostit"),
     (r"So why do some men|always seem to win", "question")],
 2: [(r"isn't just about traffic|rude email|fires back|cleaning up", "email"),
     (r"argument with his girlfriend|voice rises|doesn't mean|apology", "argue"),
     (r"deal goes wrong|pacing|swearing|shows he cares", "pacing"),
     (r"look at the people|Watch their faces|go tense|Careful", "faces"),
     (r"look at who they turn|doesn't flinch|Same problem|listens, asks|Here's what we do", "calmman"),
     (r"man people follow|Not the loudest|steadiest", "follow"),
     (r"wants to be him|no idea how", "wants")],
 3: [(r"what's happening inside|nineteen ninety five|Goleman|amygdala hijack", "goleman"),
     (r"Deep in the brain|alarm system|spot danger|Faster than thinking|save your life", "alarm"),
     (r"can't tell the difference|rude email\. A raised|fires anyway|back seat", "fires"),
     (r"can't remember why|wasn't really the one driving", "driving"),
     (r"doesn't stay inside|Hatfield|emotional contagion|automatically pick|faces, their voices", "contagion"),
     (r"room catches it|everyone's panic", "panic"),
     (r"calm man\?|catches that too", "calmroom")],
 4: [(r"decides to fix it|won't show a thing", "fix"),
     (r"boss criticises|clenches his jaw|burning|a wall", "boss"),
     (r"stops arguing|goes quiet|Shut down", "quiet"),
     (r"thinks it's working|Nobody sees", "working"),
     (r"two thousand three|Butler|suppressed|blood pressure|less connected", "butler"),
     (r"exactly what happens|locked door|something is wrong", "door"),
     (r"pressure has to go", "pressure"),
     (r"One Friday|explodes|In front of everyone", "explode"),
     (r"Bottling isn't calm|lid on|lid comes off", "lid")],
 5: [(r"fifteenth of January|took off from New York", "takeoff"),
     (r"flock of geese|engines failed", "geese"),
     (r"Sullenberger|three and a half|No engines", "sully"),
     (r"recording of his voice|steady\. Almost|gonna be in the Hudson", "radio"),
     (r"landed the plane|Every single person", "hudson"),
     (r"sickening|pit of his stomach|reacted like|pulse shot|felt all of it|fly the plane", "felt"),
     (r"first officer|checklist|Two men|next step", "checklist"),
     (r"what calm actually is|Feeling everything", "calmis"),
     (r"surprising part|twenty fourteen|Brooks|I am calm|I am excited|excited group", "brooks"),
     (r"can't force|point that energy", "energy")],
 6: [(r"stops trying to feel nothing|like a skill|Four things", "skill"),
     (r"^First|heat rises|That's anger|That's fear|UCLA", "step1"),
     (r"^Second|Two breaths|Stanford|long breath out tells", "step2"),
     (r"^Third|answer the email|Give me a minute|burns out", "step3"),
     (r"fourth|calm down|next right move|becomes fuel", "step4")],
 7: [(r"year later|same red light|swerves in front|Inches", "redlight2"),
     (r"He feels it|jolt|heat in his chest", "jolt"),
     (r"breathes out slowly|Lets the car go|gone from his mind", "letgo"),
     (r"project falls apart|talking at once|look at him", "project"),
     (r"He listens|Asks one question|Here's what we do", "leads"),
     (r"That night|Same old topic|voice wanting|names it, breathes|first time in years", "home"),
     (r"didn't become someone|stays at the wheel", "wheel"),
     (r"calm men win|Not because nothing|still choose", "final")],
 8: [(r".", "end")],
}
# [DATA] beats: the line that starts the graphic -> graphic id (graphics/)
DATA = [(r"^Captain Chesley Sullenberger", "flight")]   # moved off scene 35: the owner wants the real footage there
# [LIST] beats: numbered cards shown before the line that starts the item
LIST = [(r"^First, he names it", "Step 1.", "name it"),
        (r"^Second, he breathes it down", "Step 2.", "breathe it down"),
        (r"^Third, he buys a pause", "Step 3.", "buy a pause"),
        (r"^And fourth, he aims the energy", "Step 4.", "aim the energy")]
# accent lines (amber, script header)
KEYS = ["he lost it", "the room catches it", "bottling isn't calm", "we're gonna be in the hudson", "feeling everything", "calm men win"]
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
