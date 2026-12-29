# Video 26 thumbnail in the video 24 "depth" style (owner, 26 Dec): the owner's Fight Club still,
# a big tight lowercase title across the top that sits BEHIND both men's heads, plus one small
# label + arrow. Title "brilliant." in Nextcore red (readable on both the dark and the white curtain);
# The title ends before the right man's head so it stays readable; the left man's head overlaps it.
# label "but a coward." points at the hesitant man on the right.
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
import sys
W,H=1280,720
src=Image.open('fightclub.jpg').convert('RGB'); s=H/src.height
im=src.resize((round(src.width*s),H),Image.LANCZOS); off=(im.width-W)//2
im=im.crop((off,0,off+W,H))
im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.92)).enhance(1.06)
im=im.filter(ImageFilter.UnsharpMask(2,50,2))
# head masks: dark-ish pixels (hair/skin) against the bright curtain, inside each head's box
L=im.convert('L'); mask=Image.new('L',(W,H),0); px=mask.load(); lp=L.load()
for (x0,y0,x1,y1,thr) in [(335,90,520,300,185),(790,55,1000,300,185)]:
    for y in range(y0,y1):
        for x in range(x0,x1):
            if lp[x,y]<thr: px[x,y]=255
mask=mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
F='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
try: ImageFont.truetype(F,10)
except OSError: F='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
TITLE='brilliant.'; size=int(sys.argv[1]) if len(sys.argv)>1 else 200
font=ImageFont.truetype(F,size); track=-0.05*size
def tw(t): return sum(font.getlength(c) for c in t)+track*(len(t)-1)
x0=min(48,780-tw(TITLE)); y=22-font.getbbox('b')[1]
def draw(dr,dy,fill):
    xx=x0
    for c in TITLE: dr.text((xx,y+dy),c,font=font,fill=fill); xx+=font.getlength(c)+track
sh=Image.new('L',(W,H),0); draw(ImageDraw.Draw(sh),5,140); sh=sh.filter(ImageFilter.GaussianBlur(12))
layer=Image.composite(Image.new('RGB',(W,H),(0,0,0)),im,sh)
draw(ImageDraw.Draw(layer),0,(227,7,29))
out=Image.composite(im,layer,mask)   # heads back on top of the title
d=ImageDraw.Draw(out)
lab=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',30)
d.text((1010,455),'but a coward.',font=lab,fill=(246,246,244))
pts=[]
for i in range(21):
    q=i/20; (ax,ay),(bx,by),(cx,cy)=(1060,445),(975,300),(1060,360)
    pts.append(((1-q)**2*ax+2*(1-q)*q*cx+q*q*bx,(1-q)**2*ay+2*(1-q)*q*cy+q*q*by))
d.line(pts,fill=(246,246,244),width=3,joint='curve')
ex,ey=pts[-1]; d.line([(ex,ey),(ex+3,ey+18)],fill=(246,246,244),width=3); d.line([(ex,ey),(ex+16,ey+8)],fill=(246,246,244),width=3)
out.save('../thumbnail-depth.jpg',quality=92); mask.save('/tmp/claude-0/s/949423688956/scratchpad/thumb26/mask.png')
print(F,size,x0)
