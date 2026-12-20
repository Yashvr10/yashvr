# Video 21 thumbnail (owner, 20 Dec): the owner's 3 images, each kept WHOLE in a 1/3 panel,
# over a night sky full of stars ("Make a background of stars at night"), then the house
# lighting via make_thumb.py --plain (no added text: the images carry their own).
from PIL import Image, ImageOps, ImageDraw, ImageFilter
import subprocess, os, random
d=os.path.dirname(os.path.abspath(__file__))
W,H=1280,720; PW=W//3
random.seed(21)
# night sky like the owner's reference (Silver Surfer "I can't lose, I'm CHOSEN", 20 Dec):
# near-black, monochrome, a dense dust of tiny white specks, a few slightly bigger ones, no glow.
import numpy as np
arr=np.full((H,W),8,np.float32)
rng=np.random.default_rng(21)
n=16000
ys=rng.integers(0,H,n); xs=rng.integers(0,W,n)
arr[ys,xs]+=rng.uniform(70,255,n)
for _ in range(420):
    x,y=rng.integers(1,W-1),rng.integers(1,H-1); v=rng.uniform(170,255)
    arr[y,x]+=v; arr[y-1:y+2,x]+=v*0.45; arr[y,x-1:x+2]+=v*0.45
sky=Image.fromarray(np.clip(arr,0,255).astype('uint8')).convert('RGB').filter(ImageFilter.GaussianBlur(0.35))
sky.save(os.path.join(d,'stars.jpg'),quality=95)
out=[]
NAMES=['split-face','phone']  # owner 20 Dec: "Make it using these two"
for i,n in enumerate(NAMES):
    xs=round(W*i/len(NAMES)); xe=round(W*(i+1)/len(NAMES))
    im=Image.open(os.path.join(d,n+'.jpg')).convert('RGB')
    bg=sky.crop((xs,0,xe,H))
    fg=ImageOps.contain(im,(xe-xs-48,H-60),Image.LANCZOS)
    bg.paste(fg,((bg.width-fg.width)//2,(H-fg.height)//2))
    p=os.path.join(d,n+'-panel.jpg'); bg.save(p,quality=95); out.append(p)
subprocess.run(['python3',os.path.join(d,'../../../thumbnails/inset-glow/make_thumb.py'),
  os.path.join(d,'../thumbnail.jpg'),'','--plain','--shadow=0.45']+out,check=True)
