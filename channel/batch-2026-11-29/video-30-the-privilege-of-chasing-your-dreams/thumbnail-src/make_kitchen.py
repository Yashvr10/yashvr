# Video 30 thumbnails on the owner's kitchen-window image (29 Dec), serif depth style.
import sys; sys.path.insert(0,'../../../thumbnail-style')
from serif_depth import render
from PIL import Image
im=Image.open('owner_kitchen.jpg').convert('RGB')
s=1280/im.width; im=im.resize((1280,round(im.height*s)),Image.LANCZOS)
y=int((im.height-720)*0.45); im=im.crop((0,y,1280,y+720))
m=render(im,'../thumb-kitchen-1.jpg','the','privilege','of the chase',y_top=90,big_w=900,bright=0.9,sat=1.0)
render(im,'../thumb-kitchen-2.jpg','one day you\u2019ll','miss','this',y_top=70,big_w=620,mask=m,bright=0.9,sat=1.0)
render(im,'../thumb-kitchen-3.jpg','the chase is the','prize','not the top',y_top=80,big_w=660,mask=m,bright=0.9,sat=1.0)
