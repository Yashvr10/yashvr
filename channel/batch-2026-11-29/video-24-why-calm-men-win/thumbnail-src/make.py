# Owner's image, house lighting, glowing serif text in the empty space on the left.
import sys, subprocess
sys.path.insert(0, '../../../thumbnails/inset-glow')
import make_thumb as mt
from PIL import Image
subprocess.run(['python3','../../../thumbnails/inset-glow/make_thumb.py','graded.jpg','','--plain','--shadow=0.45','tom.jpg:0.5'],check=True)
bg=Image.open('graded.jpg').convert('RGB')
bg=mt.glow_text(bg,'Stay Calm',300,220,size=96) or bg
bg.save('../thumbnail.jpg',quality=92)
