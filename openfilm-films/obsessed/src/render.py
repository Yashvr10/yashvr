# Renders "Become So Obsessed It Scares Them" (video 09) with ffmpeg, 1920x1080, in the owner's current style:
#   - public-domain paintings (Newton and the alchemists, forges and workshops, Michelangelo's studies and the Sistine
#     ceiling, illuminated manuscripts for Jung's years in the depths, lamps burning late), plus the owner's own clips only
#     if they send clips for this video (src/clip-tags.json; none from an earlier video);
#   - normal cuts, push-ins and slow pans, some cuts a 3-frame exposure flicker; no collage stack;
#   - captions in the owner's reference reel style (2026-12-01): small plain white sans, lower case, low in the picture,
#     accent phrases as a whole caption in yellow; Bodoni Moda chapter cards;
#   - look: warm, muted, dark ("quiet fire"); any owner's clips keep their colour, muted, with film grain; the whole
#     film inset on black with 40 px rounded corners.
# Music: Kevin MacLeod (CC BY 4.0).
#   python3 src/render.py plan | audio | shots | video OUT
import json, os, re, sys, random, subprocess
FPS = 30; R = ".render"; os.makedirs(R, exist_ok=True)
sh = lambda *a: subprocess.run(a, capture_output=True, text=True)
q = lambda t: round(t * FPS) / FPS
def dur(f): return float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f).stdout)
TITLE = "Become So Obsessed It Scares Them"
CARD = 4.2
SHOT = 4.2; SHOTS = {8: 4.8, 10: 3.6}    # seconds per shot (slower in VIII, the price; brisker in X)
CLIP_SHARE = 0.5                        # at most this share of picture time from the owner's clips
MUSIC = [(1, ["dark-times.mp3", "hiding-your-reality.mp3"]), (4, ["ascending-the-vale.mp3", "echoes-of-time-v2.mp3"]),
         (8, ["heartbreaking.mp3", "dark-walk.mp3"]), (10, ["heroic-age.mp3", "lasting-hope.mp3"])]
MV = 0.40; LUFS = -15
PAINT_ONLY = {"newton", "lab", "artist", "depths", "sage"}   # history: always paintings
WARM = set()
ALIAS = {"quiet": ["quiet", "night", "o:night", "n:quiet"], "night": ["night", "quiet", "o:night", "n:night"],
         "fire": ["fire", "o:fire", "forge"], "forge": ["forge", "l:workshop", "n:workshop", "c:work"],
         "crowd": ["crowd", "c:crowd", "n:crowd", "n:doubt"], "price": ["price", "o:grief", "c:burden", "o:vanitas"],
         "road": ["road", "c:road", "o:mountain", "c:dawn"], "flow": ["flow", "artist", "forge"],
         "newton": ["newton", "n:farm", "l:science", "lab"], "lab": ["lab", "o:alchemy", "l:science"],
         "artist": ["artist"], "depths": ["depths", "o:alchemy", "o:metamorph"], "curious": ["curious", "study", "l:learning"],
         "study": ["study", "n:study", "o:sage", "l:writing"], "sage": ["sage", "o:sage", "c:sage", "n:sage"]}
LIB = {"o": "../old-self", "c": "../chosen-one", "d": "../delusional", "l": "../think-in-loops-art", "n": "../never-explain"}
NAMES = {"I", "I'm", "I've", "I'd", "I'll", "Isaac", "Newton", "Marie", "Pierre", "Curie", "Curies", "Michelangelo", "Sistine",
         "Jung", "Carl", "Red", "Book", "Seneca", "Lucilius", "Robert", "Vallerand", "Anders", "Ericsson", "Mihaly", "Csikszentmihalyi",
         "Paul", "Graham", "Rome", "Paris", "Cambridge", "Pope", "Julius", "Polish", "Nobel", "Prize", "Bollingen", "Zurich", "Freud"}
POS = [(960, 560), (1150, 560), (770, 560), (960, 690), (1180, 640), (740, 640)]   # caption spots (mid-frame, near the subject)

def grade(kind, ch):
    if kind == "clip":   # the owner's clips: their own colour, gently muted and filmic, with grain (added per shot)
        return "eq=contrast=1.05:saturation=0.72:gamma=0.97,colorbalance=rs=0.02:bs=-0.02:rm=0.02:bm=-0.02"   # grain added in the final pass
    lift = 0.03 if ch >= 10 else 0.0   # a little warmer and lighter toward the end
    return (f"eq=contrast=1.07:saturation={0.62 + lift:.2f}:gamma={0.95 + lift:.2f},"
            "colorbalance=rs=0.05:gs=0.01:bs=-0.05:rm=0.05:gm=0.01:bm=-0.05:rh=0.03:bh=-0.03")

def img(k):
    if ":" in k: p, kk = k.split(":", 1); return f"{LIB[p]}/assets/photos169/{kk}.jpg"
    return f"assets/photos169/{k}.jpg"

def pools():
    bad = set(json.load(open("src/rejected-art.json"))) if os.path.exists("src/rejected-art.json") else set()
    out = {th: [k for k in v if k not in bad and os.path.exists(img(k))] for th, v in json.load(open("src/images.json")).items()}
    for p, d in LIB.items():
        if not os.path.exists(f"{d}/src/images.json"): continue
        rej = set()
        for r in ("rejected-art.json", "rejected.json"):
            if os.path.exists(f"{d}/src/{r}"): rej |= set(json.load(open(f"{d}/src/{r}")))
        for th, v in json.load(open(f"{d}/src/images.json")).items():
            out[f"{p}:{th}"] = [f"{p}:{k}" for k in v if k not in rej and f"{p}:{k}" not in bad and os.path.exists(img(f"{p}:{k}"))]
    return out

def clip_pool():
    if not os.path.exists("src/clip-tags.json"): return {}         # paintings only unless the owner sends clips
    T = json.load(open("src/clip-tags.json")); C = {}
    for k, v in T.items():
        f = f"assets/clips/clip{k}.mp4"
        if k.startswith("_") or not os.path.exists(f): continue
        L = dur(f); free = [(0.3, L - 0.3)]
        for a, b in v.get("skip", []):                            # cut skipped stretches out of the free time
            free = [x for (s, e) in free for x in ((s, min(e, a)), (max(s, b), e)) if x[1] - x[0] > 1.0]
        C[k] = dict(th=v["th"], free=free)
    return C

def plan():
    cfg = json.load(open("src/scenes.json"))["scenes"]; PO = pools(); CL = clip_pool()
    uses = {k: 0 for v in PO.values() for k in v}; recent = []; rnd = random.Random(7)
    tot = {"clip": 0.0, "all": 0.0}; cuses = {k: 0 for k in CL}; last = [None]
    def pick(themes, ch, n=1, own=False):
        arc = ["fire", "night"] if ch <= 3 else ["forge", "flow"] if ch <= 6 else ["depths", "night"] if ch <= 8 else ["curious", "forge"] if ch <= 10 else ["fire", "road"]
        got = []
        for _ in range(n):
            for tier in (themes or arc, themes + arc, list(PO)):
                pool = [k for th in tier for a in ALIAS.get(th, [th]) for k in PO.get(a, [])
                        if k not in recent and k not in got and (not own or ":" not in k)]
                if pool: break
            best = min(pool, key=lambda k: (uses[k], rnd.random())); uses[best] += 1; recent.append(best); del recent[:-60]; got.append(best)
        return got
    def take_clip(themes, need):
        if PAINT_ONLY & set(themes) or tot["clip"] > CLIP_SHARE * max(tot["all"], 60): return None
        best = None
        for k, c in CL.items():
            if not set(c["th"]) & set(themes) or k == last[0]: continue
            for i, (a, b) in enumerate(c["free"]):
                if b - a >= need:
                    score = (cuses[k], -len(set(c["th"]) & set(themes)), rnd.random())   # spread use over all the clips
                    if best is None or score < best[0]: best = (score, k, i)
                    break
        if not best: return None
        _, k, i = best; a, b = CL[k]["free"][i]; CL[k]["free"][i] = (a + need + 0.2, b); cuses[k] += 1; last[0] = k
        return (k, round(a, 2))
    t = 0.6; shots, vo, caps, chaps = [dict(at=0.0, len=0.6, kind="black", ch=1)], [], [], []
    burn_next = False
    for s in cfg:
        if s.get("card"):
            chaps.append(dict(at=q(t), end=q(t + CARD), num=s["num"], title=s["title"]))
            shots.append(dict(at=q(t), len=q(CARD), kind="black", ch=len(chaps))); t = q(t + CARD); burn_next = True; continue
        ch = s["chap"]; vlen = dur(f"assets/vo/{s['id']}.mp3"); ws = json.load(open(f"assets/vo/{s['id']}.words.json"))
        start, end = q(t), q(t + vlen + s["gap"]); vo.append(dict(id=s["id"], at=start, big=s.get("big")))
        SH = SHOTS.get(ch, SHOT); n = max(1, round((end - start) / SH)); cuts = [start]
        for i in range(1, n):
            want = start + (end - start) * i / n
            cand = [q(start + w["start"]) for w in ws[1:] if cuts[-1] + 2.2 < start + w["start"] < end - 2.2]
            if cand: cuts.append(min(cand, key=lambda x: abs(x - want)))
        cuts.append(end)
        prev = shots[-1]
        if prev["kind"] in ("clip", "paint") and end - start < 2.4 and prev["len"] + (end - start) < 6.5:
            prev["len"] = q(end - prev["at"]); cuts = [end]               # very short line: stay on the shot before
        for a, b in zip(cuts, cuts[1:]):
            L = q(b - a); th = s["th"]; warm = False
            base = dict(at=a, len=L, ch=ch, th=th, warm=warm, pos=rnd.randrange(len(POS)),
                        flick=rnd.random() < 0.3, burn=burn_next or (s.get("big") is not None and a == start))
            burn_next = False
            c = take_clip(th, L)
            if c:
                shots.append(dict(base, kind="clip", clip=c[0], ss=c[1])); tot["clip"] += L
            else:
                shots.append(dict(base, kind="paint", k=pick(th, ch)[0], move=rnd.choice(["in", "in", "out", "left", "right"])))
            tot["all"] += L
        # captions: short phrases (<= 7 words / 40 characters), broken at punctuation, lower case except names
        words = [w["word"] for w in ws]; groups, cur = [], []
        for i, w in enumerate(words):
            cur.append(i)
            if len(cur) >= 7 or len(" ".join(words[j] for j in cur)) > 40 or re.search(r"[.?!:;,]$", w): groups.append(cur); cur = []
        if cur: groups.append(cur)
        if len(groups) > 1 and len(groups[-1]) == 1 and len(groups[-2]) < 9:   # no one-word tail on its own
            tail = groups.pop(); groups[-1] += tail
        for gi, g in enumerate(groups):
            a = start + ws[g[0]]["start"]; b = start + ws[groups[gi + 1][0]]["start"] if gi + 1 < len(groups) else start + ws[g[-1]]["end"] + 0.25
            txt = []
            for j in g:
                w = re.sub(r"[^\w'’\-]", "", words[j])
                if w.capitalize() == w and w not in NAMES: w = w.lower()
                txt.append(w)
            caps.append(dict(at=round(a, 3), end=round(max(b, a + 0.3), 3), text=" ".join(x for x in txt if x), line=s["id"]))
        t = end
    shots.append(dict(at=q(t), len=q(5.0), kind="black", ch=12)); end_card = dict(at=q(t), end=q(t + 5.0)); film = q(t + 5.0)
    json.dump(dict(film=film, shots=shots, vo=vo, caps=caps, chaps=chaps, end=end_card), open("src/plan.json", "w"), indent=0)
    mm = lambda x: f"{int(x // 60)}:{int(x % 60):02d}"
    kinds = {k: sum(s["len"] for s in shots if s["kind"] == k) for k in ("clip", "paint")}
    pics = [s for s in shots if s["kind"] in ("clip", "paint")]
    print(f"{mm(film)} ({film:.1f}s): {len(pics)} shots, mean {sum(s['len'] for s in pics) / len(pics):.1f}s; "
          + ", ".join(f"{k} {mm(v)} ({sum(1 for s in shots if s['kind'] == k)})" for k, v in kinds.items())
          + f"; clips used {len({s['clip'] for s in shots if s['kind'] == 'clip'})}/{len(CL)}; max painting reuse {max(uses.values())}; {len(caps)} captions")
    print("chapters: " + " | ".join(f"{mm(c['at'])} {c['num']} {c['title']}" for c in chaps))

def audio():
    import numpy as np
    P = json.load(open("src/plan.json")); SR = 48000; N = int((P["film"] + 1) * SR)
    def load(f):
        b = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        return np.frombuffer(b, dtype=np.float32)
    voice = np.zeros(N, np.float32)
    for v in P["vo"]:
        x = load(f"assets/vo/{v['id']}.mp3"); i = int(v["at"] * SR); voice[i:i + len(x)] += x[:N - i]
    music = np.zeros(N, np.float32); X = 5.0
    cstart = {i + 1: c["at"] for i, c in enumerate(P["chaps"])}
    for gi, (c0, files) in enumerate(MUSIC):
        g0 = 0.0 if gi == 0 else cstart.get(c0, P["film"]) - 1.5
        g1 = P["film"] if gi + 1 == len(MUSIC) else min(P["film"], cstart.get(MUSIC[gi + 1][0], P["film"]) + 1.5)
        t = g0
        while t < g1 - 8:                                       # loop the group's tracks until the next group
            for f in files:
                if t >= g1 - 8: break
                x = load(f"assets/music/{f}")[: int(min(dur(f"assets/music/{f}") - 1.0, g1 - t) * SR)].copy()
                fi = int((2.5 if t == 0 else 3.0) * SR); fo = int(min(X, len(x) / SR / 3) * SR)
                x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
                i = int(t * SR); music[i:i + len(x)] += x[:N - i]; t += len(x) / SR - X
    sfx = np.zeros(N, np.float32); sw = load("assets/sfx/swell.mp3") * 0.22
    for c in P["chaps"]:
        i = max(0, int((c["at"] - 0.3) * SR)); sfx[i:i + len(sw)] += sw[:N - i]
    mix = voice + music * MV + sfx
    (np.clip(mix, -1, 1) * 32767).astype(np.int16).tofile(f"{R}/sound.raw")
    m = sh("ffmpeg", "-v", "info", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", f"{R}/sound.raw", "-af", f"loudnorm=I={LUFS}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-").stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    ln = (f"loudnorm=I={LUFS}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    sh("ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", f"{R}/sound.raw", "-af", ln, "-ar", str(SR), f"{R}/sound.wav"); os.remove(f"{R}/sound.raw")
    print("sound.wav", round(N / SR, 1), "s, measured", j["input_i"], "LUFS before")

def shots(i0=0, i1=None):
    P = json.load(open("src/plan.json")); os.makedirs(f"{R}/shots", exist_ok=True); lst = []
    i1 = len(P["shots"]) if i1 is None else i1
    for i, s in enumerate(P["shots"]):
        f = f"{R}/shots/{i:05d}.mp4"; lst.append(f"file '{os.path.abspath(f)}'")
        if os.path.exists(f) or not i0 <= i < i1: continue
        n = round(s["len"] * FPS); L = n / FPS
        post = []
        if s.get("flick"): post.append("fade=in:st=0:d=0.1")              # 3-frame exposure dip on the cut
        if s["kind"] == "black":
            a = ["-f", "lavfi", "-i", f"color=black:s=1920x1080:r={FPS}"]; vf = "null"
        elif s["kind"] == "clip":
            Z = 0.04
            a = ["-ss", str(s["ss"]), "-i", f"assets/clips/clip{s['clip']}.mp4"]
            vf = (f"fps={FPS},scale=2016:1134,crop=1920:1080:'48*t/{L:.2f}':'27*t/{L:.2f}',{grade('clip', s['ch'])}")
        elif s["kind"] == "paint":
            Z = 0.05; m = s["move"]
            z = {"in": f"1+{Z}*on/{n}", "out": f"{1 + Z}-{Z}*on/{n}"}.get(m, f"{1 + Z * 0.8}")
            x = {"left": f"(iw-iw/zoom)*(1-on/{n})", "right": f"(iw-iw/zoom)*on/{n}"}.get(m, "(iw-iw/zoom)/2")
            a = ["-i", img(s["k"])]
            vf = (f"scale=2880:1620:flags=lanczos,{grade('paint', s['ch'])},"
                  f"zoompan=z='{z}':x='{x}':y='(ih-ih/zoom)/2':d={n}:s=1920x1080:fps={FPS}")
        vf = ",".join([vf] + post + ["tpad=stop_mode=clone:stop_duration=3", "format=yuv420p"])   # never shorter than planned
        args = [*a, "-vf", vf]
        r = sh("ffmpeg", "-y", "-v", "error", *args, "-frames:v", str(n), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
               "-pix_fmt", "yuv420p", "-r", str(FPS), f)
        if r.returncode: raise SystemExit(f"shot {i} ({s['kind']}): {r.stderr[-600:]}")
        if i % 50 == 0: print(i, flush=True)
    open(f"{R}/shots.txt", "w").write("\n".join(lst) + "\n")
    print(len(lst), "shots")

def ass():
    """Captions in the owner's reference reel style (2026-12-01, reel DfxF1TVzOW2): plain white sans (Inter, like Helvetica),
    lower case, small, centred low in the picture, short phrases that wrap onto a second line, a soft fade in; the
    accent phrase is a whole caption in yellow, sentence case. Chapter cards stay Bodoni Moda."""
    P = json.load(open("src/plan.json"))
    ts = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
    out = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           "Style: Cap,Inter,50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,0,1.2,2,560,560,110,1",
           "Style: Acc,Inter,50,&H003CD2E6,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,0,1.2,2,560,560,110,1",
           "Style: Num,Bodoni Moda,120,&H00C0DCE9,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,40,40,0,1",
           "Style: Title,Bodoni Moda,32,&H00C0DCE9,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,13,0,1,0,0,5,300,300,0,1",
           "Style: End,Bodoni Moda,46,&H00C0DCE9,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,6,0,1,0,0,5,40,40,0,1", "",
           "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    big = {v["id"]: v.get("big") for v in P["vo"]}; done = set()
    for c in P["caps"]:
        b = big.get(c["line"]); low = " " + c["text"].lower() + " "; txt = c["text"]
        if b and c["line"] not in done and f" {max(re.findall(r'[a-z]+', b.lower()), key=len)} " in low:
            done.add(c["line"])
            out.append(f"Dialogue: 1,{ts(c['at'])},{ts(c['end'])},Acc,,0,0,0,,{{\\fad(200,120)}}{txt[:1].upper() + txt[1:]}")
        else:
            out.append(f"Dialogue: 0,{ts(c['at'])},{ts(c['end'])},Cap,,0,0,0,,{{\\fad(200,120)}}{txt}")
    for c in P["chaps"]:
        out.append(f"Dialogue: 1,{ts(c['at'] + 0.3)},{ts(c['end'] - 0.2)},Num,,0,0,0,,{{\\pos(960,470)\\fad(500,400)}}{c['num']}")
        out.append(f"Dialogue: 1,{ts(c['at'] + 0.3)},{ts(c['end'] - 0.2)},Title,,0,0,0,,{{\\pos(960,620)\\fad(500,400)}}{c['title'].upper()}")
    e = P["end"]; out.append(f"Dialogue: 1,{ts(e['at'] + 0.4)},{ts(e['end'] - 0.4)},End,,0,0,0,,{{\\pos(960,540)\\fad(700,700)}}{TITLE.upper()}")
    open(f"{R}/captions.ass", "w").write("\n".join(out) + "\n")

def frame_png():
    from PIL import Image, ImageDraw
    W, H, X, Y, RAD = 1920, 1080, 48, 27, 40
    m = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    hole = Image.new("L", (W, H), 255); ImageDraw.Draw(hole).rounded_rectangle([X, Y, W - X - 1, H - Y - 1], RAD, fill=0)
    m.putalpha(hole); m.save(f"{R}/frame.png")

def clip_spans():
    """The owner's clips get heavier grain: an enable expression covering every clip shot (adjacent shots merged)."""
    sp = []
    for s in json.load(open("src/plan.json"))["shots"]:
        if s["kind"] != "clip": continue
        a, b = s["at"], s["at"] + s["len"]
        if sp and a - sp[-1][1] < 0.05: sp[-1][1] = b
        else: sp.append([a, b])
    return "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in sp) or "0"

def video(out):
    ass(); frame_png(); fonts = os.path.abspath("fonts")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-stats", "-f", "concat", "-safe", "0", "-i", f"{R}/shots.txt", "-i", f"{R}/sound.wav",
        "-loop", "1", "-i", f"{R}/frame.png",
        "-filter_complex", f"[0:v]noise=alls=6:allf=t+u,noise=alls=10:allf=t:enable='{clip_spans()}',vignette=PI/5,subtitles={R}/captions.ass:fontsdir={fonts},"
                           f"scale=1824:1026,pad=1920:1080:48:27:black[p];[p][2:v]overlay=shortest=1[v]",
        "-map", "[v]", "-map", "1:a", "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "21", "-maxrate", "2200k", "-bufsize", "4400k",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out])
    if r.returncode: raise SystemExit("video failed")

def part(n, i0, i1):
    """Low-disk render: shots i0..i1-1 finished (grain, captions, frame) as .render/part{n}.mp4, video only; the
    timestamps are shifted to the film's clock so the captions and the clip grain land where they belong."""
    P = json.load(open("src/plan.json")); ass(); frame_png(); fonts = os.path.abspath("fonts"); t0 = P["shots"][i0]["at"]
    lst = [f"file '{os.path.abspath(f'{R}/shots/{i:05d}.mp4')}'" for i in range(i0, i1)]
    open(f"{R}/part{n}.txt", "w").write("\n".join(lst) + "\n")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-stats", "-f", "concat", "-safe", "0", "-i", f"{R}/part{n}.txt",
        "-loop", "1", "-i", f"{R}/frame.png",
        "-filter_complex", f"[0:v]setpts=PTS+{t0}/TB,noise=alls=6:allf=t+u,noise=alls=10:allf=t:enable='{clip_spans()}',vignette=PI/5,"
                           f"subtitles={R}/captions.ass:fontsdir={fonts},setpts=PTS-STARTPTS,"
                           f"scale=1824:1026,pad=1920:1080:48:27:black[p];[p][1:v]overlay=shortest=1[v]",
        "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "21", "-maxrate", "2000k", "-bufsize", "4000k",
        "-pix_fmt", "yuv420p", "-an", f"{R}/part{n}.mp4"])
    if r.returncode: raise SystemExit("part failed")

def mux(out, n):
    open(f"{R}/parts.txt", "w").write("".join(f"file '{os.path.abspath(f'{R}/part{i}.mp4')}'\n" for i in range(1, n + 1)))
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{R}/parts.txt", "-i", f"{R}/sound.wav",
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out])
    if r.returncode: raise SystemExit("mux failed")

if __name__ == "__main__":
    if sys.argv[1] == "shots" and len(sys.argv) > 2: shots(int(sys.argv[2]), int(sys.argv[3])); raise SystemExit
    if sys.argv[1] == "part": part(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])); raise SystemExit
    if sys.argv[1] == "mux": mux(sys.argv[2], int(sys.argv[3])); raise SystemExit
    {"plan": plan, "audio": audio, "shots": shots, "ass": ass, "frame": frame_png}.get(sys.argv[1], lambda: video(sys.argv[2]))()
