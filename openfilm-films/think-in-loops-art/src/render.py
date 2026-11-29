# Renders "Think in Loops" again in the painting look of the Believe and Delusional films: public-domain paintings and
# prints one at a time with a slow push or drift, dissolves through dark between them, film grain, a rounded old-TV frame,
# quiet lowercase EB Garamond captions in the middle of the frame with the sentence's key word as a big Pinyon Script accent,
# and Bodoni Moda chapter cards. Voice, music and timing are the same as the archival version (../think-in-loops): its
# plan (chapter cards, captions, voice positions) and its mixed sound are reused, so only the pictures change.
#   python3 src/render.py plan      writes src/plan.json (which picture when) and prints a summary
#   python3 src/render.py shots     renders each picture shot (1920x1080, push + fades) into .render/shots/
#   python3 src/render.py video OUT grain, TV frame, captions and sound -> OUT
# Pictures: assets/photos169/<k>.jpg (this film's own, src/images.json) and ../delusional/assets/photos169 (keys "d:<k>").
import json, os, re, sys, random, subprocess
FPS = 30; R = ".render"; os.makedirs(R, exist_ok=True)
L0 = "../think-in-loops"
sh = lambda *a: subprocess.run(a, capture_output=True, text=True)
q = lambda t: round(t * FPS) / FPS
TITLE = "Think in Loops"
SHOT = 4.6        # about one picture every 4.6 s, cut on a word
FADE = 0.4        # dip to dark at each cut
ALIAS = {"flight": ["flight", "water"], "water": ["water", "d:nature"], "bicycle": ["bicycle", "road"], "workshop": ["workshop", "loop"],
         "calendar": ["calendar", "loop", "d:nature"], "writing": ["writing", "office"], "media": ["media", "attention", "writing"],
         "office": ["office", "writing", "money"], "phone": ["phone", "writing", "attention"], "money": ["money", "office"],
         "sport": ["sport", "people"], "people": ["people", "town", "d:crowd"], "learning": ["learning", "science", "writing"],
         "science": ["science", "learning"], "clock": ["clock", "loop", "calendar"], "attention": ["attention", "people", "media"],
         "franklin": ["franklin", "writing"], "town": ["town", "people", "road"], "road": ["road", "d:road", "d:alone"],
         "loop": ["loop", "clock", "calendar", "workshop", "d:*"]}

def pools():
    P = json.load(open("src/images.json")); bad = set(json.load(open("src/rejected-art.json"))) if os.path.exists("src/rejected-art.json") else set()
    D = json.load(open("../delusional/src/images.json"))
    out = {th: [k for k in v if k not in bad and os.path.exists(f"assets/photos169/{k}.jpg")] for th, v in P.items()}
    dk = lambda k: os.path.exists(f"../delusional/assets/photos169/{k}.jpg") and f"d:{k}" not in bad
    for th, v in D.items(): out[f"d:{th}"] = [f"d:{k}" for k in v if dk(k)]
    out["d:*"] = sorted({k for th, v in out.items() if th.startswith("d:") for k in v})
    return out

def img(k): return f"../delusional/assets/photos169/{k[2:]}.jpg" if k.startswith("d:") else f"assets/photos169/{k}.jpg"

def plan():
    L = json.load(open(f"{L0}/src/plan.json")); S = {s["id"]: s for s in json.load(open("src/scenes.json"))["scenes"] if "id" in s}
    PO = pools(); uses = {k: 0 for v in PO.values() for k in v}; recent = []; rnd = random.Random(5)
    def pick(themes):
        for strict in (True, False):
            pool = [k for th in themes for a in ALIAS.get(th, [th]) for k in PO.get(a, []) if k not in recent]
            if pool or not strict: break
        if not pool: pool = [k for k in uses if k not in recent]
        best = min(pool, key=lambda k: (uses[k], rnd.random())); uses[best] += 1; recent.append(best); del recent[:-60]
        return best
    # the timeline between cards: voice lines in order, each running until the next line (or card) starts
    marks = sorted([(v["at"], "vo", v["id"]) for v in L["vo"]] + [(c["at"], "card", c["end"]) for c in L["chaps"]] + [(L["end"]["at"], "end", L["end"]["end"])])
    shots = []; prev = None
    for i, (at, kind, x) in enumerate(marks):
        if kind != "vo":
            shots.append(dict(at=q(at), len=q(x - at), k=None)); prev = None; continue
        end = marks[i + 1][0]; s = S[x]; ws = json.load(open(f"{L0}/assets/vo/{x}.words.json"))
        if prev is not None and (end - at < 3.0 or prev["len"] < 2.6):
            prev["len"] = q(end - prev["at"]); continue          # short line: the picture before it stays up
        n = max(1, round((end - at) / SHOT)); cuts = [at]
        for j in range(1, n):
            want = at + (end - at) * j / n
            cand = [q(at + w["start"]) for w in ws[1:] if cuts[-1] + 2.6 < at + w["start"] < end - 2.6]
            if cand: cuts.append(min(cand, key=lambda c: abs(c - want)))
        cuts.append(end)
        for a, b in zip(cuts, cuts[1:]):
            prev = dict(at=q(a), len=q(b - a), k=pick(s["th"]), th=s["th"], move=rnd.choice(["in", "in", "out", "left", "right", "up"]))
            shots.append(prev)
    if shots and shots[0]["at"] > 0: shots.insert(0, dict(at=0.0, len=shots[0]["at"], k=None))   # the film starts at 0
    out = []                                                   # no picture stays up longer than about 8 s
    for s in shots:
        n = int(s["len"] // 8) + 1 if s["k"] else 1
        if n == 1: out.append(s); continue
        for j in range(n):
            a = q(s["at"] + s["len"] * j / n); b = q(s["at"] + s["len"] * (j + 1) / n)
            out.append(dict(s, at=a, len=q(b - a), k=s["k"] if j == 0 else pick(s["th"]), move=rnd.choice(["in", "out", "left", "right"])))
    shots = out
    film = L["film"]
    json.dump(dict(film=film, shots=shots), open("src/plan.json", "w"), indent=0)
    pics = [s for s in shots if s["k"]]; used = {s["k"] for s in pics}
    print(f"{len(pics)} picture shots, {len(used)} different pictures ({sum(1 for k in used if not k.startswith('d:'))} new), "
          f"max reuse {max(uses.values())}, mean shot {sum(s['len'] for s in pics) / len(pics):.1f}s, longest {max(s['len'] for s in pics):.1f}s")

def shots():
    P = json.load(open("src/plan.json")); os.makedirs(f"{R}/shots", exist_ok=True); lst = []
    for i, s in enumerate(P["shots"]):
        f = f"{R}/shots/{i:05d}.mp4"; lst.append(f"file '{os.path.abspath(f)}'")
        if os.path.exists(f): continue
        n = round(s["len"] * FPS)
        if s["k"] is None:
            a = ["-f", "lavfi", "-i", f"color=black:s=1920x1080:r={FPS}", "-frames:v", str(n)]
        else:
            Z = 0.075; m = s["move"]
            z = {"in": f"1+{Z}*on/{n}", "out": f"{1 + Z}-{Z}*on/{n}"}.get(m, f"{1 + Z * 0.8}")
            x = {"left": f"(iw-iw/zoom)*(1-on/{n})", "right": f"(iw-iw/zoom)*on/{n}"}.get(m, "(iw-iw/zoom)/2")
            y = {"up": f"(ih-ih/zoom)*(1-on/{n})"}.get(m, "(ih-ih/zoom)/2")
            fo = max(0, s["len"] - FADE)
            a = ["-i", img(s["k"]), "-vf", f"scale=2880:1620:flags=lanczos,zoompan=z='{z}':x='{x}':y='{y}':d={n}:s=1920x1080:fps={FPS},"
                 f"fade=in:st=0:d={FADE},fade=out:st={fo:.3f}:d={FADE},format=yuv420p", "-frames:v", str(n)]
        r = sh("ffmpeg", "-y", "-v", "error", *a, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), f)
        if r.returncode: raise SystemExit(f"shot {i}: {r.stderr[-400:]}")
        if i % 50 == 0: print(i, flush=True)
    open(f"{R}/shots.txt", "w").write("\n".join(lst) + "\n")
    print(len(lst), "shots")

def ass():
    L = json.load(open(f"{L0}/src/plan.json")); S = json.load(open("src/scenes.json"))["scenes"]
    big = {s["id"]: s["big"] for s in S if s.get("big")}
    ts = lambda t: f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
    out = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           "Style: Cap,EB Garamond Medium,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0.3,0,1,0,2.5,5,200,200,0,1",
           "Style: Acc,Pinyon Script,200,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,0,3,5,100,100,0,1",
           "Style: Num,Bodoni Moda,120,&H00C0DCE9,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,40,40,0,1",
           "Style: Title,Bodoni Moda,32,&H00C0DCE9,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,13,0,1,0,0,5,300,300,0,1",
           "Style: End,Bodoni Moda,46,&H00C0DCE9,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,6,0,1,0,0,5,40,40,0,1", "",
           "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    # the archival plan's captions are phrases in order; each voice line's big word is shown as a script accent above the
    # phrase that contains it
    vo = sorted(L["vo"], key=lambda v: v["at"]); vi = 0
    for c in L["caps"]:
        while vi + 1 < len(vo) and vo[vi + 1]["at"] <= c["at"] + 1e-6: vi += 1
        b = big.get(vo[vi]["id"]); words = c["text"].split()
        hit = b and len(b.split()) == 1 and any(re.sub(r"\W", "", w.lower()) == b.lower() for w in words)
        if hit:
            out.append(f"Dialogue: 1,{ts(c['at'])},{ts(c['end'])},Acc,,0,0,0,,{{\\pos(960,470)\\fad(120,120)}}{b.lower()}")
            out.append(f"Dialogue: 0,{ts(c['at'])},{ts(c['end'])},Cap,,0,0,0,,{{\\pos(960,650)\\fs48\\fad(120,120)}}{c['text']}")
        else:
            out.append(f"Dialogue: 0,{ts(c['at'])},{ts(c['end'])},Cap,,0,0,0,,{{\\fad(100,100)}}{c['text']}")
    for c in L["chaps"]:
        out.append(f"Dialogue: 1,{ts(c['at'] + 0.2)},{ts(c['end'] - 0.15)},Num,,0,0,0,,{{\\pos(960,470)\\fad(300,300)}}{c['num']}")
        out.append(f"Dialogue: 1,{ts(c['at'] + 0.2)},{ts(c['end'] - 0.15)},Title,,0,0,0,,{{\\pos(960,620)\\fad(300,300)}}{c['title'].upper()}")
    e = L["end"]; out.append(f"Dialogue: 1,{ts(e['at'] + 0.3)},{ts(e['end'] - 0.3)},End,,0,0,0,,{{\\pos(960,540)\\fad(500,500)}}{TITLE.upper()}")
    open(f"{R}/captions.ass", "w").write("\n".join(out) + "\n")

def tvframe():
    # rounded old-TV corners (black outside), a darker CRT rim and a soft vignette, as a 1920x1080 RGBA overlay
    import numpy as np; from PIL import Image, ImageDraw, ImageFilter
    W, H, RAD = 1920, 1080, 72
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, W - 1, H - 1], RAD, fill=255)
    inside = np.asarray(m, np.float32) / 255
    rim = np.asarray(m.filter(ImageFilter.GaussianBlur(45)), np.float32) / 255          # darker toward the glass edge
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W / 2) / (0.75 * W / 2)) ** 2 + ((yy - H / 2) / (0.70 * H / 2)) ** 2)
    vig = np.clip((d - 0.62) / 0.38, 0, 1) * 0.28
    a = 1 - inside * (1 - np.maximum((1 - rim) * 0.7, vig))
    rgba = np.zeros((H, W, 4), np.uint8); rgba[..., 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(f"{R}/tv.png")

def video(out):
    ass(); tvframe(); fonts = os.path.abspath("fonts")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-stats", "-f", "concat", "-safe", "0", "-i", f"{R}/shots.txt", "-i", f"{L0}/.render/sound.wav",
        "-loop", "1", "-i", f"{R}/tv.png",
        "-filter_complex", f"[0:v]noise=alls=10:allf=t+u,eq=contrast=1.03[g];[g][2:v]overlay=shortest=1[f];[f]subtitles={R}/captions.ass:fontsdir={fonts}[v]",
        "-map", "[v]", "-map", "1:a", "-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "21", "-maxrate", "1500k", "-bufsize", "3000k",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", "-shortest", out])
    if r.returncode: raise SystemExit("video failed")

if __name__ == "__main__":
    {"plan": plan, "shots": shots, "ass": ass, "tv": tvframe}.get(sys.argv[1], lambda: video(sys.argv[2]))()
