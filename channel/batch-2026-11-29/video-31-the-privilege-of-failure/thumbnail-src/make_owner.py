# Video 31 thumbnail on the owner's image (1 Jan), Inter face, word behind the person.
import sys; sys.path.insert(0,'../../../thumbnail-style')
from serif_depth import render
from PIL import Image
im=Image.open('owner_pingpong.jpg').convert('RGB')
s=1280/im.width; im=im.resize((1280,round(im.height*s)),Image.LANCZOS)
y=60; im=im.crop((0,y,1280,y+720))
render(im,'../thumb-owner-a.jpg','why','failure','is a privilege',cx=1050,y_top=430,big_w=430,bright=0.95,sat=0.95,face='inter')
render(im,'../thumb-owner-b.jpg','why','failure','is a privilege',cx=640,y_top=300,big_w=860,depth=False,bright=0.9,sat=0.95,face='inter')
