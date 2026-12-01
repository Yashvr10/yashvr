import sys
from PIL import Image, ImageDraw, ImageFilter
up='/root/.claude/uploads/85a5445b-bfab-5791-b6db-5c0321ca8286/'
srcs=[(up+'f7b6237f-image.gif',0.50,0.45),(up+'09509297-image.gif',0.44,0.5),(up+'01596865-image.gif',0.56,0.5)]
W,H=1280,720; widths=[427,426,427]
out=Image.new('RGB',(W,H),'black'); x=0
for (p,fx,fy),w in zip(srcs,widths):
    im=Image.open(p); im.seek(0); im=im.convert('RGB')
    im=im.crop((4,4,im.width-4,im.height-4)).filter(ImageFilter.MedianFilter(3))
    s=max(w/im.width,H/im.height); nw,nh=round(im.width*s),round(im.height*s)
    im=im.resize((nw,nh),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
    l=min(max(round(fx*nw-w/2),0),nw-w); t=min(max(round(fy*nh-H/2),0),nh-H)
    out.paste(im.crop((l,t,l+w,t+H)),(x,0)); x+=w
d=ImageDraw.Draw(out)
for xx in (427,853): d.rectangle([xx-2,0,xx+1,H],fill='black')
out.save(sys.argv[1],quality=95)
