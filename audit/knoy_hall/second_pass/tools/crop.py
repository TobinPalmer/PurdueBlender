"""Crop (fractions or pixels) and rescale image regions; writes JPEGs.

  python crop.py <in> <out> x0 y0 x1 y1 [--scale S] [--frac] [--maxw W]
  python crop.py --jobs <jobs.json>      (list of {"in","out","box","scale","frac","maxw"})
"""
import argparse
import json
import sys

from PIL import Image


def crop_one(inp, out, box, scale=1.0, frac=False, maxw=1600):
    im = Image.open(inp).convert("RGB")
    x0, y0, x1, y1 = box
    if frac:
        x0, x1 = x0 * im.width, x1 * im.width
        y0, y1 = y0 * im.height, y1 * im.height
    c = im.crop((int(x0), int(y0), int(x1), int(y1)))
    if scale != 1.0:
        c = c.resize((max(1, int(c.width * scale)), max(1, int(c.height * scale))), Image.LANCZOS)
    if c.width > maxw:
        c = c.resize((maxw, int(c.height * maxw / c.width)), Image.LANCZOS)
    c.save(out, "JPEG", quality=90)
    print("crop", im.size, "->", c.size, out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("box", nargs="*", type=float)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--frac", action="store_true")
    ap.add_argument("--maxw", type=int, default=1600)
    ap.add_argument("--jobs")
    a = ap.parse_args()
    if a.jobs:
        for j in json.load(open(a.jobs, encoding="utf-8")):
            crop_one(j["in"], j["out"], j["box"], j.get("scale", 1.0), j.get("frac", False), j.get("maxw", 1600))
        return 0
    crop_one(a.inp, a.out, a.box, a.scale, a.frac, a.maxw)
    return 0


if __name__ == "__main__":
    sys.exit(main())
