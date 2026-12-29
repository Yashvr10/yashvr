# YouTube-style thumbnail on the owner's Spider-Man image (28 Dec), theme: fear of being ordinary.
import math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
I='/usr/share/fonts/opentype/inter/'
W,H=1280,720; RED=(227,7,29); CREAM=(238,241,218)
def base():
    c=Image.new('RGB',(W,H),(10,10,12))
    im=Image.open('spidey.jpg').convert('RGB'); s=H/im.height
    im=im.resize((round(im.width*s),H),Image.LANCZOS)
    im=ImageEnhance.Contrast(im).enhance(1.08)
    x0=W-im.width+30; c.paste(im,(x0,0))
    # fade the image's left edge into the dark ground
    g=Image.new('L',(W,H),0); d=ImageDraw.Draw(g)
    for x in range(W):
        t=(x-(x0-10))/260; d.line((x,0,x,H),fill=int(255*max(0,min(1,t))))
    dark=Image.new('RGB',(W,H),(10,10,12)); c=Image.composite(c,dark,g)
    return c
def arrow(d,p0,p1,p2,col,w=7):
    pts=[]
    for i in range(41):
        t=i/40; pts.append(((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0],(1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1]))
    d.line(pts,fill=col,width=w,joint='curve')
    a=math.atan2(pts[-1][1]-pts[-3][1],pts[-1][0]-pts[-3][0])
    for s in (2.6,-2.6):
        d.line((pts[-1],(pts[-1][0]+26*math.cos(a+s),pts[-1][1]+26*math.sin(a+s))),fill=col,width=w)
def opt_a(out):
    c=base(); d=ImageDraw.Draw(c)
    f1=ImageFont.truetype(I+'InterDisplay-Black.otf',96); f2=ImageFont.truetype(I+'InterDisplay-Black.otf',112)
    d.text((60,170),'afraid of',font=f1,fill=(245,245,245)); d.text((60,272),'being',font=f1,fill=(245,245,245))
    d.text((52,378),'ordinary?',font=f2,fill=RED)
    c.save(out,quality=94)
def opt_b(out):
    c=base(); d=ImageDraw.Draw(c)
    f1=ImageFont.truetype(I+'InterDisplay-Black.otf',110); f2=ImageFont.truetype(I+'InterDisplay-BlackItalic.otf',118)
    d.text((60,200),'just',font=f1,fill=(245,245,245)); d.text((54,318),'ordinary.',font=f2,fill=RED)
    lf=ImageFont.truetype(I+'InterDisplay-Bold.otf',40)
    d.text((70,520),'and that\u2019s the start.',font=lf,fill=CREAM)
    arrow(d,(440,560),(560,640),(640,600),CREAM)
    c.save(out,quality=94)
def opt_c(out):
    c=base(); d=ImageDraw.Draw(c)
    f2=ImageFont.truetype(I+'InterDisplay-Black.otf',124)
    d.text((50,250),'ordinary',font=f2,fill=(245,245,245))
    lf=ImageFont.truetype(I+'InterDisplay-Bold.otf',44)
    d.text((62,195),'your biggest fear:',font=lf,fill=RED)
    c.save(out,quality=94)
opt_a('option-a.jpg'); opt_b('option-b.jpg'); opt_c('option-c.jpg')
