# Thumbnail for video 15 "The Fear of Being Ordinary": a triple split screen (the owner's three pictures, 2026-12-08)
# with a heavy white headline and one yellow word, after the split-screen format in reel DgklN2Cy71l.
#   python3 thumbnail/make.py   (from openfilm-films/ordinary)  -> thumbnail/thumbnail.jpg (1280x720)
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H, GAP = 1280, 720, 6
PW = (W - 2 * GAP) // 3
# (file, crop centre x as a fraction, crop box top/bottom as fractions)
PANELS = [("thumbnail/src-1-snow.jpg", 0.52, 0.0, 1.0), ("thumbnail/src-2-room.jpg", 0.74, 0.0, 1.0),
          ("thumbnail/src-3-crowd.jpg", 0.465, 0.03, 0.97)]
out = Image.new("RGB", (W, H), (0, 0, 0))
for i, (f, cx, t, b) in enumerate(PANELS):
    im = Image.open(f).convert("RGB"); w, h = im.size
    y0, y1 = int(h * t), int(h * b); ch = y1 - y0; cw = int(ch * PW / H)
    x0 = max(0, min(w - cw, int(w * cx - cw / 2)))
    p = im.crop((x0, y0, x0 + cw, y1)).resize((PW, H), Image.LANCZOS)
    p = ImageEnhance.Contrast(p).enhance(1.08); p = ImageEnhance.Color(p).enhance(0.9)
    if p.size[1] / ch > 1.6: p = p.filter(ImageFilter.UnsharpMask(2, 80, 2))      # small source: sharpen the upscale
    out.paste(p, (i * (PW + GAP), 0))
# a dark band at the bottom so the headline reads over every panel
band = Image.new("L", (W, H), 0); d = ImageDraw.Draw(band)
for y in range(H):
    a = max(0.0, (y - H * 0.50) / (H * 0.50)); d.line([(0, y), (W, y)], fill=int(235 * min(1, a ** 1.3 * 1.25)))
out = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), out, band)
F = "fonts/InterDisplay-Black.otf"
def line(draw, y, parts, size):
    font = ImageFont.truetype(F, size); tw = sum(draw.textlength(s, font=font) for s, _ in parts); x = (W - tw) / 2
    for s, col in parts:
        for dx, dy in [(0, 6), (3, 6)]:
            draw.text((x + dx, y + dy), s, font=font, fill=(0, 0, 0))
        draw.text((x, y), s, font=font, fill=col, stroke_width=4, stroke_fill=(0, 0, 0)); x += draw.textlength(s, font=font)
d = ImageDraw.Draw(out)
line(d, 448, [("What if I'm just", (255, 255, 255))], 92)
line(d, 548, [("ordinary?", (255, 214, 10))], 132)
out.save("thumbnail/thumbnail.jpg", quality=92); print("thumbnail/thumbnail.jpg")
