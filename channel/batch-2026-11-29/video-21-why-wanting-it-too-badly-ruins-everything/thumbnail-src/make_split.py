# Owner's 3 images (20 Dec, video 21, second set) -> each kept WHOLE in a 1/3 panel on plain black,
# then the house lighting via make_thumb.py --plain (no added text: the images carry their own).
from PIL import Image, ImageOps, ImageFilter, ImageEnhance
import subprocess, os
d=os.path.dirname(os.path.abspath(__file__))
PW,PH=427,720
out=[]
for n in ['split-face','fit-in','phone']:
    im=Image.open(os.path.join(d,n+'.jpg')).convert('RGB')
    bg=Image.new('RGB',(PW,PH),(0,0,0))  # owner 19 Dec: "Make the rest space black"
    fg=ImageOps.contain(im,(PW,PH),Image.LANCZOS)
    bg.paste(fg,((PW-fg.width)//2,(PH-fg.height)//2))
    p=os.path.join(d,n+'-panel.jpg'); bg.save(p,quality=95); out.append(p)
subprocess.run(['python3',os.path.join(d,'../../../thumbnails/inset-glow/make_thumb.py'),
  os.path.join(d,'../thumbnail.jpg'),'','--plain','--shadow=0.45']+out,check=True)
