# Renders video 22 "How to Lock In When You Feel Nothing" from src/plan.json.
# Look: halftone grade (_styles/halftone), full frame, hard cuts and push-ins; captions in the "dusk" style
# (_styles/dusk/STYLE.md, dusk.py); sound effects per _styles/sfx/SFX.md (sfx.py); continuous MacLeod bed ~20 dB under the voice.
#   python3 src/render.py RAW_DIR [steps]   steps: clips cards subs audio video (default: all, in order)
# clips : clip stretches (_clips22/src/clips.py export) -> .render/clips/<k>-b.mp4; graphics -> .render/clips/g-<id>.mp4
# cards : the four step cards, dusk style (Bodoni italic "step n." over an amber Inter Display line) -> card-*.mp4
# subs  : .render/subs.ass (dusk.ass): phrases build word by word, left-anchored on the free side of each shot
# audio : .render/mix.wav: narration, bed, sound effects; -15 LUFS
# video : .render/master.mp4: halftone dot screen over the picture, the picture inset with rounded corners on a dark ground
#         (owner, 2026-12-21), then the captions (crisp, no blur); no flashes
import json, os, re, subprocess, sys
import numpy as np
RAW = sys.argv[1]; STEPS = sys.argv[2:] or ["clips", "cards", "subs", "audio", "video"]
UPTO = float(os.environ.get("UPTO", "0"))
P = json.load(open("src/plan.json")); END = P["end"]; FPS = P["fps"]
R = ".render"; C = f"{R}/clips"; os.makedirs(C, exist_ok=True)
CL = os.path.abspath("../_clips22/src/clips.py")
STY = os.path.abspath("../_styles"); sys.path.insert(0, f"{STY}/dusk"); sys.path.insert(0, f"{STY}/sfx")
import dusk, sfx
FONTS = f"{STY}/dusk/fonts"
KEYS = ["nothing", "flat", "someday", "spark", "move", "decision"]
def sh(*a, **k): return subprocess.run(list(a), check=True, **k)
pics = sorted(P["pics"], key=lambda p: p["at"])
# ---------------------------------------------------------------- clips
if "clips" in STEPS:
    json.dump(P["uses"], open(f"{R}/uses.json", "w")); json.dump(dict(slow=P["slow"]), open(f"{R}/slow.json", "w"))
    sh("python3", CL, "export", RAW, f"{R}/uses.json", C, f"{R}/slow.json")
    for g in sorted(set(i["g"] for i in P["items"] if i["kind"] == "graphic")):
        sh("ffmpeg", "-v", "error", "-y", "-i", f"assets/graphics/{g}.mp4", "-vf", "scale=1920:1080:flags=lanczos,setsar=1,fps=30,format=yuv420p",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", f"{C}/g-{g}.mp4")
    print("clips done")
# ---------------------------------------------------------------- cards
def card_name(t): return "card-" + re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
if "cards" in STEPS:
    from PIL import Image, ImageDraw, ImageFont
    Se = ImageFont.truetype(f"{FONTS}/BodoniModa-Italic.ttf", 150); Sa = ImageFont.truetype(f"{FONTS}/InterDisplay-Bold.otf", 78)
    for i in [i for i in P["items"] if i["kind"] == "list"]:
        im = Image.new("RGB", (1920, 1080), (14, 12, 11)); d = ImageDraw.Draw(im)
        d.text((960, 500), i["title"].lower(), font=Se, fill=(251, 246, 244), anchor="ms")
        # the sub line in the sunset amber gradient (#FACC88 at the top -> #EAA664 at the bottom)
        m = Image.new("L", (1920, 1080), 0); ImageDraw.Draw(m).text((960, 620), i["sub"].lower(), font=Sa, fill=255, anchor="ms")
        gr = np.zeros((1080, 1920, 3), np.uint8); top, bot = np.array([250, 204, 136]), np.array([234, 166, 100])
        y0, y1 = 560, 640; f = np.clip((np.arange(1080) - y0) / (y1 - y0), 0, 1)[:, None]
        gr[:] = (top * (1 - f) + bot * f).astype(np.uint8)[:, None, :]
        im.paste(Image.fromarray(gr), (0, 0), m)
        png = f"{C}/{card_name(i['title'])}.png"; im.save(png)
        sh("ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", str(i["len"] + 0.1), "-i", png, "-vf", "format=yuv420p",
           "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-tune", "stillimage", f"{C}/{card_name(i['title'])}.mp4")
    print("cards done")
# ---------------------------------------------------------------- subtitles
def lines():
    return [{"at": i["at"], "text": i["text"], "acc": bool(i.get("acc")), "words": json.load(open(f"assets/vo/{i['id']}.words.json"))}
            for i in P["items"] if i["kind"] == "line"]
if "subs" in STEPS:
    sides = []
    for n, p in enumerate(pics):
        if "clip" not in p: sides.append((p["at"], p["at"] + p["len"], "C")); continue
        png = f"{R}/side-{n}.png"
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{p.get('off', 0) + p['len'] / 2:.3f}", "-i", f"{C}/{p['clip']}-b.mp4", "-frames:v", "1", png)
        sides.append((p["at"], p["at"] + p["len"], dusk.free_side(png)))
    json.dump(sides, open(f"{R}/sides.json", "w"))
    spot = lambda t: next((s for a, b, s in sides if a <= t < b), "C")
    holes = [(g["at"] - 0.05, g["at"] + g["len"]) for g in P["items"] if g["kind"] in ("graphic", "list")]
    open(f"{R}/subs.ass", "w").write(dusk.ass(lines(), spot, 0.0, holes, KEYS)); print("subs done")
# ---------------------------------------------------------------- audio
SR = 48000
def decode(f, a=None, b=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(a), "-to", str(b)] if a is not None else []) + ["-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).reshape(-1, 2).copy()
def lufs_arr(x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", f"{R}/_t.wav"], input=x.astype(np.float32).tobytes(), check=True)
    e = subprocess.run(["ffmpeg", "-i", f"{R}/_t.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
def gain(x, target): return x * 10 ** ((target - lufs_arr(x)) / 20)
def sfx_events():
    # whooshes on the faster cuts: chapter changes and every third change between two short shots
    chap = [i["at"] for i in P["items"] if i["kind"] == "part" and i["at"] > 1]
    fast = []
    for k in range(1, len(pics)):
        a, b = pics[k - 1], pics[k]
        if "clip" in a and "clip" in b and a["clip"] != b["clip"] and min(a["len"], b["len"]) < 3.0: fast.append(b["at"])
    cuts = [min((p["at"] for p in pics), key=lambda t: abs(t - c)) for c in chap] + fast[::3]
    keyt = []
    for L in lines():
        for w in L["words"]:
            if dusk.clean(w["word"]).lower().strip("?") in KEYS: keyt.append(L["at"] + w["start"])
    ev = sfx.events(P, cuts, keyt, FPS)
    # the ch 2 care note (depression, seeing a doctor) stays calm: no effects from just before it to just after it
    cl = [i for i in P["items"] if i["kind"] == "line" and i.get("scene") == "care"]
    c0, c1 = cl[0]["at"] - 1.0, cl[-1]["at"] + cl[-1]["len"] + 1.0
    ev = [e for e in ev if not (c0 <= e[0] <= c1)]
    sw = next((p for p in pics if p.get("clip") == "x09"), None)          # water on screen: the river rapids
    if sw and all(abs(sw["at"] - t) >= sfx.GAP for t, _ in ev): ev.append((sw["at"] + 0.3, "splash"))
    return sorted(ev)
if "audio" in STEPS:
    N = int((END + 0.5) * SR); vo = np.zeros((N, 2), np.float32)
    for it in P["items"]:
        if it["kind"] == "line":
            x = decode(f"assets/vo/{it['id']}.mp3"); i = int(it["at"] * SR); vo[i:i + len(x)] += x[:N - i]
    vo = gain(vo, -17.0)
    bed = np.zeros((N, 2), np.float32)
    for m in P["music"]:
        a, b = m["at"], min(m["end"], END + 0.5); L = b - a
        x = decode(f"assets/music/{m['name']}.mp3", 0, L + 0.1)[: int(L * SR)]
        x = gain(x, -38.0); f = int(2.0 * SR)
        if m is not P["music"][0]: x[:f] *= np.sqrt(np.linspace(0, 1, f))[:, None]
        if m is not P["music"][-1]: x[-f:] *= np.sqrt(np.linspace(1, 0, f))[:, None]
        else: x[-int(3 * SR):] *= np.linspace(1, 0, int(3 * SR))[:, None]
        i = int(a * SR); bed[i:i + len(x)] += x[:N - i]
    talk = np.abs(vo).max(1) > 0.01
    k = int(0.35 * SR); act = np.convolve(talk.astype(np.float32), np.ones(k) / k, "same") > 0.02
    lvl = np.where(act, 1.0, 1.6).astype(np.float32)
    sm = int(0.25 * SR); lvl = np.convolve(lvl, np.ones(sm) / sm, "same")
    ev = sfx_events(); json.dump(ev, open(f"{R}/sfx.json", "w")); print(len(ev), "sound effects:", {k: sum(1 for _, j in ev if j == k) for _, k in ev})
    fx, dips = sfx.render(ev, N, SR, decode, gain)
    bed *= (lvl * dips)[:, None]
    mix = vo + bed + fx
    L = lufs_arr(mix); mix *= 10 ** ((-15.0 - L) / 20)
    g = 0.0
    for _ in range(4):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                        f"volume={g:.2f}dB,alimiter=limit=0.84:attack=2:release=50:level=false", "-c:a", "pcm_s16le", f"{R}/mix.wav"],
                       input=mix.astype(np.float32).tobytes(), check=True)
        e = subprocess.run(["ffmpeg", "-i", f"{R}/mix.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        got = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); print("limited mix", got, "LUFS at", round(g, 2), "dB")
        if abs(got + 15.0) < 0.2: break
        g += -15.0 - got
    v, bd = lufs_arr(vo), lufs_arr(bed); print("voice", v, "bed", bd, "-> bed", round(v - bd, 1), "dB under")
# ---------------------------------------------------------------- video
if "video" in STEPS:
    ins, idx, fl = [], {}, []
    def inp(f):
        if f not in idx: idx[f] = len(ins); ins.append(f)
        return idx[f]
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
        if f == "bg": fl.append(f"color=c=0x0e0c0b:s=1920x1080:r=30:d={L / FPS:.4f},format=yuv420p,trim=end_frame={L}[s{n}]")
        else:
            i = inp(f)
            fl.append(f"[{i}:v]fps=30,trim=start_frame={off}:end_frame={off + L},setpts=PTS-STARTPTS,format=yuv420p,setsar=1,"
                      f"tpad=stop_mode=clone:stop={L},trim=end_frame={L}[s{n}]")
        parts.append(f"[s{n}]")
    cnt = {}
    for k in range(len(fl)):
        m = re.match(r"\[(\d+):v\]", fl[k])
        if m: cnt[m.group(1)] = cnt.get(m.group(1), 0) + 1
    pre, used = [], {}
    for i, c in cnt.items():
        if c > 1: pre.append(f"[{i}:v]split={c}" + "".join(f"[i{i}_{q}]" for q in range(c)))
    for k in range(len(fl)):
        m = re.match(r"\[(\d+):v\]", fl[k])
        if m and cnt[m.group(1)] > 1:
            q = used.get(m.group(1), 0); used[m.group(1)] = q + 1; fl[k] = f"[i{m.group(1)}_{q}]" + fl[k][len(m.group(0)):]
    HT = f"{STY}/halftone/halftone.png"
    # rounded corners (owner, 2026-12-21): the picture inset slightly in the frame, rounded, on a dark ground; captions on top
    RW, RH, RR, BG = 1792, 1008, 40, (11, 11, 12)
    MK = f"{R}/round-mask.png"
    if not os.path.exists(MK):
        from PIL import Image, ImageDraw
        m = Image.new("RGBA", (1920, 1080), BG + (255,)); hole = Image.new("L", (1920 * 4, 1080 * 4), 0)
        x0, y0 = (1920 - RW) // 2 * 4, (1080 - RH) // 2 * 4
        ImageDraw.Draw(hole).rounded_rectangle([x0, y0, x0 + RW * 4 - 1, y0 + RH * 4 - 1], RR * 4, fill=255)
        hole = hole.resize((1920, 1080), Image.LANCZOS); m.putalpha(Image.eval(hole, lambda v: 255 - v)); m.save(MK)
    graph = ";".join(pre + fl) + ";" + "".join(parts) + f"concat=n={len(parts)}:v=1:a=0,format=gbrp[vg];[{len(ins)}:v]format=gbrp,fps=30[ht];" \
            f"[vg][ht]blend=all_mode=multiply:all_opacity=0.10:shortest=1,format=yuv420p,scale={RW}:{RH}:flags=lanczos," \
            f"pad=1920:1080:{(1920 - RW) // 2}:{(1080 - RH) // 2}:color=0x0b0b0c[pp];[{len(ins) + 2}:v]format=rgba[mk];[pp][mk]overlay=0:0:format=auto," \
            f"format=yuv420p,subtitles={R}/subs.ass:fontsdir={FONTS}[v]"
    open(f"{R}/graph.txt", "w").write(graph)
    args = ["ffmpeg", "-v", "error", "-y"]
    for f in ins: args += ["-i", f]
    args += ["-loop", "1", "-framerate", "30", "-i", HT, "-i", f"{R}/mix.wav", "-loop", "1", "-framerate", "30", "-i", MK, "-filter_complex_script", f"{R}/graph.txt", "-map", "[v]", "-map", f"{len(ins) + 1}:a",
             "-t", f"{UPTO or END:.3f}", "-c:v", "libx264", "-crf", "20", "-maxrate", "7M", "-bufsize", "14M", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30",
             "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", f"{R}/test.mp4" if UPTO else f"{R}/master.mp4"]
    sh(*args); print("master done")
