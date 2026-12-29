# Slide 1 on the owner's manga image (29 Dec): full-bleed, two cover lines in the black space above the bubble.
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1350; I='/usr/share/fonts/opentype/inter/'
im=Image.open('owner_cover.jpg').convert('RGB'); s=W/im.width; im=im.resize((W,round(im.height*s)),Image.LANCZOS)
y0=170; c=im.crop((0,y0,W,y0+H)); d=ImageDraw.Draw(c)
d.rectangle((W-10,0,W,300),fill=(0,0,0))  # hide a thin white line on the source's right edge
f1=ImageFont.truetype(I+'InterDisplay-Bold.otf',62); f2=ImageFont.truetype(I+'InterDisplay-Black.otf',66)
def ct(t,f,y,col):
    tw=d.textlength(t,font=f); d.text(((W-tw)/2,y),t,font=f,fill=col)
ct('Their opinion was never the cage.',f1,70,(245,245,245))
ct('Your need for it was.',f2,152,(227,7,29))
c.save('../01.jpg',quality=93)
