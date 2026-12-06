# The owner's clips for video 13 "Is It Too Late to Start Over?" (sent 2026-12-06), 01-42, and speech clips S010, S014, S015.
# Each clip: its picture area (cropdetect), cropped to 16:9 around the centre unless an override says otherwise, and the
# stretches to keep. Burned-in captions, watermarks and end cards are cropped away or cut out (owner rules, 2026-12-01).
#   python3 src/clips.py scan RAW_DIR [clip ...]   -> src/avail.json  (usable stretches per clip, black spans removed)
#   python3 src/clips.py export RAW_DIR USES OUT    -> OUT/<name>-b.mp4 (the used stretch, graded, grain, vignette)
import subprocess, sys, os, re, json
AREA = json.load(open(os.path.join(os.path.dirname(__file__), "area.json")))   # clip -> [w, h, x, y] picture area
OVER = {
 "32": ("660:371:28:448", None),                       # vertical; rounded picture band inside a grey frame
 "26": ("1444:812:0:60", None),                        # top-aligned crop clears the bottom caption band
 "30": ("1058:595:111:0", None),                       # subtitles sit at 0.9 of the height
 "17": (None, [(9.8, 13.1), (14.0, None)]),            # burned-in captions at 0-9.5 s and 13.5 s
 "28": (None, [(0, 3.2), (5.2, None)]),                # title card around 3.9 s
 "16": (None, [(3.0, None)]),                          # "LOST" title at the start
 "34": (None, [(0, 48)]),                              # end card
 "37": (None, [(0, 74)]),                              # end card
 "15": (None, [(0, 2.4), (3.4, None)]),                # "VISIONIST" watermark on the cavalry shot
}                    # clip -> (crop "w:h:x:y" or None for the centred 16:9 crop, [(keep_from, keep_to), ...] or None)
SPEECH = {"S010": "pad", "S014": "pad", "S015": "pad"}   # shown whole with their own sound and captions
def crop16(k):
    if k in OVER and OVER[k][0]: return OVER[k][0]
    w, h, x, y = AREA[k]
    if w * 9 > h * 16: cw = (h * 16 // 9) // 2 * 2; return f"{cw}:{h}:{x + (w - cw) // 2}:{y}"
    ch = (w * 9 // 16) // 2 * 2; return f"{w}:{ch}:{x}:{y + (h - ch) // 2}"
def keep(k): return OVER.get(k, (None, None))[1]
def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)
def blacks(f, crop):
    e = subprocess.run(["ffmpeg", "-i", f, "-vf", f"crop={crop},blackdetect=d=0.2:pix_th=0.08", "-an", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", e)]
# the clip look: colour kept, gently muted and filmic, visible grain (owner, 2026-12-01), a soft vignette (editing style, 2026-12-06)
LOOK = "eq=saturation=0.86:contrast=1.04:gamma=0.98,curves=preset=medium_contrast,vignette=angle=PI/5,noise=alls=11:allf=t"
VF = lambda crop: f"crop={crop},scale=1920:1080:flags=lanczos,setsar=1,fps=30,{LOOK},format=yuv420p"
if __name__ == "__main__":
    mode, RAW = sys.argv[1], sys.argv[2]
    if mode == "scan":
        only = sys.argv[3:]; P = os.path.join(os.path.dirname(__file__), "avail.json")
        av = json.load(open(P)) if only and os.path.exists(P) else {}
        for k in sorted(AREA):
            if only and k not in only: continue
            if OVER.get(k) == "drop": continue
            src = f"{RAW}/{k}.mp4"; d = dur(src); bl = blacks(src, crop16(k)); segs = []
            for a, b in keep(k) or [(0, None)]:
                s = [(a, b or d)]
                for x0, x1 in bl:
                    s = [x for sa, sb in s for x in ((sa, min(sb, x0)), (max(sa, x1), sb)) if x[1] - x[0] > 0.6]
                segs += s
            av[k] = [(round(a + 0.05, 2), round(b - 0.05, 2)) for a, b in segs]
            print(k, crop16(k), round(sum(b - a for a, b in av[k]), 1), flush=True)
        json.dump(av, open(P, "w"), indent=0)
    else:
        uses, OUT = json.load(open(sys.argv[3])), sys.argv[4]; os.makedirs(OUT, exist_ok=True)
        for k, (a, b) in uses.items():
            if k in SPEECH:
                vf = "scale=-2:1080:flags=lanczos,pad=1920:1080:(ow-iw)/2:0:black,setsar=1,fps=30,format=yuv420p"
                au = ["-c:a", "aac", "-b:a", "192k"]
            else:
                vf = VF(crop16(k)); au = ["-an"]
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", f"{RAW}/{k}.mp4", "-vf", vf,
                            *au, "-c:v", "libx264", "-crf", "21", "-maxrate", "12M", "-bufsize", "24M", "-preset", "medium", f"{OUT}/{k}-b.mp4"], check=True)
            print(k, f"{a:.1f}-{b:.1f}", flush=True)
