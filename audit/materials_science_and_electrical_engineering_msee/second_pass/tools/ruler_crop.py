import sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
src,out,x0,y0,x1,y1,S = sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8])
im = Image.open(src).convert('RGB').crop((x0,y0,x1,y1))
im = im.resize((im.size[0]*S, im.size[1]*S), Image.LANCZOS)
d = ImageDraw.Draw(im)
# ruler every 10 px orig
for y in range(y0 - y0%10 + 10, y1, 10):
    yy=(y-y0)*S; d.line([(0,yy),(12 if y%50 else 30,yy)], fill=(0,255,255), width=1)
    if y%50==0: d.text((32,yy-6), str(y), fill=(0,255,255))
for x in range(x0 - x0%10 + 10, x1, 10):
    xx=(x-x0)*S; d.line([(xx,0),(xx,12 if x%50 else 30)], fill=(255,255,0), width=1)
    if x%50==0: d.text((xx+2,32), str(x), fill=(255,255,0))
im.save(out, quality=90); print(im.size)
