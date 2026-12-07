import os, random, math
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance, ImageChops, ImageFont
H=os.path.dirname(os.path.abspath(__file__)); W,Hh=1280,720
random.seed(7)
def L(n): return Image.open(os.path.join(H,n)).convert('RGB')
# panels: (image, crop box in source to drop watermarks, focus x 0-1)
panels=[('spartan.jpg',None,0.50),('wojak.jpg',(0,0,430,280),0.55),('whiteboard.jpg',None,0.55),
        ('kitchen.jpg',(0,30,700,474),0.55),('norton.jpg',None,0.50)]
# seams top x / bottom x
seams=[(250,190),(500,430),(800,850),(1050,1090)]
def jag(x0,x1,amp=9,step=6):
    pts=[];off=0
    for y in range(-10,Hh+11,step):
        off=max(-amp,min(amp,off+random.uniform(-4,4)))
        x=x0+(x1-x0)*y/Hh+off; pts.append((x,y))
    return pts
seam_pts=[jag(a,b) for a,b in seams]
canvas=Image.new('RGB',(W,Hh))
bounds=[[(-20,-20),(-20,Hh+20)]]+[p for p in seam_pts]+[[(W+20,-20),(W+20,Hh+20)]]
for i,(n,box,fx) in enumerate(panels):
    left=bounds[i] if i==0 else seam_pts[i-1]; right=bounds[-1] if i==len(panels)-1 else seam_pts[i]
    poly=[(x,y) for x,y in left]+[(x,y) for x,y in reversed(right)]
    m=Image.new('L',(W,Hh),0); ImageDraw.Draw(m).polygon(poly,fill=255)
    xs=[p[0] for p in poly]; x0,x1=max(0,int(min(xs))),min(W,int(max(xs)))
    im=L(n); im=im.crop(box) if box else im
    bw=x1-x0+40; s=max(bw/im.width,Hh/im.height); im=im.resize((int(im.width*s)+1,int(im.height*s)+1),Image.LANCZOS)
    cx=int(im.width*fx); ox=max(0,min(im.width-bw,cx-bw//2)); oy=(im.height-Hh)//2
    tile=im.crop((ox,oy,ox+bw,oy+Hh))
    layer=Image.new('RGB',(W,Hh)); layer.paste(tile,(x0-20,0))
    canvas.paste(layer,(0,0),m)
# unify grade: cool, slightly desaturated, darker
canvas=ImageEnhance.Color(canvas).enhance(0.75)
tint=Image.new('RGB',(W,Hh),(20,35,60)); canvas=Image.blend(canvas,tint,0.18)
canvas=ImageEnhance.Brightness(canvas).enhance(0.72)
# torn paper seams: shadow + white ragged band
sh=Image.new('L',(W,Hh),0); band=Image.new('L',(W,Hh),0)
for pts in seam_pts:
    a=[(x-random.uniform(3,9),y) for x,y in pts]; b=[(x+random.uniform(3,9),y) for x,y in pts]
    poly=a+list(reversed(b))
    ImageDraw.Draw(band).polygon(poly,fill=255)
    ImageDraw.Draw(sh).polygon([(x+6,y+4) for x,y in poly],fill=200)
sh=sh.filter(ImageFilter.GaussianBlur(6))
canvas=Image.composite(Image.new('RGB',(W,Hh),(0,0,0)),canvas,sh.point(lambda v:int(v*0.7)))
paper=Image.new('RGB',(W,Hh),(238,236,230))
canvas=Image.composite(paper,canvas,band.filter(ImageFilter.GaussianBlur(0.6)))
# vignette
v=Image.new('L',(W,Hh),0); dv=ImageDraw.Draw(v)
for r in range(60):
    dv.rectangle([r*4,r*3,W-r*4,Hh-r*3],outline=int(200*(1-r/60)))
canvas=Image.composite(Image.new('RGB',(W,Hh),(0,0,0)),canvas,v.filter(ImageFilter.GaussianBlur(40)).point(lambda x:int(x*0.6)))
# center cutout: flood-fill pure-black background from the borders
p=L('center-praying.jpg'); g=p.convert('L')
bg=g.point(lambda x:255 if x<=6 else 0)
seed=Image.new('L',p.size,0)
ImageDraw.floodfill(bgc:=bg.copy(),(0,0),128)
for pt in [(p.width-1,0),(0,p.height-1),(p.width-1,p.height-1)]: ImageDraw.floodfill(bgc,pt,128)
mask=bgc.point(lambda x:0 if x==128 else 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
bb=mask.getbbox(); p=p.crop(bb); mask=mask.crop(bb)
s=640/p.height; p=p.resize((int(p.width*s),640),Image.LANCZOS); mask=mask.resize(p.size,Image.LANCZOS)
px=(W-p.width)//2; py=Hh-p.height+6
# white sticker outline + glow
out=mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1))
glow=mask.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(18))
gl=Image.new('L',(W,Hh),0); gl.paste(glow,(px,py))
canvas=Image.composite(Image.new('RGB',(W,Hh),(0,0,0)),canvas,gl.point(lambda x:int(x*0.75)))
ol=Image.new('L',(W,Hh),0); ol.paste(out,(px,py))
canvas=Image.composite(paper,canvas,ol)
canvas.paste(p,(px,py),mask)
# text
F='/mnt/skills/examples/canvas-design/canvas-fonts/Outfit-Bold.ttf'
txt='is it too late?'; f=ImageFont.truetype(F,128)
d=ImageDraw.Draw(canvas); bx=d.textbbox((0,0),txt,font=f); tw=bx[2]-bx[0]
tx=(W-tw)//2; ty=Hh-bx[3]-34
tl=Image.new('L',(W,Hh),0); ImageDraw.Draw(tl).text((tx,ty),txt,font=f,fill=255)
canvas=Image.composite(Image.new('RGB',(W,Hh),(0,0,0)),canvas,tl.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(10)).point(lambda x:min(255,int(x*1.4))))
d=ImageDraw.Draw(canvas); d.text((tx,ty),txt,font=f,fill=(240,222,160))
canvas.save(os.path.join(H,'..','thumbnail.jpg'),quality=92)
