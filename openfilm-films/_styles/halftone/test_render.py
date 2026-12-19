# 14 s test of the "halftone" style (_styles/halftone/STYLE.md) on the opening of video 19 (its clips, voice and mix):
# full frame, warm soft grade with bloom, a fine halftone dot screen, vignette; slow push-in on each shot; 2-frame negative
# flash on some cuts; one word at a time, small and centred (Inter), key words in a large serif.
#   python3 _styles/halftone/test_render.py RAW_DIR OUT.mp4
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../_clips19/src")); import clips
F = os.path.join(os.path.dirname(__file__), "../../really-want"); RAW, OUT = sys.argv[1], sys.argv[2]
P = json.load(open(f"{F}/src/plan.json")); USES = json.load(open(f"{F}/.render/uses.json"))
T0, T1 = 0.0, 14.0; TMP = os.path.join(os.path.dirname(OUT), "ht"); os.makedirs(TMP, exist_ok=True)
GRADE = ("eq=contrast=1.04:saturation=1.08:gamma=1.04,curves=all='0/0.025 1/1',colorbalance=rm=0.04:gm=0.01:bm=-0.04:rh=0.03:bh=-0.03,"
         "format=gbrp,split[a][b];[b]curves=all='0/0 0.6/0.05 1/1',gblur=sigma=24[g];[a][g]blend=all_mode=screen:all_opacity=0.32,"
         "vignette=angle=PI/5")
def halftone(path):                                     # fine dot screen, 6 px pitch, rotated 45 degrees
    from PIL import Image, ImageDraw
    im = Image.new("L", (2800, 2800), 255); d = ImageDraw.Draw(im)
    for y in range(0, 2800, 6):
        for x in range(0, 2800, 6): d.ellipse([x + 1, y + 1, x + 4, y + 4], fill=150)
    im.rotate(45).crop((440, 860, 2360, 1940)).save(path)
HT = f"{TMP}/halftone.png"; os.path.exists(HT) or halftone(HT)
# shots in the window
segs = []
for p in P["pics"]:
    if "clip" not in p or p["at"] + p["len"] <= T0 or p["at"] >= T1: continue
    a, b = max(p["at"], T0), min(p["at"] + p["len"], T1); k = p["clip"]
    segs.append((k, USES[k][0] + p["off"] + (a - p["at"]), a - T0, b - a))
parts = []
for i, (k, src, at, ln) in enumerate(segs):
    o = f"{TMP}/s{i}.mp4"
    vf = (f"crop={clips.crop16(k)},scale=1920:1080:flags=lanczos,setsar=1,fps=30,"
          f"scale=w='trunc(1920*(1+0.05*t/{ln:.3f})/2)*2':h='trunc(1080*(1+0.05*t/{ln:.3f})/2)*2':eval=frame,crop=1920:1080,"
          + GRADE)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{src:.3f}", "-t", f"{ln:.3f}", "-i", f"{RAW}/{k}.mp4",
                    "-filter_complex", vf, "-an", "-c:v", "libx264", "-crf", "16", "-preset", "fast", o], check=True)
    parts.append(o)
open(f"{TMP}/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
# captions: every word, one at a time, centred
KEYS = ["is this the life i really want"]
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
ev = []
for it in P["items"]:
    if it.get("kind") != "line" or it["at"] > T1 or it["at"] + it["len"] < T0: continue
    W = json.load(open(f"{F}/assets/vo/{it['id']}.words.json")); acc = it["text"].lower() in KEYS
    for j, w in enumerate(W):
        s = it["at"] + w["start"] - T0; e = it["at"] + (W[j + 1]["start"] if j + 1 < len(W) else w["end"] + 0.25) - T0
        if e <= 0 or s >= T1 - T0: continue
        t = re.sub(r"[.,!?;:\"“”]", "", w["word"])
        key = acc or t[:1].isupper() and j > 0 or t.isdigit() or len(t) >= 8
        st = "Key" if key else ("Ital" if j + 1 == len(W) and len(t) >= 5 else "Word")
        ev.append(f"Dialogue: 0,{ts(max(s, 0))},{ts(e)},{st},,0,0,0,,{t if st == 'Key' else t.lower()}")
open(f"{TMP}/subs.ass", "w").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Word,Inter,52,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,0,2,5,0,0,0,1
Style: Ital,Inter SemiBold,56,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,-1,0,0,100,100,0,0,1,0,2,5,0,0,0,1
Style: Key,Liberation Serif,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,0,2,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(e.replace(",,0,0,0,,", ",,0,0,0,,{\\blur4}") for e in ev) + "\n")
# negative flash (2 frames) on every other cut
fl = "+".join(f"between(t,{at - 0.034:.3f},{at + 0.033:.3f})" for i, (_, _, at, _) in enumerate(segs) if i and i % 2 == 1) or "0"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-loop", "1", "-i", HT,
                "-ss", f"{T0}", "-t", f"{T1 - T0}", "-i", f"{F}/.render/mix.wav", "-filter_complex",
                f"[1:v]format=gbrp,fps=30[h];[0:v]format=gbrp[c];[c][h]blend=all_mode=multiply:all_opacity=0.10:shortest=1,"
                f"negate=enable='{fl}',ass={TMP}/subs.ass,format=yuv420p[v]",
                "-map", "[v]", "-map", "2:a", "-t", f"{T1 - T0}", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
print(OUT, len(segs), "shots", len(ev), "words")
