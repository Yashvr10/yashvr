# Cinematic minimalist version: 2.39:1 letterbox, muted grade, lots of dark space,
# small wide-tracked caps in the empty left, a thin rule and a quiet subtitle line.
import random
from PIL import Image, ImageOps, ImageDraw, ImageEnhance, ImageFilter, ImageFont
W,H=1280,720
im=ImageOps.fit(Image.open('tom.jpg').convert('RGB'),(W,H),Image.LANCZOS,centering=(0.5,0.5))
im=ImageEnhance.Color(im).enhance(0.7)
im=ImageEnhance.Brightness(im).enhance(0.82)
im=ImageEnhance.Contrast(im).enhance(1.08)
# gentle vignette
vg=Image.new('L',(W,H),0); d=ImageDraw.Draw(vg); d.ellipse((-260,-200,W+260,H+200),fill=255)
vg=vg.filter(ImageFilter.GaussianBlur(160))
im=Image.composite(im,Image.new('RGB',(W,H),(8,7,6)),vg)
# letterbox 2.39:1
bar=round((H-W/2.39)/2)
d=ImageDraw.Draw(im); d.rectangle((0,0,W,bar),fill=(0,0,0)); d.rectangle((0,H-bar,W,H),fill=(0,0,0))
def tracked(draw,xy,text,font,fill,track):
    x,y=xy
    for ch in text:
        draw.text((x,y),ch,font=font,fill=fill); x+=font.getlength(ch)+track
    return x
def width(text,font,track): return sum(font.getlength(c) for c in text)+track*(len(text)-1)
big=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraLight.otf',48)
small=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraLight.otf',18)
t1='STAY CALM'; tr1=16
x0=110; y0=196
tracked(d,(x0,y0),t1,big,(236,232,224),tr1)
w1=width(t1,big,tr1)
d.line((x0,y0+84,x0+60,y0+84),fill=(200,70,55),width=2)
tracked(d,(x0,y0+104),'WHY CALM MEN WIN',small,(170,164,156),7)
# fine grain
random.seed(7)
g=Image.effect_noise((W,H),18).convert('RGB')
im=Image.blend(im,g,0.05)
im.save('../thumbnail-cinematic.jpg',quality=92)
print(w1, bar)
