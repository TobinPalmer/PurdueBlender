import os, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
src = sys.argv[1]; out = sys.argv[2]
for f in sorted(os.listdir(src)):
    if not f.lower().endswith(('.jpg','.jpeg','.png')): continue
    im = Image.open(os.path.join(src,f)); im = im.convert('RGB')
    w,h = im.size
    s = 1600/max(w,h)
    if s < 1: im = im.resize((int(w*s), int(h*s)), Image.LANCZOS)
    o = os.path.join(out, f[:60].rsplit('.',1)[0] + '_1600.jpg')
    im.save(o, quality=85)
    print(f, w, h, '->', o, im.size)
