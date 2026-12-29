# Reel "why bother?" (owner, 2026-12-29): in the style of reel instagram.com/reel/DgtnE4iteCL (square rounded picture on black,
# 9:16, word-by-word captions mixing a bold lower-case sans, a thin italic serif and big capitals; an opening on black; a white
# card in the middle). Audio: the owner's reel 1 (DTpsu1mD1xM) whole, captioned. Picture: reels 2-4 (DZjHEA6RuDw, DgimZLcKkar,
# DhejkBRvMpP), muted, each one unbroken stretch.  python3 src/build.py RAW_DIR OUT.mp4
import json, os, subprocess, sys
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
# captions: the Nextcore house style of the YouTube videos (owner, 2026-12-29: "do the captioning like you do in yt videos"):
# tight heavy lower-case Inter Display Bold at -0.07 em, phrases of up to 4 words building word by word on two lines, red bold
# italic key words, the last line pale lime; on the white card the words are near-black.
sys.path.insert(0, os.path.join(HERE, "..", "..", "_styles", "nextcore")); import nextcore
nextcore.POS = {"L": (150, 960, 4), "R": (930, 960, 6), "C": (540, 960, 5), "low": (540, 1340, 2)}   # inside the square box
nextcore.SIZE = {"L": 96, "R": 96, "C": 96, "low": 70}
KEYS = ["never", "worse", "splendid"]
CARD = (8.70, 11.90)
lines, cur = [], []
for w in WORDS:
    cur.append({"word": w["w"], "start": w["s"], "end": w["e"]})
    if w["w"][-1] in ".?!": lines.append(cur); cur = []
if cur: lines.append(cur)
L = [{"at": 0.0, "text": " ".join(x["word"] for x in ws), "words": ws, "acc": i == len(lines) - 1} for i, ws in enumerate(lines)]
txt = nextcore.ass(L, lambda t: "C", keys=KEYS, W=W, H=H)
out = []
for ln in txt.split("\n"):
    if ln.startswith("Dialogue:"):
        t0 = ln.split(",")[1]; hh, mm, ss = t0.split(":"); t0 = int(hh) * 3600 + int(mm) * 60 + float(ss)
        if CARD[0] <= t0 < CARD[1]:
            ln = ln.replace(",N,,0,0,0,,{", ",N,,0,0,0,,{\\c&H00111111&\\shad0", 1)
        if ln.split(",")[2] > f"0:00:{CARD[0]:05.2f}" and t0 < CARD[0]:          # a phrase before the card stops at the card
            ln = ln.replace(ln.split(",")[2], f"0:00:{CARD[0]:05.2f}", 1)
        if t0 >= CARD[1] - 0.01 or t0 < CARD[0]:
            pass
    out.append(ln)
open("/tmp/reel.ass", "w").write("\n".join(out))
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
g += f"subtitles=/tmp/reel.ass,fade=t=out:st={END - 0.35:.2f}:d=0.35,format=yuv420p[v];"
g += f"[{na + 1}:a]atrim=0:{END},afade=t=out:st={END - 0.6:.2f}:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", g, "-map", "[v]", "-map", "[a]", "-t", f"{END}",
                "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
print("done", OUT)
