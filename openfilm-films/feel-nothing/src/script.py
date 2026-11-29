# Writes src/scenes.json and src/lines.json for "Why You Feel Nothing When They Come Back", from src/narration.txt (the
# owner's approved script, text under the headings only). "# ..." lines are chapter cards (I-XI); "#! end" marks the call
# to action, which is narrated with no card. Each line gets picture themes, a key word for the script accent (used
# sparingly) and its chapter (for the colour arc: night, twilight, dawn).
#   python3 src/script.py
import json, hashlib, re, collections
ROMAN = "I II III IV V VI VII VIII IX X XI".split()
RULES = [
 (r"message|phone|text|texts|call|voice on the phone|check your phone", "phone"),
 (r"door|knock|house|home|room|lives there|live there", "door"),
 (r"river|current|flow|flows|flowing|channel|stream", "river"),
 (r"storm|rain|ache|crying|tears|grief|wound", "rain"),
 (r"night|evening|late|dark|alone|silence|waiting|wait", "night"),
 (r"picture|screen|project|reflect|mirror|face|unknown face|copy", "mirror"),
 (r"scale|weight|threshold|tips|gradually|suddenly|bankrupt", "scale"),
 (r"travel|sky|escape|road|path|journey", "road"),
 (r"morning|wake|dawn|sun|light|new|home|calm|peace|quiet", "dawn"),
 (r"love|loved|lovers|ex|partner|friend|parent|together|apolog|sorry|forgive", "people"),
 (r"Jung|psyche|Freud|Heraclitus|Plato|Seneca|Marcus|Epictetus|Stoic|philosoph|wrote|Hemingway", "sage"),
 (r"music|meal|nature|work|body|book|training|plans|life", "life"),
]
KEYS = [("already gone", "gone"), ("projection", "projection"), ("spell is broken", "spell"), ("spell", "spell"),
        ("not the same person", "not the same"), ("not the same", "not the same"), ("got it back", "back"),
        ("nothing comes", "nothing"), ("calm", "calm"), ("home", "home"), ("enantiodromia", "enantiodromia"),
        ("individuation", "whole"), ("given it back", "given back"), ("suddenly", "suddenly"), ("course", "course"),
        ("peace", "peace"), ("numbness", "numbness")]
def theme(t):
    th = [n for p, n in RULES if re.search(p, t, re.I)]
    return th[:2] or ["night"]
used = collections.Counter()
def big(t):
    low = t.lower()
    for phrase, word in KEYS:
        if phrase in low and used[word] < 3: used[word] += 1; return word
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
        S.append(dict(id="n" + hashlib.sha1(t.encode()).hexdigest()[:10], text=t, th=theme(t), big=big(t), red=False, chap=ch,
                      gap=round((0.95 if last else 0.45) * 1.15, 2)))     # slow, reflective pacing
json.dump(dict(scenes=S), open("src/scenes.json", "w"), indent=1, ensure_ascii=False)
lines = {x["id"]: x["text"] for x in S if "text" in x}
json.dump(lines, open("src/lines.json", "w"), indent=1, ensure_ascii=False)
print(len(lines), "lines,", sum(len(t.split()) for t in lines.values()), "words, cards", sum(1 for x in S if x.get("card")), "unique", len(set(lines)) == len(lines))
print(sorted(collections.Counter(t for x in S if "th" in x for t in x["th"]).items(), key=lambda z: -z[1]))
print([x["big"] for x in S if x.get("big")])
