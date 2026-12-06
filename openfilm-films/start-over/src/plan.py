# Timeline for video 13 "Is It Too Late to Start Over?", built in invideo (src/iv_build.py).
# Style: openfilm-films/_styles/edit/EDITING-STYLE.md (owner, 2026-12-06) on top of _styles/lost/STYLE.md (video 12):
#   each clip once as one unbroken block (interesting clips may run long); a slow push-in on every shot and a punch-in
#   (115%) on the key lines; a motion graphic for every study, number and idea (slides in with a whoosh, a line draws on
#   under it with a ding); captions only on short key phrases (3 words at most); typed "PART N:" labels with key clicks;
#   red cards on the three biggest lines (hit); a riser into S010 and a hit on "he has just one", then a beat of silence;
#   music by chapter mood (ducked under the voice), fading out at chapter ends, a hard stop before S010, lifting at ch 6.
# Reads src/scenes.json (python3 src/script.py), the narration (assets/vo: <id>.mp3, <id>.words.json) and
# ../_clips13/src/avail.json; writes src/plan.json.
#   python3 src/plan.py
import json, subprocess, os
FPS = 30
S = json.load(open("src/scenes.json"))["scenes"]
AV = json.load(open("../_clips13/src/avail.json"))
def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
# ---- scenes: which picture pool each line draws from, by chapter and line number
def scene(ch, k):
    if ch == 1: return "routine" if 5 <= k <= 8 else "night"
    if ch == 2: return "end" if k <= 6 else "routine" if k >= 16 else "youth"
    if ch == 3: return "night" if k >= 16 else "time"
    if ch == 4: return "monday" if k <= 13 else "slip"
    if ch == 5: return "reflect"
    if ch == 6: return "habits"
    return "night" if k <= 1 else "dawn"
POOL = {"night": ["10", "40", "24", "28", "12"], "end": ["14", "38", "08", "03"], "youth": ["35", "42", "19"],
        "routine": ["04", "20", "17"], "time": ["21", "18", "23", "15", "22", "33", "29"], "monday": ["11", "01", "37", "39"],
        "slip": ["13", "05", "26", "27", "32", "34"], "reflect": ["36", "16", "06", "31"], "habits": ["30", "09"], "dawn": ["02"]}
POOL = {k: [c for c in v if c in AV] for k, v in POOL.items()}
FREE = [c for c in AV if c[0].isdigit() and not any(c in v for v in POOL.values())]   # clips no scene claimed: any scene may use them
PUNCH = {"Is it too late to start over?", "I wish I'd had the courage to live a life true to myself, not the life others expected of me.",
         "He said it is not that we have a short time to live, but that we waste a lot of it.", "It's too late now.",
         "Starting now.", "It really is too late.", "The second starts when he realises he has just one.", "Never miss twice.",
         "Because he stopped waiting for one.", "The moment you finally understand that you only have one.", "Enough."}
RED = {"Is it too late to start over?": "is it too late?", "It really is too late.": "it really is too late.",
       "Maybe that moment is right now.": "maybe that moment is right now."}
PARTS = ["3 a.m.", "the life nobody chose.", "where the years went.", "the first fall.", "the second life.",
         "how he starts again.", "it's not too late."]
# ---- timing
items, t, ch, k = [], 0.0, 0, 0
LEAD = 1.4                                    # a chapter opens on its PART label over the first shot
for x in S:
    if x.get("card"):
        if ch: t += 0.8                       # the music has faded out; a breath between chapters
        ch += 1; k = 0; items.append(dict(kind="chapter", ch=ch, at=t, title=PARTS[ch - 1])); t += LEAD; continue
    if x.get("speech"):
        t += 2.0 if x["speech"] == "S010" else 0.5             # S010: music stops, a riser fills the gap
        L = x["b"] - x["a"]
        items.append(dict(kind="speech", ch=ch, clip=x["speech"], a=x["a"], b=x["b"], at=t, dur=L))
        t += L + (1.2 if x["speech"] == "S010" else 0.5); continue                    # a beat of silence after S010
    if "text" not in x: continue
    red = x["text"] in RED
    if red: t += 0.5                          # the music drops out for a beat before a red card
    f = f"assets/vo/{x['id']}.mp3"
    d = dur(f) if os.path.exists(f) else len(x["text"].split()) / 2.5
    items.append(dict(kind="line", ch=ch, k=k, id=x["id"], text=x["text"], at=t, dur=d, big=x.get("big"), red=red,
                      punch=x["text"] in PUNCH, where=scene(ch, k)))
    t += d + x["gap"] + (0.3 if red else 0); k += 1
END = t + 2.5
L_ = {(it["ch"], it["k"]): it for it in items if it["kind"] == "line"}
def line(ch, k): return L_[(ch, k)]
# ---- pictures: each clip once, as one unbroken block (owner, 2026-12-06)
shots, cards, texts, sfx, trans, gfx = [], [], [], [], [], []
cursor = {c: AV[c][0][0] for c in AV}; seg = {c: 0 for c in AV}; used_span = {}
def take(c, L):
    a, b = AV[c][seg[c]]; s0 = max(cursor[c], a); cursor[c] = s0 + L
    lo, hi = used_span.get(c, (s0, s0 + L)); used_span[c] = (min(lo, s0), max(hi, s0 + L)); return s0
slots = []                                     # (t0, t1, scene) picture spans; None ends the running block
for i, it in enumerate(items):
    nxt = items[i + 1]["at"] if i + 1 < len(items) else END
    if it["kind"] == "speech":
        e = it["at"] + it["dur"]
        shots.append(dict(clip=it["clip"], src=it["a"], at=it["at"], dur=round(it["dur"], 3), pool="speech", speech=True))
        slots.append(None)
        if nxt - e > 0.05:
            if it["clip"] == "S010": cards.append(dict(at=e, end=nxt, color="#000000"))   # held black: the silence after it
            else: slots.append((e, nxt, items[i - 1]["where"] if items[i - 1]["kind"] == "line" else "night"))
        continue
    if it["kind"] == "chapter":
        first = next(x for x in items[i + 1:] if x["kind"] == "line"); slots += [None, (it["at"], nxt, first["where"])]; continue
    if it["red"]:
        cards.append(dict(at=it["at"] - 0.1, end=it["at"] + it["dur"] + 0.35, color="#E00000")); slots.append(None)
        slots.append((it["at"] + it["dur"] + 0.35, nxt, it["where"])); continue
    if nxt - it["at"] > 0.05: slots.append((it["at"], nxt, it["where"]))
# the 2 s before S010 is black too: the music stops and the riser plays over black (the one continuity break)
s010 = next(it for it in items if it.get("clip") == "S010")
cut, ns = s010["at"] - 2.0, []
for sl in slots:
    if sl and sl[0] < cut < sl[1]: ns += [(sl[0], cut, sl[2]), None]
    elif sl and cut <= sl[0] < s010["at"]: continue
    else: ns.append(sl)
slots = ns
cards.append(dict(at=s010["at"] - 2.0, end=s010["at"], color="#000000"))
left = {}
for sl in slots:
    if sl: left[sl[2]] = left.get(sl[2], 0) + sl[1] - sl[0]
unused = {g: list(POOL[g]) for g in POOL}; free = list(FREE)
def avail(c): return sum(max(0, b - max(a, cursor[c])) for a, b in AV[c][seg[c]:])
def new_block(g):
    pool = unused[g] or free
    if not pool:                               # borrow the clip with the most footage left in any scene
        cands = [c for v in unused.values() for c in v]
        if not cands: raise SystemExit("out of footage")
        c = max(cands, key=avail); [v.remove(c) for v in unused.values() if c in v]; return c, avail(c)
    if not unused[g]: c = max(pool, key=avail)
    else: c = pool[0]
    pool.remove(c)
    return c, min(avail(c), max(left[g] / max(1, len(unused[g]) + 1), 4.0))
cur, budget = None, 0
for sl in slots:
    if sl is None or sl[1] - sl[0] <= 0.05: cur = None if sl is None else cur; continue
    t0, t1, g = sl
    if cur and cur[1] != g: cur = None
    while t1 - t0 > 0.05:
        if cur is None or budget < 0.4: c, budget = new_block(g); cur = (c, g)
        c = cur[0]
        while seg[c] < len(AV[c]) and AV[c][seg[c]][1] - max(cursor[c], AV[c][seg[c]][0]) < 0.4:
            seg[c] += 1
            if seg[c] < len(AV[c]): cursor[c] = AV[c][seg[c]][0]
        if seg[c] >= len(AV[c]): budget = 0; continue
        a, b = AV[c][seg[c]]; room = b - max(cursor[c], a)
        L = min(t1 - t0, budget, room)
        if t1 - t0 - L < 0.4 and room >= t1 - t0: L = t1 - t0
        s0 = take(c, L)
        shots.append(dict(clip=c, src=round(s0, 3), at=round(t0, 3), dur=round(L, 3), pool=g)); t0 += L; budget -= L; left[g] -= L
shots.sort(key=lambda s: s["at"])
# punch-in: cut the shot at a key line and hold it at 115% for the line (a hard scale-up says "listen")
out = []
for s in shots:
    pieces = [s]
    for it in items:
        if it["kind"] != "line" or not it["punch"] or it["red"]: continue
        a, b = it["at"], it["at"] + it["dur"] + 0.3
        nxt = []
        for p in pieces:
            p0, p1 = p["at"], p["at"] + p["dur"]
            if p.get("speech") or p1 <= a or p0 >= b or p.get("zoom"): nxt.append(p); continue
            for q0, q1, z in ((p0, max(p0, a), None), (max(p0, a), min(p1, b), 1.15), (min(p1, b), p1, None)):
                if q1 - q0 > 0.05: nxt.append(dict(p, at=round(q0, 3), dur=round(q1 - q0, 3), src=round(p["src"] + q0 - p0, 3), **({"zoom": z} if z else {})))
        pieces = nxt
    out += pieces
shots = sorted(out, key=lambda s: s["at"])
# ---- text: PART labels typed with a key click per word (video 12 style)
def words(it):
    f = f"assets/vo/{it['id']}.words.json"
    if not os.path.exists(f):
        ws = it["text"].split(); step = it["dur"] / len(ws); return [(w, it["at"] + j * step, it["at"] + (j + 1) * step) for j, w in enumerate(ws)]
    return [(w["word"], it["at"] + w["start"], it["at"] + w["end"]) for w in json.load(open(f))]
def phrase_states(ws, t_end, style, x, y, kind, color="#FFFFFF"):
    for j, (w, a, b) in enumerate(ws):
        nxt = ws[j + 1][1] if j + 1 < len(ws) else t_end
        texts.append(dict(text=" ".join(v[0] for v in ws[:j + 1]), at=round(a, 3), end=round(max(nxt, a + 0.1), 3),
                          style=style, x=x, y=y, kind=kind, color=color))
for it in items:
    if it["kind"] != "chapter": continue
    ws = (f"PART {it['ch']}: " + it["title"]).split(); a = it["at"] + 0.15
    phrase_states([(w, a + 0.16 * j, 0) for j, w in enumerate(ws)], it["at"] + LEAD + 2.6, "part", -880, 60, "part")
    for j in range(len(ws)): sfx.append(dict(name="key-press", at=a + 0.16 * j, gain=-8))
# ---- motion graphics: a title (and a small line under it) that slides up into place with a whoosh, and a line drawn on
#      under the key word with a ding. Colour: red for the negative, gold for the positive (editing style, pillar 2).
GOLD, RED_ = "#F2C14E", "#E0403A"
def graphic(at, end, title, sub=None, color="#FFFFFF", line=None, x=0, y=-300, size="gfx"):
    gfx.append(dict(at=round(at, 3), end=round(end, 3), title=title, sub=sub, color=color, line=line, x=x, y=y, size=size))
    sfx.append(dict(name="whoosh-short", at=at - 0.15, gain=-12))
    if line: sfx.append(dict(name="chime", at=at + 0.45, gain=-14))
def over(it, pad=0.4): return it["at"] - 0.1, it["at"] + it["dur"] + pad
a, b = over(line(1, 0), 1.2); graphic(a + 1.5, b, "3:00 AM", None, "#FFFFFF", None, 0, -60, "clock")
a, b = over(line(1, 4)); graphic(a, b, "29", "years old", "#FFFFFF", None, 520, -40, "clock")
a, b = over(line(2, 2), 0.8); graphic(a + 0.8, b, "BRONNIE WARE", "palliative care nurse · Australia", "#FFFFFF", GOLD)
a, b = over(line(2, 4)); graphic(a, b, "the #1 regret of the dying", None, "#FFFFFF", None, 0, 330, "sub")
a, b = over(line(2, 6), 0.8); graphic(a, b, "\"the courage to live a life true to myself\"", "Bronnie Ware, The Top Five Regrets of the Dying", GOLD, GOLD, 0, 0, "quote")
a, b = over(line(3, 2)); graphic(a, b, "SENECA", "On the Shortness of Life · c. 49 AD", "#FFFFFF", GOLD)
a, b = over(line(3, 3), 0.8); graphic(a, b, "\"we waste a lot of it\"", None, RED_, RED_, 0, 0, "quote")
a, b = over(line(4, 9), 0.4); graphic(a, line(4, 12)["at"] + line(4, 12)["dur"] + 0.4, "THE FRESH START EFFECT", "Dai, Milkman & Riis · 2014", "#FFFFFF", GOLD)
it = line(4, 13)                                  # the days tick by: DAY 1 ... DAY 9, a shutter click each
for d in range(1, 10):
    t0 = it["at"] + (d - 1) * it["dur"] / 9
    gfx.append(dict(at=round(t0, 3), end=round(t0 + it["dur"] / 9, 3) if d < 9 else round(line(4, 14)["at"], 3), title=f"DAY {d}", sub=None,
                    color="#FFFFFF", line=None, x=0, y=-40, size="clock", still=True))
    sfx.append(dict(name="click-soft", at=t0, gain=-10))
it = line(4, 14); gfx.append(dict(at=round(it["at"], 3), end=round(it["at"] + it["dur"] + 0.5, 3), title="DAY 10", sub=None, color=RED_, line=None, x=0, y=-40, size="clock", still=True))
sfx.append(dict(name="impact-bass-2", at=it["at"], gain=-10))
a, b = over(line(4, 19), 1.6); graphic(a, b, "THE WHAT-THE-HELL EFFECT", "Polivy & Herman · dieting research", RED_, RED_)
a, b = over(line(5, 13), 0.3); graphic(a, b, "LIFE 1", "on autopilot", "#FFFFFF", None, -480, 0, "clock")
a, b = over(line(5, 14), 1.2); graphic(a, line(5, 15)["at"] + line(5, 15)["dur"] + 0.4, "LIFE 2", "the one you only get once", GOLD, GOLD, 480, 0, "clock")
a, b = over(line(5, 21)); graphic(a, b, "CARL JUNG", "The Stages of Life · 1930", "#FFFFFF", GOLD)
it = line(5, 23); gfx.append(dict(at=round(it["at"] - 0.2, 3), end=round(line(5, 24)["at"] + line(5, 24)["dur"] + 0.3, 3), kind="sun",
                                  title="morning", sub="afternoon", color=GOLD))
sfx.append(dict(name="whoosh", at=it["at"] - 0.3, gain=-12)); sfx.append(dict(name="sparkle", at=it["at"] + 1.0, gain=-14))
for n, (kk, name) in enumerate([(1, "START SMALL"), (8, "NEVER MISS TWICE"), (13, "GUARD YOUR HOURS"), (17, "WANT ONE THING"), (23, "ASK THE QUESTION")], 1):
    it = line(6, kk); nx = [6, 12, 16, 22, 26][n - 1]; e = line(6, nx)["at"] + line(6, nx)["dur"] + 0.3
    graphic(it["at"] - 0.1, e, f"{n} · {name}", None, GOLD if n == 2 else "#FFFFFF", GOLD, -560, 380, "step")
a, b = over(line(7, 10), 0.6); graphic(a, line(7, 11)["at"] + line(7, 11)["dur"] + 0.6, "your age + one thing", "in the comments", "#FFFFFF", GOLD, 0, 300, "sub")
GFX_SPANS = [(g["at"], g["end"]) for g in gfx]
def free_of_gfx(a, b): return all(b <= g0 or a >= g1 for g0, g1 in GFX_SPANS)
# ---- red cards, captions (3 words at most, key phrases only), accents
POS = [(-470, 170), (470, -120), (-430, -250), (430, 250), (0, 360), (-520, 40), (520, 120)]
pos_i = 0
for it in items:
    if it["kind"] != "line": continue
    ws = words(it); end = it["at"] + it["dur"] + 0.25
    if it["red"]:
        clean = [(w.lower().strip(".,"), a, b) for w, a, b in ws]
        phrase_states(clean, it["at"] + it["dur"] + 0.35, "card", 0, 0, "card")
        sfx.append(dict(name="impact-bass-1", at=it["at"] - 0.1, gain=-9)); continue
    if len(ws) <= 3 and free_of_gfx(it["at"], end):
        x, y = POS[pos_i % len(POS)]; pos_i += 1
        style = "accent" if it.get("big") else ("serif" if pos_i % 5 == 0 else "plain")
        phrase_states([(w.lower().strip(".,"), a, b) for w, a, b in ws], end, style, x, y, "caption")
        sfx.append(dict(name="pop", at=ws[0][1], gain=-14))
# ---- the big moment: a riser over black into S010, a hit on "he has just one" (S010 words at 3.55 s), silence after
sfx.append(dict(name="riser", at=s010["at"] - 2.0, gain=-8, end=s010["at"]))
sfx.append(dict(name="impact-bass-1", at=s010["at"] + 3.55, gain=-6))
it = line(7, 9); sfx.append(dict(name="riser", at=it["at"] - 2.0, gain=-12, end=it["at"]))      # the last big line
# ---- music: a track per chapter's mood, faded out at the chapter's end; holes before red cards and during speech;
#      a hard stop 2 s before S010; ch 6 lifts (the problem -> solution turn)
TRACKS = {1: "lightless-dawn", 2: "hiding-your-reality", 3: "hiding-your-reality", 4: "dark-fog", 5: "ossuary-6-air",
          6: "inspired", 7: "clean-soul"}
chap_at = {it["ch"]: it["at"] for it in items if it["kind"] == "chapter"}
holes = [(c["at"] - 0.6, c["end"]) for c in cards if c["color"] != "#000000"] + \
        [(it["at"] - 0.2, it["at"] + it["dur"] + 0.2) for it in items if it["kind"] == "speech"] + [(s010["at"] - 2.0, s010["at"] + s010["dur"] + 1.2)]
music, src_at = [], {}
for c in range(1, 8):
    name = TRACKS[c]; a = chap_at[c]; b = chap_at.get(c + 1, END) - 0.5; Lm = dur(f"assets/music/{name}.mp3")
    src = src_at.get(name, 0.0) if c != 3 else src_at.get(name, 0.0)
    pieces = [(a, b)]
    for h0, h1 in sorted(holes):
        pieces = [p for p0, p1 in pieces for p in ((p0, min(p1, h0)), (max(p0, h1), p1)) if p[1] - p[0] > 0.3]
    for j, (p0, p1) in enumerate(pieces):
        if src + (p1 - p0) > Lm - 1: src = 8.0
        music.append(dict(name=name, at=round(p0, 3), src=round(src, 3), dur=round(p1 - p0, 3), ch=c,
                          fade_out=1.8 if j == len(pieces) - 1 else 0.3, fade_in=0.8 if j == 0 else 0.3)); src += p1 - p0
    src_at[name] = src
# ---- transitions: a soft light leak into each chapter, a blur-swipe with a whoosh on some block changes
for it in items:
    if it["kind"] == "chapter" and it["ch"] > 1:
        trans.append(dict(at=it["at"], type="light_leak", in_f=6, out_f=6)); sfx.append(dict(name="whoosh-cinematic", at=it["at"] - 0.3, gain=-12))
nb = 0
for j, s in enumerate(shots[1:], 1):
    p = shots[j - 1]
    if s["clip"] == p["clip"] or "speech" in (s["pool"], p["pool"]) or abs(p["at"] + p["dur"] - s["at"]) > 0.02 or s.get("zoom") or p.get("zoom"): continue
    if any(abs(s["at"] - it["at"]) < 0.05 for it in items if it["kind"] == "chapter"): continue
    nb += 1
    if nb % 3 == 0: trans.append(dict(at=s["at"], type="slide_blur", in_f=4, out_f=4)); sfx.append(dict(name="whoosh-short", at=s["at"] - 0.1, gain=-13))
json.dump(dict(fps=FPS, end=END, items=items, shots=shots, cards=cards, texts=texts, gfx=gfx, sfx=sorted(sfx, key=lambda z: z["at"]),
               music=music, trans=trans, uses={k: (round(max(0, a - 0.2), 2), round(b + 0.2, 2)) for k, (a, b) in used_span.items()}),
          open("src/plan.json", "w"), indent=0)
blocks = [s["clip"] for j, s in enumerate(shots) if j == 0 or s["clip"] != shots[j - 1]["clip"]]
import collections
rep = [k for k, v in collections.Counter(blocks).items() if v > 1]
print(f"end {END/60:.2f} min; {len(shots)} shots, {len(set(blocks))} clips, repeats {rep}; {len(texts)} text clips, {len(gfx)} graphics, "
      f"{len(cards)} cards, {len(sfx)} sfx, {len(music)} music pieces, {len(trans)} transitions")
print({g: round(v, 1) for g, v in left.items()})
