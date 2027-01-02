# For effects that are light streaks on green (rain): white layer whose transparency follows how much brighter
# each pixel is than the green ground. Usage: python key_light.py <effect.mp4> <out_dir> [fps] [width] [gain]
import sys,os,subprocess,numpy as np
from PIL import Image
src,out=sys.argv[1],sys.argv[2];fps=sys.argv[3] if len(sys.argv)>3 else '15';W=int(sys.argv[4]) if len(sys.argv)>4 else 960;g=float(sys.argv[5]) if len(sys.argv)>5 else 4
os.makedirs(out,exist_ok=True);H=None
p=subprocess.run(['ffmpeg','-v','error','-i',src,'-vf',f'fps={fps},scale={W}:-2','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
H=int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',src],capture_output=True,text=True).stdout.split(',')[1]);H=round(H*W/int(subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width','-of','csv=p=0',src],capture_output=True,text=True).stdout))//2*2
a=np.frombuffer(p,np.uint8).reshape(-1,H,W).astype(np.float32);bg=np.median(a[::4],axis=0)
for i,f in enumerate(a):
    al=np.clip((f-bg)*g,0,255).astype(np.uint8);im=np.dstack([np.full_like(al,255)]*3+[al]);Image.fromarray(im,'RGBA').save(f'{out}/f{i+1:04d}.png')
print(len(a),'frames in',out)
