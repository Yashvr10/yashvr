# Writes description.md for "The Man You're Becoming Is Watching You" from package.md, plan.json (chapter times, pictures and clips used)
# and the credit lists. src/clip-sources.json names the film/TV/game each of the owner's clips appears to come from
# (identified by eye from the clips; the owner sent them as Instagram reels without sources), for Content ID planning.
import json, re, collections
P = json.load(open("src/plan.json"))
pk = open("src/package.md").read()
LIB = {}
cred = {None: {}}
for p, d in LIB.items(): cred[p] = json.load(open(d + "/src/photo-credits.json"))
def ts(t): t = int(t); return f"{t//60}:{t%60:02d}"
chap = "\n".join(f"{ts(0 if i == 0 else c['at'])} {c['title']}" for i, c in enumerate(P["chaps"]))
desc = pk.split("## Description\n")[1].split("## Tags")[0]
desc = re.sub(r"In this video:\n.*?\(Chapter timestamps get filled in from the final render\.\)\n", "In this video:\n" + chap + "\n", desc, flags=re.S)
tags = pk.split("## Tags\n")[1].strip()
music = "\n".join(m["attribution"] for m in json.load(open("src/music-credits.json")))
keys = []
for s in P["shots"]:
    keys += [s["k"]] if s.get("k") else s.get("ks", [])
seen, art = set(), []
for k in keys:
    if k in seen: continue
    seen.add(k); pre, key = (k.split(":", 1) if ":" in k else (None, k))
    c = cred[pre].get(key)
    if c: art.append(f"- {c['title']}, {c['artist']}, {c['date']}. {c['license']}. {c['source']}")
    else: print("no credit:", k)
# the owner's clips: seconds on screen per clip, then grouped by source
on = collections.Counter()
for s in P["shots"]:
    if s["kind"] in ("clip", "speech"): on[s["clip"]] += s["len"]
SRC = json.load(open("src/clip-sources.json")) if __import__("os").path.exists("src/clip-sources.json") else {}
by = collections.defaultdict(lambda: [0.0, []])
for c, sec in on.items():
    name = SRC.get(c) or SRC.get(c.rstrip("abcdefgh"), "unidentified"); by[name][0] += sec; by[name][1].append(c)
clips = "\n".join(f"- {n}: {round(v[0])} s on screen (clips {', '.join(sorted(v[1]))})" for n, v in sorted(by.items(), key=lambda z: -z[1][0]))
T = [l[3:].strip() for l in pk.split("## Title")[1].split("## Description")[0].strip().split("\n")[1:] if l[:2] in ("A.", "B.", "C.")]
out = f"""# The Man You're Becoming Is Watching You

**Title:** {T[0]}
(Alternatives: {" / ".join(chr(34) + t + chr(34) for t in T[1:])})

Thumbnail: supplied by the owner (thumbnail.jpg on the strategy branch).

**Description:**

{desc.strip()}

Music:
{music}

Narration: the creator's own voice, generated with a voice model (tick YouTube's "altered or synthetic content" box).

**Tags:** {tags}

## Film/TV clips (owner's clips; not for the public description)
The whole picture ({round(sum(on.values()) / 60, 1)} min) is the owner's clips; no paintings (in muted colour with film grain, silent except the three speech clips, inset in the rounded
frame). They are copyrighted film/TV/game footage and may draw Content ID claims. Sources as identified by eye:
{clips}

"""
open("description.md", "w").write(out)
print(len(art), "works;", len(on), "clips;", len(out.split("**Tags:**")[0].split("**Description:**")[1]), "chars of description")
