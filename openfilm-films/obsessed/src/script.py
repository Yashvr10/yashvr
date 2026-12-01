# Writes src/scenes.json and src/lines.json for "Become So Obsessed It Scares Them", from src/narration.txt (the
# owner's approved script, text under the headings only). "# ..." lines are chapter cards (I-XII); "#! end" marks the
# call to action (narrated, no card). Each line gets picture themes, an accent phrase (sparingly) and its chapter.
#   python3 src/script.py
import json, hashlib, re, collections
ROMAN = "I II III IV V VI VII VIII IX X XI XII".split()
RULES = [
 (r"Newton|apple|gravity|prism|Principia|Cambridge|plague|telescope", "newton"),
 (r"Curie|Marie|Pierre|radium|polonium|pitchblende|shed|laborator|chemist|tons", "lab"),
 (r"Michelangelo|Sistine|ceiling|fresco|scaffold|chapel|sonnet|marble|sculpt|paint", "artist"),
 (r"Jung|Red Book|depths|vision|dream|unconscious|mandala|manuscript|Bollingen|images", "depths"),
 (r"Seneca|Lucilius|Stoic|philosoph|letter", "sage"),
 (r"Vallerand|Ericsson|Krampe|Tesch|Csikszentmihalyi|study|studies|research|psycholog|violin|musician|chess|experiment", "study"),
 (r"practice|practise|deliberate|craft|skill|hours|train|repetition|workshop|tools|build|built|forge|hammer", "forge"),
 (r"flow|absorb|lost in|time disappear|hours vanish|focus|attention", "flow"),
 (r"night|late|lamp|candle|dark|sleep|midnight|alone|quiet", "night"),
 (r"burn|price|cost|sacrific|health|exhaust|harm|lost|family|friends|relationship|rigid|compuls|obsessive", "price"),
 (r"scare|uncomfortable|strange|weird|crazy|mad|judge|laugh|people|they|others|crowd", "crowd"),
 (r"bus ticket|collect|curious|curiosity|question|wonder|interest|fascinat|child", "curious"),
 (r"fire|passion|desire|hunger|obsess|intense|burning", "fire"),
 (r"motivation|morning|start|begin|today|road|path|years|future|next", "road"),
]
KEYS = [("thinking on it continually", "thinking on it continually"), ("bus ticket theory", "bus ticket"),
        ("harmonious passion", "harmonious"), ("obsessive passion", "obsessive"), ("deliberate practice", "deliberate practice"),
        ("what he called flow", "flow"), ("the price", "the price"), ("can't put down", "you can't put down")]
LIMIT = {"the price": 1}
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
                      gap=round((0.85 if last else 0.4) * (1.0), 2)))
json.dump(dict(scenes=S), open("src/scenes.json", "w"), indent=1, ensure_ascii=False)
lines = {x["id"]: x["text"] for x in S if "text" in x}
json.dump(lines, open("src/lines.json", "w"), indent=1, ensure_ascii=False)
print(len(lines), "lines,", sum(len(t.split()) for t in lines.values()), "words, cards", sum(1 for x in S if x.get("card")))
print(sorted(collections.Counter(t for x in S if "th" in x for t in x["th"]).items(), key=lambda z: -z[1]))
print([x["big"] for x in S if x.get("big")])
