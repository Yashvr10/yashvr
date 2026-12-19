# Owner's 3 images (19 Dec) -> each kept WHOLE in a 1/3 panel over a blurred, dimmed copy of itself,
# then the house lighting via make_thumb.py --plain (no added text: the images carry their own).
from PIL import Image, ImageOps, ImageFilter, ImageEnhance
import subprocess, os
d=os.path.dirname(os.path.abspath(__file__))
PW,PH=427,720
out=[]
for n in ['chess','fightclub','pawn']:
    im=Image.open(os.path.join(d,n+'.jpg')).convert('RGB')
    bg=ImageOps.fit(im,(PW,PH)).filter(ImageFilter.GaussianBlur(30))
    bg=ImageEnhance.Brightness(bg).enhance(0.35)
    fg=ImageOps.contain(im,(PW,PH),Image.LANCZOS)
    bg.paste(fg,((PW-fg.width)//2,(PH-fg.height)//2))
    p=os.path.join(d,n+'-panel.jpg'); bg.save(p,quality=95); out.append(p)
subprocess.run(['python3',os.path.join(d,'../../../thumbnails/inset-glow/make_thumb.py'),
  os.path.join(d,'../thumbnail-split.jpg'),'','--plain','--shadow=0.45']+out,check=True)
