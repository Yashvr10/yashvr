# Video 29 thumbnail options 5-14 (owner, 28 Dec: "Give me 10 more"), stills from the finished cut.
import sys; sys.path.insert(0,'.')
from _base import *
from PIL import ImageFont
out={}
# 5 young DiCaprio, the "old photo"
im=grad(still('0.5'),'r',0.5,200)
out['5-photo']=stack(im,[("you don't",WHITE),('recognise',WHITE),('him.',RED)],1235,170,116,align='right')
# 6 the mask
im=grad(patch(still('60'),(20,230,330,420),30),'l',0.45,190)
out['6-mask']=stack(im,[("they'll",WHITE),('find',WHITE),('out.',RED)],45,150,150)
# 7 man holding his head at sunset
im=grad(still('151'),'l',0.45,210)
out['7-voices']=stack(im,[('it never',WHITE),('stops',WHITE),('talking.',RED)],45,150,140)
# 8 Spider-Man falling over the city
im=grad(patch(still('232'),(1010,245,1278,395),30),'r',0.5,190)
out['8-drop']=stack(im,[("don't",WHITE),('fear',WHITE),('the drop.',RED)],1240,150,140,align='right')
# 9 Spider-Man mask close-up
im=grad(patch(still('230'),(950,260,1278,390),30),'r',0.5,200)
out['9-spidey']=stack(im,[("who's",WHITE),('behind',WHITE),('the mask?',RED)],1240,160,126,align='right')
# 10 Edward Norton, Fight Club
im=grad(still('292'),'l',0.5,150)
out['10-norton']=stack(im,[('two of',WHITE),('you.',RED)],45,210,170)
# 11 face in hands
im=grad(patch(still('299'),(500,610,700,700),24),'l',0.5,200)
out['11-hands']=stack(im,[("you're",WHITE),('not a',WHITE),('fraud.',RED)],40,150,150)
# 12 anime eye in shadow
im=grad(still('548'),'r',0.5,200)
out['12-eye']=stack(im,[('it knows',WHITE),('your',WHITE),('weakest',WHITE),('hour.',RED)],1240,95,124,align='right')
# 13 the bloody boxer on the ropes
im=grad(patch(still('625'),(880,230,1278,340),30),'r',0.42,220)
out['13-boxer']=stack(im,[('falling',WHITE),('tells you',WHITE),('who you',WHITE),('are.',RED)],1245,110,112,align='right')
# 14 bearded man in a suit at the window
im=grad(patch(still('674'),(1100,230,1278,340),24),'r',0.5,150)
out['14-suit']=stack(im,[('will you',BLACK),('pay it',BLACK),('in full?',RED)],1170,150,128,align='right',shadow=False)
for k,v in out.items(): v.save(f'../thumb-option-{k}.jpg',quality=92)
f=ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf',40)
s=Image.new('RGB',(1280,360*5)); d=ImageDraw.Draw(s)
for i,(k,v) in enumerate(out.items()):
    x,y=(i%2)*640,(i//2)*360; s.paste(v.resize((640,360)),(x,y))
    d.rounded_rectangle((x+10,y+300,x+80,y+350),10,fill=(20,20,20)); d.text((x+18,y+302),k.split('-')[0],font=f,fill=(255,255,255))
s.save('../thumb-options-sheet-2.jpg',quality=90)
