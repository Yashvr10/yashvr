# Video 27 thumbnail, option 2 (owner, 27 Dec: "try another"): still from the owner's reel DLRMAm7y9zC
# (5.09 s), a man standing still in a street while chaos goes on behind him. "busy." sits left of and
# BEHIND his head (the full stop tucks under his hair); label "the one who stopped." with an arrow.
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
W,H=1280,720; Y0=40
src=Image.open('street.jpg').convert('RGB'); s=W/src.width
im=src.resize((W,round(src.height*s)),Image.LANCZOS).crop((0,Y0,W,Y0+H))
im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.9)).enhance(1.07).filter(ImageFilter.UnsharpMask(2,60,2))
pts=[(541,255),(537,185),(556,125),(605,84),(668,70),(730,84),(766,140),(772,205),(762,265),(742,330),(704,392),(640,404),(590,372),(560,322)]
mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).polygon([(x,y-Y0) for x,y in pts],fill=255)
mask=mask.filter(ImageFilter.GaussianBlur(1.8))
F='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
TITLE='busy.'; size=225; font=ImageFont.truetype(F,size); track=-0.05*size
def tw(t): return sum(font.getlength(c) for c in t)+track*(len(t)-1)
x0=590-tw(TITLE); y=26-font.getbbox('b')[1]
def draw(dr,dy,fill):
    xx=x0
    for c in TITLE: dr.text((xx,y+dy),c,font=font,fill=fill); xx+=font.getlength(c)+track
sh=Image.new('L',(W,H),0); draw(ImageDraw.Draw(sh),6,160); sh=sh.filter(ImageFilter.GaussianBlur(14))
layer=Image.composite(Image.new('RGB',(W,H),(0,0,0)),im,sh)
draw(ImageDraw.Draw(layer),0,(227,7,29))
out=Image.composite(im,layer,mask)
lab=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',32)
T='the one who stopped.'; LX,LY=70,560
d=ImageDraw.Draw(out); tl=d.textlength(T,font=lab)
plate=Image.new('L',(W,H),0); ImageDraw.Draw(plate).rounded_rectangle((LX-18,LY-12,LX+tl+18,LY+48),14,fill=150)
out=Image.composite(Image.new('RGB',(W,H),(10,10,10)),out,plate.filter(ImageFilter.GaussianBlur(6)))
d=ImageDraw.Draw(out); d.text((LX,LY),T,font=lab,fill=(246,246,244))
q=[]
for i in range(21):
    t=i/20; (ax,ay),(bx,by),(cx,cy)=(LX+tl-30,LY-16),(560,318),(500,430)
    q.append(((1-t)**2*ax+2*(1-t)*t*cx+t*t*bx,(1-t)**2*ay+2*(1-t)*t*cy+t*t*by))
d.line(q,fill=(246,246,244),width=4,joint='curve')
ex,ey=q[-1]; d.line([(ex,ey),(ex-18,ey+6)],fill=(246,246,244),width=4); d.line([(ex,ey),(ex-2,ey+19)],fill=(246,246,244),width=4)
out.save('../thumbnail-street.jpg',quality=92); print(x0)
