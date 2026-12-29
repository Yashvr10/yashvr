# Daily Instagram carousel library (owner, 29 Dec). House carousel look (stoicmindset0 reference):
# slide 1 = two stacked stills with film subtitles; slides 2..N = white, black Inter text, page pill.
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
def frame(p,border=True): # crop our cuts' rounded-corner border away (720p stills)
    im=Image.open(p).convert('RGB')
    return im.crop((44,24,1236,696)) if border and im.size==(1280,720) else im
def panel(im,h,cy=0.5):
    s=W/im.width; im=im.resize((W,round(im.height*s)),Image.LANCZOS)
    y=int((im.height-h)*cy); return im.crop((0,y,W,y+h))
def subtitle(im,text,y):
    # film-subtitle look of the reference cover: white text on a translucent dark box
    d=ImageDraw.Draw(im); tw=d.textlength(text,font=sub); x=(W-tw)/2
    box=Image.new('L',im.size,0); ImageDraw.Draw(box).rectangle((x-14,y-4,x+tw+14,y+58),fill=150)
    im.paste((0,0,0),(0,0),box)
    d=ImageDraw.Draw(im); d.text((x,y),text,font=sub,fill=(245,245,245))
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
def cover(panels):
    """panels: two dicts {img, sub, cy=0.4, zoom=1.0, cx=0.5}"""
    c=Image.new('RGB',(W,H),(255,255,255))
    for k,p in enumerate(panels):
        im=frame(p['img']); z=p.get('zoom',1.0)
        if z!=1.0:
            w,h=im.size; cw=int(w/z); ch=int(h/z); x=int((w-cw)*p.get('cx',0.5)); y=int((h-ch)*p.get('cy',0.4))
            im=im.crop((x,y,x+cw,y+ch))
        pn=panel(im,600,p.get('cy',0.4)); subtitle(pn,p['sub'],500); c.paste(pn,(0,70+610*k))
    return c
def build(outdir,panels,slides):
    """slides: list of texts for slides 2..N (N = 1+len(slides))."""
    global N; N=1+len(slides)
    import os; os.makedirs(outdir,exist_ok=True)
    cover(panels).save(os.path.join(outdir,'01.jpg'),quality=93)
    for i,t in enumerate(slides,2): text_slide(i,t).save(os.path.join(outdir,f'{i:02d}.jpg'),quality=93)
