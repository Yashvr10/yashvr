# Video 30 thumbnail options from stills of the finished 720p cut (29 Dec).
import math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
I='/usr/share/fonts/opentype/inter/'; W,H=1280,720; RED=(227,7,29); CREAM=(238,241,218); WH=(248,248,248)
def still(p,zoom=1.0,cx=0.5,cy=0.5):
    im=Image.open(p).convert('RGB').crop((44,24,1236,696))
    w,h=im.size; cw,ch=w/zoom,h/zoom; x=(w-cw)*cx; y=(h-ch)*cy
    im=im.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((W,H),Image.LANCZOS)
    return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.1)).enhance(1.08)
def F(n,s): return ImageFont.truetype(I+n,s)
def arrow(d,p0,p1,p2,col,w=7):
    pts=[((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0],(1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1]) for t in [i/40 for i in range(41)]]
    d.line(pts,fill=col,width=w,joint='curve')
    a=math.atan2(pts[-1][1]-pts[-3][1],pts[-1][0]-pts[-3][0])
    for s in (math.radians(150),-math.radians(150)):
        d.line((pts[-1],(pts[-1][0]+24*math.cos(a+s),pts[-1][1]+24*math.sin(a+s))),fill=col,width=w)
# 1 hiker: the chase is the prize
c=still('still_hiker.jpg',1.15,0.65,0.3); d=ImageDraw.Draw(c)
d.text((60,60),'the chase',font=F('InterDisplay-Black.otf',118),fill=WH)
d.text((56,180),'is the prize.',font=F('InterDisplay-BlackItalic.otf',118),fill=RED)
c.save('../thumb-option-1.jpg',quality=94)
# 2 hiker: label + arrow
c=still('still_hiker.jpg',1.15,0.65,0.3); d=ImageDraw.Draw(c)
d.text((60,60),'this is the',font=F('InterDisplay-Black.otf',110),fill=WH)
d.text((56,172),'good part.',font=F('InterDisplay-BlackItalic.otf',120),fill=RED)
d.text((70,520),'not the top.',font=F('InterDisplay-Bold.otf',46),fill=CREAM)
arrow(d,(380,550),(520,600),(640,500),CREAM)
c.save('../thumb-option-2.jpg',quality=94)
# 3 cave (Iron Man building): privilege
c=still('still_cave.jpg',1.25,0.2,0.4); d=ImageDraw.Draw(c)
d.text((640,190),'the',font=F('InterDisplay-Black.otf',100),fill=WH)
d.text((630,290),'privilege.',font=F('InterDisplay-BlackItalic.otf',124),fill=RED)
d.text((646,440),'of chasing it.',font=F('InterDisplay-Bold.otf',52),fill=CREAM)
c.save('../thumb-option-3.jpg',quality=94)
# 4 desk at night: you'll miss this
c=still('still_desk.jpg',1.1,0.3,0.6); d=ImageDraw.Draw(c)
d.text((60,70),'you\u2019ll miss',font=F('InterDisplay-Black.otf',118),fill=WH)
d.text((56,190),'this.',font=F('InterDisplay-BlackItalic.otf',130),fill=RED)
c.save('../thumb-option-4.jpg',quality=94)
