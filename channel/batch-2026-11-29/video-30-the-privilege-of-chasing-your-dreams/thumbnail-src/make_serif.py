# Video 30 thumbnails in the owner's serif typography (29 Dec reference). Uses channel/thumbnail-style.
import sys; sys.path.insert(0,'../../../thumbnail-style')
from serif_depth import render
from PIL import Image
def still(p,zoom=1.0,cx=0.5,cy=0.5):
    im=Image.open(p).convert('RGB').crop((44,24,1236,696)); w,h=im.size; cw,ch=w/zoom,h/zoom
    x=(w-cw)*cx; y=(h-ch)*cy; return im.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((1280,720),Image.LANCZOS)
hik=still('still_hiker.jpg',1.0,0.5,0.4)
m=render(hik,'../thumb-serif-1.jpg','the','privilege','of the chase',cx=640,y_top=120,big_w=900)
render(hik,'../thumb-serif-2.jpg','the chase is the','prize','not the top',cx=640,y_top=120,big_w=620,mask=m)
cave=still('still_cave.jpg',1.0,0.5,0.5)
render(cave,'../thumb-serif-3.jpg','the','privilege','of chasing it',cx=850,y_top=130,big_w=700)
desk=still('still_desk.jpg',1.0,0.5,0.5)
render(desk,'../thumb-serif-4.jpg','one day you\u2019ll','miss','this',cx=640,y_top=90,big_w=560)
