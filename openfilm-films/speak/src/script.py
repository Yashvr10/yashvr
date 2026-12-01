# Writes src/scenes.json and src/lines.json for "How to Speak Like You Know Who You Are", from src/narration.txt (the
# owner's approved script, text under the headings only). "# ..." lines are chapter cards (I-XII); "#! end" marks the
# call to action (narrated, no card). Each line gets picture themes, an accent phrase (sparingly) and its chapter.
# Chapter 8 ("The power of the pause") gets longer gaps between lines, as the brief asks.
#   python3 src/script.py
import json, hashlib, re, collections
ROMAN = "I II III IV V VI VII VIII IX X XI XII".split()
RULES = [
 (r"Demosthenes|pebble|sea|waves|shore|underground|shaved|uphill|breath", "sea"),
 (r"court|trial|witness|testimony|verdict|jury|judge", "court"),
 (r"Athens|assembly|orator|oratory|Cicero|Roman|forum|rhetoric|Quintilian|eloquence|speech|speeches|stage", "orator"),
 (r"Lincoln|Gettysburg|Everett|battlefield|two minutes|two hours", "lincoln"),
 (r"Stoic|Zeno|Epictetus|Marcus|Rusticus|philosoph|Diogenes|students|taught", "sage"),
 (r"study|studies|experiment|psycholog|researcher|Mehrabian|Klofstad|Erickson|O'Barr|Clark|Fox Tree|Bem|percent|recorded|listeners|participants", "study"),
 (r"pause|silence|quiet|stop|wait|rest|calm|slow", "quiet"),
 (r"mirror|record yourself|listen back|watch|hear yourself|yourself", "mirror"),
 (r"voice|pitch|deep|throat|chest|shoulders|tone", "voice"),
 (r"fake|con artist|manipulat|fraud|counterfeit|perform|polished|costume|mask", "mask"),
 (r"meeting|interview|room|date|family|conversation|people|crowd|someone|listen", "room"),
 (r"apolog|sorry|nervous|doubt|unsure|hesitat|tension|humiliat|laughed|embarrass", "doubt"),
 (r"becoming|future|identity|who you are|week|year|today|next sentence|begin", "road"),
]
KEYS = [("know who you are", "who you are"), ("powerless style", "powerless"), ("other was powerful", "powerful"),
        ("only seven percent", "seven percent"), ("pebbles in his mouth", "pebbles"), ("say less", "say less"),
        ("the pause.", "the pause"), ("good man, skilled in speaking", "a good man skilled in speaking"),
        ("your very next sentence", "your next sentence")]
LIMIT = {"who you are": 1, "say less": 2}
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
                      gap=round((0.85 if last else 0.4) * (1.25 if ch == 8 else 0.9 if ch == 11 else 1.0), 2)))
json.dump(dict(scenes=S), open("src/scenes.json", "w"), indent=1, ensure_ascii=False)
lines = {x["id"]: x["text"] for x in S if "text" in x}
json.dump(lines, open("src/lines.json", "w"), indent=1, ensure_ascii=False)
print(len(lines), "lines,", sum(len(t.split()) for t in lines.values()), "words, cards", sum(1 for x in S if x.get("card")))
print(sorted(collections.Counter(t for x in S if "th" in x for t in x["th"]).items(), key=lambda z: -z[1]))
print([x["big"] for x in S if x.get("big")])
