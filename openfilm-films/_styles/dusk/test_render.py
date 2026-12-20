# 20 s demo of the "dusk" captions (STYLE.md) on video 20 footage (22-42 s), halftone grade, hard cuts.
#   python3 _styles/dusk/test_render.py OUT.mp4
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import dusk
F = f"{H}/../../good-man"; OUT = sys.argv[1]; TMP = os.path.join(os.path.dirname(os.path.abspath(OUT)), "tmp"); os.makedirs(TMP, exist_ok=True)
P = json.load(open(f"{F}/src/plan.json")); T0, T1 = 22.0, 42.0
segs = []
for p in P["pics"]:
    if "clip" not in p or p["at"] + p["len"] <= T0 or p["at"] >= T1: continue
    a, b = max(p["at"], T0), min(p["at"] + p["len"], T1)
    segs.append((f"{F}/.render/clips/{p['clip']}-b.mp4", p.get("off", 0) + a - p["at"], a, b - a))
sides = []
for n, (f, off, at, ln) in enumerate(segs):            # the free side of each shot, from its middle frame
    png = f"{TMP}/m{n}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{off + ln / 2:.3f}", "-i", f, "-frames:v", "1", png], check=True)
    sides.append((at, at + ln, dusk.free_side(png)))
spot = lambda t: next((s for a, b, s in sides if a <= t < b), "C")
lines = [{"at": i["at"], "text": i["text"], "acc": bool(i.get("acc")), "words": json.load(open(f"{F}/assets/vo/{i['id']}.words.json"))}
         for i in P["items"] if i["kind"] == "line" and i["at"] < T1 and i["at"] + i["len"] > T0]
open(f"{TMP}/subs.ass", "w").write(dusk.ass(lines, spot, T0, keys=["truth", "silence"]))
ins, fl = [], []
for n, (f, off, at, ln) in enumerate(segs):
    ins += ["-ss", f"{off:.3f}", "-t", f"{ln:.3f}", "-i", f]
    fl.append(f"[{n}:v]fps=30,setpts=PTS-STARTPTS,format=yuv420p,setsar=1[s{n}]")
k = len(segs)
graph = ";".join(fl) + ";" + "".join(f"[s{n}]" for n in range(k)) + f"concat=n={k}:v=1:a=0,format=gbrp[c];[{k}:v]format=gbrp,fps=30[h];" \
        f"[c][h]blend=all_mode=multiply:all_opacity=0.10:shortest=1,format=yuv420p,subtitles={TMP}/subs.ass:fontsdir={H}/fonts[v]"
subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-loop", "1", "-i", f"{H}/../halftone/halftone.png", "-ss", f"{T0}", "-t", f"{T1 - T0}",
                "-i", f"{F}/.render/mix.wav", "-filter_complex", graph, "-map", "[v]", "-map", f"{k + 1}:a", "-t", f"{T1 - T0}",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
print(OUT, "sides", sides)
