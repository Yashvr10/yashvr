# Writes src/scenes.json and src/lines.json for "Never Explain Your Plans", from src/narration.txt (the owner's
# approved script, text under the headings only). "# ..." lines are chapter cards (I-XII); "#! end" marks the call to
# action (narrated, no card). Each line gets picture themes, an accent phrase (sparingly) and its chapter.
#   python3 src/script.py
import json, hashlib, re, collections
ROMAN = "I II III IV V VI VII VIII IX X XI XII".split()
RULES = [
 (r"sheep|shepherd|grass|wool|milk|flock|pasture", "sheep"),
 (r"Epictetus|Stoic|philosoph|Enchiridion", "sage"),
 (r"Jung|manikin|attic|pencil case|carved|ruler|scroll of paper", "attic"),
 (r"Newton|Woolsthorpe|farm|plague|Cambridge|apple|gravity|countryside", "farm"),
 (r"Einstein|patent|clerk|Bern|office|desk|physics|papers", "clerk"),
 (r"Darwin|notebook|journal|wrote|writing|twenty years|essay|letter", "notebook"),
 (r"mentor|teacher|coach|apprentice|master|guide|advisor", "mentor"),
 (r"craft|workshop|build|built|hands|tools|work on|working|practice|train", "workshop"),
 (r"seed|soil|root|grow|garden|plant|sprout", "seed"),
 (r"cage|prison|trap|walls|expect|locked|box", "cage"),
 (r"study|studies|experiment|researcher|psycholog|Gollwitzer|Wicklund|Klein|students|law|lawyer|participants", "study"),
 (r"announce|tell|told|telling|share|sharing|post|social media|friends|people|everyone|crowd|applause|praise|likes", "crowd"),
 (r"doubt|laugh|mock|judge|critic|opinion|advice", "doubt"),
 (r"identity|who you are|mirror|image|feel like|already", "mirror"),
 (r"silence|silent|quiet|alone|secret|hidden|private|no one|nobody", "quiet"),
 (r"night|dark|lamp|candle|late", "night"),
 (r"morning|result|finished|done|reveal|speak|today|first step|start|started", "morning"),
 (r"road|walk|path|journey|years|months|ninety days", "road"),
]
KEYS = [("reward you haven't earned", "a reward you haven't earned"), ("when intentions go public", "when intentions go public"),
        ("larping with your mouth", "larping with your mouth"), ("cage of expectation", "the cage of expectation"),
        ("produce wool and milk", "they make wool"), ("protected seed", "a protected seed"), ("move in silence", "move in silence"),
        ("write one word: started", "started")]
LIMIT = {"when intentions go public": 1, "move in silence": 2}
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
    sents = re.split(r'(?<=[.?!])["”\']?\s+(?=["“\'A-Z])', para)
    for i, t in enumerate(sents):
        t = t.strip()
        if not t: continue
        last = i == len(sents) - 1
        S.append(dict(id="c" + hashlib.sha1(t.encode()).hexdigest()[:10], text=t, th=theme(t), big=big(t), red=False, chap=ch,
                      gap=round((0.85 if last else 0.4) * (0.9 if ch == 11 else 1.0), 2)))
json.dump(dict(scenes=S), open("src/scenes.json", "w"), indent=1, ensure_ascii=False)
lines = {x["id"]: x["text"] for x in S if "text" in x}
json.dump(lines, open("src/lines.json", "w"), indent=1, ensure_ascii=False)
print(len(lines), "lines,", sum(len(t.split()) for t in lines.values()), "words, cards", sum(1 for x in S if x.get("card")))
print(sorted(collections.Counter(t for x in S if "th" in x for t in x["th"]).items(), key=lambda z: -z[1]))
print([x["big"] for x in S if x.get("big")])
