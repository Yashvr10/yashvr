# Carousel cover (slide 1) on the owner's Spider-Man image: full-bleed, text written straight on the image,
# no dark band or shadow (owner, 28 Dec).
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import sys
I='/usr/share/fonts/opentype/inter/'; W,H=1080,1350; RED=(227,7,29)
im=Image.open('../thumbnail/spidey.jpg').convert('RGB'); im=ImageEnhance.Contrast(im).enhance(1.08)
s=H/im.height; im=im.resize((round(im.width*s),H),Image.LANCZOS)
X=int(sys.argv[1]) if len(sys.argv)>1 else 90
c=im.crop((X,0,X+W,H)); d=ImageDraw.Draw(c)
f1=ImageFont.truetype(I+'InterDisplay-Black.otf',80); f2=ImageFont.truetype(I+'InterDisplay-Black.otf',100)
d.text((48,40),'afraid of',font=f1,fill=(255,255,255))
d.text((48,122),'being',font=f1,fill=(255,255,255))
d.text((42,200),'ordinary?',font=f2,fill=RED)
c.save('../01.jpg',quality=93)
