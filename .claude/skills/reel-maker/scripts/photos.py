"""Look at photo candidates, then save the chosen ones. Works with links from the Unsplash connector or any direct picture link.

  python photos.py <reel folder> sheet statue1=<link> statue2=<link> ...   one sheet with names under them -> photos/_candidates.jpg
  python photos.py <reel folder> get statue=<link> cup=<link> ...          saves photos/<name>.jpg, up to 3000 px
Use the small preview links for the sheet and the connector's download link for the photos you keep.
"""
import sys, os, io, re, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageOps
if len(sys.argv) < 4: sys.exit(__doc__)
root, what = sys.argv[1:3]; items = [a.split('=', 1) for a in sys.argv[3:]]; P = lambda *a: os.path.join(root, 'photos', *a); os.makedirs(P(), exist_ok=True)
for n, u in items:
    if not re.fullmatch(r'[\w-]+', n) or not u.startswith('https://'): sys.exit(f'Write it as name=https://...  Problem: {n}')
def grab(it):
    n, u = it
    try: return n, ImageOps.exif_transpose(Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()))).convert('RGB'), ''
    except Exception as e: return n, None, str(e)
with ThreadPoolExecutor(6) as ex: got = list(ex.map(grab, items))
bad = [(n, e) for n, im, e in got if im is None]; got = [(n, im) for n, im, _ in got if im is not None]
if what == 'sheet' and got:
    c = min(5, len(got)); s = Image.new('RGB', (c * 320, -(-len(got) // c) * 360), '#222'); d = ImageDraw.Draw(s)
    for i, (n, im) in enumerate(got):
        full = im.size; im.thumbnail((304, 310)); x, y = i % c * 320, i // c * 360; s.paste(im, (x + (320 - im.width) // 2, y + 6)); d.text((x + 10, y + 326), f'{n}', fill='white', font_size=22)
    s.save(P('_candidates.jpg'), quality=88); print('Look at photos/_candidates.jpg')
elif what == 'get':
    for n, im in got: im.thumbnail((3000, 3000)); im.save(P(n + '.jpg'), quality=94); print(f'{n}: {im.width}x{im.height}' + ('  NOTE: small, use it only as a small object' if max(im.size) < 1400 else ''))
for n, e in bad: print(f'{n}: could not be downloaded ({e}). If the site is blocked, ask the user to allow it in Settings, Capabilities.')
sys.exit(1 if bad else 0)
