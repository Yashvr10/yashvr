# Video 30 thumbnail (owner, 29 Dec): "the prize is never the top" on the owner's sparks image, Inter face.
import sys; sys.path.insert(0,'../../../thumbnail-style')
from serif_depth import render
from PIL import Image
im=Image.open('owner_sparks.jpg').convert('RGB')
s=max(1280/im.width,720/im.height); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
x=(im.width-1280)//2; y=(im.height-720)//2; im=im.crop((x,y,x+1280,y+720))
render(im,'../thumb-prize-never.jpg','the prize is','never','the top',cx=1000,y_top=150,big_w=480,bright=0.9,sat=1.0,face='inter')
