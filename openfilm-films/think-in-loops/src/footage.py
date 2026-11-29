# Archival footage for "Think in Loops": public-domain films from the Prelinger Archives (Internet Archive), colour films first.
# For each theme, films from a few searches; from each film, up to 8 shots (scene changes, away from titles and end cards),
# each up to 4 s, saved ungraded as assets/clips/<theme>-v<n>.mp4 (960x540, 16:9 crop, no sound). The warm, faded 1970s
# grade, grain and vignette are applied at the final render (src/render.py). Lists: src/clips.json {theme: [keys]},
# credits: src/clip-credits.json. The source film is deleted after cutting.
#   python3 src/footage.py [theme ...]
import json, os, re, subprocess, random, sys, urllib.parse
os.makedirs("assets/clips", exist_ok=True)
TMP = "/tmp/claude-0/-home-user-yashvr/e8ef4912-7fb7-5fb5-bff2-235d930430f1/scratchpad/ia"; os.makedirs(TMP, exist_ok=True)
Q = json.load(open("src/footage-queries.json"))     # {theme: [target clips, [queries]]}
ONLY = set(sys.argv[1:])
sh = lambda *a: subprocess.run(a, capture_output=True, text=True)
def get(u):
    try: return json.loads(subprocess.check_output(["curl", "-s", "--max-time", "60", u]))
    except Exception: return {}
CL = json.load(open("src/clips.json")) if os.path.exists("src/clips.json") else {}
CR = json.load(open("src/clip-credits.json")) if os.path.exists("src/clip-credits.json") else {}
BAD = set(json.load(open("src/bad-films.json"))) if os.path.exists("src/bad-films.json") else set()
used = {c["film"] for c in CR.values()} | BAD
random.seed(7)
SAT_MIN = 9.0      # mean saturation (signalstats SATAVG, 8-bit scale); black-and-white film measures about 0-4
def satavg(src, dur):
    vals = []
    for f in (0.2, 0.35, 0.5, 0.65, 0.8):
        o = sh("ffmpeg", "-ss", f"{dur * f:.1f}", "-i", src, "-frames:v", "1", "-vf", "signalstats,metadata=print:key=lavfi.signalstats.SATAVG", "-f", "null", "-").stderr
        vals += [float(x) for x in re.findall(r"SATAVG=([\d.]+)", o)]
    return sum(vals) / max(1, len(vals))
def search(q, colour):
    c = " AND color:(color)" if colour else ""
    s = get("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode({"q": f'collection:prelinger AND mediatype:movies AND ({q}){c}',
            "fl[]": ["identifier", "title", "year"], "rows": 12, "output": "json", "sort[]": "downloads desc"}, doseq=True))
    return (s.get("response") or {}).get("docs", [])
for th, (target, qs) in Q.items():
    if ONLY and th not in ONLY: continue
    for colour in (True, False):     # films flagged colour first, then the rest; both are measured
        for q in qs:
            for d in search(q, colour):
                if len(CL.get(th, [])) >= target: break
                ident = d["identifier"]
                if ident in used: continue
                used.add(ident)
                files = (get(f"https://archive.org/metadata/{ident}/files") or {}).get("result", [])
                mp4 = sorted([f for f in files if f["name"].endswith(".mp4") and 3e6 < int(f.get("size", 1e12)) < 160e6], key=lambda f: -int(f.get("size", 0)))
                if not mp4: continue
                src = f"{TMP}/src.mp4"
                if sh("curl", "-sL", "--max-time", "300", "-o", src, f"https://archive.org/download/{ident}/{urllib.parse.quote(mp4[0]['name'])}").returncode: continue
                if os.path.getsize(src) < int(mp4[0]["size"]) * 0.98: print("short download", ident); os.remove(src); continue
                dur = float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src).stdout or 0)
                if dur < 60: os.remove(src); continue
                sat = satavg(src, dur)          # archive.org's colour flag is often wrong: measure it
                if sat < SAT_MIN:
                    print("black and white, skipped", ident, round(sat, 1), flush=True); BAD.add(ident); os.remove(src)
                    json.dump(sorted(BAD), open("src/bad-films.json", "w"), indent=0); continue
                cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", sh("ffmpeg", "-i", src, "-vf", "select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-").stderr)]
                bounds = [0] + cuts + [dur]
                shots = [(a, b) for a, b in zip(bounds, bounds[1:]) if b - a >= 2.6 and a > dur * 0.06 and b < dur * 0.95]
                random.shuffle(shots); n = 0
                for a, b in shots[:8]:
                    if len(CL.get(th, [])) >= target: break
                    L = min(4.0, b - a - 0.3); st = a + (b - a - L) / 2
                    k = f"{th}-v{max([int(x.rsplit('-v', 1)[1]) for x in CL.get(th, [])] or [0]) + 1}"
                    r = sh("ffmpeg", "-y", "-loglevel", "error", "-ss", f"{st:.2f}", "-t", f"{L:.2f}", "-i", src, "-an", "-vf",
                           "scale=960:540:force_original_aspect_ratio=increase,crop=960:540,setsar=1,fps=30", "-c:v", "libx264", "-crf", "22", "-preset", "fast", "-pix_fmt", "yuv420p", f"assets/clips/{k}.mp4")
                    if r.returncode: continue
                    CL.setdefault(th, []).append(k); n += 1
                    CR[k] = dict(film=ident, title=d.get("title"), year=d.get("year"), at=round(st, 1), len=round(L, 2), colour=colour,
                                 source=f"https://archive.org/details/{ident}", license="Public domain (Prelinger Archives)")
                os.remove(src)
                json.dump(CL, open("src/clips.json", "w"), indent=1); json.dump(CR, open("src/clip-credits.json", "w"), indent=1)
                print(th, q, ident, d.get("year"), "colour" if colour else "b&w", n, len(CL.get(th, [])), flush=True)
print(sum(map(len, CL.values())), "clips")
