# Video 32 thumbnail (owner, 2 Jan): the "slow ambition" look: white page, B&W high-contrast cut-out, huge red lowercase word across the top, head over the word.
from PIL import Image, ImageOps, ImageEnhance, ImageFilter, ImageFont, ImageDraw
from rembg import remove, new_session
W,H=1280,720; RED=(238,16,16)
F='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
src=Image.open('owner_tom.jpg').convert('RGB')
m=remove(src,session=new_session('u2net_human_seg'),only_mask=True).point(lambda v:255 if v>128 else 0).filter(ImageFilter.GaussianBlur(0.8))
g=ImageOps.grayscale(src); g=ImageOps.autocontrast(g,cutoff=1); g=ImageEnhance.Contrast(g).enhance(1.6); g=ImageEnhance.Brightness(g).enhance(1.15)
g=g.filter(ImageFilter.UnsharpMask(2,160,2))
# keep only the main figure: the largest blob touching the bottom centre
import numpy as np
from scipy import ndimage
a=np.array(m)>128; lab,n=ndimage.label(a); cx=a.shape[1]//2
ids=[lab[-1,x] for x in range(cx-150,cx+150) if lab[-1,x]]; keep=max(set(ids),key=ids.count)
m=Image.fromarray(((lab==keep)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.8))
bb=m.getbbox(); person=g.crop(bb).convert('RGB'); pm=m.crop(bb)
pa=np.array(pm)>128; top=pa[:int(pa.shape[0]*0.3)]; cols=np.where(top.any(0))[0]; HEADX=(cols.min()+cols.max())/2/pa.shape[1]
def word(text,width):
    f=ImageFont.truetype(F,400); track=-0.055*400
    w=int(sum(f.getlength(c) for c in text)+track*(len(text)-1))+40
    mk=Image.new('L',(w,520),0); d=ImageDraw.Draw(mk); x=20
    for c in text: d.text((x,20),c,font=f,fill=255); x+=f.getlength(c)+track
    mk=mk.crop(mk.getbbox()); s=width/mk.width; return mk.resize((width,int(mk.height*s)),Image.LANCZOS)
def build(out,text,ph=640,px=None,ty=28,tw=1200):
    c=Image.new('RGB',(W,H),'white')
    wm=word(text,tw); c.paste(Image.new('RGB',wm.size,RED),((W-wm.width)//2,ty),wm)
    s=ph/person.height; p=person.resize((int(person.width*s),ph),Image.LANCZOS); q=pm.resize(p.size,Image.LANCZOS)
    x=int(px-HEADX*p.width) if px is not None else int(W/2-HEADX*p.width)
    c.paste(p,(x,H-ph+2),q); c.save(out,quality=94)
caps=[('still them',640),('can’t forget',640),('the one',640),('never over',640),('still you',640),('it was you',640)]
for i,(t,x) in enumerate(caps,1): build(f'../thumb-cap-{i}.jpg',t,px=x)
build('../thumb-cap-2q.jpg','can’t forget?',px=640)
