# run: python3 make-thumbnail.py thumbnail.jpg 145 192 2.0  (size, centre y, hair feather)
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H=1280,720
base=Image.open('base.png').convert('RGB')
def spline(pts,n=12):
    out=[]; P=[pts[0]]+pts+[pts[-1]]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        for k in range(n):
            t=k/n; t2=t*t; t3=t2*t
            out.append(tuple(0.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in (0,1)))
    out.append(pts[-1]); return out
lefttop=[(318,300),(322,272),(330,260),(340,250),(348,240),(355,229),(359,218),(365,209),(373,202),(381,198),(390,197),(398,198),(406,201),(414,204),(424,205),(436,204),(447,205),(456,208),(463,213),(468,220),(471,228),(473,238),(475,252),(476,275),(476,300)]
left=spline(lefttop)+[(476,360),(470,420),(318,420)]
hand=[(541,300),(541,280),(541,262),(545,252),(550,250),(554,256),(558,268),(562,275),(568,268),(574,258),(578,244),(580,232),(583,224),(587,224),(590,230),(593,236),(597,234),(601,238),(602,250),(603,270),(605,300),(606,340),(540,340)]
right=[(778,300),(776,280),(777,262),(780,248),(785,234),(791,212),(800,201),(820,197),(845,191),(865,189),(882,190),(897,196),(910,206),(920,219),(930,234),(940,249),(950,264),(960,279),(966,293),(970,320),(960,420),(778,420)]
lm=Image.new('L',(W,H),0); ImageDraw.Draw(lm).polygon(left,fill=255)
lm=lm.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(float(sys.argv[4])))
om=Image.new('L',(W,H),0); g=ImageDraw.Draw(om)
for p in (hand,right): g.polygon(p,fill=255)
om=om.filter(ImageFilter.GaussianBlur(0.9))
mask=ImageChops.lighter(lm,om)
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
box=(310,160,500,270)
w=Image.new('RGB',(1520,440))
w.paste(out.crop(box).resize((760,440),Image.LANCZOS),(0,0)); w.paste(base.crop(box).resize((760,440),Image.LANCZOS),(760,0)); w.save('cmp7.png')
