# Plans video 32 "Why You Can Never Forget Your First Love" in the "greatness" house edit style (_styles/greatness/STYLE.md,
# owner 2027-01-02) from src/scenes.json and the narration (assets/vo/<id>.mp3 + .words.json). Writes src/plan.json:
#   items : lines, the title card, red condensed chapter cards, colour cards / word slams (own text, word builds),
#           numbered cards, graphics (reel-style news pages etc.), key-word landings, original-audio gaps
#   pics  : the picture track (the owner's clips, each once as one unbroken stretch; graphics; cards; fx segments)
#   uses/slow/audio : for _clips32/src/clips.py export;  music : the bed, one track per chapter mood
#   python3 src/plan.py
import json, os, re, subprocess, functools
FPS = 30
S = json.load(open("src/scenes.json"))["scenes"]
AV = json.load(open("../_clips32/src/avail.json"))
@functools.lru_cache(None)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def words(i):
    f = f"assets/vo/{i}.words.json"
    return json.load(open(f)) if os.path.exists(f) else []
def word_at(it, w, default=0.0):
    return next((x["start"] for x in words(it["id"]) if w in x["word"].lower()), default)
# --- the timeline ------------------------------------------------------------------------------------------------------
LEAD = 0.4
CHAP = 2.1                 # red condensed chapter card, typed on word by word, a low hit when it completes
TITLE = 2.6                # the title card after the intro (reference: "THE COST OF GREATNESS" at 0:51)
CARD = 1.5                 # numbered cards 1-4 (red), over the start of their line
TAIL = 2.5                 # hold after the last line
# original-audio moments (greatness point 2): the clip's own sound plays with the narration paused, where its words say the point
# (words from VoiceStudio's Whisper pass, handoff/firstlove-clipaudio): after the line -> (clip, from, secs)
ORIG = {r"^The first time someone chose you": ("p27", 0.0, 3.6),          # "Francis, will you marry me?" "Yes ... I will marry you."
        r"^Fourth, ask what you're actually missing": ("p15", 0.25, 4.6)}   # "I miss being around you, hearing your laugh and holding your hand."
def build(gs):
    items, t = [], LEAD; pend = None
    for x in S:
        if x.get("card") == "part":
            if x["num"] == 1: continue
            if x["num"] == 2:                                  # the title, then chapter one
                t += 0.3; items.append(dict(kind="title", at=round(t, 3), len=TITLE)); t += TITLE + 0.15
            if x["num"] >= 6: continue                         # the close has no card
            t += 0.15; items.append(dict(kind="chap", num=x["num"] - 1, chap=x["num"], title=x["title"], at=round(t, 3), len=CHAP)); t += CHAP + 0.25
            continue
        if x.get("card") == "list": pend = dict(kind="list", title=x["title"], sub=x["sub"]); continue
        if "scene" not in x: continue
        f = f"assets/vo/{x['id']}.mp3"
        L = dur(f) if os.path.exists(f) else len(x["text"].split()) / 2.35 + 0.5
        it = dict(kind="line", id=x["id"], text=x["text"], scene=x["scene"], acc=x.get("acc"), data=x.get("data"), chap=x["chap"], at=round(t, 3), len=round(L, 3))
        items.append(it)
        if pend: items.append(dict(pend, at=it["at"], len=CARD)); pend = None
        t += L + x["gap"] * gs
        o = next((v for pat, v in ORIG.items() if re.search(pat, x["text"])), None)
        if o:
            t -= x["gap"] * gs * 0.5; k, a0, secs = o
            items.append(dict(kind="orig", clip=k, a=a0, scene=x["scene"], at=round(t, 3), len=secs)); t += secs + 0.35
    return items, round(t + TAIL, 3)
GS = 1.0
items, END = build(GS)
while END > 720.0 and GS > 0.3: GS -= 0.05; items, END = build(GS)
lines = [i for i in items if i["kind"] == "line"]
def line_of(pat): return next(i for i in lines if re.search(pat, i["text"]))
def scene_end(sc):
    L = [i for i in lines if i["scene"] == sc][-1]; return L["at"] + L["len"]
def scene_start(sc): return min(i["at"] for i in lines if i["scene"] == sc)
def next_start(sc):
    later = [i["at"] for i in items if i["kind"] in ("line", "chap", "title") and i["at"] > scene_end(sc) - 0.01]
    return min(later + [END])
# --- graphics: over their lines ----------------------------------------------------------------------------------------
GR = [("n11", "fisher", None, None), ("n16", "brain", None, None), ("n26", "bump", 6.0, None), ("n38", "recon", 6.0, None),
      ("n49", "phone", 6.0, "messages"), ("n50", "journal", 8.0, "story"), ("n58", "neruda", None, None)]
for sc, g, L, after in GR:
    it = next(i for i in lines if i["scene"] == sc)
    at = it["at"] - 0.1
    if after:
        it = next(i for i in lines if i["scene"] == sc and after in i["text"].lower())
        at = max(it["at"] + word_at(it, after, 0.0) - 0.15, scene_start(sc) + CARD)
    if L is None: L = next_start("n59" if g == "neruda" else sc) - at   # card-only scenes: the graphic holds to the next scene
    items.append(dict(kind="graphic", g=g, at=round(at, 3), len=round(L, 3)))
# --- colour cards and slams: full frame, their own words building as spoken ------------------------------------------
CC = [("n06", "black"), ("n08", "red"), ("n10", "cream"), ("n17", "black"), ("n20", "red"), ("n43", "black"), ("n47", "lav"),
      ("n62", "black"), ("n63", "red")]
for sc, style in CC:
    a = scene_start(sc) - 0.05; b = next_start(sc)
    ws = [dict(word=w["word"], t=round(L["at"] + w["start"] - a, 3)) for L in lines if L["scene"] == sc for w in words(L["id"])]
    if not ws: ws = [dict(word=w, t=round(0.1 + n * 0.32, 3)) for n, w in enumerate(" ".join(L["text"] for L in lines if L["scene"] == sc).split())]
    items.append(dict(kind="ccard", style=style, scene=sc, at=round(a, 3), len=round(b - a, 3), words=ws))
SLAM = [("n31", "pencil", "PENCIL.")]                          # huge white condensed word on black, heavy hit
for sc, w, txt in SLAM:
    it = [i for i in lines if i["scene"] == sc][-1]; a = it["at"] + word_at(it, w, it["len"] - 0.6)
    items.append(dict(kind="slam", text=txt, at=round(a, 3), len=round(next_start(sc) - a, 3)))
# --- key-word landings on the clip: 1 blurred full-width frame, then red condensed caps behind the subject -----------
LAND = [("n18", "withdrawal"), ("n28", "everything"), ("n30", "ink"), ("n41", "story"), ("n57", "real")]
LANDLEN = 1.3
for sc, w in LAND:
    it = next(i for i in lines if i["scene"] == sc and w in i["text"].lower())
    items.append(dict(kind="land", word=w, scene=sc, at=round(it["at"] + word_at(it, w, it["len"] * 0.6), 3), len=LANDLEN))
# --- the picture: each group of scenes gets its clips in order (each clip once, one unbroken stretch) ----------------
# the approved clip plan, rebalanced so every stretch is long enough (long reels cover neighbouring scenes)
CLIPS = {"n01": ["s01"], "n02": ["s02"], "n03": ["s03"], "n07": ["s07"], "n09": ["p18", "p12"],
         "n12": ["p14"], "n18": ["p28"], "n21": ["p25"], "n22": ["p06", "p29"], "n24": ["p24"],
         "n25": ["p08"], "n28": ["p26"], "n29": ["p30"], "n30": ["p01"], "n32": ["p19"], "n34": ["p17", "p16"],
         "n36": ["p02"], "n38": ["p23"], "n40": ["p13"], "n44": ["p09"], "n45": ["p21"],
         "n48": ["p03"], "n49": ["p20"], "n51": ["p04"], "n53": ["p07"], "n55": ["p22"], "n57": ["p10", "p05"], "n60": ["p11"]}
MERGE = {"n19", "n23", "n50", "n04", "n05", "n13", "n14", "n15", "n26", "n27", "n33", "n35", "n37", "n39", "n41", "n42", "n46", "n52", "n54", "n56", "n59", "n61"}
CARD_ONLY = {"n06", "n08", "n10", "n11", "n16", "n17", "n20", "n31", "n43", "n47", "n58", "n62", "n63"}
SC = list(dict.fromkeys(i["scene"] for i in lines))
GROUPS = []
for sc in SC:
    if sc in MERGE and GROUPS: GROUPS[-1][0].append(sc); continue
    GROUPS.append(([sc], [] if sc in CARD_ONLY else CLIPS.get(sc, [])))
START = {}
def longest(k):
    a, b = max(AV[k], key=lambda ab: ab[1] - ab[0]); return (max(a, START.get(k, a)), b)
spans = []
for gi, (scenes, clips) in enumerate(GROUPS):
    a = scene_start(scenes[0]) if gi else 0.0
    nxt = [scene_start(g[0][0]) for g in GROUPS[gi + 1:]]
    spans.append([a, nxt[0] if nxt else END])
# chapter and title cards sit just before a group's first line: they belong to the gap, so pull the span start back to them
for k in range(1, len(spans)): spans[k][0] = spans[k - 1][1]
HOLE_KINDS = ("graphic", "list", "chap", "title", "ccard", "slam", "orig")
pics, uses, slow, short = [], {}, {}, []
for (scenes, clips), (a, b) in zip(GROUPS, spans):
    holes = sorted((g["at"], g["at"] + g["len"]) for g in items if g["kind"] in HOLE_KINDS and a - 0.01 <= g["at"] < b)
    if not clips: continue
    need = (b - a) - sum(min(h1, b) - h0 for h0, h1 in holes)
    have = {k: longest(k)[1] - longest(k)[0] for k in clips}; tot = sum(have.values())
    sp = 1.0
    if tot < need:
        sp = max(0.85, tot / need)
        if tot / sp < need - 0.05: short.append((scenes, round(need - tot / sp, 1)))
    share = {k: min(have[k] / sp, need * have[k] / tot) if tot / sp > need else have[k] / sp for k in clips}
    cur = a
    for k in clips:
        L = share[k]; s0 = longest(k)[0]
        if tot > need * 1.6 and len(clips) == 1: s0 = s0 + min(have[k] - L, have[k] * 0.15)   # skip a long clip's slow opening
        uses[k] = [round(s0 / sp, 3), round(s0 / sp + L, 3)]
        if sp != 1.0: slow[k] = round(sp, 3)
        off = 0.0
        while L > 1e-3:
            h = next((h for h in holes if h[0] <= cur < h[1]), None)
            if h: cur = h[1]; continue
            nh = min([h[0] for h in holes if h[0] > cur] + [b]); d = min(L, nh - cur)
            if d <= 1e-3: break
            pics.append(dict(clip=k, at=round(cur, 3), len=round(d, 3), off=round(off, 3))); cur += d; off += d; L -= d
    gap_end = min([h[0] for h in holes if h[0] >= cur - 1e-3] + [b])
    if pics and gap_end - cur > 0.02 and pics[-1]["clip"] in clips: pics[-1]["len"] = round(pics[-1]["len"] + gap_end - cur, 3)   # a short reel holds its last frame
for g in items:
    if g["kind"] == "graphic": pics.append(dict(graphic=g["g"], at=g["at"], len=g["len"]))
    if g["kind"] == "title": pics.append(dict(card="title", at=g["at"], len=g["len"]))
    if g["kind"] == "chap": pics.append(dict(card=f"chap-{g['num']}", num=g["num"], title=g["title"], at=g["at"], len=g["len"]))
    if g["kind"] == "list": pics.append(dict(card="list-" + g["title"].strip("."), head=g["title"], sub=g["sub"], at=g["at"], len=g["len"]))
    if g["kind"] == "ccard": pics.append(dict(card=f"cc-{g['scene']}", style=g["style"], words=g["words"], at=g["at"], len=g["len"]))
    if g["kind"] == "slam": pics.append(dict(card="slam-" + g["text"].lower().strip("."), text=g["text"], at=g["at"], len=g["len"]))
    if g["kind"] == "orig":
        pics.append(dict(clip=g["clip"], at=g["at"], len=g["len"], off=0.0, orig=True)); uses[g["clip"]] = [g["a"], round(g["a"] + g["len"] + 0.1, 3)]
pics.sort(key=lambda p: p["at"])
# landings: split the clip piece under them; render.py draws the landing into that stretch
for g in [i for i in items if i["kind"] == "land"]:
    p = next((p for p in pics if "clip" in p and p["at"] <= g["at"] < p["at"] + p["len"] - 0.3), None)
    if not p: print("landing with no clip under it:", g["word"]); continue
    d0 = g["at"] - p["at"]; L = min(g["len"], p["len"] - d0)
    rest = dict(p, at=round(g["at"] + L, 3), off=round(p["off"] + d0 + L, 3), len=round(p["len"] - d0 - L, 3))
    land = dict(p, at=g["at"], off=round(p["off"] + d0, 3), len=round(L, 3), land=g["word"])
    p["len"] = round(d0, 3); pics += [land] + ([rest] if rest["len"] > 0.05 else [])
pics = sorted([p for p in pics if p["len"] > 0.03], key=lambda p: p["at"])
# transitions on cuts between two clips: the white-silhouette cut-out (a few, where the incoming shot has a person;
# render.py checks and falls back to a flash), otherwise a 2-4 frame flash on some cuts; the rest are hard cuts
SIL_AT = {"n02", "n07", "n12", "n18", "n21", "n28", "n36", "n40", "n44", "n45"}
cuts = [(k, pics[k - 1], pics[k]) for k in range(1, len(pics)) if "clip" in pics[k - 1] and "clip" in pics[k] and pics[k - 1]["clip"] != pics[k]["clip"]
        and not pics[k].get("land") and abs(pics[k - 1]["at"] + pics[k - 1]["len"] - pics[k]["at"]) < 0.02]
scene_of = lambda t: next((i["scene"] for i in reversed(lines) if i["at"] <= t + 0.05), "n01")
for n, (k, a, b) in enumerate(cuts):
    sc = scene_of(b["at"])
    if any(sc == s or scene_of(b["at"] + 0.6) == s for s in SIL_AT) and a["len"] > 0.4: b["tr"] = "sil"
    elif n % 3 == 1: b["tr"] = "flash"
# --- music: dark, cinematic, pulsing (greatness); one track per chapter mood with 2 s crossfades --------------------
part_at = {1: 0.0}
for x in items:
    if x["kind"] in ("chap",): part_at[x["chap"]] = x["at"]
    if x["kind"] == "line" and x["chap"] not in part_at: part_at[x["chap"]] = x["at"]
TR = [("interloper", 1, 0.0), ("lightless-dawn", 2, 183.0), ("echoes-of-time-v2", 3, 0.0), ("heartbreaking", 4, 0.0), ("sincerely", 5, 0.0)]
music = []
for i, (name, c, off) in enumerate(TR):
    a = 0.0 if i == 0 else part_at[c] - 1.0
    b = END if i == len(TR) - 1 else part_at[TR[i + 1][1]] + 1.0
    music.append(dict(name=name, at=round(a, 3), end=round(b, 3), off=off))
audio = sorted(set(g["clip"] for g in items if g["kind"] == "orig"))
json.dump(dict(fps=FPS, end=END, items=items, pics=pics, uses=uses, slow=slow, audio=audio, music=music), open("src/plan.json", "w"), indent=0)
print("gap scale", round(GS, 2), "| end", round(END, 1), "s =", f"{int(END // 60)}:{END % 60:04.1f}", "| pictures", len(pics), "| slowed", slow)
print("chapters", {k: f"{int(v // 60)}:{int(v % 60):02d}" for k, v in part_at.items()})
print("transitions", sum(1 for p in pics if p.get("tr") == "sil"), "silhouettes,", sum(1 for p in pics if p.get("tr") == "flash"), "flashes")
if short: print("SHORT of footage:", short)
for (scenes, clips), (a, b) in zip(GROUPS, spans): print(f"{a:7.1f} {b - a:5.1f}  {'+'.join(scenes):30s} {clips}")
