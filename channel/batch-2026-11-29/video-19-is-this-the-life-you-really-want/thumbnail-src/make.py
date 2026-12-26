# Owner's square thumbnail -> 1280x720 pillarbox on a blurred, darkened copy of itself.
from PIL import Image, ImageFilter, ImageEnhance
import os
d=os.path.dirname(os.path.abspath(__file__))
src=Image.open(os.path.join(d,'owner.jpg')).convert('RGB')
W,H=1280,720
bg=src.resize((W,W)).crop((0,(W-H)//2,W,(W+H)//2)).filter(ImageFilter.GaussianBlur(40))
bg=ImageEnhance.Brightness(bg).enhance(0.35)
fg=src.resize((H,H),Image.LANCZOS)
x=(W-H)//2
mask=Image.new('L',(H,H),255)
# soft left/right edges so the square blends into the background
for i in range(60):
    a=int(255*i/60)
    for y in (i,H-1-i):
        mask.paste(a,(y,0,y+1,H))
bg.paste(fg,(x,0),mask)
bg.save(os.path.join(d,'..','thumbnail.jpg'),quality=92)
