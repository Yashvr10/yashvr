# The owner's clips for video 15 "The Fear of Being Ordinary" (31 reels sent 2026-12-07, 01-31) and speech clips S012,
# S024, S001. Each clip: its picture area (cropdetect, area.json), cropped to 16:9 (centred, or top-aligned where captions
# sit low), and the stretches to keep. Burned-in captions, watermarks and titles are cropped away or cut out (owner
# rules, 2026-12-01). Every clip is shown with rounded corners, inset in the frame on a dark ground (owner, 2026-12-07).
#   python3 src/clips.py scan RAW_DIR [clip ...]   -> src/avail.json  (usable stretches per clip, black spans removed)
#   python3 src/clips.py export RAW_DIR USES OUT [PLAN] -> OUT/<name>-b.mp4 (the used stretch, graded, grain, rounded frame);
#       PLAN (plan.json) gives "slow": {clip: speed}; those clips' USES times are on the slowed axis (raw time / speed)
import subprocess, sys, os, re, json
HERE = os.path.dirname(os.path.abspath(__file__))
AREA = json.load(open(os.path.join(HERE, "area.json")))   # clip -> [w, h, x, y] picture area
AREA.update({"S012": [1440, 1080, 0, 0], "S024": [1652, 1080, 0, 0], "S001": [1080, 748, 0, 586]})
TOP = "top"                                              # 16:9 crop from the top of the picture: clears low captions
OVER = {
 "02": (TOP, None),                                      # subtitles at 0.9 of the height (Ratatouille part)
 "03": ("1380:776:0:130", [(0, 18.9), (21.0, None)]),    # "WTF CINEMA" watermark top right; "LONG LIVE, CHILE." title
 "04": (None, [(0, 13.4)]),                              # "OCEAN'S" title at the end
 "05": (TOP, [(6.6, 7.8), (9.3, None)]),                 # opening text cards; "cinelated" watermark mid-frame at 8.3 s, low later
 "06": (None, [(0, 18.0)]),                              # "PUSHER II" title
 "12": (TOP, None),                                      # subtitles
 "14": (None, [(0, 16.5)]),                              # overlaid lyrics from 17 s
 "15": ("1440:810:0:20", None),                          # subtitles at 0.9
 "16": (TOP, [(9.0, None)]),                             # logo intro; copyright line at the bottom at the end
 "18": (TOP, None), "20": (TOP, None), "22": (TOP, None), "24": (TOP, None), "28": (TOP, None),   # subtitles
 "21": ("1016:572:128:0", None),                         # big captions at 0.85
 "29": ("720:405:0:100", None),                          # Chinese and English subtitles low
 "30": ("1686:948:115:0", None),                         # subtitles at 0.93
 "31": ("1418:798:249:0", None),                         # subtitles and a title at 0.8
}                    # clip -> (crop "w:h:x:y", TOP or None for the centred 16:9 crop, [(keep_from, keep_to), ...] or None)
SPEECH = ("S012", "S024", "S001")                         # shown whole with their own sound and captions
# the frame: picture inset with rounded corners on a dark ground
W, H, R, BG = 1792, 1008, 40, (11, 11, 12)
def crop16(k):
    o = OVER.get(k, (None, None))[0]; w, h, x, y = AREA[k]
    if o and o != TOP: return o
    if w * 9 > h * 16: cw = (h * 16 // 9) // 2 * 2; return f"{cw}:{h}:{x + (w - cw) // 2}:{y}"
    ch = (w * 9 // 16) // 2 * 2; return f"{w}:{ch}:{x}:{y if o == TOP else y + (h - ch) // 2}"
def keep(k): return OVER.get(k, (None, None))[1]
def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)
def blacks(f, crop):
    e = subprocess.run(["ffmpeg", "-i", f, "-vf", f"crop={crop},blackdetect=d=0.2:pix_th=0.08", "-an", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", e)]
def mask(w, h, path):
    """1920x1080 PNG: dark ground with a transparent rounded hole of w x h in the middle"""
    from PIL import Image, ImageDraw
    m = Image.new("RGBA", (1920, 1080), BG + (255,)); hole = Image.new("L", (1920 * 4, 1080 * 4), 0)
    x0, y0 = (1920 - w) // 2 * 4, (1080 - h) // 2 * 4
    ImageDraw.Draw(hole).rounded_rectangle([x0, y0, x0 + w * 4 - 1, y0 + h * 4 - 1], R * 4, fill=255)
    hole = hole.resize((1920, 1080), Image.LANCZOS)          # anti-aliased corners
    a = Image.eval(hole, lambda v: 255 - v); m.putalpha(a); m.save(path)
# the clip look: colour kept, gently muted and filmic, visible grain (owner, 2026-12-01), a soft vignette
LOOK = "eq=saturation=0.86:contrast=1.04:gamma=0.98,curves=preset=medium_contrast,vignette=angle=PI/5,noise=alls=11:allf=t"
if __name__ == "__main__":
    mode, RAW = sys.argv[1], sys.argv[2]
    if mode == "scan":
        only = sys.argv[3:]; P = os.path.join(HERE, "avail.json")
        av = json.load(open(P)) if only and os.path.exists(P) else {}
        for k in sorted(AREA):
            if only and k not in only: continue
            if k in SPEECH: continue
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
        SLOW = json.load(open(sys.argv[5])).get("slow", {}) if len(sys.argv) > 5 else {}
        for k, (a, b) in uses.items():
            sp = SLOW.get(k, 1.0); slow = f",setpts=(PTS-STARTPTS)/{sp}" if sp != 1.0 else ""
            if k in SPEECH:                                  # the whole picture, rounded, inset to the frame's height
                w, h, x, y = AREA[k]; pw = round(w * H / h / 2) * 2
                mk = f"{OUT}/.mask-{pw}x{H}.png"; os.path.exists(mk) or mask(pw, H, mk)
                vf = f"[0:v]crop={w}:{h}:{x}:{y},scale={pw}:{H}:flags=lanczos,setsar=1,fps=30,pad=1920:1080:(ow-iw)/2:(oh-ih)/2[p];[p][1:v]overlay=0:0,format=yuv420p"
                au = ["-c:a", "aac", "-b:a", "192k"]
            else:
                mk = f"{OUT}/.mask-{W}x{H}.png"; os.path.exists(mk) or mask(W, H, mk)
                vf = f"[0:v]crop={crop16(k)},scale={W}:{H}:flags=lanczos,setsar=1{slow},fps=30,{LOOK},pad=1920:1080:(ow-iw)/2:(oh-ih)/2[p];[p][1:v]overlay=0:0,format=yuv420p"
                au = ["-an"]
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a * sp:.3f}", "-to", f"{b * sp:.3f}", "-i", f"{RAW}/{k}.mp4", "-i", mk,
                            "-filter_complex", vf, *au, "-c:v", "libx264", "-crf", "21", "-maxrate", "12M", "-bufsize", "24M",
                            "-preset", "medium", f"{OUT}/{k}-b.mp4"], check=True)
            print(k, f"{a:.1f}-{b:.1f}", f"speed {sp}" if sp != 1.0 else "", flush=True)
