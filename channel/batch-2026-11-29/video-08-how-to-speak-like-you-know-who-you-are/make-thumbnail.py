import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1280,720
base=Image.open('base.png').convert('RGB')
OX,OY,Z=280,150,2  # zoom-view coords -> canvas
def P(pts): return pts
left=[(318,300),(322,268),(327,257),(335,245),(347,227),(355,215),(365,207),(375,201),(385,197),(397,196),(410,199),(420,204),(430,212),(440,222),(450,232),(460,245),(467,260),(472,275),(474,300),(475,360),(470,420),(318,420)]
hand=[(541,300),(541,280),(541,262),(545,252),(550,250),(554,256),(558,268),(562,275),(568,268),(574,258),(578,244),(580,232),(583,224),(587,224),(590,230),(593,236),(597,234),(601,238),(602,250),(603,270),(605,300),(606,340),(540,340)]
right=[(778,300),(776,280),(777,262),(780,248),(785,234),(791,212),(800,201),(820,197),(845,191),(865,189),(882,190),(897,196),(910,206),(920,219),(930,234),(940,249),(950,264),(960,279),(966,293),(970,320),(960,420),(778,420)]
mask=Image.new('L',(W,H),0); g=ImageDraw.Draw(mask)
for poly in (left,hand,right): g.polygon(P(poly),fill=255)
lm=Image.new('L',(W,H),0); ImageDraw.Draw(lm).polygon(left,fill=255)
core=lm.filter(ImageFilter.MinFilter(13))
lum=base.convert('L').filter(ImageFilter.GaussianBlur(1.5)).point(lambda v:255 if v>int(sys.argv[4]) else 0)
from PIL import ImageChops
band=ImageChops.multiply(lm,lum)
leftm=ImageChops.lighter(core,band).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
other=Image.new('L',(W,H),0); g2=ImageDraw.Draw(other)
for poly in (hand,right): g2.polygon(poly,fill=255)
mask=ImageChops.lighter(leftm,other).filter(ImageFilter.GaussianBlur(0.9))
text="Speak Confidently"; size=int(sys.argv[2]); cy=int(sys.argv[3])
f=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',size)
bb=ImageDraw.Draw(base).textbbox((0,0),text,font=f); tw,th=bb[2]-bb[0],bb[3]-bb[1]
x=(W-tw)//2-bb[0]; y=cy-th//2-bb[1]
def layer(dx):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).text((x+dx,y),text,font=f,fill=255); return m
m=layer(0); out=base.copy()
glow=m.filter(ImageFilter.GaussianBlur(18)).point(lambda v:int(v*0.55))
out=Image.composite(Image.new('RGB',(W,H),(255,255,255)),out,glow)
for dx,col in ((-6,(255,70,50)),(6,(60,130,255))):
    fm=layer(dx).filter(ImageFilter.GaussianBlur(3.5)).point(lambda v:int(v*0.8))
    out=Image.composite(Image.new('RGB',(W,H),col),out,fm)
out=Image.composite(Image.new('RGB',(W,H),(250,250,250)),out,m.filter(ImageFilter.GaussianBlur(1.6)))
out=Image.composite(base,out,mask)
out.save(sys.argv[1],quality=95)
# debug overlay
dbg=base.copy(); d=ImageDraw.Draw(dbg)
for poly in (left,hand,right): d.line(P(poly)+[P(poly)[0]],fill=(0,255,0),width=1)
dbg.crop((280,150,1000,420)).resize((1440,540)).save('dbg.png')
out.crop((280,120,1000,330)).resize((1440,420)).save('zoom2.png')
