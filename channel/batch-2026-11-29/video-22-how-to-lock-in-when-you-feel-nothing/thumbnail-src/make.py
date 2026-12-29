# Triple split, edge to edge, no gaps; each image scaled so its text is never cut.
# Leftover space above/below a panel is filled with a blurred, darkened copy of the same image.
from PIL import Image, ImageOps, ImageFilter, ImageEnhance
W,H=1280,720; PW=[427,426,427]
# (file, visible x-span in source px that must stay in frame, vertical centering)
import sys
if len(sys.argv)>1 and sys.argv[1]=='set2':
    spec=[('sleep.jpg',(110,630),0.5),('tired.jpg',(150,610),0.5),('done.jpg',(0,736),0.5)]
else:
    spec=[('ambition.jpg',(40,710),0.45),('mytime.jpg',(30,715),0.45),('allin.jpg',(95,665),0.5)]
out=Image.new('RGB',(W,H)); x=0
for (f,(a,b),cy),pw in zip(spec,PW):
    im=Image.open(f).convert('RGB')
    s=min(pw/(b-a),H/im.height); s=max(s,pw/im.width)
    iw,ih=round(im.width*s),round(im.height*s)
    sc=im.resize((iw,ih),Image.LANCZOS)
    cx=round(((a+b)/2)*s-pw/2); cx=max(0,min(iw-pw,cx))
    sc=sc.crop((cx,0,cx+pw,ih))
    bg=ImageOps.fit(im,(pw,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(28))
    bg=ImageEnhance.Brightness(bg).enhance(0.45)
    top=round((H-ih)*cy) if ih<H else 0
    if ih>H: sc=sc.crop((0,(ih-H)//2,pw,(ih-H)//2+H))
    bg.paste(sc,(0,top)); out.paste(bg,(x,0)); x+=pw
out.save('composite.jpg',quality=95)
