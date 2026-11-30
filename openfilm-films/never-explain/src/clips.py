# Converts the owner's clips (clips07/raw/NN.mp4) to clean 16:9 1920x1080 silent clips in assets/clips/.
# Each entry: (trim start, trim end or None, crop w:h:x:y in source pixels chosen to be 16:9 and to cut away any
# burned-in captions, watermarks, signatures or black bars). Checked by eye on contact sheets.
#   python3 src/clips.py RAW_DIR
import subprocess, sys, os
RAW = sys.argv[1]; OUT = "assets/clips"; os.makedirs(OUT, exist_ok=True)
C = {
 "01": (0, 6.9, "736:414:0:0"),          # Pinterest edit; autograph overlay from 7.9 s and pillarboxed shots cut
 "02": (0, None, "1536:864:192:0"),       # bottom subtitles cropped away (top 80 %)
 "03": (0, None, "1440:810:0:135"),       # 4:3 sepia church interior
 "04": (0, None, "1080:608:0:236"),       # square; "Tzztyson" watermark at the bottom cropped away
 "05": (0, None, "1916:1078:0:0"),
 "06": (0, None, "1440:810:0:875"),       # vertical with a 3:2 picture at y 800-1760
 "07": (0, None, "1080:608:0:238"),
 "08": (0, None, "1080:608:0:236"),
 "09": (0, None, "1080:608:0:236"),
 "10": (0, None, "960:540:0:90"),
 "11": (0, None, "720:405:0:40"),          # letterbox and the small bottom watermark cropped away
 "12": (0, None, "1018:573:0:0"),
 # batch 2
 "13": (0, None, "714:402:6:453"),        # vertical; picture band at y 270-1038
 "14": (0, None, "1440:810:0:60"),        # bottom subtitles cropped away
 "15": (0, None, "1080:608:0:236"),       # small bottom watermark cropped away
 "17": (0, None, "1080:608:0:236"),
 "18": (0, None, "720:405:0:158"),
 "19": (0, None, "1440:810:0:135"),
 "22": (0, None, "1916:1078:0:0"),
 "23": (0, None, "1440:810:0:135"),
 "24": (0, None, "1440:810:0:0"),         # bottom subtitles cropped away
 "26": (0, None, "960:540:0:90"),
 "27": (0, None, "1076:605:0:238"),
 "28": (0, None, "1080:608:0:236"),
 "16": (0, None, "1916:1078:82:0"),       # wide 2080x1078 cropped to 16:9
 "20": (0, None, "1220:686:30:0"),
 "25": (0, None, "720:405:0:158"),
 # batch 3 and 4
 "29": (0, None, "1916:1078:0:0"),
 "30": (0, None, "1440:810:0:135"),
 "31": (0, None, "1920:1080:0:0"),
 "32": (0, None, "1080:608:0:236"),
 "33": (0, None, "1440:810:0:135"),
 "34": (0, None, "1920:1080:0:0"),
 "35": (0, None, "1916:1078:0:1"),
 "36": (0, 45, "1440:810:0:877"),         # vertical; picture band y 428-2136; drawing-on-easel promo from 45 s cut
 "37": (0, None, "1440:810:0:135"),
 "38": (0, None, "1440:810:0:135"),
 "40": (0, None, "576:324:0:350"),         # vertical; band y 222-802
 "41": (0, None, "1080:608:0:236"),
 "42": (0, None, "720:405:0:380"),         # vertical; band y 280-1002; "xraze7.ae" watermark (y ~940) cropped away
 "43": (0, 17.5, "1080:608:0:236"),        # Arabic text overlay from 18 s cut
 "44": (0, None, "1080:608:0:236"),
 "46": (0, None, "1916:1078:0:0"),
 "47": (0, None, "1440:810:0:135"),
 "39": (0, None, "1724:970:0:54"),        # game footage, night forest walk
 "45": (0, None, "1440:810:0:135"),
}
ONLY = sys.argv[2:]
for k, (a, b, crop) in C.items():
    if ONLY and k not in ONLY: continue
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(a)] + (["-to", str(b)] if b else []) + ["-i", f"{RAW}/{k}.mp4",
           "-vf", f"crop={crop},scale=1920:1080:flags=lanczos,setsar=1,fps=30,format=yuv420p", "-an",
           "-c:v", "libx264", "-crf", "20", "-preset", "medium", f"{OUT}/clip{k}.mp4"]
    subprocess.run(cmd, check=True); print(k, flush=True)
