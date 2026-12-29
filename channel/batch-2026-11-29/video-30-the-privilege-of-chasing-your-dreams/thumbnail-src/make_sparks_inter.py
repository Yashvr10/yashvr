# Video 30 thumbnails on the owner's sparks image (29 Dec), serif depth style.
import sys; sys.path.insert(0,'../../../thumbnail-style')
from serif_depth import render
from PIL import Image
im=Image.open('owner_sparks.jpg').convert('RGB')
s=max(1280/im.width,720/im.height); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
x=(im.width-1280)//2; y=(im.height-720)//2; im=im.crop((x,y,x+1280,y+720))
k=dict(bright=0.9,sat=1.0,face='inter')
m=render(im,'../thumb-sparks-inter-1.jpg','the','privilege','of the chase',cx=990,y_top=150,big_w=520,**k)
render(im,'../thumb-sparks-inter-2.jpg','one day you\u2019ll','miss','this',cx=1000,y_top=150,big_w=440,mask=m,**k)
render(im,'../thumb-sparks-inter-3.jpg','the chase is the','prize','not the top',cx=1000,y_top=150,big_w=460,mask=m,**k)
