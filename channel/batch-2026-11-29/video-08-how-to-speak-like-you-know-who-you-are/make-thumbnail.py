import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
src='/root/.claude/uploads/85a5445b-bfab-5791-b6db-5c0321ca8286/de96f890-image.jpg'
W,H=1280,720
im=Image.open(src).convert('RGB')
s=W/im.width; im=im.resize((W,round(im.height*s)),Image.LANCZOS)
T=int(sys.argv[2]) if len(sys.argv)>2 else 0
base=im.crop((0,T,W,T+H))
text="Speak Confidently"
f=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',int(sys.argv[3]) if len(sys.argv)>3 else 150)
d=ImageDraw.Draw(base); bb=d.textbbox((0,0),text,font=f); tw,th=bb[2]-bb[0],bb[3]-bb[1]
cy=int(sys.argv[4]) if len(sys.argv)>4 else 200
x=(W-tw)//2-bb[0]; y=cy-th//2-bb[1]
def layer(dx):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).text((x+dx,y),text,font=f,fill=255); return m
m=layer(0)
out=base.copy()
# soft outer glow / haze
glow=m.filter(ImageFilter.GaussianBlur(18)).point(lambda v:int(v*0.55))
out=Image.composite(Image.new('RGB',(W,H),(255,255,255)),out,glow)
# chromatic fringes
for dx,col in ((-6,(255,70,50)),(6,(60,130,255))):
    fm=layer(dx).filter(ImageFilter.GaussianBlur(3.5)).point(lambda v:int(v*0.8))
    out=Image.composite(Image.new('RGB',(W,H),col),out,fm)
core=m.filter(ImageFilter.GaussianBlur(1.6))
out=Image.composite(Image.new('RGB',(W,H),(250,250,250)),out,core)
# foreground occlusion mask (heads, beard, raised hand), canvas coords before crop offset
fg=Image.new('L',(W,H),0); g=ImageDraw.Draw(fg)
def E(cx,cy,rx,ry): g.ellipse((cx-rx,cy-ry-T,cx+rx,cy+ry-T),fill=255)
for e in sys.argv[5].split(';') if len(sys.argv)>5 and sys.argv[5] else []:
    E(*[int(v) for v in e.split(',')])
fg=fg.filter(ImageFilter.GaussianBlur(4))
out=Image.composite(base,out,fg)
out.save(sys.argv[1],quality=95)
