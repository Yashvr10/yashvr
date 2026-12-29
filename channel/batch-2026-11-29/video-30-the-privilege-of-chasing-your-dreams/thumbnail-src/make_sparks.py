# Video 30 thumbnails on the owner's sparks image (29 Dec), serif depth style.
import sys; sys.path.insert(0,'../../../thumbnail-style')
from serif_depth import render
from PIL import Image
im=Image.open('owner_sparks.jpg').convert('RGB')
s=max(1280/im.width,720/im.height); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
x=(im.width-1280)//2; y=(im.height-720)//2; im=im.crop((x,y,x+1280,y+720))
k=dict(bright=0.9,sat=1.0)
m=render(im,'../thumb-sparks-1.jpg','the','privilege','of the chase',cx=850,y_top=70,big_w=760,**k)
render(im,'../thumb-sparks-2.jpg','one day you\u2019ll','miss','this',cx=880,y_top=60,big_w=600,mask=m,**k)
render(im,'../thumb-sparks-3.jpg','the chase is the','prize','not the top',cx=900,y_top=60,big_w=640,mask=m,**k)
