from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys,os
here=os.path.dirname(os.path.abspath(__file__))
im=Image.open(os.path.join(here,'fightclub-split.jpg')).convert('RGB')
W,H=im.size; ch=int(W*9/16); top=40
im=im.crop((0,top,W,top+ch)).resize((1280,720),Image.LANCZOS)
# darken lower part for legibility
grad=Image.new('L',(1280,720),0); g=ImageDraw.Draw(grad)
for y in range(720):
    t=max(0,(y-330)/390); g.line([(0,y),(1280,y)],fill=int(200*min(1,t)**1.2))
im=Image.composite(Image.new('RGB',im.size,(0,0,0)),im,grad)
F='/mnt/skills/examples/canvas-design/canvas-fonts/Outfit-Bold.ttf'
small=ImageFont.truetype(F,40); big=ImageFont.truetype(F,96)
l1='fall 17 times,'; l2='get up 18 times.'
lay=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
def w(t,f): b=d.textbbox((0,0),t,font=f); return b[2]-b[0]
y1=500; y2=545
d.text(((1280-w(l1,small))//2,y1),l1,font=small,fill=(255,255,255,240))
d.text(((1280-w(l2,big))//2,y2),l2,font=big,fill=(255,255,255,250))
sh=lay.split()[3].filter(ImageFilter.GaussianBlur(8))
shadow=Image.new('RGBA',im.size,(0,0,0,0)); shadow.putalpha(sh.point(lambda a:int(a*0.6)))
out=im.convert('RGBA'); out.alpha_composite(shadow); out.alpha_composite(lay)
out.convert('RGB').save(os.path.join(here,'..','thumbnail.jpg'),quality=92)
