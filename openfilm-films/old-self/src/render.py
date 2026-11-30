# Renders "Act As If You're the Chosen One" with ffmpeg, 1920x1080, in the owner's painting look: public-domain hero and
# myth art, pilgrims, wanderers and Romantic landscapes, one at a time with gentle moves and dips through dark, film grain
# and the rounded old-TV frame; EB Garamond captions with a soft dark edge, a few Pinyon Script accent words on the key
# lines, Bodoni Moda chapter cards. The grade follows the script's arc: muted cool "waiting room" (I-II), warm candlelight
# and old-master tones (III-VI), plain warm work light with a gilded, hollow cast for the counterfeit (VII-VIII), the dark
# of the belly of the whale (IX), gold dawn light (X-XI and the ending). Pace: slower in I-II and IX, more drive in VII
# and X-XI. Music: Kevin MacLeod (CC BY 4.0), one group of tracks per part of the arc, starting on its chapter card.
# No images, logos or music from the films and books the script alludes to; only public-domain art.
#   python3 src/render.py plan | audio | shots | video OUT
import json, os, re, sys, random, subprocess
FPS = 30; R = ".render"; os.makedirs(R, exist_ok=True)
sh = lambda *a: subprocess.run(a, capture_output=True, text=True)
q = lambda t: round(t * FPS) / FPS
def dur(f): return float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f).stdout)
TITLE = "Act As If"
CARD = 4.6
SHOTS = {1: 7.0, 2: 7.0, 7: 4.8, 9: 7.0, 10: 5.0, 11: 5.0}   # seconds per picture by chapter (default 5.8)
SHOT = 5.8
FADE = 0.6
MUSIC = [(1, ["long-note-two.mp3"]), (3, ["ascending-the-vale.mp3", "dreamer.mp3"]), (7, ["lord-of-the-land.mp3", "healing.mp3"]),
         (9, ["ossuary-air.mp3"]), (10, ["heroic-age.mp3", "bittersweet.mp3", "heroic-age.mp3"])]
MV = 0.40
LUFS = -15
ALIAS = {"ordinary": ["ordinary", "work", "f:alone", "waiting"], "waiting": ["waiting", "f:room", "f:window", "f:alone"],
         "myth": ["myth", "hero", "d:war", "d:empire"], "road": ["road", "f:road", "d:road", "d:alone", "myth"], "hero": ["hero", "myth", "d:war"],
         "burden": ["burden", "work", "hero"], "sage": ["sage", "l:science", "l:writing", "d:sage"], "voice": ["voice", "f:window", "d:faith", "sage"],
         "work": ["work", "l:workshop", "l:loop", "l:calendar"], "kind": ["kind", "f:people", "crowd"], "vanity": ["vanity", "d:empire", "d:mask"],
         "dark": ["dark", "f:night", "f:rain", "d:storm"], "crowd": ["crowd", "d:crowd", "l:people"], "dawn": ["dawn", "f:dawn", "road", "f:road"]}
LIB = {"f": "../feel-nothing", "d": "../delusional", "l": "../think-in-loops-art"}      # pictures already framed for earlier films
def grade(ch):
    if ch <= 2:   # the waiting room: muted, cool
        return "eq=brightness=-0.03:contrast=1.02:saturation=0.45:gamma=0.97,colorbalance=rs=-0.05:bs=0.07:rm=-0.03:bm=0.04:rh=-0.02:bh=0.03"
    if ch <= 6:   # the call: candlelight, old-master warmth
        return "eq=brightness=-0.02:contrast=1.07:saturation=0.85,colorbalance=rs=0.07:gs=0.02:bs=-0.07:rm=0.06:bm=-0.05:rh=0.05:bh=-0.05"
    if ch <= 8:   # the work, and the gilded counterfeit
        return "eq=contrast=1.05:saturation=0.80,colorbalance=rs=0.04:gs=0.03:bs=-0.06:rm=0.05:gm=0.02:bm=-0.06:rh=0.07:gh=0.04:bh=-0.08"
    if ch == 9:   # the belly of the whale
        return "eq=brightness=-0.08:contrast=1.10:saturation=0.50:gamma=0.85,colorbalance=rs=-0.06:bs=0.08:rm=-0.04:bm=0.05"
    return "eq=brightness=0.02:contrast=1.04:saturation=0.90,colorbalance=rs=0.07:gs=0.03:bs=-0.08:rm=0.08:gm=0.03:bm=-0.07:rh=0.08:gh=0.05:bh=-0.08"   # dawn gold
NAMES = {"I", "I'm", "I've", "I'd", "I'll", "Jung", "Carl", "Joseph", "Campbell", "Hero", "Thousand", "Faces", "Hans", "Vaihinger", "Alfred", "Adler",
         "William", "James", "Aristotle", "Nicomachean", "Ethics", "Daryl", "Bem", "Epictetus", "Stoic", "Greek", "Norse", "Hindu", "Buddhist",
         "Native", "American", "African", "German", "Latin", "Tuesday", "Philosophy", "As", "If", "Development", "Personality"}

def pools():
    bad = set(json.load(open("src/rejected-art.json"))) if os.path.exists("src/rejected-art.json") else set()
    P = json.load(open("src/images.json"))
    out = {th: [k for k in v if k not in bad and os.path.exists(img(k))] for th, v in P.items()}
    for p, d in LIB.items():
        if not os.path.exists(f"{d}/src/images.json"): continue
        rej = set()
        for r in ("rejected-art.json", "rejected.json"):
            if os.path.exists(f"{d}/src/{r}"): rej |= set(json.load(open(f"{d}/src/{r}")))
        for th, v in json.load(open(f"{d}/src/images.json")).items():
            out[f"{p}:{th}"] = [f"{p}:{k}" for k in v if k not in rej and f"{p}:{k}" not in bad and os.path.exists(img(f"{p}:{k}"))]
    return out

def img(k):
    if ":" in k: p, kk = k.split(":", 1); return f"{LIB[p]}/assets/photos169/{kk}.jpg"
    return f"assets/photos169/{k}.jpg"

def plan():
    cfg = json.load(open("src/scenes.json"))["scenes"]; PO = pools()
    uses = {k: 0 for v in PO.values() for k in v}; recent = []; rnd = random.Random(9)
    def pick(themes, ch):
        arc = ["waiting", "ordinary"] if ch <= 2 else (["dark"] if ch == 9 else (["dawn", "road"] if ch >= 10 else ["road", "myth", "hero"]))
        for tier in ((["dark"] if ch == 9 else themes), themes + arc, list(PO)):
            pool = [k for th in tier for a in ALIAS.get(th, [th]) for k in PO.get(a, []) if k not in recent]
            if pool: break
        best = min(pool, key=lambda k: (uses[k], rnd.random())); uses[best] += 1; recent.append(best); del recent[:-45]
        return best
    t = 0.6; shots, vo, caps, chaps, swells = [dict(at=0.0, len=0.6, k=None, ch=1)], [], [], [], []
    for s in cfg:
        if s.get("card"):
            chaps.append(dict(at=q(t), end=q(t + CARD), num=s["num"], title=s["title"])); swells.append(q(t))
            shots.append(dict(at=q(t), len=q(CARD), k=None, ch=len(chaps))); t = q(t + CARD); continue
        ch = s["chap"]; vlen = dur(f"assets/vo/{s['id']}.mp3"); ws = json.load(open(f"assets/vo/{s['id']}.words.json"))
        start, end = q(t), q(t + vlen + s["gap"]); vo.append(dict(id=s["id"], at=start, big=s.get("big")))
        prev = shots[-1]
        if prev["k"] and (end - start < 3.5 or prev["len"] < 4.5) and prev["len"] + (end - start) < 11:
            prev["len"] = q(end - prev["at"])                     # short line: the picture before it stays up
        else:
            SH = SHOTS.get(ch, SHOT); n = max(1, round((end - start) / SH)); cuts = [start]
            for i in range(1, n):
                want = start + (end - start) * i / n
                cand = [q(start + w["start"]) for w in ws[1:] if cuts[-1] + 4 < start + w["start"] < end - 4]
                if cand: cuts.append(min(cand, key=lambda x: abs(x - want)))
            cuts.append(end)
            for a, b in zip(cuts, cuts[1:]):
                shots.append(dict(at=a, len=q(b - a), k=pick(s["th"], ch), ch=ch, th=s["th"], move=rnd.choice(["in", "in", "out", "left", "right"])))
        # captions: short phrases (<= 7 words / 40 characters), broken at punctuation, lower case except names
        words = [w["word"] for w in ws]; groups, cur = [], []
        for i, w in enumerate(words):
            cur.append(i)
            if len(cur) >= 7 or len(" ".join(words[j] for j in cur)) > 40 or re.search(r"[.?!:;,]$", w): groups.append(cur); cur = []
        if cur: groups.append(cur)
        for gi, g in enumerate(groups):
            a = start + ws[g[0]]["start"]; b = start + ws[groups[gi + 1][0]]["start"] if gi + 1 < len(groups) else start + ws[g[-1]]["end"] + 0.25
            txt = []
            for j in g:
                w = re.sub(r"[^\w'’\-]", "", words[j])
                if w.capitalize() == w and w not in NAMES: w = w.lower()
                txt.append(w)
            caps.append(dict(at=round(a, 3), end=round(b, 3), text=" ".join(x for x in txt if x), line=s["id"]))
        t = end
    out = []                                                       # no picture stays longer than 11 s
    for s in shots:
        n = int(s["len"] // 11) + 1 if s["k"] else 1
        if n == 1: out.append(s); continue
        for j in range(n):
            a = q(s["at"] + s["len"] * j / n); b = q(s["at"] + s["len"] * (j + 1) / n)
            out.append(dict(s, at=a, len=q(b - a), k=s["k"] if j == 0 else pick(s["th"], s["ch"])))
    shots = out
    shots.append(dict(at=q(t), len=q(5.0), k=None, ch=12)); end_card = dict(at=q(t), end=q(t + 5.0)); film = q(t + 5.0)
    json.dump(dict(film=film, shots=shots, vo=vo, caps=caps, chaps=chaps, swells=swells, end=end_card), open("src/plan.json", "w"), indent=0)
    pics = [s for s in shots if s["k"]]; used = {s["k"] for s in pics}; mm = lambda x: f"{int(x // 60)}:{int(x % 60):02d}"
    print(f"{mm(film)} ({film:.1f}s): {len(pics)} picture shots, {len(used)} pictures, max reuse {max(uses.values())}, "
          f"mean shot {sum(s['len'] for s in pics) / len(pics):.1f}s, longest {max(s['len'] for s in pics):.1f}s, {len(caps)} captions")
    print("chapters: 0:00 opening | " + " | ".join(f"{mm(c['at'])} {c['num']} {c['title']}" for c in chaps))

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
    for gi, (c0, files) in enumerate(MUSIC):                    # each group starts on its chapter card, ends at the next group
        g0 = 0.0 if gi == 0 else cstart[c0] - 1.5
        g1 = P["film"] if gi + 1 == len(MUSIC) else cstart[MUSIC[gi + 1][0]] + 1.5
        t = g0
        for f in files:
            if t >= g1 - 8: break
            x = load(f"assets/music/{f}")[: int(min(dur(f"assets/music/{f}") - 1.0, g1 - t) * SR)].copy()
            fi = int((2.5 if t == 0 else 3.0) * SR); fo = int(min(X, len(x) / SR / 3) * SR)
            x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
            i = int(t * SR); music[i:i + len(x)] += x[:N - i]; t += len(x) / SR - X
    sfx = np.zeros(N, np.float32); sw = load("assets/sfx/swell.mp3") * 0.25
    for a in P["swells"]:
        i = max(0, int((a - 0.3) * SR)); sfx[i:i + len(sw)] += sw[:N - i]
    mix = voice + music * MV + sfx
    (np.clip(mix, -1, 1) * 32767).astype(np.int16).tofile(f"{R}/sound.raw")
    m = sh("ffmpeg", "-v", "info", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", f"{R}/sound.raw", "-af", f"loudnorm=I={LUFS}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-").stderr
    j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
    ln = (f"loudnorm=I={LUFS}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    sh("ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", f"{R}/sound.raw", "-af", ln, "-ar", str(SR), f"{R}/sound.wav"); os.remove(f"{R}/sound.raw")
    print("sound.wav", round(N / SR, 1), "s, measured", j["input_i"], "LUFS before")

def shots():
    P = json.load(open("src/plan.json")); os.makedirs(f"{R}/shots", exist_ok=True); lst = []
    for i, s in enumerate(P["shots"]):
        f = f"{R}/shots/{i:05d}.mp4"; lst.append(f"file '{os.path.abspath(f)}'")
        if os.path.exists(f): continue
        n = round(s["len"] * FPS)
        if s["k"] is None:
            a = ["-f", "lavfi", "-i", f"color=black:s=1920x1080:r={FPS}", "-frames:v", str(n)]
        else:
            Z = 0.05; m = s["move"]
            z = {"in": f"1+{Z}*on/{n}", "out": f"{1 + Z}-{Z}*on/{n}"}.get(m, f"{1 + Z * 0.8}")
            x = {"left": f"(iw-iw/zoom)*(1-on/{n})", "right": f"(iw-iw/zoom)*on/{n}"}.get(m, "(iw-iw/zoom)/2")
            fo = max(0, s["len"] - FADE)
            a = ["-i", img(s["k"]), "-vf", f"scale=2880:1620:flags=lanczos,{grade(s['ch'])},"
                 f"zoompan=z='{z}':x='{x}':y='(ih-ih/zoom)/2':d={n}:s=1920x1080:fps={FPS},"
                 f"fade=in:st=0:d={FADE},fade=out:st={fo:.3f}:d={FADE},format=yuv420p", "-frames:v", str(n)]
        r = sh("ffmpeg", "-y", "-v", "error", *a, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), f)
        if r.returncode: raise SystemExit(f"shot {i}: {r.stderr[-400:]}")
        if i % 50 == 0: print(i, flush=True)
    open(f"{R}/shots.txt", "w").write("\n".join(lst) + "\n")
    print(len(lst), "shots")

def ass():
    P = json.load(open("src/plan.json"))
    ts = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
    out = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           "Style: Cap,EB Garamond,60,&H00FFFFFF,&H00FFFFFF,&HA0000000,&H50000000,0,0,0,0,100,100,0.3,0,1,1.4,2.5,5,200,200,0,1",
           "Style: Acc,Pinyon Script,190,&H00FFFFFF,&H00FFFFFF,&HA0000000,&H64000000,0,0,0,0,100,100,0,0,1,1,3,5,100,100,0,1",
           "Style: Num,Bodoni Moda,120,&H00C0DCE9,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,40,40,0,1",
           "Style: Title,Bodoni Moda,32,&H00C0DCE9,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,13,0,1,0,0,5,300,300,0,1",
           "Style: End,Bodoni Moda,46,&H00C0DCE9,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,6,0,1,0,0,5,40,40,0,1", "",
           "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    big = {v["id"]: v.get("big") for v in P["vo"]}; done = set()
    for c in P["caps"]:
        b = big.get(c["line"]); low = " " + c["text"].lower() + " "
        if b and c["line"] not in done and f" {b.lower()} " in low:
            done.add(c["line"])
            out.append(f"Dialogue: 1,{ts(c['at'])},{ts(c['end'] + 0.4)},Acc,,0,0,0,,{{\\pos(960,450)\\fad(300,400)}}{b.lower()}")
            out.append(f"Dialogue: 0,{ts(c['at'])},{ts(c['end'])},Cap,,0,0,0,,{{\\pos(960,640)\\fs50\\fad(150,150)}}{c['text']}")
        else:
            out.append(f"Dialogue: 0,{ts(c['at'])},{ts(c['end'])},Cap,,0,0,0,,{{\\fad(150,150)}}{c['text']}")
    for c in P["chaps"]:
        out.append(f"Dialogue: 1,{ts(c['at'] + 0.3)},{ts(c['end'] - 0.2)},Num,,0,0,0,,{{\\pos(960,470)\\fad(500,400)}}{c['num']}")
        out.append(f"Dialogue: 1,{ts(c['at'] + 0.3)},{ts(c['end'] - 0.2)},Title,,0,0,0,,{{\\pos(960,620)\\fad(500,400)}}{c['title'].upper()}")
    e = P["end"]; out.append(f"Dialogue: 1,{ts(e['at'] + 0.4)},{ts(e['end'] - 0.4)},End,,0,0,0,,{{\\pos(960,540)\\fad(700,700)}}{TITLE.upper()}")
    open(f"{R}/captions.ass", "w").write("\n".join(out) + "\n")

def tvframe():
    import numpy as np; from PIL import Image, ImageDraw, ImageFilter
    W, H, RAD = 1920, 1080, 72
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, W - 1, H - 1], RAD, fill=255)
    inside = np.asarray(m, np.float32) / 255
    rim = np.asarray(m.filter(ImageFilter.GaussianBlur(45)), np.float32) / 255
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (0.75 * W / 2)) ** 2 + ((yy - H / 2) / (0.70 * H / 2)) ** 2)
    vig = np.clip((d - 0.6) / 0.4, 0, 1) * 0.34
    a = 1 - inside * (1 - np.maximum((1 - rim) * 0.7, vig))
    rgba = np.zeros((H, W, 4), np.uint8); rgba[..., 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(f"{R}/tv.png")

def video(out):
    ass(); tvframe(); fonts = os.path.abspath("fonts")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-stats", "-f", "concat", "-safe", "0", "-i", f"{R}/shots.txt", "-i", f"{R}/sound.wav",
        "-loop", "1", "-i", f"{R}/tv.png",
        "-filter_complex", f"[0:v]noise=alls=8:allf=t+u[g];[g][2:v]overlay=shortest=1[f];[f]subtitles={R}/captions.ass:fontsdir={fonts}[v]",
        "-map", "[v]", "-map", "1:a", "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "21", "-maxrate", "2000k", "-bufsize", "4000k",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out])
    if r.returncode: raise SystemExit("video failed")

if __name__ == "__main__":
    {"plan": plan, "audio": audio, "shots": shots, "ass": ass, "tv": tvframe}.get(sys.argv[1], lambda: video(sys.argv[2]))()
