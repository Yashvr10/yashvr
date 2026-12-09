# Video 16 thumbnail: a "photo dump" grid of the owner's six images (sent 2026-12-09), 3 x 2, thin dark gutters (the white text tile keeps its edge).
#   python3 thumbnail/make.py  -> thumbnail/thumbnail.jpg (1280x720)
from PIL import Image, ImageOps
import os
D = os.path.dirname(os.path.abspath(__file__))
W, H, G = 1280, 720, 8                       # canvas and gutter
ORDER = [("1-cat", (0.5, 0.75)), ("2-memories", (0.5, 0.5)), ("3-guys", (0.5, 0.5)),
         ("4-quiet", (0.5, 0.5)), ("5-guitar", (0.5, 0.5)), ("6-ears", (0.5, 0.4))]   # (file, crop centre)
cw, ch = (W - 4 * G) // 3, (H - 3 * G) // 2
out = Image.new("RGB", (W, H), (17, 17, 17))
for i, (name, c) in enumerate(ORDER):
    im = Image.open(f"{D}/src/{name}.jpg").convert("RGB")
    tile = ImageOps.fit(im, (cw, ch), Image.LANCZOS, centering=c)
    x = G + (i % 3) * (cw + G); y = G + (i // 3) * (ch + G)
    out.paste(tile, (x, y))
out.save(f"{D}/thumbnail.jpg", quality=92)
print(cw, ch)
