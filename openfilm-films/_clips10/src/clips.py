# The owner's clips for video 10 "Play" (sent 2026-12-02) as clean 16:9 1920x1080 clips in assets/clips/, in their original
# colour (the film adds the muted grade and grain). Each entry: crop w:h:x:y in source pixels (16:9, chosen on contact
# sheets, cropdetect and a Tesseract text scan to cut away bars, burned-in captions, credits and logos) and the stretches to
# keep. Where captions could not be cropped away, those scenes are cut (the owner's rule); a clip kept in several stretches
# becomes clipNNa, clipNNb... Black at the head or tail of a stretch, and black gaps inside it, are dropped automatically.
# Clip 05 (reel/Dc3kU2fIhh7) never downloaded; clip 18 is left out (a moving watermark across the picture).
# Speech clips S013/S017/S018 keep their own sound and, at the owner's request (2026-12-02), their own burned-in captions:
#   shown whole. S013 is already 16:9 (black side bars around the studio shots); S017 is 4:3, pillarboxed on black; S018
#   loses 18 px at each side.
#   python3 src/clips.py RAW_DIR [NN ...]
import subprocess, sys, os, re
RAW = sys.argv[1]; OUT = "assets/clips"; os.makedirs(OUT, exist_ok=True)
C = {
 "01": ("576:324:0:126", [(0, 18.0), (23.0, None)]),   # square; "Written by" credit 18-23 s cut
 "02": ("1080:608:0:236", None), "03": ("1080:608:0:236", None), "04": ("1088:612:0:238", None),
 "06": ("1440:810:0:135", None), "07": ("1620:911:0:84", None), "08": ("1440:810:0:135", None),
 "09": ("1440:810:0:135", None), "10": ("1264:711:0:112", None), "11": ("980:551:0:11", None),   # 11 black and white
 "12": ("708:398:24:0", None), "13": ("1422:800:248:140", None),  # 13 letterboxed; black gap in the middle dropped
 "14": ("1440:810:0:135", None), "15": ("996:560:0:79", None), "16": ("1916:1078:0:0", None),
 "17": ("1080:608:0:56", None), "19": ("1440:810:0:135", None), "20": ("1440:810:0:135", None),
 "21": ("1440:810:0:135", None), "22": ("1440:810:0:135", None),
 "23": ("1914:1077:0:1", [(1.6, 15.5)]),            # "ENERGY" title at the head and "HUDSONFILMS" end card cut
 "24": ("768:432:0:72", None), "25": ("1440:810:0:135", None), "26": ("1436:808:233:40", None),
 "27": ("590:332:65:474", None),                   # small framed picture inside a vertical video
 "28": ("1080:608:0:679", None), "29": ("1440:810:0:135", None),
  "30": ("1080:608:0:40", None),                   # vertical; subtitles at the foot cropped away
 "31": ("1440:810:0:135", None), "32": ("1916:1078:0:0", None), "33": ("1080:608:0:236", None),
}
S = {"S013": "1916:1078:0:0", "S017": "pad", "S018": "1240:698:18:10"}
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
