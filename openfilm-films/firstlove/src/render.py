# Renders video 32 "Why You Can Never Forget Your First Love" from src/plan.json in the "greatness" house edit style
# (_styles/greatness/STYLE.md, greatness.py; owner 2027-01-02): the owner's clips with the halftone grade, picture inset with
# rounded corners (standing rule), lower-case heavy grotesk captions word by word beside the subject (nextcore.ass), red condensed
# chapter and title cards typed on, red/black/lavender/cream colour cards building with the voice, huge white word slams,
# key-word landings behind the subject, the white-silhouette cut-out transition and 2-4 frame flashes, the owner's SFX pack,
# a dark pulsing MacLeod bed about 11 dB under the voice, mix at -13 LUFS.
#   python3 src/render.py RAW_DIR [steps]   steps: clips cards fx subs audio video (default: all, in order)
import json, os, re, subprocess, sys
import numpy as np
RAW = sys.argv[1]; STEPS = sys.argv[2:] or ["clips", "cards", "fx", "subs", "audio", "video"]
UPTO = float(os.environ.get("UPTO", "0"))
P = json.load(open("src/plan.json")); END = P["end"]; FPS = P["fps"]
R = ".render"; C = f"{R}/clips"; os.makedirs(C, exist_ok=True)
CL = os.path.abspath("../_clips32/src/clips.py")
STY = os.path.abspath("../_styles")
for d in ("dusk", "nextcore", "greatness"): sys.path.insert(0, f"{STY}/{d}")
import dusk, nextcore, greatness as G
SFXD = f"{STY}/greatness/sfx"
KEYS = ["withdrawal", "wiring", "ink", "pencil", "editing", "forever", "real", "understand"]
def sh(*a, **k): return subprocess.run(list(a), check=True, **k)
pics = sorted(P["pics"], key=lambda p: p["at"])
FR = lambda t: int(round(t * FPS))
def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
def pic_file(p):
    if "graphic" in p: return f"{C}/g-{p['graphic']}.mp4"
    if "card" in p: return f"{C}/card-{slug(p['card'])}.mp4"
    return f"{C}/{p['clip']}-b.mp4"
# ---------------------------------------------------------------- clips
if "clips" in STEPS:
    json.dump(P["uses"], open(f"{R}/uses.json", "w")); json.dump(dict(slow=P["slow"], audio=P["audio"]), open(f"{R}/ex.json", "w"))
    sh("python3", CL, "export", RAW, f"{R}/uses.json", C, f"{R}/ex.json")
    for g in sorted(set(p["graphic"] for p in pics if "graphic" in p)):
        sh("ffmpeg", "-v", "error", "-y", "-i", f"assets/graphics/{g}.mp4", "-vf", "scale=1920:1080:flags=lanczos,setsar=1,fps=30,format=yuv420p",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", f"{C}/g-{g}.mp4")
    print("clips done")
# ---------------------------------------------------------------- cards
if "cards" in STEPS:
    for p in [p for p in pics if "card" in p]:
        out = pic_file(p); L = p["len"] + 0.1
        if p["card"] == "title": G.card(out, "title", L, title="why you can never forget your first love")
        elif p["card"].startswith("chap-"): G.card(out, "chapter", L, title=p["title"], num=p["num"])
        elif p["card"].startswith("list-"):
            ws = [(p["head"], 0.02)] + [(w, 0.18 + 0.12 * j) for j, w in enumerate(p["sub"].split())]
            G.card(out, "red", L, words=ws)
        elif p["card"].startswith("cc-"): G.card(out, p["style"], L, words=[(w["word"], max(0.0, w["t"] - 0.03)) for w in p["words"]])
        elif p["card"].startswith("slam-"): G.card(out, "slam", L, words=[(p["text"], 0)])
    print("cards done")
# ---------------------------------------------------------------- fx: landings and transitions (own short files)
def fx_name(p, kind): return f"{C}/fx-{kind}-{FR(p['at'])}.mp4"
if "fx" in STEPS:
    for n, p in enumerate(pics):
        if p.get("land"):
            fr = G.read(pic_file(p), p["off"], FR(p["len"]))
            G.write(G.landing(fr, p["land"]), fx_name(p, "land")); print("landing", p["land"])
        if p.get("tr"):
            q = pics[n - 1]; inc = G.read(pic_file(p), p["off"], 9)
            out = G.read(pic_file(q), q["off"] + q["len"] - 1 / FPS, 1)[0]
            kind = p["tr"]
            if kind == "sil":
                m = G.mask(inc[0]); cover = m.mean()
                if cover < 0.04 or cover > 0.6: kind = "flash"          # no clear person in the incoming shot
            if kind == "sil": frames = G.silhouette(out, inc[3:9])
            else: frames = [np.clip(f.astype(np.float32) * (1 - a) + 255 * a, 0, 255).astype(np.uint8) for f, a in zip(inc[:3], (0.9, 0.55, 0.22))]
            p["tr_done"] = kind
            G.write(frames, fx_name(p, "tr")); print("transition", kind, round(p["at"], 2))
    json.dump([p.get("tr_done") for p in pics], open(f"{R}/tr.json", "w"))
# ---------------------------------------------------------------- subtitles
def lines():
    out = []
    for i in P["items"]:
        if i["kind"] != "line": continue
        f = f"assets/vo/{i['id']}.words.json"
        out.append({"at": i["at"], "text": i["text"], "acc": bool(i.get("acc")), "words": json.load(open(f)) if os.path.exists(f) else []})
    return out
HOLE_KINDS = ("graphic", "list", "chap", "title", "ccard", "slam", "orig", "land")
if "subs" in STEPS:
    sides = []
    for n, p in enumerate(pics):
        if "clip" not in p: sides.append((p["at"], p["at"] + p["len"], "C")); continue
        png = f"{R}/side-{n}.png"
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{p.get('off', 0) + p['len'] / 2:.3f}", "-i", pic_file(p), "-frames:v", "1", png)
        sides.append((p["at"], p["at"] + p["len"], dusk.free_side(png)))
    spot = lambda t: next((s for a, b, s in sides if a <= t < b), "C")
    holes = [(g["at"] - 0.05, g["at"] + g["len"]) for g in P["items"] if g["kind"] in HOLE_KINDS]
    open(f"{R}/subs.ass", "w").write(nextcore.ass(lines(), spot, holes, KEYS)); print("subs done")
# ---------------------------------------------------------------- audio
SR = 48000
def decode(f, a=None, b=None, loop=False):
    cmd = ["ffmpeg", "-v", "error"] + (["-stream_loop", "-1"] if loop else []) + (["-ss", str(a)] if a else []) + ["-i", f] + \
          (["-t", str(b - (a or 0))] if b is not None else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).reshape(-1, 2).copy()
def lufs_arr(x):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", f"{R}/_t.wav"], input=x.astype(np.float32).tobytes(), check=True)
    e = subprocess.run(["ffmpeg", "-i", f"{R}/_t.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
def gain(x, target): return x * 10 ** ((target - lufs_arr(x)) / 20)
# the owner's pack, placed as in the reference: heavy hits on slams/landings/card completions, ticks on word builds, whooshes on cuts
LVL = {"BASS WOOSH": 0.55, "Heavy Click": 0.42, "Charge": 0.22, "Click 1": 0.2, "Click 2": 0.2, "Click 3": 0.2, "Click 4": 0.2, "UI Click": 0.16,
       "Tactile": 0.2, "Deep Woosh": 0.38, "FLASH": 0.26, "FOCUS": 0.3, "Retro Cam": 0.3, "Vintage Cam": 0.3, "OLD FLICKER": 0.25, "Mechanical": 0.22, "Gear": 0.2}
def sfx_events(tr):
    ev, dips = [(0.05, "OLD FLICKER")], []
    for p in P["items"]:
        a = p["at"]
        if p["kind"] == "title":
            ev += [(a - 2.9, "Charge"), (a, "BASS WOOSH")]; dips.append((a, 1.2))
            ws, done = G.type_times("why you can never forget your first love"); ev += [(a + t, f"Click {1 + j % 4}") for j, t in enumerate(ws)]
        if p["kind"] == "chap":
            ws, done = G.type_times(p["title"]); ev += [(a + t, f"Click {1 + j % 4}") for j, t in enumerate(ws)] + [(a + done + 0.05, "BASS WOOSH")]
        if p["kind"] == "list": ev.append((a, "Heavy Click"))
        if p["kind"] == "ccard": ev += [(a + w["t"], "Tactile" if p["style"] == "cream" else "UI Click") for w in p["words"]]
        if p["kind"] == "slam": ev += [(a, "BASS WOOSH"), (a, "Heavy Click")]; dips.append((a, 1.0))
        if p["kind"] == "land": ev += [(a, "BASS WOOSH"), (a + 1 / FPS, "FOCUS")]; dips.append((a, 1.1))
        if p["kind"] == "graphic": ev.append((a + 0.05, {"phone": "UI Click", "journal": "Mechanical", "brain": "Deep Woosh"}.get(p["g"], "Retro Cam")))
    cut = 0
    for n, p in enumerate(pics):
        if n == 0: continue
        if tr[n] == "sil": ev.append((p["at"] - 0.1, "Deep Woosh"))
        elif tr[n] == "flash": ev.append((p["at"], "FLASH"))
        elif "clip" in p and "clip" in pics[n - 1] and p["clip"] != pics[n - 1]["clip"] and not p.get("land"):
            cut += 1
            if cut % 2: ev.append((p["at"], "Tactile"))
    ev = sorted((t, k) for t, k in ev if 0 <= t < END)
    return ev, dips
if "audio" in STEPS:
    tr = json.load(open(f"{R}/tr.json")) if os.path.exists(f"{R}/tr.json") else [p.get("tr") for p in pics]
    N = int((END + 0.5) * SR); vo = np.zeros((N, 2), np.float32)
    for it in P["items"]:
        if it["kind"] == "line" and os.path.exists(f"assets/vo/{it['id']}.mp3"):
            x = decode(f"assets/vo/{it['id']}.mp3"); i = int(it["at"] * SR); vo[i:i + len(x)] += x[:N - i]
    vo = gain(vo, -17.0)
    orig = np.zeros((N, 2), np.float32)                         # clips' own sound at the original-audio moments
    for it in [i for i in P["items"] if i["kind"] == "orig"]:
        p = next(p for p in pics if p.get("orig") and abs(p["at"] - it["at"]) < 0.01)
        x = decode(pic_file(p), p["off"], p["off"] + it["len"]); x = gain(x, -19.0); f = int(0.15 * SR)
        x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; i = int(it["at"] * SR); orig[i:i + len(x)] += x[:N - i]
    bed = np.zeros((N, 2), np.float32)
    for m in P["music"]:
        a, b = m["at"], min(m["end"], END + 0.5); L = b - a
        x = decode(f"assets/music/{m['name']}.mp3", m.get("off", 0.0), m.get("off", 0.0) + L + 0.1, loop=True)[: int(L * SR)]
        x = gain(x, -28.0); f = int(2.0 * SR)
        if m is not P["music"][0]: x[:f] *= np.sqrt(np.linspace(0, 1, f))[:, None]
        if m is not P["music"][-1]: x[-f:] *= np.sqrt(np.linspace(1, 0, f))[:, None]
        else: x[-int(3 * SR):] *= np.linspace(1, 0, int(3 * SR))[:, None]
        i = int(a * SR); bed[i:i + len(x)] += x[:N - i]
    talk = np.abs(vo).max(1) > 0.01
    k = int(0.35 * SR); act = np.convolve(talk.astype(np.float32), np.ones(k) / k, "same") > 0.02
    lvl = np.where(act, 1.0, 1.35).astype(np.float32)          # the bed lifts a little in the pauses
    ev, dips = sfx_events(tr); json.dump(ev, open(f"{R}/sfx.json", "w"))
    for it in [i for i in P["items"] if i["kind"] == "orig"]: dips.append((it["at"] - 0.2, it["len"] + 0.4))
    for a, d in dips:                                           # the bed drops out for landings, slams and original audio
        i0, i1 = int(a * SR), int((a + d) * SR); lvl[max(0, i0):i1] = 0.08
    sm = int(0.12 * SR); lvl = np.convolve(lvl, np.ones(sm) / sm, "same")
    fx = np.zeros((N, 2), np.float32); cache = {}
    for t, k in ev:
        if k not in cache:
            x = decode(f"{SFXD}/{k}.MP3"); cache[k] = x / max(1e-6, np.abs(x).max()) * LVL[k]
        x = cache[k]; i = int(t * SR); fx[i:i + len(x)] += x[:N - i]
    print(len(ev), "sound effects:", {k: sum(1 for _, j in ev if j == k) for k in sorted(set(j for _, j in ev))})
    bed *= lvl[:, None]
    mix = vo + orig + bed + fx
    L = lufs_arr(mix); mix *= 10 ** ((-13.0 - L) / 20)
    g = 0.0
    for _ in range(4):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                        f"volume={g:.2f}dB,alimiter=limit=0.89:attack=2:release=50:level=false", "-c:a", "pcm_s16le", f"{R}/mix.wav"],
                       input=mix.astype(np.float32).tobytes(), check=True)
        e = subprocess.run(["ffmpeg", "-i", f"{R}/mix.wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        got = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); print("limited mix", got, "LUFS at", round(g, 2), "dB")
        if abs(got + 13.0) < 0.2: break
        g += -13.0 - got
    v, bd = lufs_arr(vo), lufs_arr(bed * act[:, None]); print("voice", v, "bed under speech", bd, "->", round(v - bd, 1), "dB under")
# ---------------------------------------------------------------- video
if "video" in STEPS:
    tr = json.load(open(f"{R}/tr.json")) if os.path.exists(f"{R}/tr.json") else [None] * len(pics)
    segs, cur = [], 0
    for n, p in enumerate(pics):
        f0, f1 = FR(p["at"]), FR(p["at"] + p["len"])
        if f0 > cur: segs.append(("bg", 0, f0 - cur)); cur = f0
        f0 = max(f0, cur)
        if f1 <= f0: continue
        if p.get("land"): segs.append((fx_name(p, "land"), 0, f1 - f0)); cur = f1; continue
        f = pic_file(p); off = FR(p.get("off", 0.0)) if "clip" in p else 0
        if tr[n] in ("sil", "flash"):
            k = 9 if tr[n] == "sil" else 3; k = min(k, f1 - f0)
            segs.append((fx_name(p, "tr"), 0, k)); f0 += k; off += k
            if f1 <= f0: cur = f1; continue
        segs.append((f, off, f1 - f0)); cur = f1
    if FR(END) > cur: segs.append(("bg", 0, FR(END) - cur))
    ins, idx, fl, parts = [], {}, [], []
    def inp(f):
        if f not in idx: idx[f] = len(ins); ins.append(f)
        return idx[f]
    for n, (f, off, L) in enumerate(segs):
        if f == "bg": fl.append(f"color=c=0x0b0b0c:s=1920x1080:r=30:d={L / FPS:.4f},format=yuv420p,trim=end_frame={L}[s{n}]")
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
    RW, RH, RR, BG = 1792, 1008, 40, (11, 11, 12)               # rounded corners on a dark ground (standing rule, 2026-12-25)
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
            f"format=yuv420p,subtitles={R}/subs.ass[v]"
    open(f"{R}/graph.txt", "w").write(graph)
    args = ["ffmpeg", "-v", "error", "-y"]
    for f in ins: args += ["-i", f]
    args += ["-loop", "1", "-framerate", "30", "-i", HT, "-i", f"{R}/mix.wav", "-loop", "1", "-framerate", "30", "-i", MK, "-filter_complex_script", f"{R}/graph.txt",
             "-map", "[v]", "-map", f"{len(ins) + 1}:a", "-t", f"{UPTO or END:.3f}", "-c:v", "libx264", "-crf", "20", "-maxrate", "7M", "-bufsize", "14M",
             "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
             f"{R}/test.mp4" if UPTO else f"{R}/master.mp4"]
    sh(*args); print("master done")
