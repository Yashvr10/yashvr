# Timeline for video 15 "The Fear of Being Ordinary" (v2, approved 2026-12-07), built in invideo (src/iv_build.py).
# Style: video 12 (openfilm-films/fall/src/plan.py, _styles/lost/STYLE.md): captions pop on word by word on short lines,
#   bold-italic accents, red cards, typed PART labels with key clicks, a flash into each chapter and a whip every 4th cut;
#   the lo-fi MacLeod bed plays continuously (owner, 2026-12-07). The clips are shown with rounded corners, inset on a dark
#   ground (owner, 2026-12-07; baked in by ../_clips15/src/clips.py). The film opens cold on speech clip S012.
# Reads src/scenes.json (python3 src/script.py), the narration (assets/vo: <id>.mp3, <id>.words.json) and
# ../_clips15/src/avail.json; writes src/plan.json.
#   python3 src/plan.py
import json, subprocess, os
FPS = 30
S = json.load(open("src/scenes.json"))["scenes"]
AV = json.load(open("../_clips15/src/avail.json"))
def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
# ---- scenes (src/scenes.md): each line belongs to the scene that its first words open, until the next one
STARTS = [("What do you plan", 1), ("For most of us", 2), ("Around a hundred", 3), ("Now think about", 4), ("But on the drive", 5),
          ("The strange thing", 6), ("And then, as Leon", 7), ("So our man decides", 8), ("The man in the interview is running", 9),
          ("So he decides", 10), ("A year later, he has", 11), ("The way out", 12), ("Anthony Bourdain understood", 13),
          ("So now go back", 14), ("So this time", 15), ("For a long time", 16), ("A year later, there's", 17), ("Because for the first", 18)]
# which scenes each clip can serve, best first (from the contact sheets); src/plan.py picks one scene per clip so every
# scene's clips cover its narration (each clip once, owner rule 2026-12-06)
FIT = {"19": [1, 14, 6], "16": [1, 9, 14, 10],          # F1 driver walking out; Spider-Man diving
       "10": [2, 11, 7], "21": [2, 8], "22": [2, 8, 18, 12, 11],   # uneasy in a shop; Sasuke alone; a lone figure at dusk
       "28": [11, 2, 7],                                  # alone in his room (anime)
       "20": [3, 13, 18, 7],                              # city crowds, Tokyo neon, roads
       "12": [6, 3, 4],                                   # crowds of students, a school
       "04": [4, 6], "07": [4, 7, 17], "09": [4, 16, 17],  # a party, drinks (Ocean's Eleven); BoJack's party, selfies; JoJo's friends
       "15": [17, 4],                                     # black tie, the old man (Alfred) asking
       "13": [5, 2, 7],                                   # BoJack driving alone at night
       "08": [6, 11, 15, 3],                              # school, classroom, a boy alone in the rain
       "30": [7, 10, 2],                                  # numb, a man lying in the grass
       "26": [7, 11, 10, 2],                              # DiCaprio: a notebook, despair
       "05": [8, 12, 2], "11": [8, 2],                    # Grave of the Fireflies; a dark eye in the dark
       "03": [9, 13, 18, 10],                             # The Motorcycle Diaries: riding toward something
       "17": [10, 9, 11], "14": [10, 14, 16], "25": [14, 10, 1],   # leaving everything; Ippo's fight; Eminem
       "06": [11, 2, 10],                                 # alone in prison, a field
       "31": [12, 18, 8], "24": [12, 18, 11, 2],          # an old face, then the road; snow and time
       "02": [13, 4, 17],                                 # Ratatouille's critic, wandering the world
       "23": [14, 16, 10, 1], "27": [15, 16, 14, 10],     # Ippo: the fight; Ippo training
       "29": [15, 10, 18, 7, 11],                         # plain daily life: commuting, eating alone, a window
       "18": [18, 13, 9, 1], "01": [18, 15, 13]}          # mountains, a hand in the wind; a river, a camp, sunset
RED = {"What if this is it?": "what if this is it?", "He quits before it can fail.": "he quits before it can fail.",
       "Even emperors are forgotten.": "even emperors are forgotten.", "Being ordinary was never the danger.": "being ordinary was never the danger."}
PARTS = ["the question.", "nothing to report.", "running from ordinary.", "the chase.", "everyone is forgotten.",
         "why it never enters his mind.", "the answer."]
MUTE = {}
# ---- timing
items, t, ch, k, scn = [], 0.0, 0, 0, 1
LEAD = 1.4                                    # a chapter opens on its PART label over the first shot
for x in S:
    if x.get("card"):
        if ch: t += 0.6
        ch += 1; k = 0; items.append(dict(kind="chapter", ch=ch, at=t, title=PARTS[ch - 1])); t += LEAD; continue
    if x.get("speech"):
        if t > 0: t += 0.3
        L = x["b"] - x["a"]; vo = MUTE.get(x["speech"])
        if vo:                                 # muted: the clip plays silent under our own narration of its words
            vd = dur(f"assets/vo/{vo}.mp3"); L = max(L, vd + 0.3)
        items.append(dict(kind="speech", ch=ch, clip=x["speech"], a=x["a"], b=x["a"] + L, at=t, dur=L, **({"vo": vo, "mute": True} if vo else {})))
        t += L + (0.5 if items[:-1] else 0.0); continue
    if "text" not in x: continue
    scn = next((n for p, n in STARTS if x["text"].startswith(p)), scn)
    red = x["text"] in RED
    if red: t += 0.5                          # the music drops out for a beat before a red card
    f = f"assets/vo/{x['id']}.mp3"
    d = dur(f) if os.path.exists(f) else len(x["text"].split()) / 2.5
    items.append(dict(kind="line", ch=ch, k=k, id=x["id"], text=x["text"], at=t, dur=d, big=x.get("big"), red=red,
                      where=scn))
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
        shots.append(dict(clip=it["clip"], src=it["a"], at=it["at"], dur=round(it["dur"], 3), pool="speech", speech=True, **({"mute": True} if it.get("mute") else {})))
        slots.append(None)
        if nxt - e > 0.05:
            slots.append((e, nxt, items[i - 1]["where"] if items[i - 1]["kind"] == "line" else 1))
        continue
    if it["kind"] == "chapter":
        first = next(x for x in items[i + 1:] if x["kind"] == "line"); slots += [None, (it["at"], nxt, first["where"])]
        sfx.append(dict(name="whoosh", at=it["at"], gain=-6)); continue
    if it["red"]:
        cards.append(dict(at=it["at"] - 0.1, end=it["at"] + it["dur"] + 0.35, color="#E00000")); slots.append(None)
        sfx.append(dict(name="impact-bass-1", at=it["at"] - 0.1, gain=-9))
        slots.append((it["at"] + it["dur"] + 0.35, nxt, it["where"])); continue
    if nxt - it["at"] > 0.05: slots.append((it["at"], nxt, it["where"]))
left = {}
for sl in slots:
    if sl: left[sl[2]] = left.get(sl[2], 0) + sl[1] - sl[0]
# ---- picture: one unbroken block per clip (owner, 2026-12-06), planned for the whole film at once.
# Runs are the picture stretches between breaks (red card, speech clip, chapter); a run splits where its scene changes
# (a scene change shorter than 4 s rides on its neighbour), and long segments split at line changes into pieces. There are
# fewer clips than 11 s pieces, so the piece length grows until every piece can have its own clip; long clips carry the
# long pieces. Pieces are given clips longest first: the shortest clip of their own scene that covers them, else the
# shortest that covers them from scenes with footage to spare.
def tot(c): return sum(b - a for a, b in AV[c])
runs, cur_run = [], []
for sl in slots:
    if sl is None:
        if cur_run: runs.append(cur_run); cur_run = []
    elif sl[1] - sl[0] > 0.05: cur_run.append(sl)
if cur_run: runs.append(cur_run)
segs = []                                       # [(slots, scene)] per run
for r in runs:
    ss = []
    for sl in r:
        if ss and ss[-1][1] == sl[2]: ss[-1][0].append(sl)
        else: ss.append([[sl], sl[2]])
    changed = True
    while changed and len(ss) > 1:
        changed = False
        for j, (sl_, g_) in enumerate(ss):
            if sum(x[1] - x[0] for x in sl_) < 4.0:
                k = j - 1 if j > 0 else j + 1
                if k < j: ss[k][0].extend(sl_)
                else: ss[k][0][:0] = sl_
                del ss[j]; changed = True; break
    segs.append(ss)
clips = [c for c in AV if c[0].isdigit()]
flat = [(sl_, g_) for ss in segs for sl_, g_ in ss]
# MILP over segments (a scene's stretch between breaks: red card, speech clip, chapter): each clip serves at most one
# segment of a scene it fits; each segment's clips cover it with a little slack (4% + 1.5 s for cuts at line changes).
# Shortfalls cost the most, then a clip away from its best scene.
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
SEG = [(sl_[0][0], sl_[-1][1], g_, [x[0] for x in sl_[1:]]) for sl_, g_ in flat]
V = [(c, j) for c in clips if c in FIT for j, sg in enumerate(SEG) if sg[2] in FIT[c]]; nV, nS = len(V), len(SEG)
SLOWEST = 0.9                                   # a clip a little short is slowed (to 90% at most) in its export
cap = lambda c: tot(c) / SLOWEST
cost = np.array([FIT[c].index(SEG[j][2]) + 0.001 * tot(c) for c, j in V] + [1000.0] * nS)
A, lo, hi = [], [], []
for c in clips:
    A.append([1.0 if v[0] == c else 0.0 for v in V] + [0.0] * nS); lo.append(0); hi.append(1)
for j, (t0, t1, g, _) in enumerate(SEG):
    A.append([cap(v[0]) if v[1] == j else 0.0 for v in V] + [1.0 if q == j else 0.0 for q in range(nS)])
    lo.append((t1 - t0) * 1.02 + 0.6); hi.append(np.inf)
r = milp(cost, constraints=LinearConstraint(np.array(A), lo, hi), integrality=[1] * nV + [0] * nS,
         bounds=Bounds([0] * (nV + nS), [1] * nV + [np.inf] * nS))
own = {j: [V[i][0] for i in range(nV) if r.x[i] > 0.5 and V[i][1] == j] for j in range(nS)}
SHORT = {f"scene {SEG[j][2]} at {SEG[j][0]:.0f}s": round(r.x[nV + j], 1) for j in range(nS) if r.x[nV + j] > 0.05}
print("short", SHORT)
# fill each segment with its clips, longest first, each piece cut at the line change nearest the clip's length
if SHORT: print("  ** footage short even at 90% speed: tell the owner", SHORT)
pieces = []
for j, (t0, t1, g_, bounds) in enumerate(SEG):
    cs = sorted(own[j], key=tot, reverse=True)
    if not cs: raise SystemExit(f"no clip for scene {g_} at {t0:.1f}")
    for n, c in enumerate(cs):
        rest = sum(cap(x) for x in cs[n + 1:])
        if n == len(cs) - 1: end = t1
        else:
            hi_ = min(t0 + cap(c) - 0.05, t1 - 3); lo_ = max(t0 + 3, t1 - rest + 0.05)
            bs = [x for x in bounds if lo_ <= x <= hi_]
            ok = [x for x in bs if x - t0 <= tot(c) - 0.05]       # prefer a cut that needs no slow-down
            end = max(ok or bs) if bs else max(lo_, min(hi_, t0 + (t1 - t0) * cap(c) / (cap(c) + rest)))
        pieces.append(dict(at=t0, end=end, pool=g_, clip=c)); t0 = end
pieces.sort(key=lambda x: x["at"]); free = set(clips) - {p_["clip"] for p_ in pieces}; borrowed = {}
# slowed clips: the time axis of the clip's usable spans is stretched by 1/speed (clips.py export slows the stretch to match)
SLOW = {}
for p_ in pieces:
    c = p_["clip"]; L = p_["end"] - p_["at"] + 0.1
    if L > tot(c): SLOW[c] = round(max(SLOWEST, tot(c) / L) - 0.005, 3)
AV = {c: ([(round(a / SLOW[c], 3), round(b / SLOW[c], 3)) for a, b in v] if c in SLOW else v) for c, v in AV.items()}
print("slowed", SLOW)
print("pieces", len(pieces), "; unused clips", sorted(free), "; borrowed", borrowed)
for p_ in pieces:
    c = p_["clip"]; t0 = p_["at"]
    s0 = max(AV[c][0][0], (tot(c) - (p_["end"] - p_["at"])) * 0.25 + AV[c][0][0]) if len(AV[c]) == 1 else AV[c][0][0]
    cursor[c] = s0
    for a, b in AV[c]:                          # walk the clip's usable spans (black spans were removed by the scan)
        if t0 >= p_["end"] - 0.05: break
        if b <= cursor[c] + 0.4: continue
        s_ = max(a, cursor[c]); LL = min(b - s_, p_["end"] - t0)
        shots.append(dict(clip=c, src=round(s_, 3), at=round(t0, 3), dur=round(LL, 3), pool=p_["pool"])); t0 += LL; cursor[c] = s_ + LL
    if p_["end"] - t0 > 0.05: raise SystemExit(f"clip {c} short for piece at {p_['at']:.1f}")
shots.sort(key=lambda s: s["at"])
uses = {}                                       # the stretch of each clip the film shows (+0.2 s handles), for clips.py export
for s in shots:
    a, b = uses.get(s["clip"], (s["src"], s["src"] + s["dur"])); uses[s["clip"]] = (min(a, s["src"]), max(b, s["src"] + s["dur"]))
uses = {k: (round(max(0, a - 0.2), 2), round(b + 0.2, 2)) for k, (a, b) in uses.items()}
for cd in cards:                                # a red card covers the tail of the shot before it
    for x in shots:
        if x["at"] < cd["at"] < x["at"] + x["dur"]: x["dur"] = round(cd["at"] - x["at"], 3)
shots.sort(key=lambda s: s["at"])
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
# ---- red cards, captions (lines of 6 words or fewer, words pop on as spoken), accents (bold italic, a pop): video 12
ACCENT = {"just ordinary", "escape", "running away", "no happy ending", "straight through it", "nothing left", "ordinary days"}
POS = [(-470, 170), (470, -120), (-430, -250), (430, 250), (0, 360), (-520, 40), (520, 120)]
pos_i = 0
for it in items:
    if it["kind"] != "line": continue
    ws = words(it); low = it["text"].lower().strip(".?!,"); end = it["at"] + it["dur"] + 0.25
    if it["red"]:
        clean = [(w.lower().strip(".,") if not w.endswith("?") else w.lower(), a, b) for w, a, b in ws]
        phrase_states(clean, it["at"] + it["dur"] + 0.35, "card", 0, 0, "card"); continue
    acc = next((p for p in sorted(ACCENT, key=len, reverse=True) if p in low), None)
    if acc and it.get("big"):
        n = len(acc.split()); m = [j for j in range(len(ws)) if " ".join(v[0].lower().strip(".,?!") for v in ws[j:j + n]) == acc]
        if m:
            j = m[0]; sub = [(v[0].lower().strip(".,"), v[1], v[2]) for v in ws[j:j + n]]
            phrase_states(sub, end + 0.4, "accent", 120, 150, "accent")
            sfx.append(dict(name="pop", at=sub[0][1], gain=-10)); continue
    if len(ws) <= 6:
        x, y = POS[pos_i % len(POS)]; pos_i += 1
        phrase_states([(w.lower().strip(".,"), a, b) for w, a, b in ws], end, "serif" if pos_i % 6 == 0 else "plain", x, y, "caption")
# ---- music (owner, 2026-12-07, standing rule): the bed plays CONTINUOUSLY from start to finish, as in videos 5-11. The
#      video-12 lo-fi MacLeod tracks, two chapters a piece, crossfading (2 s) at the chapter changes on two alternating bed
#      tracks; about 19 dB under the voice, 6 dB lower still under the speech clips that keep their own sound. No drop-outs.
TRACKS = [("sincerely", 1, 2), ("study-and-relax", 3, 4), ("chill-wave", 5, 6), ("too-cool", 7, 7)]
XF = 2.0
chap_at = {it["ch"]: it["at"] for it in items if it["kind"] == "chapter"}
under = sorted((it["at"] - 0.3, it["at"] + it["dur"] + 0.3) for it in items if it["kind"] == "speech" and not it.get("mute"))
music = []
for n, (name, c0, c1) in enumerate(TRACKS):
    a = 0.0 if c0 == 1 else chap_at[c0] - XF / 2; b = min(END, chap_at.get(c1 + 1, END) + (XF / 2 if c1 < 7 else 0))
    Lm = dur(f"assets/music/{name}.mp3"); src = 0.0
    cuts = sorted({a, b} | {x for u in under for x in u if a < x < b})     # pieces: under a speech clip or not
    for p0, p1 in zip(cuts, cuts[1:]):
        if src + (p1 - p0) > Lm - 1: src = 8.0
        low = any(u0 <= p0 + 0.01 and p1 <= u1 + 0.01 for u0, u1 in under)
        music.append(dict(name=name, bed=n % 2, at=round(p0, 3), src=round(src, 3), dur=round(p1 - p0, 3), low=low,
                          fade_in=(XF if c0 > 1 else 0.5) if p0 == a else 0.15, fade_out=(XF if c1 < 7 else 2.5) if p1 == b else 0.15))
        src += p1 - p0
# ---- transitions: a flash into each chapter, a whip (slide_blur + whoosh) on every 4th block change
for it in items:
    if it["kind"] == "chapter" and it["ch"] > 1: trans.append(dict(at=it["at"], type="flash", in_f=3, out_f=3))
nb = 0
for j, s in enumerate(shots[1:], 1):
    p = shots[j - 1]
    if s["clip"] == p["clip"] or "speech" in (s["pool"], p["pool"]) or abs(p["at"] + p["dur"] - s["at"]) > 0.02: continue
    nb += 1
    if nb % 4 == 0: trans.append(dict(at=s["at"], type="slide_blur", in_f=4, out_f=4)); sfx.append(dict(name="whoosh-short", at=s["at"] - 0.1, gain=-12))
json.dump(dict(fps=FPS, end=END, slow=SLOW, items=items, shots=shots, cards=cards, texts=texts, gfx=gfx, sfx=sorted(sfx, key=lambda z: z["at"]),
               music=music, trans=trans, uses=uses),
          open("src/plan.json", "w"), indent=0)
blocks = [s["clip"] for j, s in enumerate(shots) if j == 0 or s["clip"] != shots[j - 1]["clip"]]
import collections
rep = [k for k, v in collections.Counter(blocks).items() if v > 1]
print(f"end {END/60:.2f} min; {len(shots)} shots, {len(set(blocks))} clips, repeats {rep}; {len(texts)} text clips, {len(gfx)} graphics, "
      f"{len(cards)} cards, {len(sfx)} sfx, {len(music)} music pieces, {len(trans)} transitions")
print({g: round(v, 1) for g, v in left.items()})
