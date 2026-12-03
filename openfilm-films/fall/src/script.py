# Writes src/scenes.json and src/lines.json for "Why Do We Fall?", from src/narration.txt (the
# owner's approved script, text under the headings only). "# ..." lines are chapter cards (I-VII); "#! end" marks the
# call to action (narrated, no card). Each line gets picture themes, an accent phrase (sparingly) and its chapter.
# "#> Sxxx a b" lines are the owner's speech clips (played with their own sound from a to b seconds, not narrated).
#   python3 src/script.py
import json, hashlib, re, collections
ROMAN = "I II III IV V VI VII VIII IX X XI XII XIII".split()
RULES = [
 (r"toddler|infant|child|walk|steps|seventeen|crawl|boy|Adolph", "child"),
 (r"fall|fell|falling|ground|down|verdict|failed|failing|lost", "fall"),
 (r"Batman|Bruce|Wayne|Alfred|butler|burning|home|well|dark|father", "well"),
 (r"Seneca|Stoic|Marcus|emperor|gold|fire|misfortune|hardship", "fire"),
 (r"rock|headland|wave|sea|storm|shape", "storm"),
 (r"face|fear|anger|pain|wall|distract|look away|pretend|Shi Heng Yi|Shaolin", "face"),
 (r"Kipling|poem|triumph|disaster|impostor|winnings|lose|arrogant|worthless", "triumph"),
 (r"rebuild|brick|workout|habit|build|lay one|write it down", "rebuild"),
 (r"help|someone|friend|conversation|relationships|person the truth|Alfred stayed", "help"),
 (r"kintsugi|bowl|crack|scar|heal|wound|growth|Tedeschi|Calhoun", "scar"),
 (r"get up|getting up|rise|running|strength|strong|stronger|picks? ourselves up", "rise"),
]
KEYS = [("seventeen times an hour", "seventeen falls an hour"), ("why do we fall", "why do we fall"),
        ("fire tests gold", "fire tests gold"), ("facing the fall", "face it"), ("two impostors", "two impostors"),
        ("brick for brick", "brick for brick"), ("then get up", "get up")]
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
for x in S:                                                   # real pauses between the closing fragments (chapter 7)
    if x.get("text") in ("Why do we fall?", "So that we can learn to pick ourselves up.", "Solved for this lifetime.",
                         "Triumph and disaster.", "Two impostors.", "Then get up.", "Seventeen times an hour."): x["gap"] = 1.1
json.dump(dict(scenes=S), open("src/scenes.json", "w"), indent=1, ensure_ascii=False)
lines = {x["id"]: x["text"] for x in S if "text" in x}
json.dump(lines, open("src/lines.json", "w"), indent=1, ensure_ascii=False)
print(len(lines), "lines,", sum(len(t.split()) for t in lines.values()), "words, cards", sum(1 for x in S if x.get("card")))
print(sorted(collections.Counter(t for x in S if "th" in x for t in x["th"]).items(), key=lambda z: -z[1]))
print([x["big"] for x in S if x.get("big")])
