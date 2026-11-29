# Writes src/scenes.json and src/lines.json for "Think in Loops", from src/narration.txt (the user's script retold in our
# own words; see NOTES.md). "# ..." lines are chapters; no epigraphs in this film.
# "# ..." lines become chapter cards (I-IX); "> ..." lines are the chapter epigraphs (one clip each, shown as a quote).
#   python3 src/script.py
import json, hashlib, re
ROMAN = "I II III IV V VI VII VIII IX".split()
RULES = [
 (r"Wright|glider|fly|flew|flight|lift|wing|engine|sky|air", "flight"),
 (r"Langley|river|houseboat|water|swim", "water"),
 (r"bicycle|bike|ride", "bicycle"),
 (r"shop|build|built|tunnel|machine|tested|engineer|product|software|ship", "workshop"),
 (r"January|December|year|calendar|March|summer|season|month", "calendar"),
 (r"write|writing|writer|wrote|book|publish|page|notebook|document|journal|note", "writing"),
 (r"video|subscriber|audience|share|post|creator|online|trending", "media"),
 (r"client|freelanc|proposal|invoice|meeting|office|desk|career|job|boss|work", "office"),
 (r"sell|sales|message|email|call|buyer|reply|replied|phone", "phone"),
 (r"money|earn|spend|spent|save|saving|bank|loan|price|purchase|rich|wealth|adviser", "money"),
 (r"health|walk|gym|strength|marathon|exercise|athlete|Olympic|knee|sleep|energy", "sport"),
 (r"partner|couple|relationship|friend|love|spouse|together|hurt", "people"),
 (r"child|learn|learned|talk|walk|school|lesson|teach|skill|practi", "learning"),
 (r"scien|experiment|data|measure|track|signal|number|test", "science"),
 (r"clock|time|hour|week|day|morning|evening|afternoon|Monday|Friday|Sunday|Tuesday|tomorrow|today", "clock"),
 (r"attention|bored|news|react|focus", "attention"),
 (r"Franklin|virtue|autobiography", "franklin"),
 (r"Groundhog|weatherman|town|festival|piano|ice|tree|boy|winter|snow", "town"),
 (r"compass|direction|road|path|heading|map", "road"),
 (r"loop|round|cycle|repeat|again|wheel", "loop"),
]
KEYS = ("loop loops goals goal lap luck fragile compass signal feedback one weekly review willpower identity virtue "
        "tuesday repeating march wind tunnel twice potomac lift systems losing direction small control").split()
def theme(t):
    th = [n for p, n in RULES if re.search(p, t, re.I if n != "sage" else 0)]
    return th[:2] or ["loop"]
def big(t):
    ws = [w.strip('.,;:?!"“”()\'‘’…').lower() for w in t.split()]
    for k in KEYS:
        if k in ws: return k
    return None
S, ch = [], 0
for para in open("src/narration.txt").read().strip().split("\n"):
    para = para.strip()
    if not para: continue
    if para.startswith("#"):
        S.append(dict(id=f"ch{ch + 1}", card="chapter", num=ROMAN[ch], title=para.lstrip("# ").strip(), len=4.4)); ch += 1; continue
    if para.startswith(">"):
        t = para.lstrip("> ").strip()
        S.append(dict(id="q" + hashlib.sha1(t.encode()).hexdigest()[:10], text=t, quote=True, th=theme(t), big=None, red=False, gap=1.6)); continue
    sents = re.split(r'(?<=[.?!])["”\']?\s+(?=["“\'A-Z])', para)
    for i, t in enumerate(sents):
        t = t.strip()
        if not t: continue
        last = i == len(sents) - 1
        S.append(dict(id="s" + hashlib.sha1(t.encode()).hexdigest()[:10], text=t, th=theme(t), big=big(t), red=False,
                      gap=round((0.75 if last else 0.35) * 1.15, 2)))
json.dump(dict(scenes=S), open("src/scenes.json", "w"), indent=1, ensure_ascii=False)
lines = {x["id"]: x["text"] for x in S if "text" in x}
json.dump(lines, open("src/lines.json", "w"), indent=1, ensure_ascii=False)
print(len(lines), "lines,", sum(len(t.split()) for t in lines.values()), "words,", ch, "chapters,", len(set(lines)) == len(lines))
import collections; print(sorted(collections.Counter(t for x in S if "th" in x for t in x["th"]).items(), key=lambda z: -z[1]))
