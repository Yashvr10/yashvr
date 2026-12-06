# The owner's clips for video 12 "Why Do We Fall?" (sent 2026-12-03/04), plus free Mixkit stock for the baby scenes.
# Each entry: crop w:h:x:y in source pixels (16:9, chosen on contact sheets, cropdetect and a Tesseract text scan to cut
# away bars, subtitles, watermarks and end cards) and the stretches to keep. Writing that is part of the scene stays.
# Speech clips S006 (Batman Begins), S020 (Shi Heng Yi), S030 (a reading of "If-") stay whole with their own sound.
#   python3 src/clips.py scan RAW_DIR [clip ...]  -> src/avail.json  (usable stretches per clip, black spans removed)
#   python3 src/clips.py export RAW_DIR USES OUT -> OUT/<name>.mp4  (only the used stretch of each clip, graded, grain)
import subprocess, sys, os, re, json
C = {
 "01": ("720:405:0:380", None), "02": ("720:405:0:180", None),
 "03": ("1080:608:0:236", None), "04": ("1080:608:0:236", None),
 "05": ("1080:608:0:296", None),                        # "BlackScar" watermark at the very bottom cropped away
 "06": ("1440:810:0:60", None),                         # subtitles at y 0.85-0.91 cropped away
 "07": ("663:373:28:446", None),                        # vertical; picture band y 446-872, subtitles from y 819 cropped
 "08": ("960:540:100:90", None),                        # watermark top right and captions at the bottom cropped away
 "09": ("1080:608:0:0", None), "10": ("1920:1080:0:0", None),
 "11": ("1440:810:0:135", None),
 "12": ("1440:810:0:135", [(0, 17.2), (18.7, None)]),    # "CINECROWD" watermark cropped; title card at 17.5-18 cut
 "13": ("1272:716:0:1", None), "14": ("768:432:0:467", None), "15": ("960:540:0:90", None),
 "17": ("1080:608:0:620", None),                        # vertical; header caption above the picture cropped away
 "18": ("720:405:0:158", None), "19": ("960:540:0:90", None),
 "20": ("1440:810:0:100", None),                        # "CINEMA NERD" tag and subtitles cropped away
 "21": ("1440:810:0:135", None),
 "22": ("1280:720:0:0", [(0, 13.6)]),                   # "ZAYZ" end card cut
 "23": ("1088:612:0:662", None), "24": ("1916:1078:0:0", None),
 "25": ("1130:636:75:2", None),
 "26": ("1080:608:0:640", None),                        # vertical; caption above the picture cropped away
 "27": ("1080:608:0:610", None),                        # vertical; subtitles at y 1229+ cropped away
 "28": ("960:540:0:255", None), "29": ("1018:572:0:1", None),
 "30": ("1016:572:32:673", None),                       # vertical; picture band only
 "32": ("720:405:0:158", None), "33": ("1296:729:0:175", None), "35": ("1080:608:0:0", None),
 "36": ("960:540:0:90", None), "37": ("1916:1078:0:0", None),
 "38": ("1440:810:0:120", None),                        # subtitles at y 0.91-0.96 cropped away
 "39": ("1620:911:0:85", None), "40": ("1440:810:0:135", None),
 "41": ("1916:1078:0:0", [(0, 10.2)]),                  # "STEVENISH" end card cut
 "42": ("1916:1078:0:0", None),
 "43": ("832:468:125:626", None),                       # vertical; picture band only
 "44": ("960:540:0:88", None), "45": ("720:405:0:162", None), "46": ("960:540:0:90", None),
 "47": ("1440:810:0:100", None),                        # subtitles at y 0.87+ cropped away
}
# baby part (owner, 2026-12-06): six child-Naruto clips B1-B6 replace 01, 02 and the Mixkit stock
C.update({
 "B1": ("720:405:0:158", None),                         # square; centre band
 "B2": ("1440:810:0:100", None),                        # subtitles at the bottom cropped away
 "B3": ("960:540:0:90", [(0, 8.4), (11.1, None)]),       # subtitles cropped; "@.omxu" watermark scene cut
 "B4": ("1916:1078:0:0", None),
 "B5": ("560:315:40:0", None),                          # subtitles and a corner tag at the bottom cropped away
 "B6": ("1920:1076:0:0", [(6.9, None)]),                 # kinetic yellow words over the first 6.8 s cut
})
# not used: 16, 31 and 34 (near-black vertical clips; 34 also carries an "@prithvi021" watermark)
STOCK = ["M11670", "M11554", "M21713", "M49952", "M7754", "M27551", "M7763", "M48171"]   # Mixkit, 1280x720 / 1920x1080
for m in STOCK: C[m] = ("iw:ih:0:0", None)
SPEECH = {"S006": "pad", "S020": "pad", "S030": "1916:1078:0:0"}
B_W = set()                                             # clips that are black and white in the source stay so
def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)
def blacks(f, crop):
    e = subprocess.run(["ffmpeg", "-i", f, "-vf", f"crop={crop},blackdetect=d=0.2:pix_th=0.08", "-an", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", e)]
# the clip look: colour kept, gently muted and filmic, visible grain (owner, 2026-12-01)
LOOK = "eq=saturation=0.86:contrast=1.04:gamma=0.98,curves=preset=medium_contrast,noise=alls=11:allf=t"
VF = lambda crop: f"crop={crop},scale=1920:1080:flags=lanczos,setsar=1,fps=30,{LOOK},format=yuv420p"
if __name__ == "__main__":
    mode, RAW = sys.argv[1], sys.argv[2]
    if mode == "scan":                                   # scan RAW [clip ...]: only those, kept with the rest
        only = sys.argv[3:]; av = json.load(open("src/avail.json")) if only else {}
        for k, (crop, keep) in C.items():
            if only and k not in only: continue
            src = f"{RAW}/{k}.mp4"
            if not os.path.exists(src): print(k, "missing"); continue
            d = dur(src); bl = blacks(src, crop); segs = []
            for a, b in keep or [(0, None)]:
                s = [(a, b or d)]
                for x0, x1 in bl:
                    s = [x for sa, sb in s for x in ((sa, min(sb, x0)), (max(sa, x1), sb)) if x[1] - x[0] > 0.6]
                segs += s
            av[k] = [(round(a + 0.05, 2), round(b - 0.05, 2)) for a, b in segs]
            print(k, round(sum(b - a for a, b in av[k]), 1), flush=True)
        json.dump(av, open("src/avail.json", "w"), indent=0)
    else:
        uses, OUT = json.load(open(sys.argv[3])), sys.argv[4]; os.makedirs(OUT, exist_ok=True)
        for k, (a, b) in uses.items():                   # one file per clip: its used stretch, a little margin
            if k in SPEECH:
                vf = ("scale=-2:1080:flags=lanczos,pad=1920:1080:(ow-iw)/2:0:black" if SPEECH[k] == "pad"
                      else f"crop={SPEECH[k]},scale=1920:1080:flags=lanczos") + f",setsar=1,fps=30,noise=alls=11:allf=t,format=yuv420p"
                au = ["-c:a", "aac", "-b:a", "192k"]
            else:
                vf = VF(C[k][0]); au = ["-an"]
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", f"{RAW}/{k}.mp4", "-vf", vf,
                            *au, "-c:v", "libx264", "-crf", "21", "-preset", "medium", f"{OUT}/{k}.mp4"], check=True)
            print(k, f"{a:.1f}-{b:.1f}", flush=True)
