# Video 27 thumbnail, video 26 depth style (owner, 27 Dec: "use any still from clips"). The still is
# from the owner's scene 1 reel DQrIYL8iMSM (0.84 s): Cillian Murphy sitting blank in an empty office.
# "busy." in Nextcore red sits BEHIND his hair; a small label "none of it is yours." with an arrow.
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
W,H=1280,720; Y0=60
src=Image.open('office.jpg').convert('RGB'); s=W/src.width
im=src.resize((W,round(src.height*s)),Image.LANCZOS).crop((0,Y0,W,Y0+H))
im=ImageEnhance.Contrast(im).enhance(1.06).filter(ImageFilter.UnsharpMask(2,50,2))
# head/hair mask (coordinates in the 1280-wide full frame, shifted by Y0)
pts=[(300,340),(315,275),(355,218),(418,190),(472,184),(532,198),(578,232),(603,282),(610,335),(598,380),(590,430),(586,480),(560,525),(565,570),(330,570),(330,470),(318,420)]
mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).polygon([(x,y-Y0) for x,y in pts],fill=255)
mask=mask.filter(ImageFilter.GaussianBlur(1.5))
F='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
TITLE='busy.'; size=270; font=ImageFont.truetype(F,size); track=-0.05*size
x0=515; y=18-font.getbbox('b')[1]
def draw(dr,dy,fill):
    xx=x0
    for c in TITLE: dr.text((xx,y+dy),c,font=font,fill=fill); xx+=font.getlength(c)+track
    return xx
sh=Image.new('L',(W,H),0); end=draw(ImageDraw.Draw(sh),6,150); sh=sh.filter(ImageFilter.GaussianBlur(14))
layer=Image.composite(Image.new('RGB',(W,H),(0,0,0)),im,sh)
draw(ImageDraw.Draw(layer),0,(227,7,29))
out=Image.composite(im,layer,mask)
d=ImageDraw.Draw(out)
lab=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',32)
LX,LY=905,470
# soft dark plate so the label reads on the bright floor and windows
plate=Image.new('L',(W,H),0); ImageDraw.Draw(plate).rounded_rectangle((LX-18,LY-12,LX+d.textlength('none of it is yours.',font=lab)+18,LY+48),14,fill=150)
out=Image.composite(Image.new('RGB',(W,H),(10,10,10)),out,plate.filter(ImageFilter.GaussianBlur(6)))
d=ImageDraw.Draw(out)
d.text((LX,LY),'none of it is yours.',font=lab,fill=(246,246,244))
q=[]
for i in range(21):
    t=i/20; (ax,ay),(bx,by),(cx,cy)=(LX+20,LY-16),(655,380),(760,470)
    q.append(((1-t)**2*ax+2*(1-t)*t*cx+t*t*bx,(1-t)**2*ay+2*(1-t)*t*cy+t*t*by))
d.line(q,fill=(246,246,244),width=4,joint='curve')
ex,ey=q[-1]; d.line([(ex,ey),(ex+19,ey-3)],fill=(246,246,244),width=4); d.line([(ex,ey),(ex+9,ey+16)],fill=(246,246,244),width=4)
out.save('../thumbnail-depth.jpg',quality=92)
print(end)
