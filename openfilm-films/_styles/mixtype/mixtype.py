"""Mixed-type captions and transitions (owner, 2026-12-20, reel instagram.com/reel/DeXiEGyI25t). See STYLE.md.

captions:  ass(lines, T0=0)        -> full .ass text
           lines = [{"at": s, "words": [{"word","start","end"}...], "text": str, "acc": bool}]
transitions: pre_eq(cuts, fades)   -> ffmpeg eq filter for the fade-ups from black (put BEFORE the captions)
             post_eq(flashes)      -> ffmpeg eq filter for the white flash + bleached frame (put AFTER the captions)
"""
import hashlib, re

FPS = 30
Y = 500                                            # captions sit a little above centre, at eye level, \an5
STOP = set("a an the of in on at to for and or but so is it its be was are i you he she we they my your his her our their "
           "that this as by with from if not no do did had has have just than then when what who all can".split())
SOFT = set("feel felt love alone life dream dreams quiet quietly maybe soul heart lonely hope gentle softly slowly carefully "
           "friend friends support someday tired lost peace home again ever never forever kind tender sorry remember".split())
NUM = re.compile(r"^(\d[\d,.%]*|one|two|three|four|five|six|seven|eight|nine|ten|twenty|forty|fifty|hundred|thousand|million|millions|billion|billions|percent)$", re.I)
TINTS = ["FBA6E3", "F0D39F", "B4C8FF"]             # lavender, pale sky blue, peach; ~20% see-through so they pick up the picture


def h(s): return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)
def ts(t): t = max(0.0, t); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
def clean(w): return re.sub(r"[^\w'%*.-]", "", w).strip(".") or w


def chunks(W):
    """1-3 word pieces: a short function word rides with the next word ("in the", "for a second"), max 14 characters."""
    out, cur = [], []
    for j, w in enumerate(W):
        cur.append(w)
        txt = " ".join(clean(x["word"]) for x in cur)
        nxt = W[j + 1] if j + 1 < len(W) else None
        join = (nxt and clean(w["word"]).lower() in STOP and len(cur) < 3 and len(txt) + 1 + len(clean(nxt["word"])) <= 14
                and nxt["start"] - w["end"] < 0.25)
        if not join: out.append(cur); cur = []
    return out


HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Word,Inter Display,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,-1,0,0,0,100,100,-2.5,0,1,0,2,5,0,0,0,1
Style: Small,Inter Display,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,-1,0,0,0,100,100,-2,0,1,0,2,5,0,0,0,1
Style: Caps,Inter Display,70,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,-1,0,0,0,100,100,-2,0,1,0,2,5,0,0,0,1
Style: Big,Inter Display,138,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,-1,0,0,0,100,100,-5,0,1,0,3,5,0,0,0,1
Style: Script,Instrument Serif,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,0,-1,0,0,100,100,0,0,1,0,2,5,0,0,0,1
Style: CardCaps,Inter Display,104,&H00000000,&H00000000,&H00000000,&H00000000,-1,0,0,0,100,100,-2,0,1,0,0,5,0,0,0,1
Style: CardScript,Instrument Serif,130,&H00000000,&H00000000,&H00000000,&H00000000,0,-1,0,0,100,100,0,0,1,0,0,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def ass(lines, T0=0.0, holes=(), card_every=45.0, keys=()):
    """One piece at a time, hard switches, dead centre at eye level.
    Mix: bold tight sans (lower case) for most pieces, smaller for function words; ALL CAPS building word by word for
    punch lines (acc / short lines of <= 4 words); huge bold for numbers / key words; thin serif italic for soft words;
    now and then a piece tinted lavender / sky / peach. About every `card_every` s one short punch line becomes a
    full-screen card (white with black caps, black with white caps, or white with black italic)."""
    ev, last_card, cards = [], -1e9, []
    keys = {k.lower() for k in keys}
    for li, L in enumerate(lines):
        W = L["words"]
        if not W: continue
        t_line0, t_line1 = L["at"] + W[0]["start"] - T0, L["at"] + W[-1]["end"] - T0
        if any(a <= t_line0 + T0 < b for a, b in holes): continue
        n = len(W)
        punch = L.get("acc") or n <= 4
        # a full-screen card for a short punch line now and then
        if punch and n <= 3 and t_line0 - last_card >= card_every and li > 0:
            kind = ["white", "black", "script"][len(cards) % 3]; cards.append((t_line0, t_line1 + 0.25, kind)); last_card = t_line0
            for j, w in enumerate(W):
                s = L["at"] + w["start"] - T0; e = L["at"] + (W[j + 1]["start"] if j + 1 < n else w["end"] + 0.25) - T0
                txt = " ".join(clean(x["word"]) for x in W[:j + 1])
                bg = "&H00FFFFFF&" if kind != "black" else "&H00000000&"
                ev.append(f"Dialogue: 0,{ts(s)},{ts(e)},Word,,0,0,0,,{{\\an7\\pos(0,0)\\p1\\bord0\\shad0\\1c{bg}}}m 0 0 l 1920 0 1920 1080 0 1080")
                if kind == "script": ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},CardScript,,0,0,0,,{{\\pos(960,540)}}{txt.lower()}")
                else:
                    col = "" if kind == "white" else "{\\1c&H00FFFFFF&}"
                    ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},CardCaps,,0,0,0,,{{\\pos(960,540)}}{col}{txt.upper()}")
            continue
        if punch:                                      # ALL CAPS, building word by word ("IN" -> "IN THE" -> "IN THE MAKING.")
            for j, w in enumerate(W):
                s = L["at"] + w["start"] - T0; e = L["at"] + (W[j + 1]["start"] if j + 1 < n else w["end"] + 0.35) - T0
                if any(a <= s + T0 < b for a, b in holes): continue
                txt = " ".join(clean(x["word"]) for x in W[:j + 1]).upper()
                if j + 1 == n and L["text"].rstrip().endswith("."): txt += "."
                ev.append(f"Dialogue: 0,{ts(s)},{ts(e)},Caps,,0,0,0,,{{\\pos(960,{Y})}}{txt}")
            continue
        C = chunks(W)
        for ci, c in enumerate(C):
            s = L["at"] + c[0]["start"] - T0
            e = L["at"] + (C[ci + 1][0]["start"] if ci + 1 < len(C) else c[-1]["end"] + 0.25) - T0
            if e - s > 1.3: e = s + 1.3
            if any(a <= s + T0 < b for a, b in holes): continue
            words = [clean(x["word"]) for x in c]; txt = " ".join(words); low = txt.lower(); k = h(f"{li}:{ci}:{low}")
            content = [x for x in words if x.lower() not in STOP]
            lastw = ci + 1 == len(C)
            if any(NUM.match(x) for x in words) or low in keys or any(x.lower() in keys for x in words) or \
                    (any(x[:1].isupper() for x in words[(1 if ci == 0 else 0):]) and len(txt) <= 10):
                st, out = "Big", (txt if any(x[:1].isupper() for x in words) else low)
            elif any(x.lower() in SOFT for x in words) or (lastw and len(txt) >= 5 and k % 3 == 0):
                st, out = "Script", low
            elif not content:
                st, out = "Small", low
            else:
                st, out = "Word", low
            tag = f"{{\\pos(960,{Y})}}"
            if st == "Word" and k % 9 == 4: tag = f"{{\\pos(960,{Y})\\1c&H{TINTS[k % 3]}&\\1a&H30&}}"
            if lastw and L["text"].rstrip().endswith(".") and st in ("Word", "Big") and k % 4 == 1: out += "."
            ev.append(f"Dialogue: 0,{ts(s)},{ts(e)},{st},,0,0,0,,{tag}{out}")
    return HEAD + "\n".join(ev) + "\n", cards


def _win(a, b): return f"between(t,{a:.3f},{b:.3f})"


def pre_eq(fades, dur=0.35):
    """Fade up from black over `dur` s at each time in `fades` (after a card, at a turn in the story)."""
    if not fades: return "null"
    terms = "+".join(f"{_win(t, t + dur)}*(1-(t-{t:.3f})/{dur})" for t in fades)
    return f"eq=brightness='-1*({terms})':eval=frame"


def post_eq(flashes):
    """One full white frame on the cut, then two bleached frames of the new shot settling (white -> overexposed -> normal)."""
    if not flashes: return "null"
    f = 1 / FPS
    w = "+".join(_win(t - f / 2, t + f / 2) for t in flashes)
    b = "+".join(f"{_win(t + f / 2, t + 2.5 * f)}*0.45" for t in flashes)
    return f"eq=brightness='{w}+{b}':contrast='1+0.4*({'+'.join(_win(t + f / 2, t + 2.5 * f) for t in flashes)})':eval=frame"
