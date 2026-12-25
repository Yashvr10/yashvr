# Plans video 24 "Why Calm Men Win" (halftone grade + dusk captions, _styles/dusk/STYLE.md) from src/scenes.json and the
# narration (assets/vo/<id>.mp3 + .words.json). Writes src/plan.json: the timeline (lines, speech clips, chapter labels,
# list cards, data graphics), the picture track (the owner's clip stretches, each clip once as one unbroken stretch),
# the music bed and the clip uses for _clips24/src/clips.py export.
#   python3 src/plan.py
import json, os, re, subprocess
FPS = 30
S = json.load(open("src/scenes.json"))["scenes"]
AV = json.load(open("../_clips24/src/avail.json"))
SPEECH_LEN = {}
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
# --- the timeline ------------------------------------------------------------------------------------------------
LEAD = 0.5                 # silence before the first word
PART_GAP = 0.0             # no break between chapters: one flow, chapters only in the timestamps (owner, 2026-12-09)
EXTRA = {"question": 14.2}   # seconds of music after the scene's last line: the owner's scene 7 reel plays whole, to Erwin Smith's face reveal
CARD = 1.25                # a numbered list card (flow style), shown over the start of its line
def build(gs):
  items, t = [], LEAD
  pending_card = None
  for x in S:
      if x.get("card") == "part":
          if t > LEAD: t += PART_GAP
          items.append(dict(kind="part", num=x["num"], title=x["title"], at=round(t, 3), len=0.0)); continue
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
GS = 1.0
items, END = build(GS)
while END < 485.0 and GS < 2.5:
    GS += 0.05; items, END = build(GS)

# --- data graphics: over their line, as long as the graphic runs ----------------------------------------------------
GLEN = {"flight": 8.0}
for it in [i for i in items if i["kind"] == "line" and i.get("data")]:
    items.append(dict(kind="graphic", g=it["data"], at=it["at"], len=GLEN[it["data"]]))
# --- the picture: each group of scenes gets its clips in order (each clip once, one unbroken stretch) --------------
ALT = {"s09": "m20876", "s12": "m46676", "s32": "m17969", "s49": "m46513"}    # stock if the owner's reel could not be downloaded
GROUPS = [                                                   # (scenes, clips in order) - owner's scene list (2026-12-25) + stock
 (["redlight"], ["s01"]), (["swerve"], ["s02", "m31035"]), (["snap"], ["m16314", "m404"]), (["chase"], ["s04"]), (["alone"], ["s05"]),
 (["lostit"], ["m33464"]), (["question"], ["s07"]), (["email"], ["m41287", "m39858"]), (["argue"], ["s09", "m46513"]),
 (["pacing"], ["m6094", "m16206"]), (["faces"], ["m46442", "m4607"]), (["calmman"], ["s12", "m46676"]), (["follow", "wants", "goleman"], ["s13", "m51605"]),
 (["alarm"], ["m47698", "m51093"]), (["fires"], ["s17"]), (["driving"], ["s18"]), (["contagion"], ["m4139", "m981"]),
 (["panic"], ["m24352"]), (["calmroom"], ["m17000"]), (["fix"], ["m9188"]), (["boss"], ["m46678"]), (["quiet"], ["s24"]),
 (["working"], ["s25"]), (["butler"], ["s26", "m5934", "m4748"]), (["door"], ["m35896", "m16293"]), (["pressure"], ["s28"]), (["explode"], ["s29"]),
 (["lid"], ["m9681", "m2778"]), (["takeoff"], ["r31"]), (["geese"], ["s32"]), (["sully", "radio"], ["s33"]), (["hudson"], ["r35"]),
 (["felt"], ["s36"]), (["checklist"], ["m46521"]), (["calmis"], ["s38"]), (["brooks"], ["s39", "m50972"]), (["energy"], ["m52084"]),
 (["skill"], ["s41"]), (["step1"], ["s42"]), (["step2"], ["s43", "m3404", "m17913"]), (["step3"], ["m23717", "m5683"]),
 (["step4"], ["m9069", "m46559"]), (["redlight2"], ["s01b"]), (["jolt"], ["m20311"]), (["letgo"], ["s48"]), (["project"], ["s49", "m42666"]),
 (["leads"], ["s50"]), (["home"], ["m45730", "m46095"]), (["wheel"], ["s52"]), (["final", "end"], ["s53", "m4202"]),
]
GROUPS = [(sc, [k if k in AV else ALT[k] for k in cl]) for sc, cl in GROUPS]
START = {}                                                   # where in a clip to begin
FILL = {"m46676", "m42666", "m46513", "m51605", "m5934", "m4748", "m50972", "m31035", "m404", "m3404", "m17913", "m4202"}                                              # stock added where a scene's own clip runs short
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
    if gi and items[[k for k, x in enumerate(items) if x is mine[0]][0] - 1]["kind"] == "part":   # start under the label
        a = min(a, next(x["at"] for x in items if x["kind"] == "part" and abs(x["at"] - mine[0]["at"]) < 0.01))
    spans.append([a, b])
for k in range(1, len(spans)): spans[k][0] = spans[k - 1][1]            # contiguous
pics, uses, slow, short = [], {}, {}, []
sp_items = [i for i in items if i["kind"] == "speech"]
for (scenes, clips), (a, b) in zip(GROUPS, spans):
    holes = [(s["at"], s["at"] + s["len"]) for s in sp_items if a <= s["at"] < b]   # speech clips inside
    holes += [(g["at"], g["at"] + g["len"]) for g in items if g["kind"] in ("graphic", "list") and a <= g["at"] < b]
    holes.sort()            # the clip pauses under a speech clip, a data graphic or a list card and goes on after it
    need = (b - a) - sum(h1 - h0 for h0, h1 in holes)
    have = {k: longest(k)[1] - longest(k)[0] for k in clips}
    tot = sum(have.values())
    sp = 1.0
    if tot < need:
        sp = max(0.9, tot / need)                                       # slow down up to 10 % (baked into the export)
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
    if g["kind"] == "list": pics.append(dict(card=g["title"], sub=g["sub"], at=g["at"], len=g["len"]))
pics.sort(key=lambda p: p["at"])
# --- music: one track per mood, 2 s crossfades (flow palette) ------------------------------------------------------
part_at = {}
for x in items:
    if x["kind"] == "line" and x["chap"] not in part_at: part_at[x["chap"]] = x["at"]
part_at[1] = 0.0
TR = [("covert-affair", 1), ("smooth-lovin", 3), ("hackbeat", 5), ("funky-chunk", 6), ("bossa-antigua", 7)]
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
