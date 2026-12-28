# Video 29 thumbnail on the owner's second image (28 Dec, "Try on this"): Spider-Man selfie high above
# the night city. Depth style (videos 24/26/27): "don't fear" | "the drop." across the top, behind his head.
import sys; sys.path.insert(0,'.')
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageChops
W,H=1280,720; RED=(227,7,29); WHITE=(248,248,246)
im=Image.open('spidey_night.jpg').convert('RGB').resize((W,H),Image.LANCZOS)
im=ImageEnhance.Contrast(im).enhance(1.06).filter(ImageFilter.UnsharpMask(2,60,2))
# head mask: an ellipse around the head, refined to the red suit + black outline + eye whites
cx,cy,rx,ry=603,250,152,178
ell=Image.new('L',(W,H),0); ImageDraw.Draw(ell).ellipse((cx-rx,cy-ry,cx+rx,cy+ry),fill=255)
px=im.load(); col=Image.new('L',(W,H),0); cp=col.load()
for y in range(max(0,cy-ry),min(H,cy+ry)):
    for x in range(cx-rx,cx+rx):
        r,g,b=px[x,y]
        if (r>110 and r>1.7*g and r>1.5*b) or (r+g+b<60) or (r>170 and g>170 and b<170): cp[x,y]=255
mask=ImageChops.multiply(ell,col).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
F='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; size=int(sys.argv[2]) if len(sys.argv)>2 else 118
font=ImageFont.truetype(F,size); tr=-0.05*size
def tw(t): return sum(font.getlength(c) for c in t)+tr*(len(t)-1)
L,R='don\u2019t fear','the drop.'
words=[(L,WHITE,640-tw(L)),(R,RED,620)]
y=50-font.getbbox('l')[1]
def draw(dr,dy,mono=None):
    for t,c,x0 in words:
        xx=x0
        for ch in t: dr.text((xx,y+dy),ch,font=font,fill=mono if mono is not None else c); xx+=font.getlength(ch)+tr
sh=Image.new('L',(W,H),0); draw(ImageDraw.Draw(sh),6,170); sh=sh.filter(ImageFilter.GaussianBlur(14))
layer=Image.composite(Image.new('RGB',(W,H),(0,0,0)),im,sh); draw(ImageDraw.Draw(layer),0)
out=Image.composite(im,layer,mask)
out.save(sys.argv[1] if len(sys.argv)>1 else '../thumb-option-16-night.jpg',quality=92)
mask.save('/tmp/claude-0/s/949423688956/scratchpad/nightmask.png'); print(round(tw(L)),round(tw(R)))
