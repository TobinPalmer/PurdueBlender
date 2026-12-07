import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
src, out, x0,y0,x1,y1, W = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:8])
im = Image.open(src).convert('RGB')
w,h = im.size
box = (int(x0*w), int(y0*h), int(x1*w), int(y1*h))
c = im.crop(box)
s = W / c.size[0]
c = c.resize((int(c.size[0]*s), int(c.size[1]*s)), Image.LANCZOS)
c.save(out, quality=88); print(box, c.size)
