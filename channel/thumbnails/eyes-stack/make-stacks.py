import itertools, os
from PIL import Image, ImageDraw, ImageFont
up='/root/.claude/uploads/85a5445b-bfab-5791-b6db-5c0321ca8286/'
srcs={1:('51bf8de8-image.jpg',0.55),2:('13591638-image.jpg',0.5),3:('5d9412db-image.jpg',0.5),
      4:('99c36489-image.jpg',0.72),5:('49f294d0-image.jpg',0.58),6:('4f5c5306-image.jpg',0.55)}
W,H=1280,720; heights=[240,240,240]; gap=4
def strip(i,h):
    p,fy=srcs[i]; im=Image.open(up+p).convert('RGB')
    s=max(W/im.width,h/im.height); nw,nh=round(im.width*s),round(im.height*s)
    im=im.resize((nw,nh),Image.LANCZOS)
    t=min(max(round(fy*nh-h/2),0),nh-h); l=(nw-W)//2
    return im.crop((l,t,l+W,t+h))
out_dir='/home/user/yashvr/channel/thumbnails/eyes-stack'
combos=list(itertools.combinations(range(1,7),3)); thumbs=[]
for n,c in enumerate(combos,1):
    out=Image.new('RGB',(W,H),'black'); y=0
    for i,h in zip(c,heights): out.paste(strip(i,h),(0,y)); y+=h
    d=ImageDraw.Draw(out)
    for yy in (240,480): d.rectangle([0,yy-gap//2,W,yy+gap//2-1],fill='black')
    name=f'{n:02d}_{c[0]}-{c[1]}-{c[2]}.jpg'; out.save(os.path.join(out_dir,name),quality=92); thumbs.append((name,out))
# contact sheet 4 columns x 5 rows
cw,ch=480,270; f=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',30)
sheet=Image.new('RGB',(4*cw+5*10,5*ch+6*10),(30,30,30))
for k,(name,im) in enumerate(thumbs):
    x=10+(k%4)*(cw+10); y=10+(k//4)*(ch+10)
    sheet.paste(im.resize((cw,ch),Image.LANCZOS),(x,y))
    d=ImageDraw.Draw(sheet); d.rectangle([x,y,x+64,y+40],fill=(230,40,40)); d.text((x+8,y+3),f'{k+1:02d}',font=f,fill='white')
sheet.save(os.path.join(out_dir,'00_contact-sheet.jpg'),quality=90)
print(len(thumbs))
