# Cinematic minimalist: 2.39:1 band from the owner's elevator image, black letterbox bars,
# muted grade + vignette + grain; small wide-tracked caps set in the bottom bar so no face is covered.
import random
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
W,H=1280,720; BAR=92; BH=H-2*BAR
src=Image.open('elevator.jpg').convert('RGB')
s=W/src.width; im=src.resize((W,round(src.height*s)),Image.LANCZOS)
Y0=62  # keeps the top face and the bottom-right face inside the band
band=im.crop((0,Y0,W,Y0+BH))
band=ImageEnhance.Color(band).enhance(0.72)
band=ImageEnhance.Brightness(band).enhance(0.86)
band=ImageEnhance.Contrast(band).enhance(1.06)
vg=Image.new('L',(W,BH),0); ImageDraw.Draw(vg).ellipse((-220,-160,W+220,BH+160),fill=255)
vg=vg.filter(ImageFilter.GaussianBlur(130))
band=Image.composite(band,Image.new('RGB',(W,BH),(8,7,6)),vg)
out=Image.new('RGB',(W,H),(0,0,0)); out.paste(band,(0,BAR))
d=ImageDraw.Draw(out)
def width(t,f,tr): return sum(f.getlength(c) for c in t)+tr*(len(t)-1)
def tracked(t,f,fill,tr,cy):
    x=(W-width(t,f,tr))/2; l,tp,r,b=f.getbbox('A'); y=cy-(b+tp)/2
    for c in t:
        if c!=' ': d.text((x,y),c,font=f,fill=fill)
        x+=f.getlength(c)+tr
big=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraLight.otf',40)
small=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraLight.otf',15)
tracked('STAY CALM',big,(236,232,224),18,H-BAR/2)
tracked('WHY CALM MEN WIN',small,(150,145,138),6,BAR/2)
g=Image.effect_noise((W,H),18).convert('RGB')
out=Image.blend(out,g,0.045)
out.save('../thumbnail-elevator.jpg',quality=92)
