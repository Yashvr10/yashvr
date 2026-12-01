# The owner's clips for video 09 (sent 2026-12-01, evening) as clean 16:9 1920x1080 silent clips in assets/clips/, in their
# original colour (the film adds the muted grade and grain). Each entry: crop w:h:x:y in source pixels (16:9, chosen on
# contact sheets and a Tesseract text scan to cut away black bars, burned-in subtitles, watermarks and end-card logos), and
# the stretches to keep. Where captions could not be cropped away, those scenes are cut (the owner's rule); a clip kept in
# two stretches becomes clipNNa and clipNNb. Leading/trailing black is trimmed automatically.
#   python3 src/clips.py RAW_DIR [NN ...]
import subprocess, sys, os, re
RAW = sys.argv[1]; OUT = "assets/clips"; os.makedirs(OUT, exist_ok=True)
C = {
 "01": ("1080:608:0:236", None),                 # square; subtitles at the bottom (9-14 s) cropped away
 "02": ("1440:810:0:135", None),
 "03": ("1440:810:0:60", None),                  # yellow subtitles at the bottom throughout, cropped away
 "04": ("1440:810:0:135", [(0, 9.8)]),           # "@SHOTBYGUR" end card cut
 "05": ("720:405:0:150", None),                  # square
 "06": ("1080:608:0:0", None),
 "07": ("1440:810:0:874", None),                 # vertical; 16:9 band
 "08": ("720:405:0:170", [(0, 26.0)]),           # "REALB" end card cut
 "09": ("1080:608:0:642", None),                 # vertical; band y 604-1288
 "10": ("960:540:0:90", None),
 "11": ("1440:810:0:874", None),                 # vertical; 16:9 band
 "12": ("720:405:0:120", None),                  # square
 "13": ("1080:608:0:100", None),
 "14": ("1440:810:0:135", [(0, 9.8)]),           # "@ethan.fernando" watermark at the end cut
 "15": ("1080:608:0:150", None),                 # square
 "16": ("1440:810:0:135", None),
 "17": ("960:540:0:60", None),                   # subtitles at the bottom (7-10 s) cropped away
 "19": ("1280:720:134:0", [(0, 51.5)]),          # wide; "TACODMR" logo at the end cut
 "20": ("1440:810:0:60", None),                  # "@SHOTBYGUR" watermark at the bottom left cropped away
 "21": ("1080:608:0:656", None),                 # vertical; band y 638-1282
 "22": ("1440:810:0:135", None),
 "23": ("1440:810:0:874", None),                 # vertical; 16:9 band
 "24": ("576:324:0:350", None),                  # vertical; 4:3 band y 296-728
 "25": ("768:432:0:72", None),
 "26": ("480:270:0:100", None),
 "27": ("1080:608:0:200", [(0, 7.6), (10.6, None)]),   # "def" logo 8-10 s cut; small bottom logo cropped away
 "28": ("1080:608:0:236", None),                 # square
 "29": ("1232:693:0:100", None),
 "30": ("960:540:0:90", None),
 "31": ("1038:584:21:668", None),                # vertical; band y 668-1252
 "32": ("960:540:0:60", None),                   # subtitles at the bottom throughout, cropped away
 "33": ("1080:608:0:656", [(0, 15.8)]),          # vertical, square band y 420-1500; "VELKRISFILMS" end card cut
 "34": ("720:405:0:400", None),                  # vertical; subtitles at the foot of the band cropped away
 "35": ("808:455:0:60", None),
 "36": ("1916:1078:0:0", None),
 "37": ("1620:911:0:85", None),
 "38": ("1440:810:0:60", None),                  # subtitles at the bottom throughout, cropped away
 "39": ("1440:810:0:135", None),
 "40": ("960:540:0:90", None),
 "41": ("1916:1078:0:0", None),
 "42": ("1920:1080:0:0", None),
 "43": ("1080:608:0:56", None),
 "44": ("1916:1078:0:0", [(0, 22.8), (25.6, None)]),   # "playdigest" overlay 23-25.5 s cut
 "45": ("1920:1080:0:0", None),
}
def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)
def blacks(f, crop):
    e = subprocess.run(["ffmpeg", "-i", f, "-vf", f"crop={crop},blackdetect=d=0.2:pix_th=0.08", "-an", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", e)]
ONLY = sys.argv[2:]
for k, (crop, keep) in C.items():
    if ONLY and k not in ONLY: continue
    src = f"{RAW}/{k}.mp4"
    if not os.path.exists(src): print(k, "missing"); continue
    d = dur(src); bl = blacks(src, crop); keep = keep or [(0, None)]
    for j, (a, b) in enumerate(keep):
        b = b or d
        for s, e in bl:                     # trim black at the head or the tail of each stretch
            if s <= a + 0.05 and e > a: a = max(a, e)
            elif e >= b - 0.1 and s < b: b = min(b, s)
        name = f"clip{k}" + ("abcd"[j] if len(keep) > 1 else "")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", src,
                        "-vf", f"crop={crop},scale=1920:1080:flags=lanczos,setsar=1,fps=30,format=yuv420p", "-an",
                        "-c:v", "libx264", "-crf", "20", "-preset", "medium", f"{OUT}/{name}.mp4"], check=True)
        print(name, f"{a:.1f}-{b:.1f}", flush=True)
