"""Small image utility for the Union Club Hotel research (plain Python + PIL; cache outputs).

  python sheet.py sheet OUT.jpg COLS CELLW CELLH img1 img2 ...      contact sheet with labels
  python sheet.py crop  OUT.jpg IMG x0 y0 x1 y1 [scale] [grid]      crop (pixel box), optional
                                                                     upscale and pixel grid labels
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
FONT = ImageFont.load_default()


def sheet(out, cols, cw, ch, paths):
    ims = [p for p in paths if os.path.exists(p)]
    rows = max(1, (len(ims) + cols - 1) // cols)
    S = Image.new("RGB", (cols * cw, rows * ch), (255, 255, 255))
    d = ImageDraw.Draw(S)
    for k, p in enumerate(ims):
        im = Image.open(p).convert("RGB")
        w0, h0 = im.size
        im.thumbnail((cw - 6, ch - 22))
        x = (k % cols) * cw; y = (k // cols) * ch
        S.paste(im, (x + 3, y + 3))
        d.text((x + 4, y + ch - 18), ("%d %s %dx%d" % (k, os.path.basename(p), w0, h0))[:100], fill=(0, 0, 0), font=FONT)
    S.save(out, quality=88)
    print("SHEET", out, S.size)


def crop(out, img, x0, y0, x1, y1, scale=1.0, grid=0):
    im = Image.open(img).convert("RGB")
    c = im.crop((x0, y0, x1, y1))
    if scale != 1.0:
        c = c.resize((int(c.size[0] * scale), int(c.size[1] * scale)), Image.LANCZOS)
    if grid:
        d = ImageDraw.Draw(c)
        g = grid
        gx = (x0 // g + 1) * g
        while gx < x1:
            px = (gx - x0) * scale
            d.line([(px, 0), (px, c.size[1])], fill=(0, 140, 255), width=1)
            d.text((px + 2, 2), str(gx), fill=(0, 90, 255), font=FONT)
            gx += g
        gy = (y0 // g + 1) * g
        while gy < y1:
            py = (gy - y0) * scale
            d.line([(0, py), (c.size[0], py)], fill=(255, 60, 0), width=1)
            d.text((2, py + 2), str(gy), fill=(255, 60, 0), font=FONT)
            gy += g
    c.save(out, quality=90)
    print("CROP", out, c.size)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "sheet":
        sheet(a[1], int(a[2]), int(a[3]), int(a[4]), a[5:])
    elif a[0] == "crop":
        crop(a[1], a[2], *[int(v) for v in a[3:7]], *(float(v) for v in a[7:8]), *(int(v) for v in a[8:9]))
