# Video 21 thumbnail (owner, 20 Dec): two images side by side, filling the screen, no gap,
# and "Don't cut the who": the left panel is wider (690 px) so all its text fits.
from PIL import Image, ImageOps
import subprocess, os
d=os.path.dirname(os.path.abspath(__file__))
W,H=1280,720; LW=690
L=ImageOps.fit(Image.open(os.path.join(d,'split-face.jpg')).convert('RGB'),(LW,H),Image.LANCZOS,centering=(0.66,0.5))
R=ImageOps.fit(Image.open(os.path.join(d,'phone-trim.jpg')).convert('RGB'),(W-LW,H),Image.LANCZOS,centering=(0.4,0.5))
c=Image.new('RGB',(W,H)); c.paste(L,(0,0)); c.paste(R,(LW,0))
p=os.path.join(d,'composite.jpg'); c.save(p,quality=96)
subprocess.run(['python3',os.path.join(d,'../../../thumbnails/inset-glow/make_thumb.py'),os.path.join(d,'../thumbnail.jpg'),'','--plain','--shadow=0.45',p],check=True)
