# Video 27 thumbnail options 12-17 (owner, 27 Dec: "try more on different stills"), from OpenFilm's
# second batch of stills from the owner's reels.
import sys; sys.path.insert(0,'.')
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from make_stacked import fit, stack, W, H, RED, WHITE, BLACK, BLK
CREAM=(238,241,218)
SEMI='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
def panel(path,box,size):
    im=Image.open(path).convert('RGB'); s=1280/im.width
    im=im.resize((1280,round(im.height*s)),Image.LANCZOS).crop(box)
    return ImageEnhance.Contrast(im.resize(size,Image.LANCZOS)).enhance(1.06)
def line(im,text,x,y,size,fill=WHITE,align='left',shadow=True):
    f=ImageFont.truetype(SEMI,size); d=ImageDraw.Draw(im); w=d.textlength(text,font=f)
    xx=x if align=='left' else x-w
    if shadow:
        sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).text((xx,y+2),text,font=f,fill=200); sh=sh.filter(ImageFilter.GaussianBlur(5))
        im=Image.composite(Image.new('RGB',(W,H),(0,0,0)),im,sh); d=ImageDraw.Draw(im)
    d.text((xx,y),text,font=f,fill=fill); return im
out={}
# 12 Oscar Isaac close, sunset sky on the left
im=fit('oscar.jpg',y0=40)
im=stack(im,[('stop.',RED)],40,80,200)
im=line(im,'doing things that',50,300,42); im=line(im,'mean nothing to you.',50,352,42)
out['12-sunset']=im
# 13 wide wheat field, huge sky
im=fit('field.jpg',y0=0)
im=stack(im,[('is this',BLACK),('your',RED),('life?',BLACK)],60,40,150,shadow=False)
out['13-field']=im
# 14 Tom Cruise, plain wall on the left
im=fit('cruise.jpg',scale_h=True,x0=0)
im=stack(im,[('none',BLACK),('of it',BLACK),('was',BLACK),('yours.',RED)],50,60,138,shadow=False)
out['14-wall']=im
# 15 red card + the one calm man in a roaring crowd
c=Image.new('RGB',(W,H),RED)
c.paste(panel('crowd.jpg',(380,60,1020,780),(640,720)),(640,0))
c=stack(c,[('busy',WHITE),("isn't",WHITE),('a life.',BLACK)],55,120,150,shadow=False)
out['15-crowd']=c
# 16 cream card + anime worker, face in his hands
c=Image.new('RGB',(W,H),CREAM)
c.paste(panel('anime_hands.jpg',(200,0,900,787),(640,720)),(640,0))
c=stack(c,[('why am I',RED),('always',RED),('so busy?',BLACK)],50,150,130,shadow=False)
out['16-anime']=c
# 17 Wolf of Wall Street office, bright window on the right
im=fit('wolf.jpg',y0=60)
im=stack(im,[('a full',BLACK),('calendar',BLACK),("isn't a",BLACK),('full life.',RED)],1240,60,120,align='right',shadow=False)
out['17-wolf']=im
if __name__=="__main__":
 for k,v in out.items(): v.save(f"../thumb-option-{k}.jpg",quality=92)
 from PIL import ImageFont as IF
 f=IF.truetype(BLK,40); s=Image.new('RGB',(1280,360*3)); d=ImageDraw.Draw(s)
 for i,(k,v) in enumerate(out.items()):
    x,y=(i%2)*640,(i//2)*360; s.paste(v.resize((640,360)),(x,y))
    d.rounded_rectangle((x+10,y+300,x+80,y+350),10,fill=(20,20,20)); d.text((x+18,y+302),k.split('-')[0],font=f,fill=(255,255,255))
 s.save('../thumb-options-sheet-3.jpg',quality=90)
 print(list(out))
