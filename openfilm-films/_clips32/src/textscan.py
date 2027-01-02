# Finds burned-in text in the 16:9 crop of each clip: tesseract on frames twice a second; prints the times with words found.
#   python3 src/textscan.py RAW_DIR [clip ...]  -> src/text.json {clip: [[t, "words"], ...]}
import sys, os, json, subprocess, tempfile, re
sys.argv += [] ; RAW = sys.argv[1]; only = sys.argv[2:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location("clips", os.path.join(os.path.dirname(os.path.abspath(__file__)), "clips.py")); C = importlib.util.module_from_spec(spec)
sys_argv = sys.argv; sys.argv = ["x", "none", RAW]; spec.loader.exec_module(C); sys.argv = sys_argv
out = {}
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "text.json")
if only and os.path.exists(P): out = json.load(open(P))
for k in sorted(C.AREA):
    if only and k not in only: continue
    d = tempfile.mkdtemp()
    subprocess.run(["ffmpeg", "-v", "error", "-i", f"{RAW}/{k}.mp4", "-vf", f"crop={C.crop16(k)},scale=1280:720,fps=2,format=gray", f"{d}/f%04d.png"], check=True)
    hits = []
    for f in sorted(os.listdir(d)):
        t = (int(f[1:5]) - 1) / 2
        s = subprocess.run(["tesseract", f"{d}/{f}", "-", "--psm", "11"], capture_output=True, text=True).stdout
        w = [x for x in re.findall(r"[A-Za-z]{3,}", s) if x.lower() not in ("the",)]
        if len(w) >= 1 and sum(len(x) for x in w) >= 5: hits.append([t, " ".join(w)[:60]])
    out[k] = hits; print(k, len(hits), hits[:6], flush=True)
json.dump(out, open(P, "w"), indent=0)
