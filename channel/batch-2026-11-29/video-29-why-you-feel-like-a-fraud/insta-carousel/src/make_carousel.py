# Instagram carousel for video 29 (owner, 28 Dec): 8 slides in the style of the stoicmindset0 post the
# owner sent for video 26: a film-still cover with subtitle lines, then plain white slides with black text.
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W,H=1080,1350; M=86
INTER='/usr/share/fonts/opentype/inter/'
body=ImageFont.truetype(INTER+'InterDisplay-SemiBold.otf',43); TR=-0.025*43
import re
def curly(t):
    t=re.sub(r'(^|[\s(])"',lambda m:m.group(1)+'\u201c',t); t=t.replace('"','\u201d'); return t.replace("'",'\u2019')
def tlen(d,t,font): return sum(font.getlength(c) for c in t)+TR*max(len(t)-1,0)
pill=ImageFont.truetype(INTER+'Inter-SemiBold.otf',26)
sub=ImageFont.truetype(INTER+'Inter-Regular.otf',42)
N=8
def frame(p): # crop the cut's rounded-corner border away
    im=Image.open(p).convert('RGB'); return im.crop((44,24,1236,696))
def panel(im,h,cy=0.5):
    s=W/im.width; im=im.resize((W,round(im.height*s)),Image.LANCZOS)
    y=int((im.height-h)*cy); return im.crop((0,y,W,y+h))
def subtitle(im,text,y):
    # film-subtitle look of the reference cover: white text on a translucent dark box
    d=ImageDraw.Draw(im); tw=d.textlength(text,font=sub); x=(W-tw)/2
    box=Image.new('L',im.size,0); ImageDraw.Draw(box).rectangle((x-14,y-4,x+tw+14,y+58),fill=150)
    im.paste((0,0,0),(0,0),box)
    d=ImageDraw.Draw(im); d.text((x,y),text,font=sub,fill=(245,245,245))
def cover():
    c=Image.new('RGB',(W,H),(255,255,255))
    top=panel(frame('walter.jpg'),600,0.35)
    f=frame('walter.jpg'); fw,fh=f.size; cw=int(fw/1.7); ch=int(cw*600/W); cx=int(fw*0.45)
    bot=f.crop((cx-cw//2,int(fh*0.02),cx+cw//2,int(fh*0.02)+ch)).resize((W,600),Image.LANCZOS)
    subtitle(top,"You’re not a fraud.",500); subtitle(bot,"You’re becoming someone new.",500)
    c.paste(top,(0,70)); c.paste(bot,(0,680)); return c
def wrap(d,text,font,width):
    out=[]
    for para in text.split('\n'):
        if not para.strip(): out.append(''); continue
        line=''
        for w in para.split(' '):
            t=(line+' '+w).strip()
            if tlen(d,t,font)<=width: line=t
            else: out.append(line); line=w
        out.append(line)
    return out
def text_slide(i,text):
    c=Image.new('RGB',(W,H),(255,255,255)); d=ImageDraw.Draw(c)
    lines=wrap(d,curly(text),body,W-108-140); lh=51; gap=51
    hgt=sum(gap if l=='' else lh for l in lines); y=(H-hgt)//2
    for l in lines:
        if l=='': y+=gap; continue
        x=108
        for ch in l: d.text((x,y),ch,font=body,fill=(10,10,10)); x+=body.getlength(ch)+TR
        y+=lh
    lab=f'{i}/{N}'; tw=d.textlength(lab,font=pill)
    d.rounded_rectangle((W-60-tw-36,52,W-60,52+46),23,fill=(118,118,118)); d.text((W-60-tw-18,60),lab,font=pill,fill=(255,255,255))
    return c
T=[None,None,
"""Look at him properly.

The way he stood. The way he talked.
The things he was scared of.

He feels like a stranger. And if you're honest, you don't even respect him.

But here's what nobody tells you.
Some nights, he comes back.""",
"""You're in a room full of people who respect the new you. Mid-sentence. Doing well.

And for half a second, the old version grabs the wheel and whispers:
"You don't actually belong here."

People call it imposter syndrome.

It isn't proof you're a fraud.
It's proof you're changing.""",
"""Here's what that feeling really is.

You've made a decision about who you are.
The evidence just hasn't arrived yet.

You decided you're disciplined. You've been disciplined for three months.
You decided you're a builder. Nothing you've built has worked yet.

So you're standing in the gap. Between the choice and the proof.

Most men can't hold that. So they go back to the old story, because at least it's familiar.""",
"""The worst enemy you'll ever face doesn't have a face.

It waits. It learns your schedule. It knows the exact hour you're most likely to negotiate with yourself.

It's been building a case file on you for years. Every time you quit. Every time you flinched. Every time someone laughed.

And it opens that file at exactly the right moment.

It never stops talking.
You just stop treating it like it has the final say.""",
"""What kills me about smart men:

They know their patterns. Their triggers. Their childhood. They can explain exactly why they are the way they are.

And they still don't move.

Self-awareness can be a scalpel or a shield. Most pick the shield without realising they picked anything.

A smart man can always find a convincing reason to do nothing.

That's not wisdom.
That's fear wearing wisdom's clothes.""",
"""And stop keeping a plan B "just in case."

When the exit is open, part of you is always measuring the distance to it. You're running at 80%.

Researchers actually tested this. People who made a backup plan tried less, did worse, and even wanted the goal less.

The backup plan isn't a safety net.
It's a leak.

Close the door. Lock it. Throw the key somewhere you can't find it in a bad week.""",
"""Two years from now, the person you are tonight will look like a stranger too.

That's the whole point.

The fraud feeling will still visit. Let it talk.

Climbing tells you what you can do.
Falling tells you who you are.

The question isn't whether you have what this takes.
It's whether you're willing to pay for it. In full.

Don't run from the gap. Run it."""]
if __name__=='__main__':
    cover().save('../01.jpg',quality=93)
    for i in range(2,N+1): text_slide(i,T[i]).save(f'../{i:02d}.jpg',quality=93)
