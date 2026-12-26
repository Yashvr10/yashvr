import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops
import numpy as np
W,H=1280,720
phrase=sys.argv[2]
base=Image.open('thumb10/base.png').convert('RGB')
mask=Image.open('thumb10/mask.png').convert('L').filter(ImageFilter.GaussianBlur(1.3))
# background: rows of repeated text
bg=Image.new('RGB',(W,H),(8,8,8)); d=ImageDraw.Draw(bg)
f=ImageFont.truetype('/home/user/yashvr/fonts/Anton-400.ttf',int(sys.argv[3]))
unit=phrase+'  '; uw=d.textlength(unit,font=f)
bb=d.textbbox((0,0),'A',font=f); rowh=int((bb[3]-bb[1])*1.32)
random.seed(4)
y=-int(rowh*0.35); r=0
while y<H:
    col=(235,235,235) if r%2==0 else (120,120,120)
    x=int(sys.argv[4]) if len(sys.argv)>4 else 0
    while x<W: d.text((x,y-bb[1]),unit,font=f,fill=col); x+=uw
    y+=rowh; r+=1
# halftone-ish texture on the text
rng=np.random.default_rng(1)
noise=(rng.random((H,W))*70).astype('uint8')
dots=Image.new('L',(W,H),0); dd=ImageDraw.Draw(dots)
for yy in range(0,H,5):
    for xx in range((yy//5)%2*2,W,5): dd.point((xx,yy),fill=255)
tex=ImageChops.subtract(Image.fromarray(255-noise),dots.point(lambda v:v//3))
bg=ImageChops.multiply(bg,Image.merge('RGB',[tex]*3))
# red duotone person
g=ImageOps.autocontrast(base.convert('L'),cutoff=1)
lut=[]
for i in range(256):
    t=i/255
    if t<0.5: c=(int(20+t*2*215),int(0+t*2*20),int(0+t*2*20))
    else: u=(t-0.5)*2; c=(int(235+u*20),int(20+u*175),int(20+u*170))
    lut.append(c)
r=g.point([c[0] for c in lut]); gg=g.point([c[1] for c in lut]); b=g.point([c[2] for c in lut])
red=Image.merge('RGB',(r,gg,b))
grain=Image.fromarray((235+rng.random((H,W))*20).astype('uint8'))
red=ImageChops.multiply(red,Image.merge('RGB',[grain]*3))
red=ImageChops.multiply(red,Image.merge('RGB',[ImageChops.invert(dots.point(lambda v:v//6))]*3))
# soft dark halo behind person to separate from text
halo=mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*0.8))
bg=Image.composite(Image.new('RGB',(W,H),(0,0,0)),bg,halo)
out=Image.composite(red,bg,mask)
out.save(sys.argv[1],quality=95)
