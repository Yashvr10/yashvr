# Thumbnail v2 for video 15 "The Fear of Being Ordinary": a triple split screen (the owner's second set of pictures,
# 2026-12-08; the wings picture in the middle, as asked), with no text added.
# with a heavy white headline and one yellow word, after the split-screen format in reel DgklN2Cy71l.
#   python3 thumbnail/make2.py  (from openfilm-films/ordinary)  -> thumbnail/thumbnail-v2.jpg (1280x720)
from PIL import Image, ImageFilter, ImageEnhance
W, H = 1280, 720
EDGE = [round(i * W / 3) for i in range(4)]     # panels edge to edge, no dividers (owner, 2026-12-08)
# (file, crop centre x as a fraction, crop box top/bottom as fractions)
PANELS = [("thumbnail/v2-desk.jpg", 0.34, 0.555, 1.0), ("thumbnail/v2-wings.jpg", 0.66, 0.0, 1.0),
          ("thumbnail/v2-chess.jpg", 0.56, 0.0, 1.0)]
# a heavy black vignette on each picture separately, as in the owner's reference (pin 4DzOjriBQ, 2026-12-08): its edges
# and corners fall off to black, the light stays on the subject in the middle
import numpy as np
def vignette(p):
    w, h = p.size; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w * 0.62)) ** 2 + ((yy - h * 0.48) / (h * 0.62)) ** 2)
    m = np.clip(1 - np.clip((r - 0.34) / 0.70, 0, 1) ** 1.4, 0.0, 1.0) * 0.62 + 0.38      # lighter (owner, 2026-12-08)
    return Image.fromarray(np.clip(np.asarray(p).astype(np.float32) * m[..., None], 0, 255).astype(np.uint8))
out = Image.new("RGB", (W, H), (0, 0, 0))
for i, (f, cx, t, b) in enumerate(PANELS):
    im = Image.open(f).convert("RGB"); w, h = im.size
    PW = EDGE[i + 1] - EDGE[i]
    y0, y1 = int(h * t), int(h * b); ch = y1 - y0; cw = int(ch * PW / H)
    x0 = max(0, min(w - cw, int(w * cx - cw / 2)))
    p = im.crop((x0, y0, x0 + cw, y1)).resize((PW, H), Image.LANCZOS)
    p = ImageEnhance.Contrast(p).enhance(1.08); p = ImageEnhance.Color(p).enhance(0.9)
    if p.size[1] / ch > 1.6: p = p.filter(ImageFilter.UnsharpMask(2, 80, 2))      # small source: sharpen the upscale
    out.paste(vignette(p), (EDGE[i], 0))
# no text of ours (owner, 2026-12-08: "remove the text, don't write anything"); the pictures keep their own words
out.save("thumbnail/thumbnail-v2.jpg", quality=92); print("thumbnail/thumbnail-v2.jpg")
