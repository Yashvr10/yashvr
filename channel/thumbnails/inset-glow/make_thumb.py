"""Acharne house thumbnail style (owner, 9 Dec 2026, reference IMG_2560 "Why Not You?").

The look:
  * A full-frame split of the pictures (2-3 panels, edge to edge) as the background,
    dimmed, desaturated and warm, with a dark bar across the top.
  * The same split repeated as a smaller, brighter inset in the middle (about 50% size),
    with its own thin dark top bar, like a frame within the frame.
  * A short line of white serif text (Times-style, Title Case) centred on the inset,
    with a soft white glow.
  * Low, moody lighting overall plus light film grain.

Usage:
  python3 make_thumb.py OUT.jpg "Text" [--plain] [--shadow=1.0] [--y=0.57] img1[:focusx] img2[:focusx] [img3[:focusx]]
--y is the text's vertical position on the inset (0.57 = as in the reference); move it
to keep a face clear.
--plain (the DEFAULT for the owner since 9 Dec): keep the picture layout, copy only the
lighting and the glowing serif text.
focusx (0-1) is where to centre each panel's crop horizontally (default 0.5).
"""
import sys, random
from PIL import Image, ImageOps, ImageDraw, ImageFilter, ImageEnhance, ImageFont

W, H = 1280, 720
FONT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"


def split(paths, w, h):
    n = len(paths)
    xs = [round(w * i / n) for i in range(n + 1)]
    out = Image.new("RGB", (w, h))
    for i, spec in enumerate(paths):
        path, _, fx = spec.partition(":")
        fx = float(fx) if fx else 0.5
        im = Image.open(path).convert("RGB")
        out.paste(ImageOps.fit(im, (xs[i + 1] - xs[i], h), Image.LANCZOS, centering=(fx, 0.5)), (xs[i], 0))
    return out


def grade(im, bright, sat):
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Brightness(im).enhance(bright)
    warm = Image.new("RGB", im.size, (60, 45, 35))
    return Image.blend(im, warm, 0.08)


def glow_text(bg, text, cx, cy, size=64):
    font = ImageFont.truetype(FONT, size)
    l, t, r, b = font.getbbox(text)
    tx, ty = cx - (r - l) // 2 - l, cy - (b - t) // 2 - t
    glow = Image.new("L", bg.size, 0)
    ImageDraw.Draw(glow).text((tx, ty), text, font=font, fill=255)
    for radius, strength in ((26, 0.7), (10, 0.9), (3, 0.6)):
        g = glow.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: int(v * strength))
        bg = Image.composite(Image.new("RGB", bg.size, "white"), bg, g)
    ImageDraw.Draw(bg).text((tx, ty), text, font=font, fill=(250, 250, 248))
    return bg


def grain(bg):
    noise = Image.effect_noise(bg.size, 22).convert("RGB")
    return Image.blend(bg, noise, 0.06)


SHADOW = 1.0  # 1.0 = house default; lower = lighter shadow (set with --shadow=)


def make_plain(out_path, text, paths, text_y=0.5):
    """Owner's preferred variant (9 Dec): keep the picture layout as it is (edge-to-edge
    split, no inset, no bar) and copy only the reference's LIGHTING and TEXT."""
    bg = grade(split(paths, W, H), 1 - 0.28 * SHADOW, 0.62)
    m = Image.new("L", (W, H), 255)
    ImageDraw.Draw(m).rounded_rectangle((70, 60, W - 70, H - 60), radius=120, fill=0)
    m = m.filter(ImageFilter.GaussianBlur(70)).point(lambda v: int(v * 0.5 * SHADOW))
    bg = Image.composite(Image.new("RGB", (W, H), "black"), bg, m)
    if text.strip():  # an empty text means a picture-only thumbnail
        bg = glow_text(bg, text, W // 2, int(H * text_y), size=84)
    grain(bg).save(out_path, quality=92)


def make(out_path, text, paths, text_y=0.57):
    bar = (22, 17, 22)
    # background: full split, dim
    bg = grade(split(paths, W, H), 0.42, 0.55)
    d = ImageDraw.Draw(bg)
    d.rectangle((0, 0, W, 58), fill=bar)
    # inset: half size, brighter, own top bar
    iw, ih = 640, 360
    ix, iy = (W - iw) // 2 - 6, 150
    # the inset is the SAME composition as the background, scaled down
    inset = grade(split(paths, W, H).resize((iw, ih), Image.LANCZOS), 0.8, 0.65)
    shadow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shadow).rectangle((ix - 4, iy - 26, ix + iw + 4, iy + ih + 4), fill=170)
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    bg = Image.composite(Image.new("RGB", (W, H), "black"), bg, shadow)
    bg.paste(inset, (ix, iy))
    ImageDraw.Draw(bg).rectangle((ix, iy - 24, ix + iw, iy), fill=bar)
    # text with glow, centred on the inset
    font = ImageFont.truetype(FONT, 64)
    l, t, r, b = font.getbbox(text)
    tx = ix + (iw - (r - l)) // 2 - l
    ty = iy + int(ih * text_y) - (b - t) // 2 - t
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).text((tx, ty), text, font=font, fill=255)
    for radius, strength in ((26, 0.7), (10, 0.9), (3, 0.6)):
        g = glow.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: int(v * strength))
        bg = Image.composite(Image.new("RGB", (W, H), "white"), bg, g)
    ImageDraw.Draw(bg).text((tx, ty), text, font=font, fill=(250, 250, 248))
    # grain
    random.seed(7)
    noise = Image.effect_noise((W, H), 22).convert("RGB")
    bg = Image.blend(bg, noise, 0.06)
    bg.save(out_path, quality=92)


if __name__ == "__main__":
    args = sys.argv[3:]
    ty = 0.57
    plain = False
    if args and args[0] == "--plain":
        plain = True
        args.pop(0)
        ty = 0.5
    if args and args[0].startswith("--shadow="):
        SHADOW = float(args.pop(0)[9:])
    if args and args[0].startswith("--y="):
        ty = float(args.pop(0)[4:])
    text = sys.argv[2].replace("'", "\u2019")
    (make_plain if plain else make)(sys.argv[1], text, args, ty)
