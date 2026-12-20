# Video 21 thumbnail (owner, 20 Dec): the owner's 3 images, each kept WHOLE in a 1/3 panel,
# over a night sky full of stars ("Make a background of stars at night"), then the house
# lighting via make_thumb.py --plain (no added text: the images carry their own).
from PIL import Image, ImageOps, ImageDraw, ImageFilter
import subprocess, os, random
d=os.path.dirname(os.path.abspath(__file__))
W,H=1280,720; PW=W//3
random.seed(21)
# night sky: deep blue gradient, a faint milky-way band, stars of varied size with glow
sky=Image.new('RGB',(W,H))
px=sky.load()
for y in range(H):
    t=y/H
    c=(int(6+10*t),int(10+14*t),int(28+22*t))
    for x in range(W): px[x,y]=c
band=Image.new('L',(W,H),0); bd=ImageDraw.Draw(band)
for i in range(900):
    x=random.uniform(0,W); y=H*0.85-x*0.55+random.gauss(0,70)
    r=random.uniform(8,30); bd.ellipse((x-r,y-r,x+r,y+r),fill=random.randint(6,18))
band=band.filter(ImageFilter.GaussianBlur(40))
sky=Image.composite(Image.new('RGB',(W,H),(70,80,120)),sky,band)
glow=Image.new('RGB',(W,H)); gd=ImageDraw.Draw(glow)
st=Image.new('RGB',(W,H)); sd=ImageDraw.Draw(st)
for i in range(2600):
    x,y=random.uniform(0,W),random.uniform(0,H)
    b=random.random()**3
    v=int(110+145*b); r=0.4+1.3*b
    tint=random.choice([(1,1,1),(0.85,0.9,1),(1,0.95,0.85)])
    col=tuple(int(v*k) for k in tint)
    sd.ellipse((x-r,y-r,x+r,y+r),fill=col)
    if b>0.75: gd.ellipse((x-3*r,y-3*r,x+3*r,y+3*r),fill=tuple(int(c*0.35) for c in col))
from PIL import ImageChops
sky=ImageChops.add(sky,glow.filter(ImageFilter.GaussianBlur(2.5)))
sky=ImageChops.lighter(sky,st.filter(ImageFilter.GaussianBlur(0.3)))
sky.save(os.path.join(d,'stars.jpg'),quality=95)
out=[]
for i,n in enumerate(['split-face','fit-in','phone']):
    xs=round(W*i/3); xe=round(W*(i+1)/3)
    im=Image.open(os.path.join(d,n+'.jpg')).convert('RGB')
    bg=sky.crop((xs,0,xe,H))
    fg=ImageOps.contain(im,(xe-xs-24,H),Image.LANCZOS)
    bg.paste(fg,((bg.width-fg.width)//2,(H-fg.height)//2))
    p=os.path.join(d,n+'-panel.jpg'); bg.save(p,quality=95); out.append(p)
subprocess.run(['python3',os.path.join(d,'../../../thumbnails/inset-glow/make_thumb.py'),
  os.path.join(d,'../thumbnail.jpg'),'','--plain','--shadow=0.45']+out,check=True)
