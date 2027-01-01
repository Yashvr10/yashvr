# Video 31 thumbnail options: ANTIFRAGILE layout in the Inter face (as video 30).
import sys; sys.path.insert(0,'../../../thumbnail-style')
from serif_depth import render
from PIL import Image
def load(f):
    im=Image.open(f).convert('RGB'); return im.resize((1280,720),Image.LANCZOS)
render(load('still-spotlight-back.jpg'),'../thumb-option-1.jpg','why','failure','is a privilege',cx=640,y_top=120,big_w=900,bright=0.8,sat=0.8,face='inter')
render(load('still-stage.jpg'),'../thumb-option-2.jpg','why','failure','is a privilege',cx=470,y_top=120,big_w=900,bright=0.8,sat=0.8,face='inter')
#render(load('still-ippo.jpg'),'../thumb-option-3.jpg','why','failure','is a privilege',cx=640,y_top=120,big_w=900,bright=0.75,sat=0.9,face='inter')
render(load('still-rowling.jpg'),'../thumb-option-3.jpg','why','failure','is a privilege',cx=440,y_top=120,big_w=780,bright=0.8,sat=0.9,face='inter')
