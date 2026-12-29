"""House thumbnail typography (owner, 29 Dec; reference "BECOME THE / ANTIFRAGILE / man").
A darkened, slightly desaturated still; a small cream line in tall condensed serif caps;
one huge red word in the same tall serif, BEHIND the subject (person mask via rembg);
a lowercase serif-italic word under it. Fonts: Bodoni Moda (OFL) in channel/fonts.
Use: render(src, out, top, big, ital, ...) with a 1280x720 RGB still."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter, ImageChops
FD=os.path.join(os.path.dirname(__file__),'..','fonts')
W,H=1280,720; RED=(214,20,32); CREAM=(240,234,218)
def font(size,italic=False,wght=500,opsz=28):
    f=ImageFont.truetype(os.path.join(FD,'BodoniModa-Italic.ttf' if italic else 'BodoniModa.ttf'),size)
    try: f.set_variation_by_axes([wght,opsz])  # axis order: Weight, Optical size
    except Exception: pass
    return f
INTER='/usr/share/fonts/opentype/inter/'
FACE='serif'   # 'serif' = Bodoni Moda stretched; 'inter' = the channel's heavy InterDisplay
def inter(size,italic=False,wght=500):
    n='Black' if wght>=650 else 'Bold' if wght>=520 else 'SemiBold'
    return ImageFont.truetype(INTER+'InterDisplay-'+n+('Italic' if italic else '')+'.otf',size)
def tall(text,size,stretch,col,italic=False,wght=500,track=0):
    """Render text, then stretch it vertically: the condensed, tall look of the reference."""
    f=font(size,italic,wght) if FACE=='serif' else inter(size,italic,wght); d=ImageDraw.Draw(Image.new('L',(1,1)))
    w=int(sum(f.getlength(c) for c in text)+track*(len(text)-1))+20; b=f.getbbox(text); h=b[3]+20
    m=Image.new('L',(w,h),0); dd=ImageDraw.Draw(m); x=10
    for c in text: dd.text((x,5),c,font=f,fill=255); x+=f.getlength(c)+track
    m=m.crop(m.getbbox()); m=m.resize((m.width,int(m.height*stretch)),Image.LANCZOS)
    layer=Image.new('RGB',m.size,col); return layer,m
def person_mask(im):
    from rembg import remove, new_session
    m=remove(im,session=new_session('u2net_human_seg'),only_mask=True)
    return m.point(lambda v:255 if v>128 else 0).filter(ImageFilter.GaussianBlur(1.2))
def grade(im,bright=0.62,sat=0.8):
    im=ImageEnhance.Color(im).enhance(sat); im=ImageEnhance.Brightness(im).enhance(bright)
    v=Image.new('L',(W,H),0); d=ImageDraw.Draw(v); d.ellipse((-260,-200,W+260,H+200),fill=255)
    v=v.filter(ImageFilter.GaussianBlur(140))
    return Image.composite(im,ImageEnhance.Brightness(im).enhance(0.45),v)
def render(im,out,top,big,ital,cx=W//2,y_top=150,big_w=820,stretch=2.1,depth=True,mask=None,bright=0.62,sat=0.8,face='serif'):
    global FACE; FACE=face
    up=(lambda t:t.upper()) if face=='serif' else (lambda t:t.lower())
    im=im.convert('RGB').resize((W,H)); base=grade(im,bright,sat)
    if depth and mask is None: mask=person_mask(im)
    c=base.copy()
    # big red word: scale to the asked width, keep the stretch
    L,M=tall(up(big),200,stretch if face=='serif' else 1.0,RED,wght=600 if face=='serif' else 800,track=-2 if face=='serif' else -6)
    s=big_w/M.width; M=M.resize((big_w,int(M.height*s))); L=L.resize(M.size)
    tL,tM=tall(up(top),96,1.75 if face=='serif' else 1.0,CREAM,wght=560,track=0 if face=='serif' else -2)
    ts=min(1.0,(big_w*0.62)/tM.width); tM=tM.resize((int(tM.width*ts),int(tM.height*ts))); tL=tL.resize(tM.size)
    gap=-int(M.height*0.04)
    yb=y_top+tM.height+gap
    c.paste(L,(cx-M.width//2,yb),M)
    if depth: c=Image.composite(base,c,mask)   # subject back on top of the red word
    c.paste(tL,(cx-tM.width//2,y_top),tM)
    iL,iM=tall(ital.lower(),92 if face=='serif' else 70,1.0,CREAM,italic=True,wght=500 if face=='serif' else 560)
    c.paste(iL,(cx-iM.width//2,yb+M.height+18),iM)
    c.save(out,quality=94); return mask
