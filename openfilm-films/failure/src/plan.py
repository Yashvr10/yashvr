# Plans video 30 "The Privilege of Chasing Your Dreams" (Nextcore house style: halftone grade, rounded corners, Nextcore
# captions and cards, numbered cream chapter cards; _styles/nextcore/STYLE.md) from src/scenes.json and the
# narration (assets/vo/<id>.mp3 + .words.json). Writes src/plan.json: the timeline (lines, speech clips, chapter labels,
# list cards, data graphics), the picture track (the owner's clip stretches, each clip once as one unbroken stretch),
# the music bed and the clip uses for _clips30/src/clips.py export.
#   python3 src/plan.py
import json, os, re, subprocess
FPS = 30
S = json.load(open("src/scenes.json"))["scenes"]
AV = json.load(open("../_clips30/src/avail.json")) if not os.environ.get("TEST") else {}
SPEECH_LEN = {}
import functools
@functools.lru_cache(None)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
# --- the timeline ------------------------------------------------------------------------------------------------
LEAD = 0.5                 # silence before the first word
PART = 1.9                 # a numbered cream chapter card ("part one, why later feels safe"), owner 2026-12-26; intro and close have none
LAST = 6                   # the close (chapter 6) has no card
EXTRA = {}
CARD = 1.8                 # a numbered question or move card (red, white text), shown over the start of its line
def build(gs):
  items, t = [], LEAD
  pending_card = None; pend_part = None; nlines = 0
  for x in S:
      if x.get("card") == "part":
          if x["num"] in (1, LAST): continue
          t += 0.2; items.append(dict(kind="part", num=x["num"] - 1, chap=x["num"], title=x["title"], at=round(t, 3), len=PART)); t += PART + 0.25; continue
      if x.get("card") == "list":
          pending_card = dict(kind="list", title=x["title"], sub=x["sub"]); continue
      if "speech" in x:
          t += 0.35
          L = x["b"] - x["a"]
          items.append(dict(kind="speech", clip=x["speech"], a=x["a"], b=x["b"], at=round(t, 3), len=round(L, 3), chap=x["chap"]))
          t += L + 0.45; continue
      f = f"assets/vo/{x['id']}.mp3"
      L = dur(f) if os.path.exists(f) else len(x["text"].split()) / 2.5 + 0.3
      it = dict(kind="line", id=x["id"], text=x["text"], scene=x["scene"], acc=x.get("acc"), data=x.get("data"),
                chap=x["chap"], at=round(t, 3), len=round(L, 3))
      items.append(it)
      if pending_card: items.append(dict(pending_card, at=it["at"], len=CARD)); pending_card = None
      t += L + x["gap"] * gs
      nxt = S[S.index(x) + 1] if S.index(x) + 1 < len(S) else None
      if x["scene"] in EXTRA and (nxt is None or nxt.get("scene") != x["scene"]): t += EXTRA[x["scene"]]
  return items, round(t + 1.2, 3)
GS = 1.0                    # gaps between lines on top of the take's own 0.5 s end silence; kept under 10:00 (owner: 8-10 min)
items, END = build(GS)
while END > 600.0 and GS > 0.2:          # 8-10 min (standing order)
    GS -= 0.05; items, END = build(GS)

# --- data graphics: over their line, as long as the graphic runs ----------------------------------------------------
GLEN = {"stamps": 7.5, "stamps2": 5.5}
for it in [i for i in items if i["kind"] == "line" and i.get("data")]:
    items.append(dict(kind="graphic", g=it["data"], at=it["at"], len=GLEN[it["data"]]))
# --- colour cards (Nextcore): over a line from a given word, carrying their own text (no caption under them) ------------
CC = [(r"^What if the chase is the prize", None, "red", "the chase/is the prize.", None),
      (r"^And then what", None, "black", "and then what?", None),
      (r"^Those people finished faster", None, "cream", "12 stamps./2 already filled.", None),
      (r"^But Camus ended it", None, "white", "one must imagine/sisyphus happy.", None),
      (r"^The chase is the part you get to keep", None, "lav", "keep/chasing.", None)]
for pat, word, kind, txt, ln in CC:
    it = next(i for i in items if i["kind"] == "line" and re.search(pat, i["text"]))
    at = it["at"]
    wf = f"assets/vo/{it['id']}.words.json"
    if word and os.path.exists(wf):
        at += next((w["start"] for w in json.load(open(wf)) if word in w["word"].lower()), 0.0)
    if not ln:                                   # a card-only scene (14, 41): the card holds until the next scene's first line
        ln = min([i["at"] for i in items if i["kind"] == "line" and i["at"] > at and i["scene"] != it["scene"]] + [END]) - at
    items.append(dict(kind="ccard", style=kind, text=txt, at=round(at, 3), len=round(ln, 3)))
# --- the picture: each group of scenes gets its clips in order (each clip once, one unbroken stretch) --------------
SC = [x["scene"] for x in S if "scene" in x]; SC = list(dict.fromkeys(SC))
CLIPS = {                                                    # scene -> clips in order (the owner's reels sNN/pNN, Mixkit stock mNNNNN)
 "n01": ["s01"], "n02": ["s02"], "n03": ["s03"], "n04": ["s04"], "n05": ["s05"], "n06": ["s06"], "n07": ["s07"], "n09": ["s09"],
 "n10": ["p16"], "n11": ["m45229", "m44926"], "n13": ["m45033"], "n14": ["m9585"], "n15": ["p27"], "n17": ["p13"],
 "n18": ["m10134"], "n19": ["m23318"], "n20": ["p07"], "n21": ["p05"], "n24": ["p10"], "n26": ["m24683"],
 "n27": ["m44861", "m39699"], "n28": ["p11"], "n29": ["p12"], "n30": ["p02"], "n31": ["p04"], "n32": ["m30601"],
 "n33": ["p15"], "n34": ["p23"], "n35": ["m13168", "m32454"], "n36": ["m11466"], "n37": ["m4350"], "n38": ["m3574"],
 "n39": ["m3575", "m3577"], "n40": ["m222"], "n42": ["m219"], "n43": ["m17412", "m2848"], "n44": ["m1622"],
 "n45": ["p18"], "n46": ["p25"], "n47": ["p17"], "n48": ["p14"], "n49": ["m29308"], "n50": ["p06"], "n51": ["m1062"],
 "n52": ["m34860"], "n53": ["m4281"], "n55": ["m16119", "m36996"], "n56": ["m26923", "m4303"], "n57": ["p03"],
 "n58": ["p24"], "n59": ["m12987"], "n60": ["m4806", "m48972", "m45564", "m23450"], "n61": ["m17413"], "n62": ["m10330"],
 "n63": ["p01"], "n64": ["m49020", "m48202"], "n65": ["m29961"], "n66": ["m32799", "m609"], "n67": ["m717"],
 "n68": ["m33210"], "n69": ["m31410", "m24055"], "n70": ["p29"], "n72": ["p28"], "n73": ["m40765"],
}
ALT = {}                                                     # failed reels -> stock
if os.environ.get("TEST"):                                   # layout test without footage: a 60 s dummy clip per scene
    CLIPS = {sc: [f"t{n:02d}"] for n, sc in enumerate(SC)}; AV.update({k[0]: [[0.0, 60.0]] for k in CLIPS.values()})
CARD_ONLY = {"n08", "n23", "n41", "n54", "n74"}                            # colour cards fill these scenes

MERGE = {"n12": 1, "n16": 1, "n22": 1, "n25": 1, "n71": 1}                                                   # scenes that share one reel
GROUPS = []
for sc in SC:
    if sc in MERGE: GROUPS[-1][0].append(sc); continue
    cl = [] if sc in CARD_ONLY else CLIPS[sc]
    cl = sum((ALT[k] if k in ALT and k not in AV else [k] for k in cl), [])
    GROUPS.append(([sc], cl))
START = {}                                                   # where in a clip to begin
FILL = set()                                                 # stock added where the owner's reel runs short
def longest(k):                                              # the clip's longest usable stretch (from START if given)
    a, b = max(AV[k], key=lambda ab: ab[1] - ab[0])
    return (max(a, START.get(k, a)), b)
# the span of each group: from its first line to the next group's first line (speech clips cut out; their own picture)
spans = []
lines = [i for i in items if i["kind"] == "line"]
for gi, (scenes, clips) in enumerate(GROUPS):
    mine = [i for i in lines if i["scene"] in scenes]
    if not mine: raise SystemExit(f"no lines for {scenes}")
    a = min(i["at"] for i in mine) if gi else 0.0
    nxt = [i for i in lines if GROUPS.index(next(g for g in GROUPS if i["scene"] in g[0])) > gi]
    b = min(i["at"] for i in nxt) if nxt else END
    spans.append([a, b])
for k in range(1, len(spans)): spans[k][0] = spans[k - 1][1]            # contiguous
pics, uses, slow, short = [], {}, {}, []
sp_items = [i for i in items if i["kind"] == "speech"]
for (scenes, clips), (a, b) in zip(GROUPS, spans):
    holes = [(s["at"], s["at"] + s["len"]) for s in sp_items if a <= s["at"] < b]   # speech clips inside
    holes += [(g["at"], g["at"] + g["len"]) for g in items if g["kind"] in ("graphic", "list", "part", "ccard") and a <= g["at"] < b]
    holes.sort()            # the clip pauses under a speech clip, a data graphic or a list card and goes on after it
    need = (b - a) - sum(h1 - h0 for h0, h1 in holes)
    have = {k: longest(k)[1] - longest(k)[0] for k in clips}
    tot = sum(have.values())
    if not clips: continue
    sp = 1.0
    if tot < need:
        sp = max(0.86 if set(scenes) & set() else 0.88, tot / need)                                      # slow down up to 12 % (baked into the export)
        if tot / sp < need - 0.05: short.append((scenes, round(need - tot / sp, 1)))
    share = {k: min(have[k] / sp, need * have[k] / tot if tot / sp > need else have[k] / sp) for k in clips}
    main = [k for k in clips if k not in FILL]
    if len(main) < len(clips) and sum(have[k] for k in main) < need:   # the scene's own clips run whole; fills take the rest
        rest = need - sum(have[k] for k in main); ft = sum(have[k] for k in clips if k in FILL)
        share = {k: have[k] if k not in FILL else rest * have[k] / ft for k in clips}
    # lay the clips in order through the span, stepping over the speech-clip holes
    cur = a; segs = []
    for k in clips:
        L = share[k]; s0 = longest(k)[0]
        uses[k] = [round(s0 / sp, 3), round(s0 / sp + L, 3)]
        if sp != 1.0: slow[k] = round(sp, 3)
        off = 0.0
        while L > 1e-3:
            h = next((h for h in holes if h[0] <= cur < h[1]), None)
            if h: cur = h[1]; continue
            nh = min([h[0] for h in holes if h[0] > cur] + [b])
            d = min(L, nh - cur)
            pics.append(dict(clip=k, at=round(cur, 3), len=round(d, 3), off=round(off, 3))); cur += d; off += d; L -= d
    # pieces after a speech hole continue the same clip: that's still one unbroken stretch of that clip (it pauses under the speech)
for s in sp_items: pics.append(dict(clip=s["clip"], at=s["at"], len=s["len"], off=0.0, speech=True))
for g in items:
    if g["kind"] == "graphic": pics.append(dict(graphic=g["g"], at=g["at"], len=g["len"]))
    if g["kind"] == "list": pics.append(dict(card="step-" + g["title"].lower().replace(" ", "").strip("."), head=g["title"].lower().rstrip(".") + ",", sub=g["sub"], at=g["at"], len=g["len"]))
    if g["kind"] == "part": pics.append(dict(card=f"part-{g['num']}", title=g["title"], at=g["at"], len=g["len"]))
    if g["kind"] == "ccard": pics.append(dict(card=f"cc-{g['style']}", style=g["style"], text=g["text"], at=g["at"], len=g["len"]))
pics.sort(key=lambda p: p["at"])
# --- music: one track per mood, 2 s crossfades (flow palette) ------------------------------------------------------
part_at = {}
for x in items:
    if x["kind"] == "part": part_at[x["chap"]] = x["at"]
    if x["kind"] == "line" and x["chap"] not in part_at: part_at[x["chap"]] = x["at"]
part_at[1] = 0.0
TR = [("inspired", 1), ("ascending-the-vale", 2), ("sincerely", 3), ("eternal-hope", 4), ("clean-soul", 5), ("lasting-hope", 6)]   # warmer, uplifting MacLeod beds (strategy session), none from 26-29
music = []
for i, (name, c) in enumerate(TR):
    a = 0.0 if i == 0 else part_at[c] - 1.0
    b = END if i == len(TR) - 1 else part_at[TR[i + 1][1]] + 1.0
    music.append(dict(name=name, at=round(a, 3), end=round(b, 3)))
json.dump(dict(fps=FPS, end=END, items=items, pics=pics, uses=uses, slow=slow, music=music), open("src/plan.json", "w"), indent=0)
print("gap scale", round(GS, 2)); print("end", round(END, 1), "s =", f"{int(END // 60)}:{END % 60:04.1f}", "| pictures", len(pics), "| slowed", slow)
print("chapters", {k: f"{int(v // 60)}:{int(v % 60):02d}" for k, v in part_at.items()})
if short: print("SHORT of footage:", short)
for (scenes, clips), (a, b) in zip(GROUPS, spans): print(f"{a:7.1f} {b - a:5.1f}  {'+'.join(scenes):35s} {clips}")
