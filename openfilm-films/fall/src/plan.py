# Timeline for "Why Do We Fall?" in the owner's reference style (openfilm-films/_styles/lost/STYLE.md), built in invideo.
# Reads src/scenes.json, the narration (assets/vo) and its word times, and ../_clips12/src/avail.json; writes src/plan.json:
#   items    narration lines and speech clips with their times
#   shots    picture on V1: clip, source in/out, timeline in/out (fast cuts; a flicker burst opening each chapter)
#   texts    captions (sparse, words pop on as spoken), PART labels (typed), red-card words, accents
#   cards    red full-screen cards (start, end)
#   sfx      key clicks (PART labels), pops and hits (red cards, accents), whooshes (bursts)
#   music    music pieces on A2 with the drop-outs before red cards
#   trans    transitions at chapter cuts (flash) and some whip cuts (slide_blur)
# The owner's scenes (2026-12-04): babies (ch1 opening, ch7 opening), Batman (ch2 up to "A different kind of well"),
# Stoicism (ch3 Seneca/Marcus), waves (ch3 headland). A scene's clips fill only its narration; the rest is arranged here.
#   python3 src/plan.py
import json, subprocess, random, re, os
FPS = 30; random.seed(12)
F = lambda s: round(s * FPS)
S = json.load(open("src/scenes.json"))["scenes"]
AV = json.load(open("../_clips12/src/avail.json"))
def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
STOCK = ["M11670", "M11554", "M21713", "M49952", "M7754", "M27551", "M7763", "M48171"]
SCENE = {"baby": ["02", "M11670", "01", "M21713", "M11554", "M7754", "M48171", "M27551", "M7763", "M49952"],
         "batman": ["03", "04", "05", "06"], "stoic": ["08", "07", "06"], "waves": ["09", "10"]}
THEME = {"fall": ["19", "28", "32", "22", "13", "45", "25", "47"], "rise": ["15", "33", "46", "39", "25"],
         "face": ["12", "26", "36", "45", "18", "13"], "triumph": ["29", "40", "27", "20", "18"],
         "rebuild": ["22", "21", "35", "37", "42"], "help": ["24", "43", "47", "38", "40"], "scar": ["44", "38", "47"],
         "quiet": ["11", "35", "37", "42", "21", "30", "23", "17", "12", "41", "14", "43", "20", "25", "27", "24", "47"], "well": ["03", "04", "05"],
         "child": ["M7763", "M7754"], "fire": ["32", "08"], "storm": ["13", "10"], "triumph2": ["29"]}
THEME = {k: [c for c in v if c in AV] for k, v in THEME.items()}
cursor = {k: AV[k][0][0] for k in AV}
ANY = [k for k in AV if k[0].isdigit() and not any(k in v for v in SCENE.values())]; seg = {k: 0 for k in AV}; used_span = {}
def take(clip, L):
    """next L seconds of a clip (never the same footage twice); None when it has run out"""
    while seg[clip] < len(AV[clip]):
        a, b = AV[clip][seg[clip]]
        t = max(cursor[clip], a)
        if b - t >= L:
            cursor[clip] = t + L
            lo, hi = used_span.get(clip, (t, t + L)); used_span[clip] = (min(lo, t), max(hi, t + L))
            return t
        seg[clip] += 1
        if seg[clip] < len(AV[clip]): cursor[clip] = AV[clip][seg[clip]][0]
    return None
rr = {}
def pick(pool, L, key):
    """round-robin through a pool; the first clip with L seconds left"""
    i0 = rr.get(key, 0)
    for j in range(len(pool)):
        c = pool[(i0 + j) % len(pool)]; t = take(c, L)
        if t is not None: rr[key] = i0 + j + 1; return c, t
    return None, None
# which scene or theme each line draws from
def where(ch, k, x):
    if ch == 1 and k <= 12: return "baby"
    if ch == 7 and k <= 8: return "baby"
    if ch == 2 and k <= 11: return "batman"
    if ch == 3 and k <= 6: return "stoic"
    if ch == 3 and k <= 13: return "waves"
    th = x.get("th", ["quiet"])
    return th[0] if th[0] in THEME and THEME[th[0]] else "quiet"
RED = {"Seventeen times an hour.", "So that we can learn to pick ourselves up.", "Solved for this lifetime.",
       "Two impostors.", "Then get up."}
ACCENT = {"seventeen falls an hour", "fire tests gold", "face it", "brick for brick", "why do we fall", "get up"}
PARTS = ["seventeen falls an hour.", "why do we fall?", "fire tests gold.", "face it.", "triumph and disaster.",
         "brick for brick.", "get up."]
# ---- timing
items, t, ch, k = [], 0.0, 0, 0
LEAD = 1.4                                     # a chapter opens on its PART label and a flicker burst
for x in S:
    if x.get("card"):
        if ch: t += 0.6
        ch += 1; k = 0; items.append(dict(kind="chapter", ch=ch, at=t, title=PARTS[ch - 1])); t += LEAD; continue
    if x.get("speech"):
        t += 0.3; L = x["b"] - x["a"]
        items.append(dict(kind="speech", ch=ch, clip=x["speech"], a=x["a"], b=x["b"], at=t, dur=L)); t += L + 0.5; continue
    if "text" not in x: continue
    if x["text"] in RED: t += 0.5               # the music drops out for a beat before a red card
    d = dur(f"assets/vo/{x['id']}.mp3")
    items.append(dict(kind="line", ch=ch, k=k, id=x["id"], text=x["text"], at=t, dur=d, th=x.get("th", ["quiet"]),
                      big=x.get("big"), red=x["text"] in RED, where=where(ch, k, x)))
    t += d + x["gap"]; k += 1
    if x.get("text") == items[-1]["text"] and ch == 7 and x["text"].startswith("Someone reading"): pass
END = t + 2.5
# the call to action has no PART label; its lines belong to chapter 7's tail
# ---- shots
shots, cards, texts, sfx, trans = [], [], [], [], []
PATTERN = [1.6, 1.1, 2.2, 0.9, 1.4, 1.9, 1.2, 2.4, 1.0, 1.7]
pi = 0
def fill(t0, t1, pool_key, pool):
    global pi
    t = t0
    while t1 - t > 0.05:
        L = PATTERN[pi % len(PATTERN)]; pi += 1
        if t1 - t - L < 0.6: L = t1 - t
        c, s = pick(pool, L, pool_key)
        if c is None:                                    # pool ran out: say so, borrow from quiet
            if pool_key in SCENE: print("SHORT", pool_key, round(t1 - t, 1), "s at", round(t, 1))
            c, s = pick(THEME["quiet"], L, "quiet")
            if c is None: c, s = pick(ANY, L, "any")
        shots.append(dict(clip=c, src=round(s, 3), at=round(t, 3), dur=round(L, 3), pool=pool_key)); t += L
def pool_of(key): return SCENE.get(key) or THEME.get(key) or THEME["quiet"]
# spans of picture: from each item's start to the next item's start
for i, it in enumerate(items):
    nxt = items[i + 1]["at"] if i + 1 < len(items) else END
    if it["kind"] == "speech":
        shots.append(dict(clip=it["clip"], src=it["a"], at=it["at"], dur=round(it["b"] - it["a"], 3), pool="speech", speech=True))
        if nxt - (it["at"] + it["b"] - it["a"]) > 0.05: fill(it["at"] + it["b"] - it["a"], nxt, "quiet", THEME["quiet"])
        continue
    if it["kind"] == "chapter":                          # flicker burst: 9 shots of 3 frames from the chapter's first scene
        first = next(x for x in items[i + 1:] if x["kind"] == "line")
        p = pool_of(first["where"]); tt = it["at"]
        for j in range(9):
            c, s = pick(THEME["quiet"] if j % 3 == 2 else p, 0.1, "burst")
            if c is None: c, s = pick(THEME["quiet"], 0.1, "quiet")
            shots.append(dict(clip=c, src=round(s, 3), at=round(tt, 3), dur=0.1, pool="burst")); tt += 0.1
        sfx.append(dict(name="whoosh", at=it["at"], gain=-6))
        fill(tt, nxt, first["where"], p); continue
    if it["red"]:                                        # red card: no picture under it
        cards.append(dict(at=it["at"] - 0.1, end=it["at"] + it["dur"] + 0.35))
        fill(it["at"] + it["dur"] + 0.35, nxt, it["where"], pool_of(it["where"]))
        sfx.append(dict(name="impact-bass-1", at=it["at"] - 0.1, gain=-9)); continue
    fill(it["at"], nxt, it["where"], pool_of(it["where"]))
# cards cut holes in the picture: drop shots that start inside a card, end the one before at the card
for cd in cards:
    keep = []
    for s in shots:
        a, b = s["at"], s["at"] + s["dur"]
        if b <= cd["at"] + 1e-3 or a >= cd["end"] - 1e-3: keep.append(s)
        elif a < cd["at"]: s["dur"] = round(cd["at"] - a, 3); keep.append(s)
    shots = keep
shots.sort(key=lambda s: s["at"])
# ---- text
POS = [(-470, 170), (470, -120), (-430, -250), (430, 250), (0, 360), (-520, 40), (520, 120)]
pos_i = 0
def words(it):
    W = json.load(open(f"assets/vo/{it['id']}.words.json"))
    return [(w["word"], it["at"] + w["start"], it["at"] + w["end"]) for w in W]
def phrase_states(ws, t_end, style, x, y, kind):
    """one text clip per word: the phrase so far, from that word's start (pop on, no fade)"""
    for j, (w, a, b) in enumerate(ws):
        nxt = ws[j + 1][1] if j + 1 < len(ws) else t_end
        texts.append(dict(text=" ".join(v[0] for v in ws[:j + 1]), at=round(a, 3), end=round(max(nxt, a + 0.1), 3),
                          style=style, x=x, y=y, kind=kind))
for i, it in enumerate(items):
    if it["kind"] == "chapter":
        ws = (f"PART {it['ch']}: " + it["title"]).split(); a = it["at"] + 0.15
        tw = [(w, a + 0.16 * j, 0) for j, w in enumerate(ws)]
        phrase_states(tw, it["at"] + LEAD + 2.6, "part", -880, 60, "part")
        for j in range(len(ws)): sfx.append(dict(name="key-press", at=a + 0.16 * j, gain=-8))
        continue
    if it["kind"] != "line": continue
    ws = words(it); low = it["text"].lower().strip(".?!,")
    end = it["at"] + it["dur"] + 0.25
    if it["red"]:
        clean = [(w.lower().strip(".,") if not w.endswith("?") else w.lower(), a, b) for w, a, b in ws]
        phrase_states(clean, it["at"] + it["dur"] + 0.35, "card", 0, 0, "card"); continue
    acc = next((p for p in ACCENT if p in low), None)
    if acc and it.get("big"):
        # the accent phrase alone, in bold italic, lower and to the right of the last caption spot
        n = len(acc.split()); m = [j for j in range(len(ws)) if " ".join(v[0].lower().strip(".,?!") for v in ws[j:j + n]) == acc]
        if m:
            j = m[0]; sub = [(v[0].lower().strip(".,"), v[1], v[2]) for v in ws[j:j + n]]
            if acc.endswith("fall") and not sub[-1][0].endswith("?"): sub[-1] = (sub[-1][0] + "?", sub[-1][1], sub[-1][2])
            phrase_states(sub, end + 0.4, "accent", 120, 150, "accent")
            sfx.append(dict(name="pop", at=sub[0][1], gain=-10)); continue
    if len(ws) <= 6 and not it["red"]:
        x, y = POS[pos_i % len(POS)]; pos_i += 1
        serif = pos_i % 6 == 0
        phrase_states([(w.lower().strip(".,"), a, b) for w, a, b in ws], end, "serif" if serif else "plain", x, y, "caption")
# ---- music: four MacLeod pieces, dropping out before each red card and during speech clips
TRACKS = [("sincerely", 1, 2), ("study-and-relax", 3, 4), ("chill-wave", 5, 6), ("too-cool", 7, 7)]
chap_at = {it["ch"]: it["at"] for it in items if it["kind"] == "chapter"}
holes = [(c["at"] - 0.6, c["end"]) for c in cards] + [(it["at"] - 0.2, it["at"] + it["dur"] + 0.2) for it in items if it["kind"] == "speech"]
holes.sort()
music = []
for name, c0, c1 in TRACKS:
    a = chap_at[c0]; b = chap_at.get(c1 + 1, END); L = dur(f"assets/music/{name}.mp3"); src = 0.0
    pieces = [(a, b)]
    for h0, h1 in holes:
        pieces = [x for p0, p1 in pieces for x in ((p0, min(p1, h0)), (max(p0, h1), p1)) if x[1] - x[0] > 0.3]
    for p0, p1 in pieces:
        if src + (p1 - p0) > L - 1: src = 8.0          # loop past the intro if a piece runs out
        music.append(dict(name=name, at=round(p0, 3), src=round(src, 3), dur=round(p1 - p0, 3))); src += p1 - p0
# ---- transitions: a flash into each chapter's burst, a whip every so often on a long cut
for it in items:
    if it["kind"] == "chapter" and it["ch"] > 1: trans.append(dict(at=it["at"], type="flash", in_f=3, out_f=3))
for j, s in enumerate(shots[1:], 1):
    if s["pool"] not in ("burst", "speech") and shots[j - 1]["pool"] not in ("burst", "speech") and j % 11 == 0:
        trans.append(dict(at=s["at"], type="slide_blur", in_f=4, out_f=4)); sfx.append(dict(name="whoosh-short", at=s["at"] - 0.1, gain=-12))
json.dump(dict(fps=FPS, end=END, items=items, shots=shots, cards=cards, texts=texts, sfx=sorted(sfx, key=lambda z: z["at"]),
               music=music, trans=trans, uses={k: (round(max(0, a - 0.2), 2), round(b + 0.2, 2)) for k, (a, b) in used_span.items()}),
          open("src/plan.json", "w"), indent=0)
print(f"end {END/60:.2f} min; {len(shots)} shots ({sum(1 for s in shots if s['pool']=='burst')} burst), {len(texts)} text clips, "
      f"{len(cards)} red cards, {len(sfx)} sfx, {len(music)} music pieces, {len(trans)} transitions")
from collections import Counter
print(Counter(s["pool"] for s in shots))
print({k: round(b - a, 1) for k, (a, b) in used_span.items()})
