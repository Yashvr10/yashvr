# Video 27 thumbnail options 3-7 (owner, 27 Dec: "give me 6-7 potential thumbnails"), stills from the
# owner's reels (via OpenFilm's thumb-stills). Nextcore type: big stacked lowercase InterDisplay Black,
# white with one red accent word, set in the empty side of each frame; option 7 is a red Nextcore card.
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
W,H=1280,720; RED=(227,7,29); WHITE=(248,248,246); BLACK=(14,14,14)
BLK='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
def fit(path,y0=0,scale_h=False,x0=None):
    im=Image.open(path).convert('RGB')
    s=(H/im.height) if scale_h else (W/im.width)
    s=max(s,W/im.width,H/im.height)
    im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    x=(im.width-W)//2 if x0 is None else x0
    im=im.crop((x,y0,x+W,y0+H))
    return ImageEnhance.Contrast(im).enhance(1.06).filter(ImageFilter.UnsharpMask(2,50,2))
def stack(im,lines,x,y,size,align='left',lead=0.86,shadow=True):
    f=ImageFont.truetype(BLK,size); tr=-0.05*size
    def tw(t): return sum(f.getlength(c) for c in t)+tr*(len(t)-1)
    top=f.getbbox('h')[1]
    def paint(dr,dy,colfn):
        for i,(t,col) in enumerate(lines):
            xx=x if align=='left' else x-tw(t)
            yy=y+i*size*lead-top+dy
            for c in t: dr.text((xx,yy),c,font=f,fill=colfn(col)); xx+=f.getlength(c)+tr
    if shadow:
        sh=Image.new('L',(W,H),0); paint(ImageDraw.Draw(sh),5,lambda c:150); sh=sh.filter(ImageFilter.GaussianBlur(12))
        im=Image.composite(Image.new('RGB',(W,H),(0,0,0)),im,sh)
    paint(ImageDraw.Draw(im),0,lambda c:c)
    return im
out={}
# 3 Harvey: dark blurred background on the right
im=fit('harvey.jpg'); out['3-harvey']=stack(im,[('busy.',WHITE),('but',WHITE),('empty.',RED)],1220,70,170,align='right')
# 4 black and white man, bright wall on the left: dark type
im=fit('bw.jpg',scale_h=True,x0=160); out['4-bw']=stack(im,[('none',BLACK),('of it is',BLACK),('yours.',RED)],395,150,128,shadow=False)
# 5 worn out over his phone
im=fit('phone.jpg',y0=60); out['5-phone']=stack(im,[('not',WHITE),('tired.',WHITE),('empty.',RED)],45,130,148)
# 6 stunned, dark right side
im=fit('stunned.jpg',y0=0); out['6-stunned']=stack(im,[('is any',WHITE),('of this',WHITE),('yours?',RED)],1230,90,150,align='right')
# 7 red Nextcore card + face panel
card=Image.new('RGB',(W,H),RED)
face=Image.open('homelander.jpg').convert('RGB'); s=1280/face.width
face=face.resize((1280,round(face.height*s)),Image.LANCZOS).crop((330,10,970,730))
card.paste(face,(640,0))
out['7-card']=stack(card,[('busy.',WHITE),('but',WHITE),('going',WHITE),('nowhere.',BLACK)],60,90,128,shadow=False)
if __name__=="__main__":
  for k,v in out.items(): v.save(f'../thumb-option-{k}.jpg',quality=92)
  print(list(out))
