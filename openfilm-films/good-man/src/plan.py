# Plans video 20 "The Shadow: What Makes a Good Man Do Evil" (halftone style, _styles/halftone/STYLE.md) from src/scenes.json and the
# narration (assets/vo/<id>.mp3 + .words.json). Writes src/plan.json: the timeline (lines, speech clips, chapter labels,
# list cards, data graphics), the picture track (the owner's clip stretches, each clip once as one unbroken stretch),
# the music bed and the clip uses for _clips20/src/clips.py export.
#   python3 src/plan.py
import json, os, re, subprocess
FPS = 30
S = json.load(open("src/scenes.json"))["scenes"]
AV = json.load(open("../_clips20/src/avail.json"))
SPEECH_LEN = {}
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
# --- the timeline ------------------------------------------------------------------------------------------------
LEAD = 0.5                 # silence before the first word
PART_GAP = 0.0             # no break between chapters: one flow, chapters only in the timestamps (owner, 2026-12-09)
CARD = 1.25                # a numbered list card (flow style), shown over the start of its line
items, t, ch = [], LEAD, 0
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
    t += L + x["gap"]
END = round(t + 1.2, 3)
# --- data graphics: over their line, as long as the graphic runs ----------------------------------------------------
GLEN = {"dial": 5.2, "peers": 4.8}
for it in [i for i in items if i["kind"] == "line" and i.get("data")]:
    items.append(dict(kind="graphic", g=it["data"], at=it["at"], len=GLEN[it["data"]]))
# --- the picture: each group of scenes gets its clips in order (each clip once, one unbroken stretch) --------------
GROUPS = [                                                   # (scenes, clips in order) - owner's scene list (2026-12-19) + stock
 (["room", "blame"], ["01"]), (["emails"], ["07", "08"]), (["silence", "gone"], ["02"]), (["niceguy", "bury"], ["03", "04", "72"]),
 (["jung"], ["05"]), (["acting", "control"], ["06"]), (["yale"], ["09", "10"]), (["shocks"], ["11", "12", "13"]),
 (["actor"], ["14"]), (["dial"], ["15", "16", "17"]), (["sweating"], ["18"]), (["arendt"], ["19", "20", "21"]),
 (["orders"], ["22", "23"]), (["excuse"], ["24", "25"]), (["snap"], ["26", "27", "28"]), (["building"], ["29", "30", "31", "32"]),
 (["realise"], ["33", "34"]), (["tested"], ["35", "36"]), (["solzh"], ["37", "38", "39", "40"]), (["refuse"], ["41", "42", "43"]),
 (["collapse"], ["44", "45"]), (["clicks"], ["46", "47"]), (["light"], ["48", "49"]), (["step1"], ["50", "51", "52"]),
 (["step2"], ["53", "54", "55"]), (["step3"], ["56", "57", "58"]), (["step4"], ["59", "60"]), (["again"], ["61", "62"]),
 (["speaks"], ["63", "64", "65"]), (["charge"], ["66", "67", "68"]), (["end"], ["69", "70", "71"]),
]
def longest(k):                                              # the clip's longest usable stretch
    return max(AV[k], key=lambda ab: ab[1] - ab[0])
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
part_at = {x["num"]: x["at"] for x in items if x["kind"] == "part"}
TR = [("funky-chunk", 1), ("covert-affair", 3), ("smooth-lovin", 4), ("hackbeat", 6), ("bossa-antigua", 7)]
music = []
for i, (name, c) in enumerate(TR):
    a = 0.0 if i == 0 else part_at[c] - 1.0
    b = END if i == len(TR) - 1 else part_at[TR[i + 1][1]] + 1.0
    music.append(dict(name=name, at=round(a, 3), end=round(b, 3)))
json.dump(dict(fps=FPS, end=END, items=items, pics=pics, uses=uses, slow=slow, music=music), open("src/plan.json", "w"), indent=0)
print("end", round(END, 1), "s =", f"{int(END // 60)}:{END % 60:04.1f}", "| pictures", len(pics), "| slowed", slow)
print("chapters", {k: f"{int(v // 60)}:{int(v % 60):02d}" for k, v in part_at.items()})
if short: print("SHORT of footage:", short)
for (scenes, clips), (a, b) in zip(GROUPS, spans): print(f"{a:7.1f} {b - a:5.1f}  {'+'.join(scenes):35s} {clips}")
