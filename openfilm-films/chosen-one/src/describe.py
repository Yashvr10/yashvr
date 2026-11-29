# Writes description.md from package.md, plan.json (chapter times, pictures used) and the credit lists.
import json, re
P = json.load(open("src/plan.json"))
pk = open("src/package.md").read()
LIB = {"f": "../feel-nothing", "d": "../delusional", "l": "../think-in-loops-art"}
cred = {None: json.load(open("src/photo-credits.json"))}
for p, d in LIB.items(): cred[p] = json.load(open(d + "/src/photo-credits.json"))
def ts(t): t = int(t); return f"{t//60}:{t%60:02d}"
ch = [(0 if i == 0 else c["at"], c["title"].replace("as if", '"as if"')) for i, c in enumerate(P["chaps"])]
chap = "\n".join(f"{ts(t)} {n}" + (" (Carl Jung)" if "inner man" in n else "") for t, n in ch)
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
out = f"""# Act As If You're the Chosen One

**Title:** Act As If You're the Chosen One
(Alternatives: "Act As If You're the Chosen One (And Watch What Happens)" / "Nobody Is Chosen. Act As If You Are.")

Thumbnail: supplied by the owner.

**Description:**

{desc.strip()}

Music:
{music}

Art: public-domain (CC0) paintings, prints and drawings from the Cleveland Museum of Art and the Art Institute of Chicago. Full list: https://github.com/yashvr10/yashvr/blob/claude/openfilm-skills-package-sqanbv/openfilm-films/chosen-one/description.md

Narration: the creator's own voice, generated with a voice model (tick YouTube's "altered or synthetic content" box).

**Tags:** {tags}

## Art used ({len(art)} works, all public domain)
""" + "\n".join(art) + "\n"
open("description.md", "w").write(out)
print(len(art), "works;", len(out.split("**Tags:**")[0].split("**Description:**")[1]), "chars of description")
