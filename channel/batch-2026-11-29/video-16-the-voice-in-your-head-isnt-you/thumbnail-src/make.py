# Photo-dump thumbnail for video 16: 3x2 grid of the owner's six images, thin dark gaps.
from PIL import Image, ImageOps
import os
here=os.path.dirname(os.path.abspath(__file__))
W,H,G=1280,720,8
cols,rows=3,2
tw=(W-G*(cols+1))//cols; th=(H-G*(rows+1))//rows
# (file, focus x, focus y) as fractions: where the crop should centre
tiles=[("guyssss.jpg",.5,.5),("cat.jpg",.5,.62),("memories.jpg",.5,.5),
       ("quietlife.jpg",.6,.55),("ears.jpg",.5,.5),("stillhere.jpg",.5,.5)]
out=Image.new("RGB",(W,H),(12,12,12))
for i,(f,fx,fy) in enumerate(tiles):
    im=Image.open(os.path.join(here,f)).convert("RGB")
    if f=="guyssss.jpg": im=im.crop((0,170,905,940))  # centre the text block
    t=ImageOps.fit(im,(tw,th),Image.LANCZOS,centering=(fx,fy))
    c,r=i%cols,i//cols
    out.paste(t,(G+c*(tw+G),G+r*(th+G)))
out.save(os.path.join(here,"..","thumbnail.jpg"),quality=92)
print(tw,th)
