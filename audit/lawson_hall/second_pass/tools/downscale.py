"""Downscale images to committed-reference JPEGs (long edge <= 1800 px, quality 88).

python audit/lawson_hall/second_pass/tools/downscale.py <out_dir> <img> [<img> ...] [--max 1800] [--crop x0,y0,x1,y1] [--name newname.jpg]
"""
import sys
from pathlib import Path

from PIL import Image

args = sys.argv[1:]
mx = 1800; crop = None; name = None
if "--max" in args:
    i = args.index("--max"); mx = int(args[i + 1]); del args[i:i + 2]
if "--crop" in args:
    i = args.index("--crop"); crop = tuple(int(v) for v in args[i + 1].split(",")); del args[i:i + 2]
if "--name" in args:
    i = args.index("--name"); name = args[i + 1]; del args[i:i + 2]
out = Path(args[0]); out.mkdir(parents=True, exist_ok=True)
for f in args[1:]:
    im = Image.open(f).convert("RGB")
    if crop:
        im = im.crop(crop)
    s = min(1.0, mx / max(im.size))
    if s < 1:
        im = im.resize((round(im.size[0] * s), round(im.size[1] * s)), Image.LANCZOS)
    o = out / (name or (Path(f).stem + ".jpg"))
    im.save(o, quality=88)
    print(o, im.size, o.stat().st_size)
