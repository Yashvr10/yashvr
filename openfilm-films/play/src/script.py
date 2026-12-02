# Writes src/scenes.json and src/lines.json for "Play Is the Secret Weapon of Great Minds", from src/narration.txt (the
# owner's approved script, text under the headings only). "# ..." lines are chapter cards (I-XII); "#! end" marks the
# call to action (narrated, no card). Each line gets picture themes, an accent phrase (sparingly) and its chapter.
# "#> Sxxx a b" lines are the owner's speech clips (played with their own sound from a to b seconds, not narrated).
#   python3 src/script.py
import json, hashlib, re, collections
ROMAN = "I II III IV V VI VII VIII IX X XI XII XIII".split()
RULES = [
 (r"Feynman|plate|wobbl|cafeteria|Cornell|physics|electron|Nobel", "feynman"),
 (r"Einstein|Hadamard|light beam|relativity|violin|combinatory", "einstein"),
 (r"Fleming|microbe|germ|bacteria|penicillin|mould|mold|laborator|petri", "lab"),
 (r"Jung|stones|lake|shore|building game|castle|village|Bollingen|Zurich", "stones"),
 (r"Schiller|Huizinga|Homo Ludens|magic circle|game|games|rules|chess|cards|board", "game"),
 (r"child|children|kid|toy|toys|kite|playground|boy|girl|young", "child"),
 (r"paint|painter|canvas|brush|studio|artist|draw|sketch", "studio"),
 (r"study|studies|research|experiment|psycholog|Deci|Amabile|Brown|participants|students|rats", "study"),
 (r"grind|burn|empty|exhaust|work harder|hours|office|desk|deadline|pressure|duty|chore", "grind"),
 (r"fool|foolish|silly|laugh|embarrass|judge|bad at|ridiculous", "fool"),
 (r"music|piano|sing|dance|instrument", "music"),
 (r"walk|wander|nature|garden|tree|sun|morning|light", "nature"),
 (r"curious|curiosity|wonder|question|explore|tinker|piddl", "curious"),
]
KEYS = [("piddling around", "piddling around"), ("combinatory play", "combinatory play"), ("played with microbes", "I play with microbes"),
        ("only fully a human being", "fully human"), ("magic circle", "the magic circle"), ("let yourself be bad", "let yourself be bad"),
        ("never forgot how to play", "never forgot how to play")]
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
        _, k, a_, b_ = para.split(); S.append(dict(id=f"sp{k}", speech=k, a=float(a_), b=float(b_), chap=ch)); continue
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
json.dump(dict(scenes=S), open("src/scenes.json", "w"), indent=1, ensure_ascii=False)
lines = {x["id"]: x["text"] for x in S if "text" in x}
json.dump(lines, open("src/lines.json", "w"), indent=1, ensure_ascii=False)
print(len(lines), "lines,", sum(len(t.split()) for t in lines.values()), "words, cards", sum(1 for x in S if x.get("card")))
print(sorted(collections.Counter(t for x in S if "th" in x for t in x["th"]).items(), key=lambda z: -z[1]))
print([x["big"] for x in S if x.get("big")])
