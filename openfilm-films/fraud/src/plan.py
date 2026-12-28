# Plans video 29 "Why You Feel Like a Fraud" (Nextcore house style: halftone grade, rounded corners, Nextcore
# captions and cards, numbered cream chapter cards; _styles/nextcore/STYLE.md) from src/scenes.json and the
# narration (assets/vo/<id>.mp3 + .words.json). Writes src/plan.json: the timeline (lines, speech clips, chapter labels,
# list cards, data graphics), the picture track (the owner's clip stretches, each clip once as one unbroken stretch),
# the music bed and the clip uses for _clips29/src/clips.py export.
#   python3 src/plan.py
import json, os, re, subprocess
FPS = 30
S = json.load(open("src/scenes.json"))["scenes"]
AV = json.load(open("../_clips29/src/avail.json")) if not os.environ.get("TEST") else {}
SPEECH_LEN = {}
import functools
@functools.lru_cache(None)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
# --- the timeline ------------------------------------------------------------------------------------------------
LEAD = 0.5                 # silence before the first word
PART = 1.9                 # a numbered cream chapter card ("part one, why later feels safe"), owner 2026-12-26; intro and close have none
LAST = 7                   # the close (chapter 7) has no card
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
while END > 690.0 and GS > 0.2:          # video 29 runs about 11 min (owner)
    GS -= 0.05; items, END = build(GS)

# --- data graphics: over their line, as long as the graphic runs ----------------------------------------------------
GLEN = {}
for it in [i for i in items if i["kind"] == "line" and i.get("data")]:
    items.append(dict(kind="graphic", g=it["data"], at=it["at"], len=GLEN[it["data"]]))
# --- colour cards (Nextcore): over a line from a given word, carrying their own text (no caption under them) ------------
CC = [(r"You don't actually belong here", None, "black", "you don't belong here.", None),
      (r"^It's fear of being seen trying", None, "red", "seen trying.", 1.8),
      (r"^Self-awareness can be", None, "cream", "a shield,/or a scalpel?", None),
      (r"running at eighty percent", "eighty", "white", "80%.", 1.5),
      (r"^So don't run from the gap", None, "lav", "run/it.", None)]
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
 "n01": ["s01"], "n02": ["p03"], "n03": ["s03"], "n04": ["s04"], "n05": ["s05"], "n06": ["s06"], "n07": ["s07"],
 "n09": ["s09", "m50745"], "n10": ["s10"], "n11": ["s11", "m45923"], "n12": ["m34526"], "n13": ["m30733"],
 "n14": ["s14"], "n15": ["s15"], "n16": ["s16"], "n17": ["s17"], "n18": ["s18"], "n19": ["s19", "m49225"],
 "n20": ["s20"], "n21": ["s21"], "n22": ["s22"], "n23": ["m10395", "m10396"], "n24": ["s24"],
 "n25": ["m28321", "m17625", "m39843"], "n26": ["s26"], "n27": ["s27"], "n28": ["s28"], "n29": ["m524"],
 "n30": ["p20"], "n31": ["s31"], "n32": ["s32"], "n33": ["s33"], "n34": ["s34"], "n35": ["s35"], "n36": ["s36"],
 "n37": ["s37"], "n38": ["s38"], "n39": ["m22930"], "n40": ["s40"], "n41": ["m46977"], "n42": ["p16", "m36820"],
 "n43": ["p01"], "n44": ["p08"], "n45": ["p11", "m50112"], "n46": ["p18"], "n47": ["m15774", "m23674"],
 "n49": ["p12", "m48574"], "n50": ["p15"], "n51": ["m4832", "m4454"], "n52": ["m5419"], "n53": ["m28360"],
 "n54": ["p06", "m21817"], "n55": ["m40948"], "n56": ["m15897", "m4531", "m50109"], "n57": ["m26670"],
 "n58": ["m2501"], "n59": ["p17"], "n60": ["p19"], "n61": ["p13"], "n62": ["m20847"], "n63": ["p10"],
 "n64": ["p14"], "n65": ["p07", "m46893"], "n66": ["p05", "m719"], "n67": ["p04"], "n68": ["p21"],
 "n69": ["m39500", "m20438"], "n70": ["m40969"], "n71": ["m40962"], "n72": ["p23"], "n73": ["m21449"],
 "n74": ["p22"], "n75": ["p02", "m46458"], "n76": ["p09"], "n77": ["m5507"],
}
ALT = {"s05": ["m41170"], "s28": ["m606", "m39840"], "s31": ["m39668"]}   # failed reels -> stock
if os.environ.get("TEST"):                                   # layout test without footage: a 60 s dummy clip per scene
    CLIPS = {sc: [f"t{n:02d}"] for n, sc in enumerate(SC)}; AV.update({k[0]: [[0.0, 60.0]] for k in CLIPS.values()})
CARD_ONLY = {"n08", "n48", "n78"}                            # colour cards fill these scenes

MERGE = {}                                                   # scenes that share one reel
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
        sp = max(0.86 if set(scenes) & {"n14", "n38"} else 0.88, tot / need)                                      # slow down up to 12 % (baked into the export)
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
TR = [("interloper", 1), ("hiding-your-reality", 2), ("lightless-dawn", 3), ("ossuary-air", 4), ("echoes-of-time-v2", 5), ("full-moon", 6), ("dreamer", 7)]   # darker, late-night MacLeod beds (strategy session), dawn in the close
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
