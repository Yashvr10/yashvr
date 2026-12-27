# Video 27 thumbnail options 8-11 (owner, 27 Dec: "try more"): new layouts from the same stills.
import sys; sys.path.insert(0,'.')
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from make_stacked import fit, stack, W, H, RED, WHITE, BLACK, BLK
CREAM=(238,241,218); LAV=(156,148,217)
def panel(path,box,size):
    im=Image.open(path).convert('RGB'); s=1280/im.width
    im=im.resize((1280,round(im.height*s)),Image.LANCZOS).crop(box)
    return ImageEnhance.Contrast(im.resize(size,Image.LANCZOS)).enhance(1.06)
def small(d,text,xy,size=30,fill=WHITE,font='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'):
    d.text(xy,text,font=ImageFont.truetype(font,size),fill=fill)
out={}
# 8 split: drained (left) vs calm (right), one word each
c=Image.new('RGB',(W,H),(0,0,0))
c.paste(panel('phone.jpg',(250,0,1050,900),(640,720)),(0,0))
c.paste(panel('street.jpg',(300,20,1060,875),(640,720)),(640,0))
d=ImageDraw.Draw(c); d.line([(640,0),(640,720)],fill=(0,0,0),width=8)
c=stack(c,[('busy.',RED)],40,560,130)
c=stack(c,[('yours.',BLACK)],1240,560,130,align='right',shadow=False)
out['8-split']=c
# 9 cream chapter-card look + Harvey
c=Image.new('RGB',(W,H),CREAM)
c.paste(panel('harvey2.jpg',(280,0,960,684),(640,720)),(640,0))
c=stack(c,[('stop doing',RED),('things that',RED),('mean',RED),('nothing.',BLACK)],50,120,112,shadow=False)
out['9-cream']=c
# 10 four thousand weeks: Phoenix stunned
im=fit('stunned.jpg')
im=stack(im,[('4,000',WHITE),('weeks.',RED)],1230,80,190,align='right')
d=ImageDraw.Draw(im); T='how many are yours?'
f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',38); d.text((1230-d.textlength(T,font=f),440),T,font=f,fill=WHITE)
out['10-weeks']=im
# 11 lavender card + Homelander close-up, huge cream words
c=Image.new('RGB',(W,H),LAV)
c.paste(panel('homelander_close.jpg',(280,40,1000,965),(560,720)),(720,0))
c=stack(c,[('less.',CREAM),('but',CREAM),('yours.',CREAM)],55,70,185,shadow=False)
d=ImageDraw.Draw(c); small(d,'hear me out',(70,640),30,(60,55,110),'/usr/share/fonts/opentype/inter/Inter-MediumItalic.otf')
out['11-lavender']=c
for k,v in out.items(): v.save(f'../thumb-option-{k}.jpg',quality=92)
print(list(out))
