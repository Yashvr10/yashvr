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
}
for k, (a, b, crop) in C.items():
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(a)] + (["-to", str(b)] if b else []) + ["-i", f"{RAW}/{k}.mp4",
           "-vf", f"crop={crop},scale=1920:1080:flags=lanczos,setsar=1,fps=30,format=yuv420p", "-an",
           "-c:v", "libx264", "-crf", "20", "-preset", "medium", f"{OUT}/clip{k}.mp4"]
    subprocess.run(cmd, check=True); print(k, flush=True)
