# 1-minute sample in the "nextcore" style (STYLE.md), cut from video 24 "Why Calm Men Win": its recorded lines and the owner's
# clips, recut so the hook opens on the question (the reference opens on its promise), then the story, then a "part one" card.
#   python3 sample.py [--round]      -> .render/sample.mp4 (or sample-round.mp4 with the rounded-corner frame)
import json, subprocess, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); CALM = os.path.join(HERE, "../../calm")
CL = CALM + "/.render/clips/"; VO = CALM + "/assets/vo/"; MU = CALM + "/assets/music/"; SFX = os.path.join(HERE, "../sfx/kit/")
OUT = HERE + "/.render"; os.makedirs(OUT, exist_ok=True)
ROUND = "--round" in sys.argv
RED, CREAM, LIME, LAV = "EA0627", "EDF4D2", "F2FFAA", "968CD5"
W, H, FPS = 1920, 1080, 30

# (line id, shots [(clip or card, offset, share)], caption layout)
#   layout: pos = "left" | "center" | "right" | "low" (small subtitle) | "stack" (big stacked words) | "card" (centre of a card)
#   accent words: {word: style} with style lime | red | it (thin italic grey) | caps
SEQ = [   # v2 (owner, 2026-12-26): halftone grade + rounded corners kept, Nextcore captions and cards, cuts about 2-4 s a shot.
          # ("+", share) carries the previous shot on (no cut)
 ("c9bb491e625", [("s36", 1.0, 1)], dict(pos="left", acc={"calm": "lime"})),
 ("cfde9b59927", [("s07", 18.2, 1)], dict(pos="right", acc={"win?": "red"})),
 ("cf7529f3219", [("s01", 0.0, 1)], dict(pos="center")),
 ("c00e33f59ae", [("s02", 0.0, 1)], dict(pos="left", acc={"inches.": "lime"})),
 ("c5bf3c521ec", [("+", 1)], dict(pos="low")),
 ("c22aeb30247", [("card:" + RED, 0, 1)], dict(pos="card", acc={"snaps.": "caps"})),
 ("cb94a13faf0", [("m16314", 0.3, 1)], dict(pos="right")),
 ("ca0896d17df", [("+", 1)], dict(pos="stack")),
 ("c55134f0984", [("s29", 1.0, 1)], dict(pos="left", acc={"horn,": "red"})),
 ("cef070bf263", [("s04", 0.2, 1)], dict(pos="center", acc={"tailgating,": "it"})),
 ("c25f38d12ba", [("s05", 0.0, 1)], dict(pos="low")),
 ("cb2e1d7416c", [("+", .38), ("s18", 0.5, .62)], dict(pos="left", acc={"rage": "red"})),
 ("c8dc7d6d366", [("m33464", 0.5, 1)], dict(pos="stack", acc={"lost": "lime"})),
 ("c79bc08e753", [("+", 1)], dict(pos="tiny")),
 ("c5dd74a84dc", [("card:FFFFFF", 0, .42), ("s24", 0.5, .58)], dict(pos="center", first="ten minutes later")),
 ("PART", [("card:" + CREAM, 0, 1)], dict(pos="part", text="part one,\\Nthe man who reacts")),
 ("c7bd4700cba", [("s17", 2.0, 1)], dict(pos="right", acc={"traffic.": "it"})),
 ("cb5d24ca655", [("m41287", 0.2, 1)], dict(pos="left", acc={"thirty": "lime", "seconds.": "lime"})),
 ("cf648bd1d61", [("m39858", 0.3, 1)], dict(pos="low")),
 ("c5c2e75a01c", [("s09", 0.0, 1)], dict(pos="right", acc={"first.": "red"})),
 ("cabacd184de", [("card:" + LAV, 0, 1)], dict(pos="big")),
]
GAP, PART = 0.18, 1.9

def words(i):
    return [(w["word"], w["start"], w["end"]) for w in json.load(open(VO + i + ".words.json"))]
def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)

# ---------- timeline ----------
t = 0.12; items = []
for lid, shots, lay in SEQ:
    if lid == "PART":
        items.append(dict(id=lid, at=t, len=PART, shots=shots, lay=lay)); t += PART; continue
    w = words(lid); L = w[-1][1] + (w[-1][2] - w[-1][1]) if w else dur(VO + lid + ".mp3")
    items.append(dict(id=lid, at=t, len=L, w=w, shots=shots, lay=lay)); t += L + GAP
END = t + 0.6
items[-1]["len"] += 0.6
print("length", round(END, 2))

# ---------- picture: one segment per shot ----------
plan = []
for k, it in enumerate(items):
    a = it["at"]; span = (items[k + 1]["at"] if k + 1 < len(items) else END) - a
    if k == 0: a, span = 0.0, span + it["at"]
    for sh in it["shots"]:
        L = round(span * sh[-1], 3)
        if sh[0] == "+": plan[-1][2] += L
        else: plan.append([sh[0], sh[1], L])
segs = []
for src, off, L in plan:
    f = f"{OUT}/seg{len(segs):02d}.mp4"
    if src.startswith("card:"):
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x{src[5:]}:s={W}x{H}:r={FPS}:d={L}"]
    else:   # the exported clips already carry the halftone style's warm soft grade (bloom, vignette); a slow push-in
        push = f"zoompan=z='1+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}"
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(off), "-i", CL + src + "-b.mp4", "-t", str(L), "-vf", f"scale={W}:{H},setsar=1,{push},fps={FPS}"]
    subprocess.run(cmd + ["-an", "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", f], check=True)
    segs.append((f, L, src))
print("shots", [(p[0], round(p[2], 1)) for p in plan])
with open(OUT + "/segs.txt", "w") as fh:
    for f, L, _ in segs: fh.write(f"file '{f}'\n")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", OUT + "/segs.txt", "-c", "copy", OUT + "/pic.mp4"], check=True)

# ---------- captions (ASS): tight-tracked heavy grotesk, lower case, building word by word ----------
def ts(x):
    x = max(0, x); return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
def col(hexrgb): return "&H00%s%s%s&" % (hexrgb[4:6], hexrgb[2:4], hexrgb[0:2])
ST = {"lime": "{\\c%s}" % col(LIME), "red": "{\\c%s\\i1}" % col(RED), "it": "{\\fnInter Display Light\\i1\\c&H00BBBBBB&\\fsp-1}",
      "caps": "{\\fnInter Display Black\\fsp0}"}
def word_txt(w, acc):
    raw = w.lower(); key = w.lower()
    st = acc.get(key) or acc.get(key.strip(".,?!\"")) if acc else None
    if st == "caps": raw = raw.upper()
    raw = raw.strip("\"") if raw.count('"') else raw
    return (ST[st] + raw + "{\\r}") if st else raw
def chunks(ws):
    out, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) >= 4 or re.search(r"[.,?!]$", w[0]) and len(cur) >= 2: out.append(cur); cur = []
    if cur: out.append(cur)
    return out
POS = {"left": (100, 480, 4), "center": (960, 540, 5), "right": (1820, 480, 6), "low": (960, 1010, 2), "card": (960, 540, 5),
       "tiny": (960, 540, 5)}
SIZE = {"left": 108, "center": 100, "right": 108, "low": 54, "card": 112, "tiny": 40}
ev = []
for it in items:
    lay = it["lay"]; pos = lay["pos"]; a = it["at"]
    if pos == "part":
        ev.append((a + 0.08, a + it["len"] - 0.05, "{\\an5\\pos(960,540)\\fs66\\c%s\\fad(80,0)}%s" % (col(RED), lay["text"]))); continue
    acc = lay.get("acc", {}); ws = it["w"]
    if lay.get("first"):                                   # a white "time card" phrase, as in the reference's "a week later"
        ev.append((a, a + it["len"] * 0.42, "{\\an5\\pos(960,540)\\fs58\\c&H00111111&\\fad(60,0)}" + lay["first"])); ws = ws[3:]
    if pos == "big":
        shown = []
        for j, (w, s0, s1) in enumerate(ws):
            shown.append(w.lower()); e = a + (ws[j + 1][1] if j + 1 < len(ws) else it["len"] + 0.6)
            ev.append((a + s0, e, "{\\an6\\pos(1500,540)\\fs190\\fsp-10\\shad0\\c%s}" % col(CREAM) + "\\N".join(shown)))
        continue
    if pos == "stack":                                      # big words stacked on the right, one per line, building
        shown = []
        for j, (w, s0, s1) in enumerate(ws):
            shown.append(word_txt(w, acc)); e = a + (ws[j + 1][1] if j + 1 < len(ws) else it["len"] + GAP)
            ev.append((a + s0, e, "{\\an9\\pos(1820,90)\\fs168\\fsp-9\\bord0\\shad0}" + "\\N".join(shown)))
        continue
    x, y, an = POS[pos]; fs = SIZE[pos]; sp = -0.07 * fs
    cs = chunks(ws)
    for ci, c in enumerate(cs):
        end = a + (cs[ci + 1][0][1] if ci + 1 < len(cs) else it["len"] + GAP * 0.6)
        line1, line2 = c[:2] if len(c) > 2 else c, c[2:] if len(c) > 2 else []
        for j in range(len(c)):
            got = c[:j + 1]
            l1 = " ".join(word_txt(w[0], acc) for w in got[:len(line1)])
            l2 = " ".join(word_txt(w[0], acc) for w in got[len(line1):])
            txt = l1 + ("\\N" + l2 if l2 else "")
            e = a + c[j + 1][1] if j + 1 < len(c) else end
            colr = "&H00111111&" if pos == "center" and it["shots"][0][0] == "card:FFFFFF" and False else "&H00FFFFFF&"
            ev.append((a + c[j][1], e, "{\\an%d\\pos(%d,%d)\\fs%d\\fsp%.1f\\c%s}%s" % (an, x, y, fs, sp, colr, txt)))
hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: N,Inter Display,60,&H00FFFFFF,&H00FFFFFF,&H64000000,&H00000000,-1,0,0,0,100,100,-4,0,1,0,1.2,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def keep_base(txt):          # \r resets every override: put the line's size, tracking and colour back after each accent word
    m = re.match(r"\{([^}]*)\}", txt); base = re.sub(r"\\an\d|\\pos\([^)]*\)|\\fad\([^)]*\)", "", m.group(1)) if m else ""
    return txt.replace("{\\r}", "{\\r" + base + "}")
with open(OUT + "/caps.ass", "w") as fh:
    fh.write(hdr)
    for s, e, txt in ev: fh.write(f"Dialogue: 0,{ts(s)},{ts(e)},N,,0,0,0,,{keep_base(txt)}\n")

# ---------- sound: voice, a soft continuous bed, a few hits ----------
inputs, flt, n = [], [], 0
for it in items:
    if it["id"] == "PART": continue
    inputs += ["-i", VO + it["id"] + ".mp3"]; flt.append(f"[{n}:a]adelay={int(it['at']*1000)}:all=1,volume=1[v{n}]"); n += 1
vmix = "".join(f"[v{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0[voice]"
part = next(it for it in items if it["id"] == "PART")
inputs += ["-i", MU + "smooth-lovin.mp3"]; b = n; n += 1
# the bed: continuous, set 20 dB under the voice (standing rule 18-22 dB), a one-beat dip at the part card
def lufs(args):
    e = subprocess.run(["ffmpeg", "-nostats", "-y", *args, "-af" if "-filter_complex" not in args else "-map", *(["ebur128"] if "-filter_complex" not in args else ["[o]"]),
                        "-f", "null", "-"] if False else ["ffmpeg", "-nostats", *args, "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
vf_ = ";".join(flt) + ";" + vmix + ";[voice]ebur128[o]"
v_l = lufs([*inputs[:-2], "-filter_complex", vf_, "-map", "[o]"])
b_l = lufs(["-t", str(END), "-i", MU + "smooth-lovin.mp3", "-af", "ebur128"])
gain = 10 ** ((v_l - 20 - b_l) / 20); print("voice", v_l, "bed", b_l, "bed gain", round(gain, 3))
pa, pb = part["at"], part["at"] + part["len"]
flt.append(f"[{b}:a]atrim=0:{END},volume={gain:.4f},volume='if(between(t,{pa-0.05},{pa+0.45}),0.4,1)':eval=frame,afade=t=out:st={END-1.2}:d=1.2[bed]")
hits = [("impact", next(it for it in items if it["id"] == "c22aeb30247")["at"], 0.55),
        ("whoosh", next(it for it in items if it["id"] == "c8dc7d6d366")["at"] - 0.25, 0.5),
        ("impact", pa, 0.45), ("whoosh", items[0]["at"] + 3.6, 0.35)]
hl = []
for name, at, vol in hits:
    inputs += ["-i", SFX + name + ".mp3"]; flt.append(f"[{n}:a]adelay={int(at*1000)}:all=1,volume={vol}[h{n}]"); hl.append(f"[h{n}]"); n += 1
flt.append(vmix)
flt.append(f"[voice][bed]{''.join(hl)}amix=inputs={2+len(hl)}:normalize=0,atrim=0:{END},loudnorm=I=-15:TP=-1:LRA=11[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(flt), "-map", "[a]", "-ar", "48000", OUT + "/mix.wav"], check=True)

# ---------- final: the halftone dot screen (multiply 0.10, as in video 24), the rounded-corner frame, then the captions ----------
HT = os.path.join(HERE, "../halftone/halftone.png"); MK = CALM + "/.render/round-mask.png"
g = (f"[0:v]format=gbrp[vg];[2:v]format=gbrp,fps={FPS}[ht];[vg][ht]blend=all_mode=multiply:all_opacity=0.10:shortest=1,format=yuv420p,"
     f"scale=1792:1008:flags=lanczos,pad={W}:{H}:64:36:color=0x0b0b0c[pp];[3:v]format=rgba[mk];[pp][mk]overlay=0:0:format=auto,format=yuv420p,ass={OUT}/caps.ass[v]")
name = "sample-v2.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + "/pic.mp4", "-i", OUT + "/mix.wav", "-loop", "1", "-framerate", str(FPS), "-i", HT,
                "-loop", "1", "-framerate", str(FPS), "-i", MK, "-filter_complex", g, "-map", "[v]", "-map", "1:a",
                "-t", str(END), "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                OUT + "/" + name], check=True)
print("done", name)
