# Carousel cover (slide 1) on the owner's Spider-Man image, thumbnail style (owner, 28 Dec).
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
I='/usr/share/fonts/opentype/inter/'; W,H=1080,1350; RED=(227,7,29); BG=(10,10,12)
im=Image.open('../thumbnail/spidey.jpg').convert('RGB'); im=ImageEnhance.Contrast(im).enhance(1.08)
s=W/im.width; im=im.resize((W,round(im.height*s)),Image.LANCZOS)
y0=H-im.height
c=Image.new('RGB',(W,H),BG); c.paste(im,(0,y0))
m=Image.new('L',(W,H),255); d=ImageDraw.Draw(m)
for y in range(H):
    t=(y-y0)/170; d.line((0,y,W,y),fill=int(255*max(0,min(1,t))))
c=Image.composite(c,Image.new('RGB',(W,H),BG),m); d=ImageDraw.Draw(c)
f1=ImageFont.truetype(I+'InterDisplay-Black.otf',96); f2=ImageFont.truetype(I+'InterDisplay-Black.otf',150)
def ctext(t,f,y,col):
    tw=d.textlength(t,font=f); x=(W-tw)/2
    d.text((x+4,y+5),t,font=f,fill=(0,0,0)); d.text((x,y),t,font=f,fill=col)
ctext('afraid of being',f1,60,(245,245,245)); ctext('ordinary?',f2,150,RED)
c.save('../01.jpg',quality=93)
