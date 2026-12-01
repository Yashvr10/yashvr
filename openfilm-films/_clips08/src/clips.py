# The owner's clip batches 5 and 6 (sent 2026-11-30/12-01) as clean 16:9 1920x1080 silent clips in assets/clips/,
# kept in their original colour (the grade, muted colour plus grain, is applied by the film that uses them).
# Each entry: (trim start, trim end or None, crop w:h:x:y in source pixels, 16:9, chosen on contact sheets to cut
# away black bars, burned-in subtitles and watermarks). Leading/trailing black is trimmed automatically.
#   python3 src/clips.py RAW_DIR [NN ...]
import subprocess, sys, os, re
RAW = sys.argv[1]; OUT = "assets/clips"; os.makedirs(OUT, exist_ok=True)
C = {
 # batch 5 (01-25)
 "01": (0, None, "1916:1078:0:0"),
 "02": (0, None, "1440:810:0:135"),
 "03": (0, None, "1440:810:0:135"),
 "04": (0, None, "1440:810:0:135"),
 "05": (0, None, "1902:1070:1:4"),
 "06": (0, None, "1440:810:0:875"),       # vertical; picture band y 722-1838
 "07": (0, None, "1440:810:0:135"),
 "08": (0, None, "1916:1078:0:0"),
 "09": (0, None, "884:497:0:38"),
 "10": (0, None, "720:405:0:100"),        # square
 "11": (0, None, "1080:608:0:180"),       # square, black and white in the source
 "12": (0, None, "1080:608:0:100"),       # square
 "13": (0, None, "1760:990:80:0"),        # "(c) cinecut" watermark at the bottom cropped away
 "14": (0, None, "720:405:0:400"),        # vertical; band y 280-1000; black and white in the source
 "15": (0, None, "1080:608:0:656"),       # vertical; band y 656-1264; black and white in the source
 "16": (0, None, "1440:810:0:135"),
 "17": (0, None, "1080:608:0:150"),       # square
 "18": (0, None, "1440:810:0:100"),
 "19": (0, None, "1916:1078:0:0"),
 "20": (0, None, "1440:810:0:875"),       # vertical; band around y 850-1710
 "21": (0, None, "1440:810:0:135"),
 "22": (0, None, "1620:911:0:60"),
 "23": (0, None, "1620:911:0:85"),
 "24": (0, None, "640:360:0:60"),
 "25": (0, None, "1080:608:0:656"),       # vertical; band y 656-1264
 # batch 6 (26-44; 31 was a photo post, nothing to download)
 "26": (0, None, "1080:608:0:40"),        # bottom subtitles cropped away
 "27": (0, None, "1080:608:0:200"),
 "28": (0, None, "1440:810:0:135"),
 "29": (0, None, "1080:608:0:629"),       # vertical; band y 522-1398
 "30": (0, None, "1080:608:0:629"),       # vertical; band y 516-1406
 "32": (0, None, "1080:608:0:236"),       # square
 "33": (0, None, "860:484:0:150"),
 "34": (0, None, "1440:810:0:135"),
 "35": (0, None, "1080:608:0:140"),       # square
 "36": (0, None, "1440:810:0:135"),
 "37": (0, None, "640:360:0:60"),
 "38": (0, None, "1620:911:0:85"),
 "39": (0, None, "1760:990:40:45"),       # black bar on the right cropped away
 "40": (0, None, "714:402:3:0"),          # black and white in the source
 "41": (0, None, "720:405:0:120"),        # square; "THESCENESOFCINEMA" watermark at the bottom cropped away
 "42": (0, None, "1080:608:0:657"),       # vertical; band y 574-1390
 "43": (0, None, "1902:1070:7:4"),
 "44": (0, None, "1440:810:0:135"),
}
def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)
def blacks(f, crop):
    e = subprocess.run(["ffmpeg", "-i", f, "-vf", f"crop={crop},blackdetect=d=0.2:pix_th=0.08", "-an", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", e)]
ONLY = sys.argv[2:]
for k, (a, b, crop) in C.items():
    if ONLY and k not in ONLY: continue
    src = f"{RAW}/{k}.mp4"; d = dur(src); b = b or d
    for s, e in blacks(src, crop):          # trim black at the head or the tail
        if s <= a + 0.05: a = max(a, e)
        elif e >= b - 0.1: b = min(b, s)
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", src,
           "-vf", f"crop={crop},scale=1920:1080:flags=lanczos,setsar=1,fps=30,format=yuv420p", "-an",
           "-c:v", "libx264", "-crf", "20", "-preset", "medium", f"{OUT}/clip{k}.mp4"]
    subprocess.run(cmd, check=True); print(k, f"{a:.1f}-{b:.1f}", flush=True)
