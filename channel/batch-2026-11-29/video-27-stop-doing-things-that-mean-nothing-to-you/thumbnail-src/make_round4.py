# Video 27 thumbnail options 18-23 (owner, 27 Dec: "try on a 5-6 more"), the remaining stills.
import sys; sys.path.insert(0,'.')
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from make_stacked import fit, stack, W, H, RED, WHITE, BLACK, BLK
from make_round3 import panel
CREAM=(238,241,218)
out={}
# 18 black card + Johnny Depp in a packed crowd
c=Image.new('RGB',(W,H),(12,12,12))
c.paste(panel('depp.jpg',(320,100,960,820),(640,720)),(640,0))
c=stack(c,[("you'd rather",WHITE),('do anything',WHITE),('than',WHITE),('think.',RED)],55,140,104,shadow=False)
out['18-crowd']=c
# 19 Arnold, clock on the wall behind him
im=fit('arnold.jpg',scale_h=True)
im=stack(im,[("you can't",WHITE),('earn back',WHITE),('a tuesday.',RED)],1240,330,112,align='right')
out['19-clock']=im
# 20 white card + Shinji, bored, head on his hand
c=Image.new('RGB',(W,H),(246,246,244))
c.paste(panel('shinji.jpg',(0,0,1280,1280),(720,720)),(560,0))
c=stack(c,[('bored of',BLACK),('a life',BLACK),("that isn't",BLACK),('yours?',RED)],45,120,108,shadow=False)
out['20-shinji']=c
# 21 anime boy alone on a sofa in an empty room
im=fit('sofa.jpg',y0=330)
im=stack(im,[('alone with',BLACK),('your',BLACK),('thoughts?',RED)],50,40,120,shadow=False)
out['21-sofa']=im
# 22 anime meeting, head in his hands
im=fit('meeting.jpg',y0=80)
im=stack(im,[('another',BLACK),('meeting',BLACK),('that means',BLACK),('nothing.',RED)],1240,40,110,align='right',shadow=False)
out['22-meeting']=im
# 23 Tom Cruise sitting against a wall
im=fit('cruise2.jpg',scale_h=True,x0=0)
im=stack(im,[('stop',BLACK),('giving',BLACK),('your weeks',BLACK),('away.',RED)],45,40,100,shadow=False)
out['23-wall2']=im
for k,v in out.items(): v.save(f'../thumb-option-{k}.jpg',quality=92)
f=ImageFont.truetype(BLK,40); s=Image.new('RGB',(1280,360*3)); d=ImageDraw.Draw(s)
for i,(k,v) in enumerate(out.items()):
    x,y=(i%2)*640,(i//2)*360; s.paste(v.resize((640,360)),(x,y))
    d.rounded_rectangle((x+10,y+300,x+80,y+350),10,fill=(20,20,20)); d.text((x+18,y+302),k.split('-')[0],font=f,fill=(255,255,255))
s.save('../thumb-options-sheet-4.jpg',quality=90)
print(list(out))
