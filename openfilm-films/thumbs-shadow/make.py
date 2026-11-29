# 16:9 YouTube thumbnail from the user's square painting (source.jpg): the painting at full height in the middle, its own
# edge colours stretched and blurred out to the sides with a faint canvas texture, feathered seams and a soft vignette.
#   python3 make.py   -> thumbnail-16x9.jpg, thumbnail-16x9-flipped.jpg
from PIL import Image, ImageFilter, ImageOps
import numpy as np
src = Image.open("source.jpg").convert("RGB"); W, H = 1920, 1080; x0 = (W - H) // 2
fg0 = src.resize((H, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
rng = np.random.default_rng(3)
def make(fg, name):
    ext = Image.new("RGB", (W, H))
    L = fg.crop((0, 0, 60, H)).resize((x0 + 80, H), Image.BICUBIC); R = fg.crop((H - 60, 0, H, H)).resize((x0 + 80, H), Image.BICUBIC)
    ext.paste(L, (0, 0)); ext.paste(R, (W - x0 - 80, 0)); ext = ext.filter(ImageFilter.GaussianBlur(34))
    n = rng.normal(0, 1, (H // 8, W // 3)).astype(np.float32)
    nimg = Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    T = (np.asarray(nimg, np.float32) - 128)[..., None] * 0.22
    ext = Image.fromarray((np.asarray(ext, np.float32) + T).clip(0, 255).astype(np.uint8))
    full = ext.copy(); full.paste(fg, (x0, 0))
    xs = np.arange(W); f = 150; a = np.clip((xs - x0) / f, 0, 1) * np.clip((x0 + H - xs) / f, 0, 1)
    out = Image.composite(full, ext, Image.fromarray((np.tile(a, (H, 1)) * 255).astype(np.uint8)))
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt(((xx - W/2)/(W/2))**2 + ((yy - H/2)/(H/2))**2)
    v = 1 - np.clip((d - 0.7) / 0.6, 0, 1) * 0.5
    Image.fromarray((np.asarray(out, np.float32) * v[..., None]).clip(0, 255).astype(np.uint8)).save(name, quality=93)
make(fg0, "thumbnail-16x9.jpg"); make(ImageOps.mirror(fg0), "thumbnail-16x9-flipped.jpg")
