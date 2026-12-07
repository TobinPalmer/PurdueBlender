# Contact sheet helper for lawson_hall second-pass renders.
# python contact.py <out.jpg> <tile_width> <columns> <img1> [img2 ...]
import sys, os
from PIL import Image, ImageDraw

out, tw, cols = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
ims = []
for p in sys.argv[4:]:
    if not os.path.exists(p):
        print("missing", p); continue
    im = Image.open(p).convert("RGB")
    h = int(im.height * tw / im.width)
    ims.append((os.path.basename(p), im.resize((tw, h), Image.LANCZOS)))
if not ims:
    sys.exit("no images")
th = max(i.height for _, i in ims) + 18
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * th), (255, 255, 255))
d = ImageDraw.Draw(sheet)
for k, (n, im) in enumerate(ims):
    x, y = (k % cols) * tw, (k // cols) * th
    sheet.paste(im, (x, y + 18)); d.text((x + 4, y + 3), n, fill=(0, 0, 0))
sheet.save(out, quality=86)
print("sheet", out, sheet.size)
