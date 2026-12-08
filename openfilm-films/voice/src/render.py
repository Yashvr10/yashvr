# Renders video 16 "The Voice in Your Head Isn't You" locally from src/plan.json (flow style, _styles/flow/STYLE.md).
#   python3 src/render.py RAW_DIR [steps]   steps: clips cards subs audio video (default: all, in order)
# clips  : the owner's clip stretches and the speech clips (_clips16/src/clips.py export) -> .render/clips/<k>-b.mp4;
#          the data graphics, rounded like the clips -> .render/clips/g-<id>.mp4
# cards  : the numbered list cards (white rounded card, italic number + bold title) -> .render/clips/card-<n>.mp4
# subs   : .render/subs.ass: captions on every line building word by word (heavy lower-case Inter, white / near-black /
#          acid yellow #F6FD00 accents, placed around the frame), "partN. title." chapter labels
# audio  : .render/mix.wav: narration, speech clips (own sound), the music bed (continuous, crossfades, about 20 dB
#          under the voice, low under the speech clips), soft whooshes on the graphics; -15 LUFS
# video  : .render/master.mp4 (1080p) and video/<slug>-720p.mp4
import json, os, re, subprocess, sys, hashlib
import numpy as np
RAW = sys.argv[1]; STEPS = sys.argv[2:] or ["clips", "cards", "subs", "audio", "video"]
UPTO = float(os.environ.get("UPTO", "0"))                # test renders: only the first UPTO seconds
P = json.load(open("src/plan.json")); END = P["end"]; FPS = P["fps"]
R = ".render"; C = f"{R}/clips"; os.makedirs(C, exist_ok=True)
CL = os.path.abspath("../_clips16/src/clips.py")
def sh(*a, **k): return subprocess.run(list(a), check=True, **k)
# ---------------------------------------------------------------- clips
if "clips" in STEPS:
    uses = dict(P["uses"]); uses.update({i["clip"]: [i["a"], i["b"]] for i in P["items"] if i["kind"] == "speech"})
    json.dump(uses, open(f"{R}/uses.json", "w")); json.dump(dict(slow=P["slow"]), open(f"{R}/slow.json", "w"))
    sh("python3", CL, "export", RAW, f"{R}/uses.json", C, f"{R}/slow.json")
    mk = f"{C}/.mask-1792x1008.png"
    for g in sorted(set(i["g"] for i in P["items"] if i["kind"] == "graphic")):
        sh("ffmpeg", "-v", "error", "-y", "-i", f"assets/graphics/{g}.mp4", "-i", mk, "-filter_complex",
           "[0:v]scale=1792:1008:flags=lanczos,setsar=1,fps=30,pad=1920:1080:(ow-iw)/2:(oh-ih)/2[p];[p][1:v]overlay=0:0,format=yuv420p",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", f"{C}/g-{g}.mp4")
    print("clips done")
# ---------------------------------------------------------------- cards
def card_name(t): return "card-" + re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
if "cards" in STEPS:
    from PIL import Image, ImageDraw, ImageFont
    It = ImageFont.truetype("fonts/InterDisplay-MediumItalic.otf", 76); Bd = ImageFont.truetype("fonts/Inter-ExtraBold.otf", 66)
    for i in [i for i in P["items"] if i["kind"] == "list"]:
        im = Image.new("RGB", (1920, 1080), (11, 11, 12)); d = ImageDraw.Draw(im)
        S4 = Image.new("L", (1920 * 4, 1080 * 4), 0)
        ImageDraw.Draw(S4).rounded_rectangle([64 * 4, 36 * 4, (64 + 1792) * 4 - 1, (36 + 1008) * 4 - 1], 40 * 4, fill=255)
        im.paste((255, 255, 255), (0, 0), S4.resize((1920, 1080), Image.LANCZOS))
        def tight(txt, font, y):                               # tracked tight, like the caption font (-3 %)
            ws = [font.getlength(ch) for ch in txt]; sp = -0.03 * font.size; w = sum(ws) + sp * (len(txt) - 1); x = 960 - w / 2
            for ch, cw in zip(txt, ws): d.text((x, y), ch, font=font, fill=(17, 17, 17), anchor="ls"); x += cw + sp
        tight(i["title"], It, 520); tight(i["sub"], Bd, 610)
        png = f"{C}/{card_name(i['title'])}.png"; im.save(png)
        sh("ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", str(i["len"] + 0.1), "-i", png, "-vf", "format=yuv420p",
           "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-tune", "stillimage", f"{C}/{card_name(i['title'])}.mp4")
    print("cards done")
# ---------------------------------------------------------------- subtitles
def ts(t): t = max(0, t); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
YEL, WHT, BLK, RED = "&H0000FDF6&", "&H00FFFFFF&", "&H00111111&", "&H001A1AE8&"
def phrases(words):
    """caption phrases as in the reference: break at punctuation, at most 5 words, no one-word tails"""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w); end = re.search(r"[.,?!;:]$", w["w"])
        if end or len(cur) >= 5:
            out.append(cur); cur = []
    if cur:
        if len(cur) == 1 and out and len(out[-1]) < 6 and not re.search(r"[.?!]$", out[-1][-1]["w"]): out[-1] += cur
        else: out.append(cur)
    return out
def clean(t):
    t = t.lower().replace("’", "'").replace("“", "").replace("”", "").replace('"', "")
    t = re.sub(r"[.,;:]", "", t); t = re.sub(r"\s+", " ", t).strip()
    return t
def wrap(t, size):                       # the reference keeps a phrase on one line; two tight lines only when very long
    if len(t) * size * 0.47 <= 1500: return t
    ws = t.split(" "); best = min(range(1, len(ws)), key=lambda k: abs(len(" ".join(ws[:k])) - len(" ".join(ws[k:]))))
    return " ".join(ws[:best]) + "\\N" + " ".join(ws[best:])
# where the reference puts captions: mostly centred (middle, upper third, lower third), sometimes upper-left / left
POS = [(5, 960, 540), (8, 960, 150), (5, 960, 540), (2, 960, 930), (7, 110, 140), (5, 960, 330), (4, 110, 540), (5, 960, 760)]
REDW = re.compile(r"\b(no|not|don't|never|can't|won't|didn't|isn't|stop|worse|fraud|freeze|wasted|stupid|cruellest)\b")
_lum = {}
def lum_at(t, al, x, y):
    """brightness of the picture where the caption sits (0-255): black text on light pictures, as in the reference"""
    pic = next((p for p in P["pics"] if p["at"] <= t < p["at"] + p["len"]), None)
    if not pic: return 20
    if "card" in pic: return 250
    f = f"{C}/g-{pic['graphic']}.mp4" if "graphic" in pic else f"{C}/{pic['clip']}-b.mp4"
    off = (t - pic["at"]) + (pic.get("off", 0.0) if "clip" in pic else 0.0)
    key = (f, round(off, 1))
    if key not in _lum:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{off:.2f}", "-i", f, "-frames:v", "1", "-vf", "scale=96:54", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        _lum[key] = np.frombuffer(r, np.uint8).reshape(54, 96) if len(r) == 96 * 54 else np.zeros((54, 96), np.uint8)
    a = _lum[key]; cy = int(y / 20); cx = int(x / 20)
    y0, y1 = {8: (cy, cy + 6), 2: (cy - 6, cy)}.get(al, (cy - 3, cy + 3)) if al in (2, 5, 8) else ((cy, cy + 6) if al == 7 else (cy - 3, cy + 3))
    x0, x1 = (cx - 25, cx + 25) if al in (2, 5, 8) else (cx, cx + 45)
    return float(a[max(0, y0):max(1, y1), max(0, x0):max(1, x1)].mean())
if "subs" in STEPS:
    ev = []
    items = P["items"]; pics = P["pics"]
    gfx = [(g["at"], g["at"] + g["len"], g["g"]) for g in items if g["kind"] == "graphic"]
    cards = [(c["at"], c["at"] + c["len"]) for c in items if c["kind"] == "list"]
    parts = [(p["at"], p["at"] + p["len"]) for p in items if p["kind"] == "part"]
    n = 0; last = None
    for it in [i for i in items if i["kind"] == "line"]:
        if not os.path.exists(f"assets/vo/{it['id']}.words.json"): print("no words yet:", it["id"]); continue
        W = json.load(open(f"assets/vo/{it['id']}.words.json"))
        words = [dict(w=w["word"], s=it["at"] + w["start"], e=it["at"] + w["end"]) for w in W]
        ph = phrases(words)
        for k, p in enumerate(ph):
            a = p[0]["s"]; b = ph[k + 1][0]["s"] if k + 1 < len(ph) else p[-1]["e"] + 0.25
            if any(c0 - 0.05 <= a < c1 for c0, c1 in cards): continue            # the list card says it
            text = clean(" ".join(w["w"] for w in p)); n += 1
            accp = clean(it["acc"]) if it.get("acc") else ""
            is_acc = bool(accp) and (accp in text or text in accp)
            g = next((g for g0, g1, g in gfx if g0 - 0.05 <= a < g1), None)
            h = int(hashlib.md5((it["id"] + str(k)).encode()).hexdigest(), 16)
            size = 100 if len(p) <= 3 else (92 if len(text) <= 26 else 82)
            if g:                                                               # over a graphic: low centre, dark text
                al, x, y = 2, 960, 1000; size = 64
            else:
                al, x, y = POS[h % len(POS)]
                if (al, x, y) == last: al, x, y = POS[(h + 3) % len(POS)]
                if any(p0 - 0.05 <= a < p1 for p0, p1 in parts): al, x, y = 2, 960, 930     # the chapter label holds the middle
            last = (al, x, y)
            if len(text) > 18 and h % 23 == 0 and not g: size = 64                # now and then a small aside line
            light = lum_at((a + b) / 2, al, x, y) > 150
            red = bool(REDW.search(text)) and h % 4 == 0 and not is_acc
            col = YEL if is_acc or (n % 5 == 0 and len(p) >= 2 and not light) else (RED if red else (BLK if light else WHT))
            if col == YEL and light: col = BLK
            under = None                                                       # one underlined key word, sometimes
            if is_acc or h % 7 == 0:
                cand = [i for i, w in enumerate(p) if len(clean(w["w"])) >= 6]
                if cand: under = cand[h % len(cand)]
            for i, w in enumerate(p):                                           # build word by word, hard cuts
                s0 = w["s"]; e0 = p[i + 1]["s"] if i + 1 < len(p) else b
                ws = [clean(v["w"]) for v in p[:i + 1]]
                if not "".join(ws): continue
                if under is not None and under <= i:
                    ws[under] = "{\\u1}" + ws[under] + "{\\u0}"
                shown = wrap(" ".join(x_ for x_ in ws if x_), size)
                ev.append(f"Dialogue: 0,{ts(s0)},{ts(e0)},Cap,,0,0,0,,{{\\an{al}\\pos({x},{y})\\fs{size}\\c{col}}}{shown}")
    for p in [i for i in items if i["kind"] == "part"]:
        light = lum_at(p["at"] + 1.0, 5, 960, 540) > 150
        ev.append(f"Dialogue: 1,{ts(p['at'])},{ts(p['at'] + p['len'])},Part,,0,0,0,,{{\\an5\\pos(960,540)\\c{BLK if light else WHT}}}part{p['num']}. {p['title']}.")
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,-4,0,1,0,0,5,0,0,0,1
Style: Part,Inter Display,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,-3,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open(f"{R}/subs.ass", "w").write(head + "\n".join(ev) + "\n"); print(len(ev), "caption events")
# ---------------------------------------------------------------- audio
SR = 48000
def decode(f, a=None, b=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(a), "-to", str(b)] if a is not None else []) + ["-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).reshape(-1, 2)
def lufs_arr(x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", f"{R}/_t.wav"], input=x.astype(np.float32).tobytes(), check=True)
    e = subprocess.run(["ffmpeg", "-i", f"{R}/_t.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
def gain(x, target): return x * 10 ** ((target - lufs_arr(x)) / 20)
if "audio" in STEPS:
    N = int((END + 0.5) * SR); vo = np.zeros((N, 2), np.float32); spc = np.zeros((N, 2), np.float32)
    for it in P["items"]:
        if it["kind"] == "line" and os.path.exists(f"assets/vo/{it['id']}.mp3"):
            x = decode(f"assets/vo/{it['id']}.mp3"); i = int(it["at"] * SR); vo[i:i + len(x)] += x[:N - i]
    vo = gain(vo, -17.0)
    voice_env = np.zeros(N, np.float32)                     # where the narration or a speech clip sounds (for the bed level)
    for it in P["items"]:
        if it["kind"] == "speech":
            x = decode(f"{RAW}/{it['clip']}.mp4", it["a"], it["b"]); x = gain(x, -17.0)
            n = int(0.03 * SR); x[:n] *= np.linspace(0, 1, n)[:, None]; x[-n:] *= np.linspace(1, 0, n)[:, None]
            i = int(it["at"] * SR); spc[i:i + len(x)] += x[:N - i]
    # the bed: continuous, each track trimmed to its span, 2 s crossfades; -37 LUFS under the voice, -33 in the pauses
    bed = np.zeros((N, 2), np.float32)
    for m in P["music"]:
        a, b = m["at"], min(m["end"], END + 0.5); L = b - a
        x = decode(f"assets/music/{m['name']}.mp3", 0, L + 0.1)[: int(L * SR)]
        x = gain(x, -38.0)
        f = int(2.0 * SR)
        if m is not P["music"][0]: x[:f] *= np.sqrt(np.linspace(0, 1, f))[:, None]
        if m is not P["music"][-1]: x[-f:] *= np.sqrt(np.linspace(1, 0, f))[:, None]
        else: x[-int(3 * SR):] *= np.linspace(1, 0, int(3 * SR))[:, None]
        i = int(a * SR); bed[i:i + len(x)] += x[:N - i]
    # duck: a touch lower under speech clips (they carry their own sound), a little up where nothing is said
    talk = (np.abs(vo).max(1) > 0.01) | (np.abs(spc).max(1) > 0.01)
    k = int(0.35 * SR); act = np.convolve(talk.astype(np.float32), np.ones(k) / k, "same") > 0.02
    lvl = np.where(act, 1.0, 1.6).astype(np.float32)
    sp_mask = np.zeros(N, bool)
    for it in P["items"]:
        if it["kind"] == "speech": sp_mask[int(it["at"] * SR): int((it["at"] + it["len"]) * SR)] = True
    lvl = np.where(sp_mask, 0.8, lvl)
    sm = int(0.25 * SR); lvl = np.convolve(lvl, np.ones(sm) / sm, "same")
    bed *= lvl[:, None]
    sfx = np.zeros((N, 2), np.float32)
    for g in [i for i in P["items"] if i["kind"] in ("graphic",)]:
        x = decode("assets/sfx/whoosh-short.mp3"); x = gain(x, -30.0); i = max(0, int((g["at"] - 0.15) * SR)); sfx[i:i + len(x)] += x[:N - i]
    mix = vo + spc + bed + sfx
    L = lufs_arr(mix); mix *= 10 ** ((-15.0 - L) / 20)
    # a brick-wall limiter catches the few peaks, so the whole mix stays at -15 LUFS (true peak under -1 dB)
    # the limiter takes some loudness off: measure the result and correct the gain (two or three passes)
    g = 0.0
    for _ in range(4):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                        f"volume={g:.2f}dB,alimiter=limit=0.84:attack=2:release=50:level=false", "-c:a", "pcm_s16le", f"{R}/mix.wav"],
                       input=mix.astype(np.float32).tobytes(), check=True)
        e = subprocess.run(["ffmpeg", "-i", f"{R}/mix.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        got = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); print("limited mix", got, "LUFS at", round(g, 2), "dB")
        if abs(got + 15.0) < 0.2: break
        g += -15.0 - got
    v, bd = lufs_arr(vo), lufs_arr(bed); print("mix", round(lufs_arr(mix), 1), "LUFS; voice", v, "bed", bd, "-> bed", round(v - bd, 1), "dB under")
# ---------------------------------------------------------------- video
if "video" in STEPS:
    pics = sorted(P["pics"], key=lambda p: p["at"])
    ins, idx, fl = [], {}, []
    def inp(f):
        if f not in idx: idx[f] = len(ins); ins.append(f)
        return idx[f]
    # frame-exact: every boundary is rounded on the timeline once, so cuts never drift against the sound and captions
    FR = lambda t: int(round(t * FPS))
    segs, cur = [], 0
    for p in pics:
        f0, f1 = FR(p["at"]), FR(p["at"] + p["len"])
        if f0 > cur: segs.append(("bg", 0, f0 - cur)); cur = f0
        f0 = max(f0, cur)
        if f1 <= f0: continue
        if "graphic" in p: f = f"{C}/g-{p['graphic']}.mp4"; off = 0
        elif "card" in p: f = f"{C}/{card_name(p['card'])}.mp4"; off = 0
        else: f = f"{C}/{p['clip']}-b.mp4"; off = FR(p.get("off", 0.0))
        segs.append((f, off, f1 - f0)); cur = f1
    if FR(END) > cur: segs.append(("bg", 0, FR(END) - cur))
    parts = []
    for n, (f, off, L) in enumerate(segs):
        if f == "bg": fl.append(f"color=c=0x0b0b0c:s=1920x1080:r=30:d={L / FPS:.4f},format=yuv420p,trim=end_frame={L}[s{n}]")
        else:
            i = inp(f)
            fl.append(f"[{i}:v]fps=30,trim=start_frame={off}:end_frame={off + L},setpts=PTS-STARTPTS,format=yuv420p,setsar=1,"
                      f"tpad=stop_mode=clone:stop={L},trim=end_frame={L}[s{n}]")
        parts.append(f"[s{n}]")
    # split inputs used more than once (a clip resumes after a speech clip / graphic / card)
    cnt = {}
    for k in range(len(fl)):
        m = re.match(r"\[(\d+):v\]", fl[k])
        if m: cnt[m.group(1)] = cnt.get(m.group(1), 0) + 1
    pre = []
    for i, c in cnt.items():
        if c > 1: pre.append(f"[{i}:v]split={c}" + "".join(f"[i{i}_{q}]" for q in range(c)))
    used = {}
    for k in range(len(fl)):
        m = re.match(r"\[(\d+):v\]", fl[k])
        if m and cnt[m.group(1)] > 1:
            q = used.get(m.group(1), 0); used[m.group(1)] = q + 1; fl[k] = f"[i{m.group(1)}_{q}]" + fl[k][len(m.group(0)):]
    graph = ";".join(pre + fl) + ";" + "".join(parts) + f"concat=n={len(parts)}:v=1:a=0[v0];[v0]subtitles={R}/subs.ass:fontsdir=fonts[v]"
    open(f"{R}/graph.txt", "w").write(graph)
    args = ["ffmpeg", "-v", "error", "-y"]
    for f in ins: args += ["-i", f]
    args += ["-i", f"{R}/mix.wav", "-filter_complex_script", f"{R}/graph.txt", "-map", "[v]", "-map", f"{len(ins)}:a",
             "-t", f"{UPTO or END:.3f}", "-c:v", "libx264", "-crf", "20", "-maxrate", "7M", "-bufsize", "14M", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30",
             "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", f"{R}/test.mp4" if UPTO else f"{R}/master.mp4"]
    sh(*args); print("master done")
