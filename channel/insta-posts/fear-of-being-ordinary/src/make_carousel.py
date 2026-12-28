# Instagram carousel 'fear of being ordinary' (owner, 28 Dec). Same layout as the video 29 carousel (owner, 28 Dec): 8 slides in the style of the stoicmindset0 post the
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
    top=panel(frame('crowd.jpg'),600,0.4); bot=panel(frame('face.jpg'),600,0.3)
    subtitle(top,"You\u2019re terrified of being ordinary.",500); subtitle(bot,"So you never begin.",500)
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
"""You're terrified of being ordinary.

You want to matter. To be remembered. To be the one people talk about.

And because the bar is that high, nothing you could start today feels big enough.

So you start nothing.

The fear of being ordinary is the most ordinary thing about you.""",
"""Look at what it actually does to you.

You don't post because it might be average. You don't write the book because the first chapter won't be great. You don't apply because you might be just another name on the list.

You'd rather be a "potential genius" than a proven beginner.

Potential feels safe. Nobody can judge it.""",
"""Here's the trap.

You compare your first attempt to someone else's tenth year.

You see their highlight reel. You live your behind-the-scenes.

Of course you look ordinary. You're watching everyone else's best moments and your own worst ones.""",
"""In 1981, a researcher asked drivers to rate their own skill. 93% of the American drivers put themselves in the top half.

That's impossible. And that's the point.

Almost everyone secretly believes they're above average.

The need to feel special is the most common feeling there is.""",
"""What kills me about people afraid of being ordinary:

They want extraordinary results without ordinary days.

But everything you admire was built out of boring hours. Same desk. Same reps. Same unglamorous work, done again on a Tuesday when nobody was watching.

Extraordinary isn't a different kind of day.

It's an ordinary day, repeated more times than anyone else was willing to.""",
"""So let yourself be ordinary for a while.

Make the average video. Write the clumsy page. Be the beginner in the room.

Ordinary isn't where you end up.
It's where everyone who ever mattered started.

The only people who stay ordinary forever are the ones too proud to begin there.""",
"""You don't need to be special today.
You need to show up today.

Do that long enough and one day someone will call you extraordinary.

And you'll know the truth.

You were ordinary.
You just didn't stop."""]
if __name__=='__main__':
    cover().save('../01.jpg',quality=93)
    for i in range(2,N+1): text_slide(i,T[i]).save(f'../{i:02d}.jpg',quality=93)
