# Writes src/scenes.json and src/lines.json for "Your Old Self Has to Die", from src/narration.txt (the owner's approved
# script, text under the headings only). "# ..." lines are chapter cards (I-XI); "#! end" marks the call to action
# (narrated, no card). Each line gets picture themes, an accent word (sparingly, on the key lines) and its chapter.
#   python3 src/script.py
import json, hashlib, re, collections
ROMAN = "I II III IV V VI VII VIII IX X XI".split()
RULES = [
 (r"caterpillar|butterfly|chrysalis|cocoon|imaginal|wings|enzymes|soup|cells|biolog", "metamorph"),
 (r"alchem|nigredo|blackening|lead into gold|gold|solve et|whitening|reddening|dissolve", "alchemy"),
 (r"Siegfried|hero|heroic|shot and killed|murder|mountains", "fall"),
 (r"Jung|Freud|psychiatr|psycholog|patients|Zurich|Nietzsche|Turner|van Gennep|anthropolog|essay|wrote|book", "sage"),
 (r"threshold|in between|betwixt|doorway|separation|incorporation|forest|desert|hut|village", "threshold"),
 (r"ritual|rites|ceremon|initiation|wedding|coming of age|culture", "ritual"),
 (r"tower|lake|Bollingen|solitude|alone", "moon"),
 (r"grief|grieve|sad|mourn|bury|buried|burial|funeral|dead|died|dying|die|death|ending", "grief"),
 (r"letter|write it|write a|writing", "letter"),
 (r"flame|burn|ashes|fire|rise anew", "fire"),
 (r"snake|skin", "snake"),
 (r"afternoon|evening|morning|programme|stages of life|new life|begin", "sunrise"),
 (r"friends|family|colleagues|people|relationship|dinner|room|community|crowd", "people"),
 (r"habit|scroll|shows|drinks|comforts|numb|distraction|routine|gym|sticky", "habit"),
 (r"dark|darkness|black|lost|empt|depression|confusion|night|losing his mind", "night"),
 (r"collapse|broke|fell apart|coming apart|break|broken|old self|old life|old you", "ruin"),
 (r"pain|hurt|loss|alone|lonely|lost", "fog"),
]
KEYS = [("has to die", "has to die"), ("imaginal", "imaginal"), ("nigredo", "nigredo"), ("solve et coagula", "solve et coagula"),
        ("betwixt and between", "betwixt and between"), ("grieve it, and then to thank it", "grieve it, then thank it"),
        ("first become ashes", "become ashes"), ("afternoon of life according", "the afternoon of life")]
LIMIT = {"has to die": 2, "nigredo": 1, "imaginal": 1}
def theme(t):
    th = [n for p, n in RULES if re.search(p, t, re.I)]
    return th[:2] or ["fog"]
used = collections.Counter()
def big(t):
    low = t.lower()
    for phrase, word in KEYS:
        if phrase in low and used[word] < LIMIT.get(word, 2): used[word] += 1; return word
    return None
S, ch = [], 0
for para in open("src/narration.txt").read().strip().split("\n"):
    para = para.strip()
    if not para: continue
    if para == "#! end": ch += 1; continue
    if para.startswith("#"):
        S.append(dict(id=f"ch{ch + 1}", card="chapter", num=ROMAN[ch], title=para.lstrip("# ").strip(), len=4.6)); ch += 1; continue
    sents = re.split(r'(?<=[.?!])["”\']?\s+(?=["“\'A-Z])', para)
    for i, t in enumerate(sents):
        t = t.strip()
        if not t: continue
        last = i == len(sents) - 1
        S.append(dict(id="c" + hashlib.sha1(t.encode()).hexdigest()[:10], text=t, th=theme(t), big=big(t), red=False, chap=ch,
                      gap=round((0.9 if last else 0.42) * (1.0 if ch <= 7 else (0.95 if ch <= 9 else 0.9)), 2)))
json.dump(dict(scenes=S), open("src/scenes.json", "w"), indent=1, ensure_ascii=False)
lines = {x["id"]: x["text"] for x in S if "text" in x}
json.dump(lines, open("src/lines.json", "w"), indent=1, ensure_ascii=False)
print(len(lines), "lines,", sum(len(t.split()) for t in lines.values()), "words, cards", sum(1 for x in S if x.get("card")))
print(sorted(collections.Counter(t for x in S if "th" in x for t in x["th"]).items(), key=lambda z: -z[1]))
print([x["big"] for x in S if x.get("big")])
