# Reel "why bother?" (owner, 2026-12-29): in the style of reel instagram.com/reel/DgtnE4iteCL (square rounded picture on black,
# 9:16, word-by-word captions mixing a bold lower-case sans, a thin italic serif and big capitals; an opening on black; a white
# card in the middle). Audio: the owner's reel 1 (DTpsu1mD1xM) whole, captioned. Picture: reels 2-4 (DZjHEA6RuDw, DgimZLcKkar,
# DhejkBRvMpP), muted, each one unbroken stretch.  python3 src/build.py RAW_DIR OUT.mp4
import json, os, subprocess, sys
from PIL import ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(HERE, "..", "fonts")
RAW, OUT = sys.argv[1], sys.argv[2]
W, H = 1080, 1920; BX, BY, B, RAD = 80, 500, 920, 44            # the square picture box and its corner radius
END = 20.9
# picture: (start, end, source)  source = ("black",) | ("white",) | (reel, from, crop w:h:x:y)
SHOTS = [(0.0, 2.10, ("black",)),
         (2.10, 8.70, ("r2", 0.0, "1000:1000:204:0")),          # Gaara and Lee: the taunts
         (8.70, 11.90, ("white",)),                             # white card: "i don't get why you're even at this ninja academy."
         (11.90, 15.00, ("r3", 9.0, "530:530:95:375")),          # young Lee raises his hand, Guy
         (15.00, END, ("r4", 7.5, "520:520:280:702"))]          # training: sunset push-ups, the tree
WORDS = json.load(open(os.path.join(HERE, "words.json")))
# phrases: (first word index, last word index, ends at, [line, ...]); a line is [(word index, style), ...]
# styles: s plain sans, t small sans, i italic serif, c big capitals
def ix(word, after=0):
    for k in range(after, len(WORDS)):
        if WORDS[k]["w"].strip(".,?!").lower() == word: return k
    raise SystemExit(word)
PH = [
 (2.10, [[("why", "s"), ("bother?", "i")]], "dark"),
 (4.10, [[("you'll", "s"), ("never", "i")], [("be", "t"), ("a", "t")], [("ninja.", "c")]], "pic"),
 (6.05, [[("you", "t"), ("can't", "t"), ("do", "t")], [("ninjutsu", "c")], [("or", "t"), ("genjutsu", "i")]], "pic"),
 (8.70, [[("and", "t"), ("you're", "t")], [("even", "i"), ("worse", "s")], [("than", "t"), ("average", "s")], [("at", "t"), ("taijutsu.", "c")]], "pic"),
 (11.90, [[("i", "s"), ("don't", "s"), ("get", "s"), ("why", "s")], [("you're", "t"), ("even", "t"), ("at", "t"), ("this", "t")], [("ninja", "s"), ("academy.", "i")]], "card"),
 (15.00, [[("i", "t"), ("want", "t"), ("to", "t"), ("show", "t")], [("i", "s"), ("can", "s"), ("be", "s"), ("a", "s")], [("splendid", "i")], [("ninja", "s"), ("as", "t"), ("well.", "t")]], "pic"),
 (END - 0.3, [[("even", "t"), ("if", "t"), ("i", "t")], [("do", "s"), ("not", "s"), ("have", "s")], [("ninjutsu", "c")], [("or", "t"), ("genjutsu.", "i")]], "pic"),
]
FONT = {"s": ("Inter Display", os.path.join(FD, "InterDisplay-Bold.otf"), 64, True),
        "t": ("Inter Display", os.path.join(FD, "InterDisplay-Bold.otf"), 40, True),
        "i": ("Bodoni Moda 11pt", os.path.join(FD, "BodoniModa-Italic.ttf"), 84, False),
        "c": ("Inter Display", os.path.join(FD, "InterDisplay-Bold.otf"), 122, True)}
PIL = {k: ImageFont.truetype(v[1], v[2]) for k, v in FONT.items()}
def text(w, st): return w.upper() if st == "c" else w.lower()
def wid(w, st): return PIL[st].getlength(text(w, st))
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
ev = []; k = 0
for end, lines, where in PH:
    # place the block: centred in the box (cards, black) or in its lower half (footage)
    sizes = [max(FONT[st][2] for _, st in ln) for ln in lines]
    lh = [s * 0.98 for s in sizes]; tot = sum(lh)
    cy = BY + B / 2 if where != "pic" else BY + B * 0.66
    y = cy - tot / 2
    col = "&H00101010&" if where == "card" else "&H00FFFFFF&"
    for ln, h in zip(lines, lh):
        gap = 16; ws = [wid(w, st) for w, st in ln]; x = W / 2 - (sum(ws) + gap * (len(ln) - 1)) / 2
        for (w, st), ww in zip(ln, ws):
            k = ix(w.strip(".,?!"), k); t0 = WORDS[k]["s"]; k += 1
            fam, _, fs, bold = FONT[st]
            sh = "" if where == "card" else r"\bord2\3c&H000000&\3a&H90&\4c&H000000&\4a&H50&\blur3\xshad2\yshad4"
            ev.append(f"Dialogue: 0,{ts(t0)},{ts(end)},W,,0,0,0,,{{\\an1\\pos({x:.0f},{y + h * 0.80:.0f})\\fn{fam}\\fs{fs}\\b{1 if bold else 0}"
                      f"\\fsp{-2 if st != 'i' else 0}\\c{col}\\bord0\\shad0{sh}\\fad(90,0)}}{text(w, st)}")
            x += ww + gap
        y += h
open("/tmp/reel.ass", "w").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: W,Inter Display,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,0,0,1,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")
# the rounded mask for the box
from PIL import Image, ImageDraw
m = Image.new("L", (B, B), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, B - 1, B - 1), RAD, fill=255); m.save("/tmp/reel-mask.png")
# picture segments -> one box-sized stream
ins, parts = [], []
for n, (a, b, src) in enumerate(SHOTS):
    d = b - a
    if src[0] in ("black", "white"):
        ins += ["-f", "lavfi", "-t", f"{d:.3f}", "-i", f"color=c={'0x050505' if src[0] == 'black' else '0xF7F5F2'}:s={B}x{B}:r=30"]
        parts.append(f"[{n}:v]setsar=1,format=yuv420p[p{n}]")
    else:
        r, s0, cr = src
        ins += ["-ss", f"{s0:.3f}", "-t", f"{d:.3f}", "-i", f"{RAW}/{r}.mp4"]
        parts.append(f"[{n}:v]setpts=PTS-STARTPTS,crop={cr},scale={B}:{B}:flags=lanczos,setsar=1,fps=30,"
                     f"scale=w='trunc({B}*(1+0.05*t/{d:.3f})/2)*2':h='trunc({B}*(1+0.05*t/{d:.3f})/2)*2':eval=frame,crop={B}:{B}:(iw-{B})/2:(ih-{B})/2,"
                     f"eq=contrast=1.03:saturation=1.02,format=yuv420p[p{n}]")
na = len(SHOTS)
ins += ["-loop", "1", "-framerate", "30", "-i", "/tmp/reel-mask.png", "-i", f"{RAW}/r1.mp4"]
g = ";".join(parts) + ";" + "".join(f"[p{n}]" for n in range(na)) + f"concat=n={na}:v=1:a=0,format=yuva420p[box];"
g += f"[{na}:v]format=gray[mk];[box][mk]alphamerge[boxr];color=c=black:s={W}x{H}:r=30:d={END}[bg];[bg][boxr]overlay={BX}:{BY}:shortest=1,"
g += f"subtitles=/tmp/reel.ass:fontsdir={FD},fade=t=out:st={END - 0.35:.2f}:d=0.35,format=yuv420p[v];"
g += f"[{na + 1}:a]atrim=0:{END},afade=t=out:st={END - 0.6:.2f}:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", g, "-map", "[v]", "-map", "[a]", "-t", f"{END}",
                "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
print("done", OUT)
