# Real footage of the Wright brothers' flights (1909 and Huffman Prairie), black and white, kept as theme "wright".
# No saturation check: this is the historical record, and the grade at render gives it the same warm cast as the rest.
#   python3 src/wright.py
import json, os, re, subprocess, random, urllib.parse
TMP = "/tmp/claude-0/-home-user-yashvr/e8ef4912-7fb7-5fb5-bff2-235d930430f1/scratchpad/ia"; os.makedirs(TMP, exist_ok=True)
FILMS = {"WrightBrothersFlight1909": "Public domain (Public Domain Mark, Internet Archive)",
         "FirstInflightFilmFootageFromWrightFlightInItaly1909": "Public domain (Public Domain Mark, Internet Archive)",
         "gov.dod.dimoc.604273": "CC0 (U.S. Department of Defense, DIMOC)",
         "gov.dod.dimoc.21582": "CC0 (U.S. Department of Defense, DIMOC)"}
sh = lambda *a: subprocess.run(a, capture_output=True, text=True)
get = lambda u: json.loads(subprocess.check_output(["curl", "-s", "--max-time", "60", u]) or b"{}")
CL = json.load(open("src/clips.json")); CR = json.load(open("src/clip-credits.json")); random.seed(11)
CL["wright"] = [k for k in CL.get("wright", []) if os.path.exists(f"assets/clips/{k}.mp4")]
for ident, lic in FILMS.items():
    if any(c["film"] == ident for c in CR.values()): continue
    meta = get(f"https://archive.org/metadata/{ident}")
    files = meta.get("files", []); title = (meta.get("metadata") or {}).get("title", ident)
    vids = sorted([f for f in files if re.search(r"\.(mp4|mpeg|mpg|avi|mov|ogv)$", f["name"], re.I) and int(f.get("size", 1e12)) < 400e6],
                  key=lambda f: (not f["name"].lower().endswith(".mp4"), -int(f.get("size", 0))))
    if not vids: print("no video", ident); continue
    src = f"{TMP}/w-src"
    if sh("curl", "-sL", "--max-time", "600", "-o", src, f"https://archive.org/download/{ident}/{urllib.parse.quote(vids[0]['name'])}").returncode: print("fail", ident); continue
    dur = float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src).stdout or 0)
    cuts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", sh("ffmpeg", "-i", src, "-vf", "select='gt(scene,0.3)',showinfo", "-an", "-f", "null", "-").stderr)]
    b = [0] + cuts + [dur]
    shots = [(x, y) for x, y in zip(b, b[1:]) if y - x >= 2.6 and x > min(5, dur * 0.06) and y < dur - 3]
    if len(shots) < 4: shots += [(t, t + 4.3) for t in range(int(min(5, dur * 0.06)), int(dur - 8), 6)]
    random.shuffle(shots); n = 0
    for x, y in shots[:8]:
        L = min(4.0, y - x - 0.3); st = x + (y - x - L) / 2
        k = f"wright-v{len(CL['wright']) + 1}"
        r = sh("ffmpeg", "-y", "-loglevel", "error", "-ss", f"{st:.2f}", "-t", f"{L:.2f}", "-i", src, "-an", "-vf",
               "scale=960:540:force_original_aspect_ratio=increase,crop=960:540,setsar=1,fps=30", "-c:v", "libx264", "-crf", "22", "-preset", "fast", "-pix_fmt", "yuv420p", f"assets/clips/{k}.mp4")
        if r.returncode: continue
        CL["wright"].append(k); n += 1
        CR[k] = dict(film=ident, title=title, year=1909 if "1909" in ident else None, at=round(st, 1), len=round(L, 2), colour=False,
                     source=f"https://archive.org/details/{ident}", license=lic)
    os.remove(src); print(ident, round(dur), "s", n, "clips", flush=True)
    json.dump(CL, open("src/clips.json", "w"), indent=1); json.dump(CR, open("src/clip-credits.json", "w"), indent=1)
print(len(CL["wright"]), "wright clips")
