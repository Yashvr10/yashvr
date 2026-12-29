# "Dynamic" thumbnail (owner's reference, 26 Dec): full-bleed photo, natural grade,
# a huge bold lowercase title across the top that sits BEHIND the centre man's head
# (the head lands in the gap between the two words), and one small arrow + label.
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
W,H=1280,720
src=Image.open('elevator.jpg').convert('RGB'); s=H/src.height
im=src.resize((round(src.width*s),H),Image.LANCZOS); off=(im.width-W)//2
im=im.crop((off,0,off+W,H)); ox=-off
im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(0.9)).enhance(1.05)
HX=665+ox  # head centre x
mask=Image.new('L',(W,H),0); m=ImageDraw.Draw(mask)
m.ellipse((626+ox,52,704+ox,168),fill=255)
m.polygon([(642+ox,150),(690+ox,150),(700+ox,200),(632+ox,200)],fill=255)
mask=mask.filter(ImageFilter.GaussianBlur(1.6))
F='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
GAP=64; size=170
def setf(sz):
    f=ImageFont.truetype(F,sz); return f,-0.045*sz
font,track=setf(size)
def tw(t): return sum(font.getlength(c) for c in t)+track*(len(t)-1)
while tw('stay')+tw('calm')+GAP>W-90: size-=4; font,track=setf(size)
xs=[HX-GAP/2-tw('stay'), HX+GAP/2]
t=font.getbbox('l')[1]; y=34-t
def draw_words(draw,dy,fill):
    for word,x0 in zip(('stay','calm'),xs):
        xx=x0
        for c in word: draw.text((xx,y+dy),c,font=font,fill=fill); xx+=font.getlength(c)+track
sh=Image.new('L',(W,H),0); draw_words(ImageDraw.Draw(sh),4,150); sh=sh.filter(ImageFilter.GaussianBlur(12))
layer=Image.composite(Image.new('RGB',(W,H),(0,0,0)),im,sh)
draw_words(ImageDraw.Draw(layer),0,(248,248,246))
out=Image.composite(im,layer,mask)   # head back on top of the title
d=ImageDraw.Draw(out)
lab=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf',22)
d.text((470,622),'the calm one',font=lab,fill=(245,245,243))
pts=[]
for i in range(21):
    q=i/20; (x0,y0),(x1,y1),(cx,cy)=(622,634),(830,560),(760,652)
    pts.append(((1-q)**2*x0+2*(1-q)*q*cx+q*q*x1,(1-q)**2*y0+2*(1-q)*q*cy+q*q*y1))
d.line(pts,fill=(245,245,243),width=3,joint='curve')
ex,ey=pts[-1]; d.line([(ex,ey),(ex-17,ey-1)],fill=(245,245,243),width=3); d.line([(ex,ey),(ex-5,ey+15)],fill=(245,245,243),width=3)
out.save('../thumbnail-dynamic.jpg',quality=92)
print(size,xs)
