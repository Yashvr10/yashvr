import sys
from PIL import Image, ImageFilter, ImageDraw, ImageChops
import numpy as np
L1,S1=float(sys.argv[1]),float(sys.argv[2])
im=Image.open('thumb10/base.png'); W,H=im.size
a=np.asarray(im.filter(ImageFilter.BoxBlur(3))).astype(float)/255
mx=a.max(2); mn=a.min(2); sat=(mx-mn)/(mx+1e-6); lum=a.mean(2)
wall=((lum<L1)&(sat<S1)).astype('uint8')*255
w=Image.fromarray(wall).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
# flood background from border wall pixels
w=w.point(lambda v:255 if v>127 else 0)
for x in range(0,W,20):
    for y in (0,H-1):
        if w.getpixel((x,y))==255: ImageDraw.floodfill(w,(x,y),128)
for y in range(0,H,20):
    for x in (0,W-1):
        if w.getpixel((x,y))==255: ImageDraw.floodfill(w,(x,y),128)
bg=w.point(lambda v:255 if v==128 else 0)
person=ImageChops.invert(bg).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
person.save('thumb10/mask.png')
d=np.asarray(im).copy(); m=np.asarray(person)<128; d[m]=(d[m]*0.25).astype('uint8'); d[m,1]=180
Image.fromarray(d).resize((800,450)).save('thumb10/mask_dbg.jpg')
