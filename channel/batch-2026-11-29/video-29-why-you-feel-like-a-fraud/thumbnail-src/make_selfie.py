# Video 29 thumbnail on the owner's own image (28 Dec, "Do it on this one"): option 8's line on the
# Spider-Man selfie. Dark type on the bright rainy sky, top left.
import sys; sys.path.insert(0,'.')
from _stack27 import stack, W, H, RED, BLACK
from PIL import Image, ImageEnhance, ImageFilter
im=Image.open('spidey_selfie.jpg').convert('RGB').resize((W,H),Image.LANCZOS)
im=ImageEnhance.Contrast(im).enhance(1.06).filter(ImageFilter.UnsharpMask(2,60,2))
im=stack(im,[("don't",BLACK),('fear',BLACK),('the drop.',RED)],42,26,104,shadow=False)
im.save(sys.argv[1] if len(sys.argv)>1 else '../thumb-option-15-selfie.jpg',quality=92)
