# The owner's clips for video 11 "The Man You're Becoming Is Watching You" (sent 2026-12-02, evening) as clean 16:9
# 1920x1080 clips in assets/clips/, in their original colour (the film adds the muted grade and grain). Each entry: crop
# w:h:x:y in source pixels (16:9, chosen on contact sheets, cropdetect and a Tesseract text scan to cut away bars,
# burned-in text, watermarks and end cards) and the stretches to keep. Signs and writing that are part of the scene stay.
# Speech clips S002 (Brian Tracy) and S029 (The Pursuit of Happyness) are kept whole with their own sound and captions.
#   python3 src/clips.py RAW_DIR [NN ...]
import subprocess, sys, os, re
RAW = sys.argv[1]; OUT = "assets/clips"; os.makedirs(OUT, exist_ok=True)
C = {
 "01": ("640:358:0:0", None), "02": ("720:405:0:125", None), "03": ("1440:810:0:135", None),
 "04": ("1080:608:0:655", None),                     # vertical; picture band y 420-1498
 "05": ("960:540:0:90", None), "06": ("1916:1070:0:4", None), "07": ("1440:810:0:59", None),
 "08": ("1080:608:0:236", [(0, 15.8)]),              # "Wolis" signature card at the end cut
 "09": ("537:302:150:209", [(0, 3.5)]),              # scrolling end-title text from 3.5 s cut
 "11": ("1080:608:0:492", None),                     # vertical; picture band y 342-1600
 "12": ("1920:1080:0:0", None), "13": ("1460:821:0:128", None), "14": ("1920:1080:0:0", None),
 "15": ("1916:1078:0:0", None), "16": ("1436:808:2:136", None), "17": ("1916:1078:0:0", None),
 "18": ("1100:619:0:0", None),                       # "WELKIN" watermark bottom right cropped away
 "19": ("1498:843:0:117", None), "20": ("1080:608:0:656", None),   # 20 vertical; picture band y 556-1364
 "21": ("1080:608:0:236", None), "22": ("1914:1077:0:1", None), "23": ("1916:1078:0:0", None),
 "24": ("1440:810:0:135", None), "25": ("908:511:172:48", None),
 "27": ("720:405:0:158", None),                      # anime edit, letterboxed in a square
}
S = {"S002": "1920:1080:0:0", "S029": "pad"}
def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)
def blacks(f, crop):
    e = subprocess.run(["ffmpeg", "-i", f, "-vf", f"crop={crop},blackdetect=d=0.2:pix_th=0.08", "-an", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", e)]
VF = lambda crop: f"crop={crop},scale=1920:1080:flags=lanczos,setsar=1,fps=30,format=yuv420p"
ONLY = sys.argv[2:]
for k, (crop, keep) in C.items():
    if ONLY and k not in ONLY: continue
    src = f"{RAW}/{k}.mp4"
    if not os.path.exists(src): print(k, "missing"); continue
    d = dur(src); bl = blacks(src, crop); parts = []
    for a, b in keep or [(0, None)]:
        b = b or d; segs = [(a, b)]
        for s, e in bl:                                   # drop black spans inside each stretch
            segs = [x for sa, sb in segs for x in ((sa, min(sb, s)), (max(sa, e), sb)) if x[1] - x[0] > 0.6]
        parts += segs
    for j, (a, b) in enumerate(parts):
        name = f"clip{k}" + ("abcdefgh"[j] if len(parts) > 1 else "")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", src, "-vf", VF(crop), "-an",
                        "-c:v", "libx264", "-crf", "22", "-preset", "medium", f"{OUT}/{name}.mp4"], check=True)
        print(name, f"{a:.1f}-{b:.1f}", flush=True)
for k, crop in S.items():                                  # speech clips: whole, with their sound
    if ONLY and k not in ONLY: continue
    vf = "scale=-2:1080:flags=lanczos,pad=1920:1080:(ow-iw)/2:0:black,setsar=1,fps=30,format=yuv420p" if crop == "pad" else VF(crop)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{RAW}/{k}.mp4", "-vf", vf, "-c:v", "libx264", "-crf", "22",
                    "-preset", "medium", "-c:a", "aac", "-b:a", "192k", f"{OUT}/{k}.mp4"], check=True)
    print(k, "speech", flush=True)
