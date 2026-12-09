# Photo-dump thumbnail for video 16: 3x2 grid of the owner's six images, edge to edge (no gaps),
# with a dark shadow (vignette) around the whole frame. Owner, 9 Dec 2026.
from PIL import Image, ImageOps, ImageDraw, ImageFilter
import os
here=os.path.dirname(os.path.abspath(__file__))
W,H=1280,720
cols,rows=3,2
xs=[round(W*i/cols) for i in range(cols+1)]
ys=[round(H*i/rows) for i in range(rows+1)]
tiles=[("guyssss.jpg",.5,.5),("cat.jpg",.5,.62),("memories.jpg",.5,.5),
       ("quietlife.jpg",.6,.55),("ears.jpg",.5,.5),("stillhere.jpg",.5,.5)]
out=Image.new("RGB",(W,H))
for i,(f,fx,fy) in enumerate(tiles):
    im=Image.open(os.path.join(here,f)).convert("RGB")
    if f=="guyssss.jpg": im=im.crop((0,170,905,940))  # centre the text block
    c,r=i%cols,i//cols
    w,h=xs[c+1]-xs[c],ys[r+1]-ys[r]
    out.paste(ImageOps.fit(im,(w,h),Image.LANCZOS,centering=(fx,fy)),(xs[c],ys[r]))
# vignette: black frame, soft inner edge
m=Image.new("L",(W,H),255)
ImageDraw.Draw(m).rounded_rectangle((70,60,W-70,H-60),radius=120,fill=0)
m=m.filter(ImageFilter.GaussianBlur(70)).point(lambda v:int(v*0.85))
out=Image.composite(Image.new("RGB",(W,H),"black"),out,m)
out.save(os.path.join(here,"..","thumbnail.jpg"),quality=92)
