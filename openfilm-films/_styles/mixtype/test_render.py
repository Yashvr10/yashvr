# 20 s demo of the "mixtype" captions + transitions (STYLE.md) and the SFX layer (_styles/sfx) on video 20 (22-42 s).
#   python3 _styles/mixtype/test_render.py OUT.mp4
import json, os, subprocess, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, f"{H}/../sfx")
import mixtype as M, sfx as S
F = f"{H}/../../good-man"; OUT = sys.argv[1]; TMP = os.path.join(os.path.dirname(os.path.abspath(OUT)), "mt"); os.makedirs(TMP, exist_ok=True)
P = json.load(open(f"{F}/src/plan.json")); T0, T1 = 22.0, 42.0
segs = []
for p in P["pics"]:
    if "clip" not in p or p["at"] + p["len"] <= T0 or p["at"] >= T1: continue
    a, b = max(p["at"], T0), min(p["at"] + p["len"], T1)
    segs.append((f"{F}/.render/clips/{p['clip']}-b.mp4", p.get("off", 0) + a - p["at"], a - T0, b - a))
cuts = [s[2] for s in segs[1:]]
lines = [{"at": i["at"], "text": i["text"], "acc": bool(i.get("acc")), "words": json.load(open(f"{F}/assets/vo/{i['id']}.words.json"))}
         for i in P["items"] if i["kind"] == "line" and i["at"] < T1 and i["at"] + i["len"] > T0]
txt, cards = M.ass(lines, T0, card_every=12.0)
open(f"{TMP}/subs.ass", "w").write(txt)
flashes = cuts[::2]; fades = cuts[1::2] + [c[1] for c in cards]
ins, fl = [], []
for n, (f, off, at, ln) in enumerate(segs):
    ins += ["-ss", f"{off:.3f}", "-t", f"{ln:.3f}", "-i", f]
    fl.append(f"[{n}:v]fps=30,setpts=PTS-STARTPTS,format=yuv420p,setsar=1[s{n}]")
k = len(segs)
graph = ";".join(fl) + ";" + "".join(f"[s{n}]" for n in range(k)) + f"concat=n={k}:v=1:a=0,format=gbrp[c];[{k}:v]format=gbrp,fps=30[h];" \
        f"[c][h]blend=all_mode=multiply:all_opacity=0.10:shortest=1,format=yuv420p,{M.pre_eq(fades)},subtitles={TMP}/subs.ass:fontsdir={H}/fonts,{M.post_eq(flashes)}[v]"
# sound: the film's mix for the window + the SFX layer
SR = 48000
def decode(f, a=None, b=None):
    c = ["ffmpeg", "-v", "error"] + (["-ss", str(a), "-to", str(b)] if a is not None else []) + ["-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
def lufs(x):
    import re
    e = subprocess.run(["ffmpeg", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
gain = lambda x, t: x * 10 ** ((t - lufs(x)) / 20)
mix = decode(f"{F}/.render/mix.wav", T0, T1).copy(); N = len(mix)
ev = [(0.0, "wind")] + [(t, "whoosh") for t in flashes] + [(c[0], "impact") for c in cards]
if cards: ev.append((cards[0][0], "riser"))
fx, dips = S.render(ev, N, SR, decode, gain)
# SFX sit at their levels relative to a -17 LUFS voice; the film mix is at -15, so lift them by 2 dB
out = mix + fx * 10 ** (2 / 20); out /= max(1.0, np.abs(out).max() / 0.95)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", f"{TMP}/a.wav"], input=out.astype(np.float32).tobytes(), check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-loop", "1", "-i", f"{H}/../halftone/halftone.png", "-i", f"{TMP}/a.wav",
                "-filter_complex", graph, "-map", "[v]", "-map", f"{k + 1}:a", "-t", f"{T1 - T0}", "-c:v", "libx264", "-crf", "18",
                "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT], check=True)
print(OUT, len(segs), "shots", "cards", cards, "flashes", flashes, "fades", fades)
