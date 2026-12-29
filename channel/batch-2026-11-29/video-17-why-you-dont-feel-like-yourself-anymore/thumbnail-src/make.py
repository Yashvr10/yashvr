# Triple split thumbnail for video 17: desk | wojak (centre) | painting.
# Edge to edge, light shadow on each panel (matches the owner's video 15/16 choices).
from PIL import Image, ImageOps, ImageDraw, ImageFilter
import os
here=os.path.dirname(os.path.abspath(__file__))
W,H=1280,720
xs=[0,427,853,1280]
panels=[("desk.jpg",.70,.5),("wojak.jpg",.5,.5),("painting.jpg",.58,.5)]
out=Image.new("RGB",(W,H))
for i,(f,fx,fy) in enumerate(panels):
    w=xs[i+1]-xs[i]
    p=ImageOps.fit(Image.open(os.path.join(here,f)).convert("RGB"),(w,H),Image.LANCZOS,centering=(fx,fy))
    m=Image.new("L",(w,H),255)
    ImageDraw.Draw(m).rounded_rectangle((40,50,w-40,H-50),radius=80,fill=0)
    m=m.filter(ImageFilter.GaussianBlur(45)).point(lambda v:int(v*0.5))
    p=Image.composite(Image.new("RGB",(w,H),"black"),p,m)
    out.paste(p,(xs[i],0))
out.save(os.path.join(here,"..","thumbnail.jpg"),quality=92)
