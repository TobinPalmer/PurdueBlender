"""Reviewer helper: side-by-side reference | render JPEG (height-matched). usage: pair.py out.jpg H ref.jpg render.png [label]"""
import sys
from PIL import Image, ImageDraw
out, H, a, b = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
ims = []
for p, lab in ((a, "reference " + a.replace("\\", "/").split("/")[-1]), (b, "review render " + b.replace("\\", "/").split("/")[-1])):
    im = Image.open(p).convert("RGB")
    im = im.resize((int(im.width * H / im.height), H))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 7 * len(lab) + 8, 15], fill=(0, 0, 0))
    d.text((4, 2), lab, fill=(255, 255, 255))
    ims.append(im)
S = Image.new("RGB", (sum(i.width for i in ims) + 8, H), (20, 20, 20))
x = 0
for i in ims:
    S.paste(i, (x, 0)); x += i.width + 8
S.save(out, quality=86)
print(out, S.size)
