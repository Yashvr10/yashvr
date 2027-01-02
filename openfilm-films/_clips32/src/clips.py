# The owner's clips for video 32 "Why You Can Never Forget Your First Love" (ids as in src/reels.txt):
# sNN the owner's reels for scene NN (s03 covers scenes 3-5 as one stretch), pNN the pool for the other scenes, placed by fit.
# No speech clips (owner rule from video 17 on). AUDIO clips keep their own sound for the "greatness" original-audio moments.
# Each clip: its picture area (cropdetect, area.json), cropped to 16:9 (centred, from the top, or as OVER says), and the stretches to keep.
# Burned-in captions, watermarks and titles are cropped away or cut out (owner rules, 2026-12-01; p24 "cut the scene with text").
# Look: warm, gently muted, filmic (the halftone grade's base; the dot screen is added in render.py); black-and-white sources stay so.
#   python3 src/clips.py scan RAW_DIR [clip ...]   -> src/avail.json
#   python3 src/clips.py export RAW_DIR USES OUT [PLAN] -> OUT/<name>-b.mp4 (the used stretch, graded; AUDIO clips with sound)
import subprocess, sys, os, re, json
HERE = os.path.dirname(os.path.abspath(__file__))
AREA = json.load(open(os.path.join(HERE, "area.json")))   # clip -> [w, h, x, y] picture area
TOP = "top"                                              # 16:9 crop from the top of the picture: clears low captions
OVER = {
 "p11": (TOP, None),                 # above the song-lyric subtitles
 "p28": (TOP, None),                 # above the subtitles
 "s01": (TOP, None),                 # above the film's subtitles (low, all through)
 "p24": (TOP, [(4.1, 17.6)]),        # above the corner watermark; the "Made by" title (2.5-4.0 s) cut out
 "p10": (None, [(0, 7.2)]),          # the "DOS MUNDOS" title (7.3 s on) cut out
 "p27": ("900:506:0:35", None),      # clear of the watermark on the right
 "p26": (None, [(10.0, 34.6)]),      # film subtitles mid-frame in the first 10 s: cut
}                    # clip -> (crop "w:h:x:y", or TOP, or None for centred; [(keep_from, keep_to), ...] or None)
MERGE = set()                                           # brief dips to black inside the reel's own edit: kept (one stretch)
SPEECH = ()
AUDIO = set()                      # unused: plan.json "audio" lists the clips whose own sound plays (narration paused)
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
LOOK = ("eq=contrast=1.04:saturation=1.08:gamma=1.04,curves=all='0/0.025 1/1',colorbalance=rm=0.04:gm=0.01:bm=-0.04:rh=0.03:bh=-0.03,"
        "format=gbrp,split[la][lb];[lb]curves=all='0/0 0.6/0.05 1/1',gblur=sigma=24[lg];[la][lg]blend=all_mode=screen:all_opacity=0.32,"
        "vignette=angle=PI/5")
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
            if k in MERGE: segs = [(segs[0][0], segs[-1][1])]
            av[k] = [(round(a + 0.05, 2), round(b - 0.05, 2)) for a, b in segs]
            print(k, crop16(k), round(sum(b - a for a, b in av[k]), 1), flush=True)
        json.dump(av, open(P, "w"), indent=0)
    else:
        uses, OUT = json.load(open(sys.argv[3])), sys.argv[4]; os.makedirs(OUT, exist_ok=True)
        EX = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}; SLOW = EX.get("slow", {}); AUDIO_USE = set(EX.get("audio", []))
        for k, (a, b) in uses.items():
            sp = SLOW.get(k, 1.0); slow = f",setpts=(PTS-STARTPTS)/{sp}" if sp != 1.0 else ""
            if k in SPEECH:                                  # the whole picture, rounded, inset to the frame's height
                w, h, x, y = AREA[k]; pw = round(w * H / h / 2) * 2
                mk = f"{OUT}/.mask-{pw}x{H}.png"; os.path.exists(mk) or mask(pw, H, mk)
                vf = f"[0:v]crop={w}:{h}:{x}:{y},scale={pw}:{H}:flags=lanczos,setsar=1,fps=30,pad=1920:1080:(ow-iw)/2:(oh-ih)/2[p];[p][1:v]overlay=0:0,format=yuv420p"
                au = ["-c:a", "aac", "-b:a", "192k"]
            else:
                L = b - a; mk = None
                vf = (f"[0:v]crop={crop16(k)},scale=1920:1080:flags=lanczos,setsar=1{slow},fps=30,"
                      f"scale=w='trunc(1920*(1+0.06*t/{L:.3f})/2)*2':h='trunc(1080*(1+0.06*t/{L:.3f})/2)*2':eval=frame,crop=1920:1080,"
                      f"{LOOK},format=yuv420p")
                au = ["-c:a", "aac", "-b:a", "192k", "-af", f"atempo={1/sp:.4f}" if sp != 1.0 else "anull"] if k in AUDIO_USE else ["-an"]
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a * sp:.3f}", "-to", f"{b * sp:.3f}", "-i", f"{RAW}/{k}.mp4", *(["-i", mk] if mk else []),
                            "-filter_complex", vf, *au, "-c:v", "libx264", "-crf", "21", "-maxrate", "12M", "-bufsize", "24M",
                            "-preset", "medium", f"{OUT}/{k}-b.mp4"], check=True)
            print(k, f"{a:.1f}-{b:.1f}", f"speed {sp}" if sp != 1.0 else "", flush=True)
