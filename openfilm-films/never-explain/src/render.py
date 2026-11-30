# Renders "Never Explain Your Plans" with ffmpeg, 1920x1080, in the owner's reference-reel style (../_styles/reel-serif):
# a mix of the owner's own clips (assets/clips, made 16:9 and cleaned by src/clips.py) and public-domain paintings.
#   - clips where a line's themes fit one (crowds, doubt, night, the road, practice), paintings for the rest and for the
#     history (Epictetus's sheep, Jung's attic, Newton's farm, Einstein's desk, Darwin's notebooks, mentors, workshops);
#   - painting transitions: about 40 % are the collage stack (framed cards popping on over black, 2-4 per shot), the rest
#     hard cuts; some cuts get a 3-frame exposure flicker, big moments a short amber film burn;
#   - captions: tiny lower-case EB Garamond, 1-3 words at a time, placed mid-frame and held per shot; accent phrases as a
#     big Pinyon Script line with the words in small serif under it, or a giant faint italic word repeated in rows;
#   - look: mostly monochrome (ink, charcoal, sepia), cooler and busier in I-VI, with one warm lamp-light amber accent on
#     real work and results; the whole film inset on black with 40 px rounded corners (as in Y).
# Music: Kevin MacLeod (CC BY 4.0). Pace: calm, deliberate; a little brisker in XI.
#   python3 src/render.py plan | audio | shots | video OUT
import json, os, re, sys, random, subprocess
FPS = 30; R = ".render"; os.makedirs(R, exist_ok=True)
sh = lambda *a: subprocess.run(a, capture_output=True, text=True)
q = lambda t: round(t * FPS) / FPS
def dur(f): return float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f).stdout)
TITLE = "Never Explain Your Plans"
CARD = 4.2
SHOT = 4.2; SHOTS = {11: 3.4}           # seconds per shot (calm; brisker in XI)
CLIP_SHARE = 0.5                        # at most this share of picture time from the owner's clips
STACK = 0.4                             # share of painting shots done as a collage stack
MUSIC = [(1, ["lightless-dawn.mp3", "hiding-your-reality.mp3"]), (5, ["long-note-two.mp3", "bittersweet.mp3"]),
         (7, ["dreamer.mp3", "healing.mp3"]), (10, ["ascending-the-vale.mp3", "echoes-of-time-v2.mp3"]), (12, ["lasting-hope.mp3"])]
MV = 0.40; LUFS = -15
PAINT_ONLY = {"sheep", "sage", "attic", "farm", "clerk", "notebook", "portrait"}       # history: always paintings
WARM = {"workshop", "study", "notebook", "clerk", "morning", "seed", "mentor", "farm", "attic"}   # real work, results: amber
ALIAS = {"crowd": ["crowd", "o:people", "c:people", "d:crowd", "f:people"], "doubt": ["doubt", "crowd"], "cage": ["cage", "o:threshold", "f:door"],
         "study": ["study", "o:sage", "c:sage", "l:writing"], "attic": ["attic", "study"], "farm": ["farm", "morning"],
         "clerk": ["clerk", "study", "l:writing"], "notebook": ["notebook", "o:letter", "l:writing", "study"], "sheep": ["sheep"],
         "sage": ["sage", "o:sage", "c:sage"], "mentor": ["mentor", "workshop"], "workshop": ["workshop", "mentor"],
         "seed": ["seed", "morning"], "quiet": ["quiet", "night", "o:moon", "f:alone"], "night": ["night", "o:night", "c:dark"],
         "morning": ["morning", "o:sunrise", "c:dawn", "f:dawn"], "mirror": ["mirror", "quiet"], "road": ["road", "o:fall", "f:river"],
         "portrait": ["portrait", "study"]}
LIB = {"o": "../old-self", "c": "../chosen-one", "f": "../feel-nothing", "d": "../delusional", "l": "../think-in-loops-art"}
NAMES = {"I", "I'm", "I've", "I'd", "I'll", "Gollwitzer", "Peter", "Wicklund", "Robert", "Klein", "Howard", "Epictetus", "Stoic", "Jung", "Carl",
         "Isaac", "Newton", "Woolsthorpe", "Cambridge", "English", "Albert", "Einstein", "Bern", "Switzerland", "Charles", "Darwin", "Rhine",
         "Ohio", "State", "University", "Memories", "Dreams", "Reflections"}
POS = [(960, 560), (1150, 560), (770, 560), (960, 690), (1180, 640), (740, 640)]   # caption spots (mid-frame, near the subject)

def grade(ch, warm):
    cool = ch <= 6
    if warm:   # lamp-light amber: the one warm accent
        return "eq=contrast=1.08:saturation=0.55:gamma=0.96,colorbalance=rs=0.10:gs=0.03:bs=-0.10:rm=0.12:gm=0.04:bm=-0.10:rh=0.06:gh=0.02:bh=-0.08"
    if cool:   # the noisy world: ink and charcoal, a little blue
        return "eq=contrast=1.10:saturation=0.12:gamma=0.95,colorbalance=rs=-0.03:bs=0.05:rm=-0.02:bm=0.04"
    return "eq=contrast=1.08:saturation=0.14:gamma=0.97,colorbalance=rs=0.05:gs=0.02:bs=-0.05:rm=0.05:gm=0.02:bm=-0.04"   # sepia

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
        arc = ["crowd", "doubt"] if ch <= 6 else ["study", "night", "quiet"] if ch <= 9 else ["workshop", "mentor"] if ch <= 11 else ["morning"]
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
            L = q(b - a); th = s["th"]; warm = bool(WARM & set(th)) or ch == 12
            base = dict(at=a, len=L, ch=ch, th=th, warm=warm, pos=rnd.randrange(len(POS)),
                        flick=rnd.random() < 0.3, burn=burn_next or (s.get("big") is not None and a == start))
            burn_next = False
            c = take_clip(th, L)
            if c:
                shots.append(dict(base, kind="clip", clip=c[0], ss=c[1])); tot["clip"] += L
            elif rnd.random() < STACK and L >= 2.0:
                k = max(2, min(4, round(L / 1.1))); ks = pick(th, ch, k, own=True)
                pops = [round(L * i / k, 2) for i in range(k)]
                shots.append(dict(base, kind="stack", ks=ks, pops=pops, seed=rnd.randrange(10 ** 6)))
            else:
                shots.append(dict(base, kind="paint", k=pick(th, ch)[0], move=rnd.choice(["in", "in", "out", "left", "right"])))
            tot["all"] += L
        # captions: 1-3 words at a time, broken at punctuation, lower case except names
        words = [w["word"] for w in ws]; groups, cur = [], []
        for i, w in enumerate(words):
            cur.append(i)
            if len(cur) >= 3 or len(" ".join(words[j] for j in cur)) > 18 or re.search(r"[.?!:;,]$", w): groups.append(cur); cur = []
        if cur: groups.append(cur)
        for gi, g in enumerate(groups):
            a = start + ws[g[0]]["start"]; b = start + ws[groups[gi + 1][0]]["start"] if gi + 1 < len(groups) else start + ws[g[-1]]["end"] + 0.2
            txt = []
            for j in g:
                w = re.sub(r"[^\w'’\-]", "", words[j])
                if w not in NAMES: w = w.lower()
                txt.append(w)
            caps.append(dict(at=round(a, 3), end=round(max(b, a + 0.25), 3), text=" ".join(x for x in txt if x), line=s["id"]))
        t = end
    shots.append(dict(at=q(t), len=q(5.0), kind="black", ch=12)); end_card = dict(at=q(t), end=q(t + 5.0)); film = q(t + 5.0)
    json.dump(dict(film=film, shots=shots, vo=vo, caps=caps, chaps=chaps, end=end_card), open("src/plan.json", "w"), indent=0)
    mm = lambda x: f"{int(x // 60)}:{int(x % 60):02d}"
    kinds = {k: sum(s["len"] for s in shots if s["kind"] == k) for k in ("clip", "paint", "stack")}
    pics = [s for s in shots if s["kind"] in ("clip", "paint", "stack")]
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

def burn_png():
    import numpy as np; from PIL import Image
    W, H = 1920, 1080; yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx + 200) / 1300.0) ** 2 + ((yy - 380) / 900.0) ** 2)          # glow leaking in from the left edge
    a = np.clip(1.15 - d, 0, 1) ** 1.6
    rgba = np.zeros((H, W, 4), np.uint8); rgba[..., 0] = 255; rgba[..., 1] = 120; rgba[..., 2] = 30; rgba[..., 3] = (a * 210).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(f"{R}/burn.png")

def stack_frames(s, i):
    """Collage stack: framed cards popping on over black; returns a concat list of cumulative stills."""
    from PIL import Image, ImageDraw, ImageFilter, ImageOps
    rnd = random.Random(s["seed"]); W, H = 1920, 1080; layers = []; out = []
    for j, k in enumerate(s["ks"]):
        src = f"assets/photos/{k}.jpg" if os.path.exists(f"assets/photos/{k}.jpg") else img(k)
        im = Image.open(src).convert("RGB")
        h = rnd.randint(400, 480); w = int(im.width * h / im.height)
        if w > 720: w = 720; h = int(im.height * w / im.width)
        im = im.resize((w, h), Image.LANCZOS)
        card = ImageOps.expand(im, border=2, fill=(122, 92, 60))
        if j == 0: x, y = (W - card.width) // 2 + rnd.randint(-120, 120), (H - card.height) // 2 + rnd.randint(-40, 40)
        else:
            px, py, pw, ph = layers[-1][1], layers[-1][2], layers[-1][0].width, layers[-1][0].height
            dx = rnd.choice([-1, 1]) * int(pw * rnd.uniform(0.3, 0.45)); dy = rnd.choice([-1, 1]) * int(ph * rnd.uniform(0.15, 0.3))
            x = min(max(110, px + dx), W - 110 - card.width); y = min(max(70, py + dy), H - 70 - card.height)
        behind = j > 0 and rnd.random() < 0.35
        layers.insert(0, (card, x, y)) if behind else layers.append((card, x, y))
        canvas = Image.new("RGB", (W, H), (8, 8, 8))
        for c, cx, cy in layers:
            sh_ = Image.new("L", (W, H), 0); ImageDraw.Draw(sh_).rectangle([cx + 10, cy + 14, cx + c.width + 10, cy + c.height + 14], fill=170)
            canvas.paste((0, 0, 0), (0, 0), sh_.filter(ImageFilter.GaussianBlur(16))); canvas.paste(c, (cx, cy))
        f = f"{R}/stack/{i:05d}-{j}.png"; canvas.save(f); out.append(f)
    return out

def shots():
    P = json.load(open("src/plan.json")); os.makedirs(f"{R}/shots", exist_ok=True); os.makedirs(f"{R}/stack", exist_ok=True); lst = []
    if not os.path.exists(f"{R}/burn.png"): burn_png()
    for i, s in enumerate(P["shots"]):
        f = f"{R}/shots/{i:05d}.mp4"; lst.append(f"file '{os.path.abspath(f)}'")
        if os.path.exists(f): continue
        n = round(s["len"] * FPS); L = n / FPS
        post = []
        if s.get("flick"): post.append("fade=in:st=0:d=0.1")              # 3-frame exposure dip on the cut
        if s["kind"] == "black":
            a = ["-f", "lavfi", "-i", f"color=black:s=1920x1080:r={FPS}"]; vf = "null"
        elif s["kind"] == "clip":
            Z = 0.04
            a = ["-ss", str(s["ss"]), "-i", f"assets/clips/clip{s['clip']}.mp4"]
            vf = (f"fps={FPS},scale=2016:1134,crop=1920:1080:'48*t/{L:.2f}':'27*t/{L:.2f}',{grade(s['ch'], s['warm'])}")
        elif s["kind"] == "paint":
            Z = 0.05; m = s["move"]
            z = {"in": f"1+{Z}*on/{n}", "out": f"{1 + Z}-{Z}*on/{n}"}.get(m, f"{1 + Z * 0.8}")
            x = {"left": f"(iw-iw/zoom)*(1-on/{n})", "right": f"(iw-iw/zoom)*on/{n}"}.get(m, "(iw-iw/zoom)/2")
            a = ["-i", img(s["k"])]
            vf = (f"scale=2880:1620:flags=lanczos,{grade(s['ch'], s['warm'])},"
                  f"zoompan=z='{z}':x='{x}':y='(ih-ih/zoom)/2':d={n}:s=1920x1080:fps={FPS}")
        else:   # stack
            fr = stack_frames(s, i); lines = []
            for j, p in enumerate(fr):
                d = (s["pops"][j + 1] if j + 1 < len(fr) else L) - s["pops"][j]
                lines += [f"file '{os.path.abspath(p)}'", f"duration {max(d, 1 / FPS):.3f}"]
            lines.append(f"file '{os.path.abspath(fr[-1])}'"); open(f"{R}/stack/{i:05d}.txt", "w").write("\n".join(lines) + "\n")
            a = ["-f", "concat", "-safe", "0", "-i", f"{R}/stack/{i:05d}.txt"]
            vf = (f"fps={FPS},scale=2016:1134,crop=1920:1080:'48*t/{L:.2f}':'27*t/{L:.2f}',{grade(s['ch'], s['warm'])}")
        vf = ",".join([vf] + post + ["format=yuv420p"])
        if s.get("burn") and s["kind"] != "black":
            a += ["-loop", "1", "-t", "0.7", "-i", f"{R}/burn.png"]
            fc = f"[0:v]{vf}[b];[1:v]format=rgba,fade=in:st=0:d=0.2:alpha=1,fade=out:st=0.3:d=0.4:alpha=1[g];[b][g]overlay=eof_action=pass,format=yuv420p[v]"
            args = [*a, "-filter_complex", fc, "-map", "[v]"]
        else:
            args = [*a, "-vf", vf]
        r = sh("ffmpeg", "-y", "-v", "error", *args, "-frames:v", str(n), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
               "-pix_fmt", "yuv420p", "-r", str(FPS), f)
        if r.returncode: raise SystemExit(f"shot {i} ({s['kind']}): {r.stderr[-600:]}")
        if i % 50 == 0: print(i, flush=True)
    open(f"{R}/shots.txt", "w").write("\n".join(lst) + "\n")
    print(len(lst), "shots")

def ass():
    P = json.load(open("src/plan.json"))
    ts = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
    out = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           "Style: Cap,EB Garamond,46,&H00F4F4F4,&H00FFFFFF,&H90000000,&H70000000,0,0,0,0,100,100,0.5,0,1,1.2,2,5,100,100,0,1",
           "Style: Acc,Pinyon Script,200,&H00FFFFFF,&H00FFFFFF,&HA0000000,&H64000000,0,0,0,0,100,100,0,0,1,1,3,5,100,100,0,1",
           "Style: Big,EB Garamond,300,&H9AFFFFFF,&H00FFFFFF,&HFF000000,&HFF000000,0,1,0,0,100,100,0,0,1,0,0,5,0,0,0,1",
           "Style: Num,Bodoni Moda,110,&H00D8E4EC,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,40,40,0,1",
           "Style: Title,EB Garamond,44,&H00D8E4EC,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,0,0,5,300,300,0,1",
           "Style: End,EB Garamond,64,&H00D8E4EC,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,0,0,5,40,40,0,1", "",
           "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    shots = [s for s in P["shots"]]
    def pos_at(t):
        for s in shots:
            if s["at"] <= t < s["at"] + s["len"]: return POS[s.get("pos", 0)]
        return POS[0]
    big = {v["id"]: v.get("big") for v in P["vo"]}; done = set(); style = 0
    for c in P["caps"]:
        b = big.get(c["line"]); low = " " + c["text"].lower() + " "; x, y = pos_at(c["at"])
        if b and c["line"] not in done and f" {max(re.findall(r'[a-z]+', b.lower()), key=len)} " in low:
            done.add(c["line"]); style += 1
            if style % 2 == 1 or len(b) > 22:   # A: big script line, the words in small serif tucked under it
                fs = min(200, int(1500 / (0.40 * len(b))))
                out.append(f"Dialogue: 1,{ts(c['at'])},{ts(c['end'] + 0.6)},Acc,,0,0,0,,{{\\pos(960,470)\\fs{fs}\\fad(120,300)}}{b.lower()}")
                out.append(f"Dialogue: 0,{ts(c['at'])},{ts(c['end'] + 0.6)},Cap,,0,0,0,,{{\\pos(960,{470 + fs // 2 + 30})\\fs38}}{c['text']}")
            else:                               # B: one giant faint italic word in stacked rows, appearing one by one
                w = max(re.findall(r"[a-z]+", b.lower()), key=len)
                for r_, yy in enumerate((280, 540, 800)):
                    out.append(f"Dialogue: 0,{ts(c['at'] + 0.18 * r_)},{ts(c['end'] + 0.8)},Big,,0,0,0,,{{\\pos({880 + 90 * r_},{yy})\\fad(0,300)}}{w}")
                out.append(f"Dialogue: 2,{ts(c['at'])},{ts(c['end'] + 0.8)},Cap,,0,0,0,,{{\\pos({x},{y})}}{c['text']}")
        else:
            out.append(f"Dialogue: 0,{ts(c['at'])},{ts(c['end'])},Cap,,0,0,0,,{{\\pos({x},{y})}}{c['text']}")
    for c in P["chaps"]:
        out.append(f"Dialogue: 1,{ts(c['at'] + 0.3)},{ts(c['end'] - 0.2)},Num,,0,0,0,,{{\\pos(960,480)\\fad(400,300)}}{c['num']}")
        out.append(f"Dialogue: 1,{ts(c['at'] + 0.5)},{ts(c['end'] - 0.2)},Title,,0,0,0,,{{\\pos(960,600)\\fad(400,300)}}{c['title'].lower()}")
    e = P["end"]; out.append(f"Dialogue: 1,{ts(e['at'] + 0.4)},{ts(e['end'] - 0.4)},End,,0,0,0,,{{\\pos(960,540)\\fad(700,700)}}{TITLE.lower()}")
    open(f"{R}/captions.ass", "w").write("\n".join(out) + "\n")

def frame_png():
    from PIL import Image, ImageDraw
    W, H, X, Y, RAD = 1920, 1080, 48, 27, 40
    m = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    hole = Image.new("L", (W, H), 255); ImageDraw.Draw(hole).rounded_rectangle([X, Y, W - X - 1, H - Y - 1], RAD, fill=0)
    m.putalpha(hole); m.save(f"{R}/frame.png")

def video(out):
    ass(); frame_png(); fonts = os.path.abspath("fonts")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-stats", "-f", "concat", "-safe", "0", "-i", f"{R}/shots.txt", "-i", f"{R}/sound.wav",
        "-loop", "1", "-i", f"{R}/frame.png",
        "-filter_complex", f"[0:v]noise=alls=7:allf=t+u,vignette=PI/5,subtitles={R}/captions.ass:fontsdir={fonts},"
                           f"scale=1824:1026,pad=1920:1080:48:27:black[p];[p][2:v]overlay=shortest=1[v]",
        "-map", "[v]", "-map", "1:a", "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "21", "-maxrate", "2200k", "-bufsize", "4400k",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out])
    if r.returncode: raise SystemExit("video failed")

if __name__ == "__main__":
    {"plan": plan, "audio": audio, "shots": shots, "ass": ass, "frame": frame_png}.get(sys.argv[1], lambda: video(sys.argv[2]))()
