# Writes src/scenes.json and src/lines.json for "Men Don't Cry" (video 14), from src/narration.txt (the
# owner's approved script, text under the headings only). "# ..." lines are chapter cards (I-VII); "#! end" marks the
# call to action (narrated, no card). Each line gets picture themes, an accent phrase (sparingly) and its chapter.
# "#> Sxxx a b" lines are the owner's speech clips (played with their own sound from a to b seconds, not narrated).
#   python3 src/script.py
import json, hashlib, re, collections
ROMAN = "I II III IV V VI VII VIII IX X XI XII XIII".split()
# scene for each line: the picture pool it draws from (src/plan.py); first match wins, else the chapter's default
RULES = [
 (r"strong one|shoulder|leans|calls him|crisis|stays calm|proud", "strong"),
 (r"snaps|sleep|flatness|colour|weight|off", "flat"),
 (r"born|babies|little boys|girls|adolescence|toughen|be a man|fathers|coaches|boys", "boys"),
 (r"stage|film|acting|audience|moving", "boys"),
 (r"experiments|stress|body|hide|suppress|calm|closeness", "armour"),
 (r"anger|numb|drink|working|help|failing|armour|villain", "armour"),
 (r"father dies|phone|hospital|paperwork|relatives|funeral|guest|mother|sister|nothing comes|key", "funeral"),
 (r"rage|wall|kitchen floor|dark|lost|terrible|locks", "night"),
 (r"Jung|anima|psyche|tenderness|moody|irritable|possessed", "jung"),
 (r"Homer|Iliad|Achilles|Patroclus|Odyssey|Odysseus|warrior|Greek|cloak|centuries|standing", "heroes"),
 (r"Alfred|Dark Knight|butler|voice", "care"),
 (r"names it|word|tells one person|out loud|counsellor|lets it come|Gra|release|valve|strength|provides|protects", "steps"),
 (r"video on his phone|laughing|dinner|joke|cries|lighter|decade", "release"),
]
KEYS = [("what happens to a man who never lets himself feel", "never feel"), ("men will do anything but cry", "anything but cry"),
        ("not tears. the armour", "the armour"), ("and nothing comes", "nothing comes"), ("he's been armoured", "armoured"),
        ("feeling everything, and still standing", "still standing"), ("you can't carry what you won't name", "name it"),
        ("finally letting it out", "letting it out")]
LIMIT = {}
def theme(t):
    th = [n for p, n in RULES if re.search(p, t, re.I)]
    return th[:2] or ["quiet"]
used = collections.Counter()
def big(t):
    low = t.lower()
    for phrase, word in KEYS:
        if phrase in low and used[word] < LIMIT.get(word, 1): used[word] += 1; return word
    return None
S, ch = [], 0
for para in open("src/narration.txt").read().strip().split("\n"):
    para = para.strip()
    if not para: continue
    if para == "#! end": ch += 1; continue
    if para.startswith("#>"):
        _, k, a_, b_ = para.split(); S.append(dict(id=f"sp{k}-{a_}", speech=k, a=float(a_), b=float(b_), chap=ch)); continue
    if para.startswith("#"):
        S.append(dict(id=f"ch{ch + 1}", card="chapter", num=ROMAN[ch], title=para.lstrip("# ").strip(), len=4.2)); ch += 1; continue
    sents = re.split(r'(?:(?<=[.?!]["”\'])|(?<=[.?!]))\s+(?=["“\'A-Z])', para)   # keeps a closing quote with its sentence
    # keep a quotation that spans sentences in one line, and run short quoted fragments ("Kind of." "Sort of.") together
    m = []
    for t in (x.strip() for x in sents):
        if not t: continue
        if m and (m[-1].count('"') % 2 or (len(t) < 14 and t.startswith('"') and len(m[-1]) < 60 and m[-1].endswith('"'))):
            m[-1] += " " + t
        else: m.append(t)
    sents = m
    for i, t in enumerate(sents):
        t = t.strip()
        if not t: continue
        last = i == len(sents) - 1
        S.append(dict(id="c" + hashlib.sha1(t.encode()).hexdigest()[:10], text=t, th=theme(t), big=big(t), red=False, chap=ch,
                      gap=round((0.85 if last else 0.4) * (1.0), 2)))
for x in S:                                                   # a breath around the key lines (editing style, pillar 1)
    if x.get("big"): x["gap"] = 1.0
json.dump(dict(scenes=S), open("src/scenes.json", "w"), indent=1, ensure_ascii=False)
lines = {x["id"]: x["text"] for x in S if "text" in x}
json.dump(lines, open("src/lines.json", "w"), indent=1, ensure_ascii=False)
print(len(lines), "lines,", sum(len(t.split()) for t in lines.values()), "words, cards", sum(1 for x in S if x.get("card")))
print(sorted(collections.Counter(t for x in S if "th" in x for t in x["th"]).items(), key=lambda z: -z[1]))
print([x["big"] for x in S if x.get("big")])
