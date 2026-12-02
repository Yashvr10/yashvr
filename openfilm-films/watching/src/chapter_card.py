# Chapter cards from video 10 on (owner, 2026-12-02): look from reel DewiFEBOQY- (heavy condensed red caps, Anton,
# two tight lines), animation from reel DdPdXhhItNH (letters flicker in one by one in random order). No chapter sound.
import random
def split2(t):
    w=t.split(); best=min(range(1,len(w)),key=lambda k:abs(len(" ".join(w[:k]))-len(" ".join(w[k:])))) if len(w)>1 else 1
    return " ".join(w[:best]), " ".join(w[best:])
def reveal(text, seed, span=1300, fade=350):
    r=random.Random(seed); out=[]
    for ch in text:
        if ch==" ": out.append(" "); continue
        t0=r.randint(0,span-fade); t1=t0+fade
        # flicker: rise to half, dip, then full (as in the reference)
        m=t0+fade//3; n=t0+2*fade//3
        out.append(f"{{\\alpha&HFF&\\t({t0},{m},\\alpha&H70&)\\t({m},{n},\\alpha&HC0&)\\t({n},{t1},\\alpha&H00&)}}{ch}")
    return "".join(out)
def events(at,end,num,title,ts,seed):
    a,b=split2(title.upper())
    L=[f"Dialogue: 1,{ts(at)},{ts(end)},ChNum,,0,0,0,,{{\\pos(960,385)\\fad(0,350)}}{reveal('CHAPTER '+num,seed,900)}"]
    for k,(ln,y) in enumerate([(a,500),(b,630)] if b else [(a,570)]):
        L.append(f"Dialogue: 1,{ts(at+0.15)},{ts(end)},ChTitle,,0,0,0,,{{\\pos(960,{y})\\fad(0,350)}}{reveal(ln,seed+1+k)}")
    return L
STYLES=["Style: ChNum,Anton,54,&H002A10E8,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,4,0,1,0,0,5,40,40,0,1",
        "Style: ChTitle,Anton,160,&H002A10E8,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,94,100,0,0,1,0,0,5,200,200,0,1"]
if __name__=="__main__":
    ts=lambda t:f"0:00:{t:05.2f}"
    out=["[Script Info]","ScriptType: v4.00+","PlayResX: 1920","PlayResY: 1080","WrapStyle: 2","","[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    *STYLES,"","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    *events(0.3,3.8,"III","The Magic Circle of Play",ts,3)]
    open("t.ass","w").write("\n".join(out)+"\n")
