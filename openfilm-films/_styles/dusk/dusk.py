""""Dusk" captions (owner, 2026-12-20, reel instagram.com/reel/DhJy8GnCk-O). See STYLE.md.

    import dusk
    text = dusk.ass(lines, spot, T0=0, holes=(), keys=())
      lines: [{"at": s, "text": str, "acc": bool, "words": [{"word","start","end"}...]}]   (word times relative to "at")
      spot(t) -> "L" | "R" | "C": which side of the picture is free at film time t (the caption sits there, beside the subject).
                 dusk.free_side(frame_png) works it out from a frame (the calmer, emptier half).
"""
import hashlib, os, re

H = os.path.dirname(os.path.abspath(__file__))
SANS, SANS_PX, SANS_SP = os.path.join(H, "fonts/InterDisplay-Bold.otf"), 64, -1.5
SERIF, SERIF_PX = os.path.join(H, "fonts/BodoniModa-Italic.ttf"), 112
Y = 520                                   # caption line (centre of the sans line), a touch above the middle
MARGIN = 150                              # from the frame edge when the caption sits on a side
WHITE = "&H00F4F6FB&"                     # warm white #FBF6F4
BLUSH = "&H00D6D3F3&"                     # pale blush #F3D3D6
AMBER = ["&H0088CCFA&", "&H0076B9F4&", "&H0064A6EA&"]   # sunset amber, light at the top to deeper at the bottom (#FACC88 -> #EAA664)
FADE_SANS, FADE_SERIF = 130, 260          # ms: each new word fades in; the italic rises from grey to white more slowly

STOP = set("a an the of in on at to for and or but so is it its be was are i you he she we they my your his her our their "
           "that this as by with from if not no do did had has have just than then when what who all can will would".split())
SOFT = set("feel felt love alone life dream dreams quiet quietly soul heart lonely hope gentle slowly carefully friend friends "
           "yourself himself myself someday tired lost peace home again ever never forever kind sorry remember alternative "
           "truth shadow silence darkness light freedom meaning purpose why".split())


def h(s): return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)
def ts(t): t = max(0.0, t); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
def clean(w): return re.sub(r"[^\w'’?%-]", "", w)


_fonts = {}
def width(txt, serif=False):
    from PIL import ImageFont
    k = (serif,)
    if k not in _fonts: _fonts[k] = ImageFont.truetype(SERIF if serif else SANS, SERIF_PX if serif else SANS_PX)
    w = _fonts[k].getlength(txt)
    return w if serif else w + SANS_SP * max(0, len(txt) - 1)


def free_side(png):
    """Which half is emptier (less detail) in a frame: 'L' or 'R' ('C' when both are about the same)."""
    import numpy as np
    from PIL import Image, ImageFilter
    g = Image.open(png).convert("L").resize((192, 108)).filter(ImageFilter.FIND_EDGES)
    a = np.asarray(g, float)[20:90]
    l, r = a[:, 10:86].mean(), a[:, 106:182].mean()
    return "C" if abs(l - r) < 0.12 * max(l, r, 1) else ("L" if l < r else "R")


def phrases(W, text):
    """Split a line into phrases of up to ~5 words / 26 characters, at punctuation and pauses."""
    out, cur = [], []
    for j, w in enumerate(W):
        cur.append(w)
        t = " ".join(clean(x["word"]) for x in cur)
        nxt = W[j + 1] if j + 1 < len(W) else None
        brk = (nxt is None or re.search(r"[,.;:!?—]$", w["word"]) or nxt["start"] - w["end"] > 0.35 or len(cur) >= 5
               or len(t) + 1 + len(clean(nxt["word"])) > 26)
        if brk: out.append(cur); cur = []
    return out


def ass(lines, spot, T0=0.0, holes=(), keys=()):
    keys = {k.lower() for k in keys}
    ev = []
    for li, L in enumerate(lines):
        W = L["words"]
        if not W: continue
        P = phrases(W, L["text"])
        for pi, ph in enumerate(P):
            s0 = L["at"] + ph[0]["start"]
            if any(a <= s0 < b for a, b in holes): continue
            end = L["at"] + (P[pi + 1][0]["start"] if pi + 1 < len(P) else ph[-1]["end"] + 0.45)
            if pi + 1 == len(P) and li + 1 < len(lines) and lines[li + 1]["words"]:
                end = min(end, lines[li + 1]["at"] + lines[li + 1]["words"][0]["start"])
            words = [clean(x["word"]) for x in ph]
            low = [w.lower() for w in words]
            k = h(f"{li}:{pi}:{' '.join(low)}")
            # the italic: a soft / key word at the end of the phrase drops to its own line, in the serif
            last = low[-1].strip("?")
            serif_last = len(ph) >= 1 and (last in SOFT or last in keys or (L.get("acc") and pi + 1 == len(P))) and len(last) >= 4
            alone = serif_last and len(ph) == 1          # a lone italic word ("alternative?")
            sans = words[:-1] if serif_last else words
            # colour of the phrase: amber for accent lines and some phrases, blush on some single last words, else white
            amber = bool(L.get("acc")) or (k % 4 == 0 and not alone)
            blush_last = (not amber and not serif_last and len(sans) >= 2 and k % 5 == 2)
            # where: left-anchored; on the free side, so the whole phrase fits
            side = spot(s0)
            full_w = max(width(" ".join(sans).lower()) if sans else 0,
                         (0.35 * width(" ".join(sans).lower()) if sans else 0) + width(low[-1], True) if serif_last else 0)
            x = {"L": MARGIN, "R": 1920 - MARGIN - full_w, "C": (1920 - full_w) / 2}[side]
            x = int(max(60, min(x, 1920 - 60 - full_w)))
            # events: one per word, the phrase so far; the newest word fades in
            for j in range(len(ph)):
                s = L["at"] + ph[j]["start"] - T0
                e = (L["at"] + ph[j + 1]["start"] - T0) if j + 1 < len(ph) else end - T0
                if e <= s: continue
                if serif_last and j == len(ph) - 1:
                    # the italic word appears (under the sans words, shifted right and tucked up), the sans stay
                    if sans:
                        ev += _sans(s, e, x, sans, len(sans), amber, blush_last, fade_last=False)
                    sx = x + (int(0.35 * width(" ".join(sans).lower())) if sans else 0)
                    sy = Y + (int(SANS_PX * 0.80) if sans else 0)
                    txt = low[-1] if not words[-1][:1].isupper() or j == 0 else words[-1]
                    ev.append(f"Dialogue: 2,{ts(s)},{ts(e)},Serif,,0,0,0,,{{\\an4\\pos({sx},{sy})\\1c&H909090&\\alpha&HFF&"
                              f"\\t(0,{FADE_SERIF},\\alpha&H00&)\\t(0,{FADE_SERIF * 2},\\1c{WHITE})}}{txt}")
                else:
                    ev += _sans(s, e, x, sans[:j + 1], j + 1, amber, blush_last and j + 1 == len(sans), fade_last=True)
    return HEAD + "\n".join(ev) + "\n"


def _sans(s, e, x, words, n, amber, blush_last, fade_last):
    """The sans phrase so far: earlier words solid, the newest one fading in. Amber is drawn in three bands for the gradient."""
    shown = " ".join(w.lower() for w in words)
    prev = " ".join(w.lower() for w in words[:-1])
    lastw = words[-1].lower()
    def body(col_last):
        a = (prev + " ") if prev else ""
        f = f"{{\\alpha&HFF&\\t(0,{FADE_SANS},\\alpha&H00&)}}" if fade_last else ""
        return f"{a}{f}{{\\1c{col_last}}}{lastw}" if col_last else f"{a}{f}{lastw}"
    out = []
    if amber:
        # deepest amber for the whole phrase (with its shadow), lighter bands clipped over the upper part
        out.append(f"Dialogue: 0,{ts(s)},{ts(e)},Sans,,0,0,0,,{{\\an4\\pos({x},{Y})\\1c{AMBER[2]}}}{body(None)}")
        for b, (y0, y1) in ((1, (Y - 12, Y + 6)), (0, (Y - SANS_PX, Y - 12))):
            out.append(f"Dialogue: {2 - b},{ts(s)},{ts(e)},Sans,,0,0,0,,{{\\an4\\pos({x},{Y})\\1c{AMBER[b]}\\shad0\\clip(0,{y0},1920,{y1})}}{body(None)}")
    else:
        out.append(f"Dialogue: 0,{ts(s)},{ts(e)},Sans,,0,0,0,,{{\\an4\\pos({x},{Y})}}{body(BLUSH if blush_last else None)}")
    return out


HEAD = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sans,Inter Display,{SANS_PX},{WHITE[:-1]},{WHITE[:-1]},&H00000000,&HA0000000,-1,0,0,0,100,100,{SANS_SP},0,1,0,1.5,4,0,0,0,1
Style: Serif,Bodoni Moda 11pt,{SERIF_PX},{WHITE[:-1]},{WHITE[:-1]},&H00000000,&HB0000000,0,-1,0,0,100,100,0,0,1,0,1.2,4,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
