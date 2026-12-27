"""Nextcore house-style captions and cards (owner, 2026-12-26; see STYLE.md, "House style").

    import nextcore
    text = nextcore.ass(lines, spot, holes=(), keys=(), stacks=None)
      lines: [{"at": s, "text": str, "acc": bool, "words": [{"word","start","end"}...]}]   (word times relative to "at")
      spot(t) -> "L" | "R" | "C": the free side of the picture at film time t (dusk.free_side works it out from a frame)
      holes: [(a, b)] film times with no captions (cards that carry their own text, graphics)
      keys: soft/key words (red bold italic); accent lines (acc) of up to 4 words become big stacked words in the top corner,
            longer accent lines turn pale lime
    nextcore.card_png(path, kind, top, main)   kind: "part" (cream, red text) | "step" (red, white) | "red" | "black" | "white" | "lav" | "cream" (colour card, red text)
"""
import hashlib, re

FONT = "Inter Display"
RED, CREAM, LIME, LAV = "EA0627", "EDF4D2", "F2FFAA", "968CD5"
SIZE = {"L": 108, "R": 108, "C": 100, "low": 54}
POS = {"L": (100, 480, 4), "R": (1820, 480, 6), "C": (960, 540, 5), "low": (960, 1010, 2)}
TRACK = -0.07                                        # em: the letters nearly touch
STACK_PX = 168


def col(hexrgb): return "&H00%s%s%s&" % (hexrgb[4:6], hexrgb[2:4], hexrgb[0:2])
def ts(t): t = max(0.0, t); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
def clean(w): return re.sub(r"[^\w'’?%-]", "", w)
def h(s): return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)


def chunks(W):
    """Phrases of up to 4 words, broken at punctuation and pauses (the reference's 2+2 two-line builds)."""
    out, cur = [], []
    for j, w in enumerate(W):
        cur.append(w); nxt = W[j + 1] if j + 1 < len(W) else None
        if nxt is None or len(cur) >= 4 or (re.search(r"[,.;:!?—]$", w["word"]) and len(cur) >= 2) or nxt["start"] - w["end"] > 0.35:
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def _word(w, style):
    t = w.lower().replace('"', "").replace("“", "").replace("”", "")
    if style == "lime": return "{\\c%s}%s{\\r}" % (col(LIME), t)
    if style == "red": return "{\\c%s\\i1}%s{\\r}" % (col(RED), t)
    if style == "it": return "{\\fn%s Light\\i1\\c&H00BBBBBB&}%s{\\r}" % (FONT, t)
    return t


def _restore(txt):
    m = re.match(r"\{([^}]*)\}", txt)
    base = re.sub(r"\\an\d|\\pos\([^)]*\)", "", m.group(1)) if m else ""
    return txt.replace("{\\r}", "{\\r" + base + "}")


def ass(lines, spot, holes=(), keys=(), W=1920, H=1080):
    keys = {k.lower() for k in keys}
    hole = lambda t: any(a <= t < b for a, b in holes)
    ev = []
    for n, L in enumerate(lines):
        a, ws = L["at"], L["words"]
        if not ws or hole(a + ws[0]["start"]): continue
        end_line = a + ws[-1]["end"] + 0.25
        side = spot(a + ws[0]["start"])
        if L.get("acc") and len(ws) <= 4:                       # big stacked words, opposite the subject's side, building
            an, x = (7, 100) if side == "L" else (9, 1820)
            shown = []
            for j, w in enumerate(ws):
                shown.append(_word(w["word"], "lime" if j == len(ws) - 1 else None))
                e = a + ws[j + 1]["start"] if j + 1 < len(ws) else end_line + 0.2
                ev.append((a + w["start"], e, "{\\an%d\\pos(%d,90)\\fs%d\\fsp%.1f\\shad0}" % (an, x, STACK_PX, TRACK * STACK_PX) + "\\N".join(shown)))
            continue
        pos = side if side in ("L", "R") else ("low" if h(L["text"]) % 3 == 0 else "C")
        x, y, an = POS[pos]; fs = SIZE[pos]
        cs = chunks(ws)
        for ci, c in enumerate(cs):
            end = a + cs[ci + 1][0]["start"] if ci + 1 < len(cs) else end_line
            n1 = 2 if len(c) > 2 else len(c)
            for j in range(len(c)):
                def sty(w):
                    k = clean(w["word"]).lower()
                    if k in keys: return "red"
                    if L.get("acc"): return "lime"
                    return None
                got = c[:j + 1]
                l1 = " ".join(_word(w["word"], sty(w)) for w in got[:n1]); l2 = " ".join(_word(w["word"], sty(w)) for w in got[n1:])
                e = a + c[j + 1]["start"] if j + 1 < len(c) else end
                s = a + c[j]["start"]
                if hole(s): continue
                ev.append((s, e, "{\\an%d\\pos(%d,%d)\\fs%d\\fsp%.1f}%s" % (an, x, y, fs, TRACK * fs, l1 + ("\\N" + l2 if l2 else ""))))
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: N,{FONT},100,&H00FFFFFF,&H00FFFFFF,&H64000000,&H82000000,-1,0,0,0,100,100,0,0,1,0,1.2,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev.sort()
    return hdr + "".join(f"Dialogue: 0,{ts(s)},{ts(e)},N,,0,0,0,,{_restore(t)}\n" for s, e, t in ev if e > s + 0.02)


# ------------------------------------------------------------------ cards (PNG, 1920x1080)
FONT_FILE = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
CARD_BG = {"part": CREAM, "step": RED, "red": RED, "black": "000000", "white": "FFFFFF", "lav": LAV, "cream": CREAM}
CARD_FG = {"part": RED, "step": "FFFFFF", "red": "FFFFFF", "black": "FFFFFF", "white": "111111", "lav": CREAM, "cream": RED}


def _tight(draw, xy, text, font, fill, track):
    """Draw text with tight tracking, centred on xy (PIL has no letter spacing)."""
    px = font.size * track
    widths = [font.getlength(ch) for ch in text]
    total = sum(widths) + px * (len(text) - 1)
    x = xy[0] - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, xy[1]), ch, font=font, fill=fill, anchor="ls"); x += w + px
    return total


def card_png(path, kind, top, main=""):
    """part: "part one," over "the list" in red on cream (small, centred, two lines, as the reference);
       step: small "step 1," over a big item line, white on red."""
    from PIL import Image, ImageDraw, ImageFont
    rgb = lambda h_: tuple(int(h_[i:i + 2], 16) for i in (0, 2, 4))
    im = Image.new("RGB", (1920, 1080), rgb(CARD_BG[kind])); d = ImageDraw.Draw(im); fg = rgb(CARD_FG[kind])
    if kind == "part":
        f = ImageFont.truetype(FONT_FILE, 76)
        _tight(d, (960, 528), top, f, fg, TRACK); _tight(d, (960, 612), main, f, fg, TRACK)
    elif kind == "step":
        px = 150
        while px > 70 and ImageFont.truetype(FONT_FILE, px).getlength(main) * (1 + TRACK * 0.6) > 1680: px -= 6   # long lines shrink to fit
        f1, f2 = ImageFont.truetype(FONT_FILE, 64), ImageFont.truetype(FONT_FILE, px)
        _tight(d, (960, 450), top, f1, fg, TRACK); _tight(d, (960, 640), main, f2, fg, TRACK)
    else:                                    # colour card: "/" breaks lines (the lavender card is huge, the black one tiny)
        px = {"lav": 190, "black": 44, "red": 220, "white": 120, "cream": 130}.get(kind, 90)
        f = ImageFont.truetype(FONT_FILE, px); rows = top.split("/"); lh = px * 0.95
        for k, row in enumerate(rows): _tight(d, (960, 540 + px * 0.35 + (k - (len(rows) - 1) / 2) * lh), row, f, fg, TRACK)
    im.save(path)


NUM = "one two three four five six seven eight nine ten".split()
def part_title(num, title): return f"part {NUM[num - 1]},", title.lower()
