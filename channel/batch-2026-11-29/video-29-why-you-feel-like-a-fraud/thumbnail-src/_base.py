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
