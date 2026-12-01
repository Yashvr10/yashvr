import sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
up='/root/.claude/uploads/85a5445b-bfab-5791-b6db-5c0321ca8286/'
W,H=1280,720
def cover(im,w,h,fx,fy):
    s=max(w/im.width,h/im.height); nw,nh=round(im.width*s),round(im.height*s)
    im=im.resize((nw,nh),Image.LANCZOS)
    l=min(max(round(fx*nw-w/2),0),nw-w); t=min(max(round(fy*nh-h/2),0),nh-h)
    return im.crop((l,t,l+w,t+h))
def gif(p):
    im=Image.open(p); im.seek(0); im=im.convert('RGB')
    return im.crop((4,4,im.width-4,im.height-4)).filter(ImageFilter.MedianFilter(3))
out=Image.new('RGB',(W,H))
L=cover(gif(up+'09509297-image.gif'),640,H,0.56,0.5).filter(ImageFilter.UnsharpMask(2,60,2))
R=cover(gif(up+'01596865-image.gif'),640,H,0.36,0.5).filter(ImageFilter.UnsharpMask(2,60,2))
dim=float(sys.argv[2])
out.paste(ImageEnhance.Brightness(L).enhance(dim),(0,0)); out.paste(ImageEnhance.Brightness(R).enhance(dim),(640,0))
# middle card, lifted
cw,ch=int(sys.argv[3]),int(sys.argv[4])
card=cover(Image.open(up+'71eee797-image.jpg').convert('RGB'),cw,ch,0.47,0.45)
bd=6; framed=Image.new('RGB',(cw+2*bd,ch+2*bd),(245,245,245)); framed.paste(card,(bd,bd))
cx=(W-framed.width)//2; cy=(H-framed.height)//2
sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rectangle((cx+10,cy+18,cx+framed.width+10,cy+framed.height+18),fill=230)
sh=sh.filter(ImageFilter.GaussianBlur(22))
out=Image.composite(Image.new('RGB',(W,H),(0,0,0)),out,sh)
out.paste(framed,(cx,cy))
out.save(sys.argv[1],quality=95)
