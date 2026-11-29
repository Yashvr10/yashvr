# Writes src/scenes.json and src/lines.json for "Act As If You're the Chosen One", from src/narration.txt (the owner's
# approved script, text under the headings only). "# ..." lines are chapter cards (I-XI); "#! end" marks the call to
# action (narrated, no card). Each line gets picture themes, an accent word (sparingly, on the key lines) and its chapter.
#   python3 src/script.py
import json, hashlib, re, collections
ROMAN = "I II III IV V VI VII VIII IX X XI".split()
RULES = [
 (r"farm boy|orphan|hobbit|fisherman|shepherd|girl from|ordinary|overlooked|least likely", "ordinary"),
 (r"waiting|wait|waits|magazines|permission|picked", "waiting"),
 (r"myth|Greek|Norse|Hindu|Buddhist|dragon|sword|prophecy|wizard|owl|ring|fire", "myth"),
 (r"journey|road|walk|walked|path|adventure|leave|step away|lonely|alone", "road"),
 (r"hero|battle|war|fought|led|knight|courage|brave", "hero"),
 (r"burden|carry|carries|carried|weight|responsib|heavy", "burden"),
 (r"Campbell|Jung|Vaihinger|Adler|James|Aristotle|Bem|Epictetus|Stoic|philosoph|psycholog|scholar|lecture|book|essay|wrote", "sage"),
 (r"voice|listen|calling|called|call|vocation|silence|inner", "voice"),
 (r"sweep|wood|chop|hill|morning|work|task|train|practi|discipline|journal|promise|hour", "work"),
 (r"kind|generous|stranger|weak", "kind"),
 (r"counterfeit|special|entitled|costume|owe|boast|pose|mirror|hormone|viral|arrogant", "vanity"),
 (r"doubt|fraud|impostor|ridiculous|darkness|cave|whale|swallowed|night|lost|finished", "dark"),
 (r"crowd|herd|convention|family|people", "crowd"),
 (r"tomorrow|today|begin|start|dawn|stand up|walk out|destin|purpose", "dawn"),
]
KEYS = [("none of them felt chosen", "chosen"), ("refusal of the call", "refusal"), ("as if", "as if"),
        ("become just by doing", "become"), ("you become", "become"), ("vocation", "vocation"),
        ("belly of the whale", "whale"), ("how long will you wait", "wait"), ("burden", "burden"), ("responsible", "responsible")]
LIMIT = {"as if": 5, "chosen": 2, "become": 2}
def theme(t):
    th = [n for p, n in RULES if re.search(p, t, re.I)]
    return th[:2] or ["road"]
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
        slow = ch in (1, 2, 9)
        S.append(dict(id="c" + hashlib.sha1(t.encode()).hexdigest()[:10], text=t, th=theme(t), big=big(t), red=False, chap=ch,
                      gap=round((0.9 if last else 0.42) * (1.2 if slow else 1.05), 2)))
json.dump(dict(scenes=S), open("src/scenes.json", "w"), indent=1, ensure_ascii=False)
lines = {x["id"]: x["text"] for x in S if "text" in x}
json.dump(lines, open("src/lines.json", "w"), indent=1, ensure_ascii=False)
print(len(lines), "lines,", sum(len(t.split()) for t in lines.values()), "words, cards", sum(1 for x in S if x.get("card")))
print(sorted(collections.Counter(t for x in S if "th" in x for t in x["th"]).items(), key=lambda z: -z[1]))
print([x["big"] for x in S if x.get("big")])
