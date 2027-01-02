"""The "greatness" house edit style (owner, 2027-01-02; STYLE.md, reference "The Cost of Greatness"): cards, word slams,
key-word landings and the white-silhouette transition, drawn frame by frame with PIL and rembg.

    import greatness as G
    G.card(path, kind, dur, words=(), title=None, num=None)
        kind "chapter": black, small red "CHAPTER N" then the title in tall red condensed caps, typed on word by word
        kind "red" | "black" | "lav" | "cream": full-screen colour card; words = [(text, t), ...] build one by one (white bold
             lower case on red/black/lav, red on cream); the quote card ("cream") sets the words in a larger serif italic
        kind "slam": one huge white condensed word filling the frame, on black (words = [(WORD, 0)])
    G.landing(frames, word, fps=30) -> frames   key-word landing over a clip: 1 frame full-width blurred grey-white word,
        then red condensed caps with a glow, half the frame wide, BEHIND the subject (rembg mask), settling for ~0.5 s
    G.silhouette(out_frame, in_frames) -> frames   the 0:34.467 transition: 1 frame white silhouette of the incoming person
        over the outgoing shot, 2 frames of the incoming person cut out over it, then the incoming shot with a ~0.2 s
        shake and blur settle (returns 3 + len(in_frames) frames)
    G.read(path, start, n) / G.write(frames, path, fps)   frame I/O through ffmpeg (1920x1080 RGB)
"""
import os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ANTON = f"{HERE}/fonts/Anton-Regular.ttf"
INTER_BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
INTER_BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
SERIF_IT = f"{HERE}/../dusk/fonts/BodoniModa-Italic.ttf"
W, H = 1920, 1080
RED = (225, 6, 0); CARD_RED = (227, 7, 29); BLACK = (10, 9, 9); LAV = (150, 140, 213); CREAM = (237, 244, 210)
SFX = f"{HERE}/sfx"


def font(p, s): return ImageFont.truetype(p, s)


def type_times(title):
    """when each word of a chapter/title card appears (for the ticks), and when the card completes (the low hit)"""
    n = len(title.split()); per = min(0.22, 0.9 / max(1, n))
    return [0.15 + j * per for j in range(n)], 0.15 + (n - 1) * per


def read(path, start, n, fps=30):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-i", path, "-frames:v", str(n), "-vf",
                          f"fps={fps},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return [x.copy() for x in a]


def write(frames, path, fps=30):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(np.asarray(f, np.uint8).tobytes())
    p.stdin.close(); p.wait()


# ---------------------------------------------------------------- text drawing
def _fit(fp, text, max_w, max_h, start=900):
    s = start
    while s > 10:
        f = font(fp, s); b = f.getbbox(text)
        if b[2] - b[0] <= max_w and b[3] - b[1] <= max_h: return f
        s = int(s * 0.95)
    return font(fp, 10)


def _center(d, text, f, cx, cy, fill):
    b = d.textbbox((0, 0), text, font=f); d.text((cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2), text, font=f, fill=fill)


def word_layer(word, width_frac=0.5, height_frac=0.62, color=RED, glow=True, scale=1.0, cx=W / 2):
    """RGBA 1920x1080: the word in tall condensed caps, centred on cx, with a soft glow of its own colour"""
    f = _fit(ANTON, word.upper(), int(W * width_frac * scale), int(H * height_frac * scale))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    _center(d, word.upper(), f, cx, H / 2, color + (255,))
    if not glow: return L
    g = L.filter(ImageFilter.GaussianBlur(22)); ga = np.asarray(g).copy(); ga[..., 3] = (ga[..., 3] * 0.9).astype(np.uint8)
    out = Image.alpha_composite(Image.fromarray(ga), L)
    return out


def card(path, kind, dur, words=(), title=None, num=None, fps=30):
    n = int(round(dur * fps)); frames = []
    bg = {"title": BLACK, "chapter": BLACK, "red": CARD_RED, "black": BLACK, "lav": LAV, "cream": CREAM, "slam": BLACK}[kind]
    if kind in ("chapter", "title"):
        tw = title.upper().split(); per = min(0.22, 0.9 / max(1, len(tw)))
        lines = [" ".join(tw[: (len(tw) + 1) // 2]), " ".join(tw[(len(tw) + 1) // 2:])] if len(tw) > 2 else [" ".join(tw)]
        ft = _fit(ANTON, max(lines, key=len), 1500 if kind == "title" else 1300, 300 if kind == "title" else 260, 300 if kind == "title" else 260); fn = font(ANTON, 56)
        for i in range(n):
            t = i / fps; k = int((t - 0.15) / per) + 1 if t >= 0.15 else 0
            im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
            shown = tw[:max(0, k)]; y0 = H / 2 + 40 - (len(lines) - 1) * 125
            if num is not None: _center(d, f"CHAPTER {num}", fn, W / 2, y0 - 125 - 70, RED)
            cnt = 0
            for j, ln in enumerate(lines):
                ws = ln.split(); vis = ws[:max(0, len(shown) - cnt)]; cnt += len(ws)
                if vis:
                    full = d.textbbox((0, 0), ln, font=ft); x = W / 2 - (full[0] + full[2]) / 2
                    d.text((x, y0 + j * 250 - (full[1] + full[3]) / 2), " ".join(vis), font=ft, fill=RED)
            frames.append(np.asarray(im))
    elif kind == "slam":
        wd = words[0][0].upper(); base = Image.new("RGB", (W, H), bg)
        for i in range(n):
            t = i / fps; s = 1.0 + 0.05 * np.exp(-t * 6)
            f = _fit(ANTON, wd, int(W * 0.96 * s), int(H * 0.9 * s))
            im = base.copy(); d = ImageDraw.Draw(im); _center(d, wd, f, W / 2, H / 2, (245, 244, 240)); frames.append(np.asarray(im))
    else:
        quote = kind == "cream"; col = RED if quote else (255, 255, 255)
        fp = SERIF_IT if quote else INTER_BLACK; size = 92 if quote else 84
        toks = [(w.lower() if not quote else w, t) for w, t in words]
        f = font(fp, size); d0 = ImageDraw.Draw(Image.new("RGB", (W, H)))
        # wrap to lines of at most ~1400 px
        lines, cur = [], []
        for w, t in toks:
            test = " ".join(x for x, _ in cur + [(w, t)])
            if cur and d0.textlength(test, font=f) > 1400: lines.append(cur); cur = []
            cur.append((w, t))
        if cur: lines.append(cur)
        lh = size * 1.25; y0 = H / 2 - (len(lines) - 1) * lh / 2
        for i in range(n):
            t = i / fps; im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
            for j, ln in enumerate(lines):
                full = " ".join(x for x, _ in ln); x0 = W / 2 - d.textlength(full, font=f) / 2; x = x0
                for w, tw_ in ln:
                    if t >= tw_: d.text((x, y0 + j * lh - size * 0.62), w, font=f, fill=col)
                    x += d.textlength(w + " ", font=f)
            frames.append(np.asarray(im))
    write(frames, path, fps)


# ---------------------------------------------------------------- masks
_sess = None
def mask(frame):
    """float 0..1 subject mask (rembg, the person/figure in front)"""
    global _sess
    from rembg import remove, new_session
    if _sess is None: _sess = new_session("u2net_human_seg")
    small = Image.fromarray(frame).resize((960, 540))
    m = remove(small, session=_sess, only_mask=True)
    return np.asarray(m.resize((W, H), Image.BILINEAR), np.float32) / 255.0


def spot(m, word_w=W * 0.5):
    """where to centre the word so the subject covers only part of it: beside the subject's centre, toward the wider free side"""
    cols = m.mean(0); tot = cols.sum()
    if tot < 1: return W / 2
    c = float((cols * np.arange(W)).sum() / tot); xs = np.where(cols > cols.max() * 0.25)[0]; sw = xs[-1] - xs[0] if len(xs) else 0
    if sw < word_w * 0.45: return c if abs(c - W / 2) < W * 0.2 else W / 2
    side = 1 if c < W / 2 else -1
    return float(np.clip(c + side * (sw / 2 + word_w * 0.12), word_w / 2 + 40, W - word_w / 2 - 40))


def landing(frames, word, fps=30):
    out = []; masks = {}; m1 = mask(frames[min(1, len(frames) - 1)]); cx = spot(m1)
    for i, fr in enumerate(frames):
        base = Image.fromarray(fr).convert("RGBA")
        if i == 0:
            L = word_layer(word, 0.98, 0.9, (225, 225, 222), glow=False).filter(ImageFilter.GaussianBlur(18))
            out.append(np.asarray(Image.alpha_composite(base, L).convert("RGB"))); continue
        t = (i - 1) / fps; s = 1.0 + 0.08 * np.exp(-t * 5)
        L = word_layer(word, 0.5, 0.62, RED, True, s, cx)
        comp = np.asarray(Image.alpha_composite(base, L).convert("RGB"), np.float32)
        m = m1 if i == 1 else (mask(fr) if i % 3 == 1 else m)
        masks[i] = m
        o = comp * (1 - m[..., None]) + fr.astype(np.float32) * m[..., None]
        out.append(o.clip(0, 255).astype(np.uint8))
    return out


def silhouette(out_frame, in_frames):
    m = mask(in_frames[0])[..., None]; o = out_frame.astype(np.float32); inc = in_frames[0].astype(np.float32)
    res = [(o * (1 - m) + 255 * m).astype(np.uint8)]
    res += [(o * (1 - m) + inc * m).astype(np.uint8)] * 2
    n = len(in_frames)
    for i, fr in enumerate(in_frames):
        k = max(0.0, 1 - i / 6)
        if k <= 0: res.append(fr); continue
        dx, dy = int(14 * k * np.sin(i * 2.7)), int(10 * k * np.cos(i * 3.1))
        im = Image.fromarray(fr).resize((int(W * (1 + 0.03 * k)), int(H * (1 + 0.03 * k))))
        x0 = (im.width - W) // 2 + dx; y0 = (im.height - H) // 2 + dy
        im = im.crop((x0, y0, x0 + W, y0 + H)).filter(ImageFilter.GaussianBlur(6 * k))
        res.append(np.asarray(im))
    return res
