# Video 31 thumbnail on the owner's manga image (1 Jan): white page kept, red word behind the figure, black lines.
import sys; sys.path.insert(0,'../../../thumbnail-style')
import serif_depth as S
from PIL import Image, ImageFilter
from rembg import remove, new_session
S.FACE='inter'
src=Image.open('owner_lee.jpg').convert('RGB')
h=720; w=round(src.width*h/src.height); fig=src.resize((w,h),Image.LANCZOS)
def page(x0):
    im=Image.new('RGB',(1280,720),'white'); im.paste(fig,(x0,0)); return im
def mask_for(im):
    m=remove(im,session=new_session('isnet-anime'),only_mask=True)
    return m.point(lambda v:255 if v>128 else 0).filter(ImageFilter.GaussianBlur(1))
INK=(18,18,18)
def build(out,x0,cx,y_top,big_w,ital_col=INK,why_x=None,ital_x=None,fix=None):
    im=page(x0); m=mask_for(im); c=im.copy()
    if fix:  # owner 1 Jan: keep Lee's left hand in front of the red 'i' (ink closed into a solid hand shape)
        from PIL import ImageChops
        x1,y1,x2,y2=fix; box=im.crop(fix).convert('L').point(lambda v:255 if v<170 else 0)
        box=box.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(5))
        full=Image.new('L',im.size,0); full.paste(box,(x1,y1)); m=ImageChops.lighter(m,full)
    L,M=S.tall('failure',200,1.0,S.RED,wght=800,track=-6)
    s=big_w/M.width; M=M.resize((big_w,int(M.height*s))); L=L.resize(M.size)
    tL,tM=S.tall('why',96,1.0,INK,wght=560,track=-2)
    yb=y_top+tM.height-int(M.height*0.04)
    c.paste(L,(cx-M.width//2,yb),M)
    c=Image.composite(im,c,m)
    c.paste(tL,((why_x if why_x is not None else cx-tM.width//2),y_top),tM)
    iL,iM=S.tall('is a privilege',70,1.0,ital_col,italic=True,wght=560)
    c.paste(iL,((ital_x if ital_x is not None else cx-iM.width//2),yb+M.height+18),iM)
    c.save(out,quality=94)
build('../thumb-lee-a.jpg',(1280-w)//2,640,120,1100,why_x=110,ital_x=760,fix=(480,262,545,352))
build('../thumb-lee-b.jpg',1280-w+40,390,150,690)
