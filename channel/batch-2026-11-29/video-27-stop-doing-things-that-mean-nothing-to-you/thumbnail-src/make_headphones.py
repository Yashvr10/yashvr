# usage: python3 make_headphones.py LEFTWORD RIGHTWORD 'label' out.jpg
# Video 27 thumbnail on the owner's own still (27 Dec, "Make it on this one"): a man in a suit with
# headphones walking through a blurred crowd. Video 24/26 depth style: "always" | "busy." across the top
# with his head rising between the words (hair overlaps the word ends), plus a label and arrow.
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
W,H=1280,720
src=Image.open('headphones.jpg').convert('RGB'); s=H/src.height
im=src.resize((round(src.width*s),H),Image.LANCZOS); off=(im.width-W)//2; im=im.crop((off,0,off+W,H))
im=ImageEnhance.Contrast(im).enhance(1.07).filter(ImageFilter.UnsharpMask(2,60,2))
o=-off
pts=[(510,300),(510,250),(512,200),(525,160),(560,135),(610,120),(670,117),(730,127),(770,154),(790,195),(797,250),(800,300)]
mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).polygon([(x+o,y) for x,y in pts],fill=255)
mask=mask.filter(ImageFilter.GaussianBlur(2.2))
import sys
LW,RW,T,OUT=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
F='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; size=200
def setf(sz):
    global font,tr; font=ImageFont.truetype(F,sz); tr=-0.05*sz
def tw(t): return sum(font.getlength(c) for c in t)+tr*(len(t)-1)
setf(size)
while tw(LW)>548+o-30 or tw(RW)>W-30-(762+o): size-=4; setf(size)
words=[(LW,(248,248,246),548+o-tw(LW)),(RW,(227,7,29),762+o)]
y=34-font.getbbox('l')[1]
def draw(dr,dy,mono=None):
    for t,col,x0 in words:
        xx=x0
        for c in t: dr.text((xx,y+dy),c,font=font,fill=mono if mono is not None else col); xx+=font.getlength(c)+tr
sh=Image.new('L',(W,H),0); draw(ImageDraw.Draw(sh),6,170); sh=sh.filter(ImageFilter.GaussianBlur(14))
layer=Image.composite(Image.new('RGB',(W,H),(0,0,0)),im,sh); draw(ImageDraw.Draw(layer),0)
out=Image.composite(im,layer,mask)
d=ImageDraw.Draw(out)
lab=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',32)
LX,LY=915,400
TW=d.textlength(T,font=lab)
if LX+TW>W-30: LX=W-30-TW
d.text((LX,LY),T,font=lab,fill=(246,246,244))
q=[]
for i in range(21):
    t=i/20; (ax,ay),(bx,by),(cx,cy)=(LX+40,LY-14),(803+o,318),(880,320)
    q.append(((1-t)**2*ax+2*(1-t)*t*cx+t*t*bx,(1-t)**2*ay+2*(1-t)*t*cy+t*t*by))
d.line(q,fill=(246,246,244),width=4,joint='curve')
ex,ey=q[-1]; d.line([(ex,ey),(ex+18,ey-6)],fill=(246,246,244),width=4); d.line([(ex,ey),(ex+12,ey+14)],fill=(246,246,244),width=4)
out.save(OUT,quality=92); print(off,[ (t,round(x)) for t,_,x in words])
