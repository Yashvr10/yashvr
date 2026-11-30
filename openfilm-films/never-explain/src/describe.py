# Writes description.md from package.md, plan.json (chapter times, pictures used) and the credit lists.
import json, re
P = json.load(open("src/plan.json"))
pk = open("src/package.md").read()
LIB = {"f": "../feel-nothing", "d": "../delusional", "l": "../think-in-loops-art", "c": "../chosen-one"}
cred = {None: json.load(open("src/photo-credits.json"))}
for p, d in LIB.items(): cred[p] = json.load(open(d + "/src/photo-credits.json"))
def ts(t): t = int(t); return f"{t//60}:{t%60:02d}"
ch = [(0 if i == 0 else c["at"], c["title"]) for i, c in enumerate(P["chaps"])]
chap = "\n".join(f"{ts(t)} {n}" + (" (nigredo)" if n == "The blackening" else "") for t, n in ch)
desc = pk.split("## Description\n")[1].split("## Tags")[0]
desc = re.sub(r"In this video:\n.*?\(Chapter timestamps get filled in from the final render\.\)\n", "In this video:\n" + chap + "\n", desc, flags=re.S)
tags = pk.split("## Tags\n")[1].strip()
music = "\n".join(m["attribution"] for m in json.load(open("src/music-credits.json")))
seen, art = set(), []
for s in P["shots"]:
    k = s.get("k")
    if not k or k in seen: continue
    seen.add(k); pre, key = (k.split(":", 1) if ":" in k else (None, k))
    c = cred[pre].get(key)
    if c: art.append(f"- {c['title']}, {c['artist']}, {c['date']}. {c['license']}. {c['source']}")
    else: print("no credit:", k)
T = [l[3:].strip() for l in pk.split("## Title")[1].split("## Description")[0].strip().split("\n")[1:] if l[:2] in ("A.", "B.", "C.")]
out = f"""# Your Old Self Has to Die

**Title:** {T[0]}
(Alternatives: {" / ".join(chr(34) + t + chr(34) for t in T[1:])})

Thumbnail: supplied by the owner.

**Description:**

{desc.strip()}

Music:
{music}

Art: public-domain (CC0) paintings, prints, drawings and natural-history plates from the Cleveland Museum of Art and the Art Institute of Chicago. Full list: https://github.com/yashvr10/yashvr/blob/claude/openfilm-skills-package-sqanbv/openfilm-films/old-self/description.md

Narration: the creator's own voice, generated with a voice model (tick YouTube's "altered or synthetic content" box).

**Tags:** {tags}

## Art used ({len(art)} works, all public domain)
""" + "\n".join(art) + "\n"
open("description.md", "w").write(out)
print(len(art), "works;", len(out.split("**Tags:**")[0].split("**Description:**")[1]), "chars of description")
