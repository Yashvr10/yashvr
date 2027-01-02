"""Turn photos into clean cut-outs plus a depth picture (white = near, black = far).

  python cutout.py <reel folder> [name[:look[:height]] ...]

Reads photos/<name>.jpg|png|webp, writes img/<name>.png and img/<name>_d.png, and img/_check.jpg, a sheet with
every cut-out on bright green so bad edges are easy to see. With no names it does every photo.
Looks:  raw (default, natural colours) · marble (even warm white stone) · mono (black and white, strong contrast)
        solid (natural colours, and dark holes inside the object are filled again)
        keep (no cut-out: use the whole picture, still gets depth)
"""
import sys, glob, os, urllib.request
import numpy as np, cv2, onnxruntime as ort
from PIL import Image, ImageOps
from scipy import ndimage as nd
root = sys.argv[1]; P = lambda *a: os.path.join(root, *a)
os.makedirs(P('img'), exist_ok=True)
MODEL = os.path.expanduser('~/.cache/reel-maker/midas.onnx')
URL = 'https://github.com/isl-org/MiDaS/releases/download/v2_1/model-f6b98070.onnx'
if not os.path.exists(MODEL):
    print('Getting the depth model once (about 400 MB) ...', flush=True)
    os.makedirs(os.path.dirname(MODEL), exist_ok=True); urllib.request.urlretrieve(URL, MODEL + '.part'); os.replace(MODEL + '.part', MODEL)
D = ort.InferenceSession(MODEL); S = None
def mask(im):
    global S
    from rembg import remove, new_session
    S = S or new_session('birefnet-general-lite')
    return np.array(remove(Image.fromarray(im), session=S, only_mask=True)).astype(np.float32) / 255
def marble(fg, a):
    Y = fg @ np.array([.3, .59, .11], np.float32); lo, hi = np.percentile(Y[a > .9], [.5, 99.6]); Y = np.clip((Y - lo) / (hi - lo), 0, 1)
    Y = Y ** np.clip(np.log(.60) / np.log(np.clip(np.median(Y[a > .9]), .02, .98)), .45, 1.3)
    c = cv2.createCLAHE(1.6, (6, 6)).apply((Y * 255).astype(np.uint8)).astype(np.float32) / 255; Y = (.55 * Y + .45 * c)[..., None]
    return (np.array([.27, .235, .215]) * (1 - Y) + np.array([1, .975, .94]) * Y) * (.35 + .65 * np.clip(Y * 2.2, 0, 1))
def mono(fg, a):
    Y = fg @ np.array([.3, .59, .11]); lo, hi = np.percentile(Y[a > .9], [1, 99.7]); Y = np.clip((Y - lo) / (hi - lo), 0, 1)
    Y = Y ** np.clip(np.log(.42) / np.log(np.clip(np.median(Y[a > .9]), .02, .98)), .5, 1.3)
    return (.05 + .95 * Y)[..., None] * np.array([1, .985, .965])
def depth(rgb, a, h=1000):
    H, W = a.shape; n = max(H, W); x = np.full((n, n, 3), 120, np.uint8); oy, ox = (n - H) // 2, (n - W) // 2
    x[oy:oy+H, ox:ox+W] = (rgb * 255 * a[..., None] + 120 * (1 - a[..., None])).astype(np.uint8)
    r = (cv2.resize(x, (384, 384), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 - [.485, .456, .406]) / [.229, .224, .225]
    d = D.run(None, {D.get_inputs()[0].name: r.transpose(2, 0, 1)[None].astype(np.float32)})[0].squeeze()
    w = max(1, int(W * h / H)); d = cv2.resize(cv2.resize(d, (n, n), interpolation=cv2.INTER_CUBIC)[oy:oy+H, ox:ox+W], (w, h))
    B = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA) > .5; lo, hi = np.percentile(d[B], [2, 99.5]); d = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1)
    # rounded edges make the object look solid when the light moves
    dt = nd.distance_transform_edt(np.pad(B, 2))[2:-2, 2:-2]; rnd = np.sqrt(1 - (1 - np.clip(dt / (.14 * min(h, w)), 0, 1)) ** 2)
    z = .45 * d + .55 * rnd; core = nd.binary_erosion(B, iterations=5, border_value=1); core = core if core.any() else B
    i = nd.distance_transform_edt(~core, return_distances=False, return_indices=True)
    return cv2.GaussianBlur(z[tuple(i)].astype(np.float32), (0, 0), 5)
found = {os.path.splitext(os.path.basename(f))[0]: f for f in sorted(glob.glob(P('photos', '*'))) if not os.path.basename(f).startswith('_') and f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))}
done = []
for s in sys.argv[2:] or list(found):
    n, look, mh = (s.split(':') + ['raw', '1600'][len(s.split(':')) - 1:])[:3]
    if n not in found: sys.exit(f'There is no photo called {n} in photos/. Found: {", ".join(found)}')
    im = np.array(ImageOps.exif_transpose(Image.open(found[n])).convert('RGB'))
    if max(im.shape[:2]) > 3200: f = 3200 / max(im.shape[:2]); im = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    a = np.ones(im.shape[:2], np.float32) if look == 'keep' else np.clip((mask(im) - .12) / .8, 0, 1)
    if look == 'solid': a = np.maximum(a, cv2.GaussianBlur(nd.binary_fill_holes(a > .5).astype(np.float32), (0, 0), 1))
    if not (a > .5).any(): print(f'{n}: nothing was found to cut out, try another photo'); continue
    l, k = nd.label(a > .3)
    if k > 1: a = a * nd.binary_dilation(l == 1 + int(np.argmax(nd.sum(a > .3, l, range(1, k + 1)))), iterations=6)   # keep the main object
    ys, xs = np.where(a > .05); p = 12; H, W = a.shape; box = max(ys.min() - p, 0), min(ys.max() + p, H), max(xs.min() - p, 0), min(xs.max() + p, W)
    cut = [side for side, hit in dict(top=ys.min() < 3, bottom=ys.max() > H - 4, left=xs.min() < 3, right=xs.max() > W - 4).items() if hit]
    im, a = im[box[0]:box[1], box[2]:box[3]], a[box[0]:box[1], box[2]:box[3]]
    f = min(1, int(mh) / im.shape[0]); sz = max(1, int(im.shape[1] * f)), max(1, int(im.shape[0] * f))
    im = cv2.resize(im, sz, interpolation=cv2.INTER_AREA); a = cv2.resize(a, sz, interpolation=cv2.INTER_AREA)
    if look == 'keep': fg = im / 255.
    else:
        from pymatting import estimate_foreground_ml      # removes the old background colour from soft edges
        fg = estimate_foreground_ml(im / 255., a.astype(np.float64))
    rgb = np.clip({'marble': marble, 'mono': mono}.get(look, lambda q, _: q)(fg.astype(np.float32), a), 0, 1)
    out = np.dstack([rgb * 255, a * 255]).astype(np.uint8); Image.fromarray(out).save(P('img', n + '.png'), compress_level=3)
    cv2.imwrite(P('img', n + '_d.png'), (np.clip(depth(rgb, a), 0, 1) * 255).astype(np.uint8)); done.append(n)
    print(f'{n}: {out.shape[1]}x{out.shape[0]}' + (f'  NOTE: it touches the {" and ".join(cut)} of the photo, so keep that side off screen' if cut and look != 'keep' else ''), flush=True)
c = min(4, max(1, len(done))); sheet = Image.new('RGB', (c * 400, -(-len(done) // c) * 460), (40, 220, 90))
for i, n in enumerate(done):
    q = Image.open(P('img', n + '.png')); q.thumbnail((370, 430)); sheet.paste(q, (i % c * 400 + (400 - q.width) // 2, i // c * 460 + (460 - q.height) // 2), q)
if done: sheet.save(P('img', '_check.jpg'), quality=90); print('Look at img/_check.jpg')
