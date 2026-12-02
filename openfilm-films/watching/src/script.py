# Writes src/scenes.json and src/lines.json for "The Man You're Becoming Is Watching You", from src/narration.txt (the
# owner's approved script, text under the headings only). "# ..." lines are chapter cards (I-VII); "#! end" marks the
# call to action (narrated, no card). Each line gets picture themes, an accent phrase (sparingly) and its chapter.
# "#> Sxxx a b" lines are the owner's speech clips (played with their own sound from a to b seconds, not narrated).
#   python3 src/script.py
import json, hashlib, re, collections
ROMAN = "I II III IV V VI VII VIII IX X XI XII XIII".split()
RULES = [
 (r"Seneca|Lucilius|philosopher|two thousand years|Roman|witness|wrongdoing", "seneca"),
 (r"Hershfield|psycholog|brain|scanned|study|studies|research|money|save|saving", "study"),
 (r"target|hit|aim|goal|achievement|Brian Tracy|picture him|define", "target"),
 (r"father|son|dream|protect|doubt|laugh|realistic|people can't", "father"),
 (r"letter|write|wrote|writing|comments", "letter"),
 (r"mirror|face|faces|aged|older|stranger|someone else|picture|vivid|see him|images", "mirror"),
 (r"morning|wake|snooze|phone|sleep|night|evening|dawn|sunrise|tomorrow", "dawn"),
 (r"work|habit|discipline|workout|train|body|study for|focused|task|brick|promise", "discipline"),
 (r"future|years from now|becoming|decades|five years|ten years|someday|waiting", "future"),
 (r"Jung|self|wholeness|lifetime|finished|grateful", "self"),
 (r"watch|watching|eyes|sees|see everything|looking", "watch"),
]
KEYS = [("as if that person were watching", "as if he were watching"), ("a stranger", "a stranger"),
        ("can't hit a target you can't see", "you can't hit what you can't see"), ("protect him", "protect him"),
        ("give him something", "give him something"), ("watching.", "watching")]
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
for x in S:                                                   # real pauses between the closing fragments (chapter 7)
    if x.get("text") in ("So tomorrow morning, when you open your eyes, remember that he's there.", "Watching.", "Hoping.", "Counting on you."): x["gap"] = 1.1
json.dump(dict(scenes=S), open("src/scenes.json", "w"), indent=1, ensure_ascii=False)
lines = {x["id"]: x["text"] for x in S if "text" in x}
json.dump(lines, open("src/lines.json", "w"), indent=1, ensure_ascii=False)
print(len(lines), "lines,", sum(len(t.split()) for t in lines.values()), "words, cards", sum(1 for x in S if x.get("card")))
print(sorted(collections.Counter(t for x in S if "th" in x for t in x["th"]).items(), key=lambda z: -z[1]))
print([x["big"] for x in S if x.get("big")])
