# Video 29 thumbnail options from stills of the finished cut (owner, 28 Dec: "Use still from clips").
import sys; sys.path.insert(0,'.')
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from _stack27 import stack, W, H, RED, WHITE, BLACK
def still(t,box=(44,24,1236,696)):
    im=Image.open(f'still_{t}.jpg').convert('RGB').crop(box).resize((W,H),Image.LANCZOS)
    im=ImageEnhance.Contrast(im).enhance(1.08)
    return im.filter(ImageFilter.UnsharpMask(2,70,2))
def patch(im,box,blur=18):
    # hide a burned-in caption of the cut: replace the box with a heavy blur of its surroundings
    x0,y0,x1,y1=box; pad=40
    reg=im.crop((x0-pad,y0-pad,x1+pad,y1+pad)).filter(ImageFilter.GaussianBlur(blur))
    m=Image.new('L',reg.size,0); ImageDraw.Draw(m).rounded_rectangle((pad//2,pad//2,reg.width-pad//2,reg.height-pad//2),20,fill=255)
    im.paste(reg,(x0-pad,y0-pad),m.filter(ImageFilter.GaussianBlur(10))); return im
def grad(im,side,frac,alpha=200):
    g=Image.new('L',(W,H),0); d=ImageDraw.Draw(g)
    n=int((W if side in 'lr' else H)*frac)
    for i in range(n):
        a=int(alpha*(1-i/n))
        if side=='l': d.line([(i,0),(i,H)],fill=a)
        if side=='r': d.line([(W-1-i,0),(W-1-i,H)],fill=a)
        if side=='b': d.line([(0,H-1-i),(W,H-1-i)],fill=a)
    return Image.composite(Image.new('RGB',(W,H),(0,0,0)),im,g)
out={}
# 1 mirrored face: old you | new you, under each face
im=grad(patch(still('92.5'),(580,630,700,700)),'b',0.38,230)
im=stack(im,[('old you.',WHITE)],70,560,118)
im=stack(im,[('new you.',RED)],1210,560,118,align='right')
out['1-mirror']=im
# 2 Dexter under the lamp, dark left
im=grad(still('304'),'l',0.5,170)
im=stack(im,[('you',WHITE),("don't",WHITE),('belong',WHITE),('here.',RED)],45,95,132)
out['2-dexter']=im
# 3 red card + extreme close-up: the title
card=Image.new('RGB',(W,H),RED)
face=still('317.5').crop((300,0,980,720)).resize((640,678)).crop((0,0,640,678))
face=Image.open('still_317.5.jpg').convert('RGB').crop((44,24,1236,696)).resize((W,H)).crop((330,0,970,720))
card.paste(face,(640,0))
card=stack(card,[('the old',WHITE),('you',WHITE),("doesn't",WHITE),('die clean.',BLACK)],50,110,122,shadow=False)
out['3-card']=card
# 4 night drive, dark left
im=grad(patch(still('265'),(10,245,290,385),30),'l',0.55,235)
im=stack(im,[('the old you',WHITE),('is still',WHITE),('in there.',RED)],50,190,116)
out['4-night']=im
for k,v in out.items(): v.save(f'../thumb-option-{k}.jpg',quality=92)
from PIL import ImageFont
f=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf',40)
s=Image.new('RGB',(1280,720)); d=ImageDraw.Draw(s)
for i,(k,v) in enumerate(out.items()):
    x,y=(i%2)*640,(i//2)*360; s.paste(v.resize((640,360)),(x,y))
    d.rounded_rectangle((x+10,y+300,x+60,y+350),10,fill=(20,20,20)); d.text((x+20,y+302),k[0],font=f,fill=(255,255,255))
s.save('../thumb-options-sheet.jpg',quality=90)
