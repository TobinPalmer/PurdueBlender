"""Crop boxes out of one or more images, upscale them and paste them side by side (plain Python + PIL).

  python crop_zoom.py <out.jpg> <scale> <image>:<x0>,<y0>,<x1>,<y1> [<image>:<x0>,<y0>,<x1>,<y1> ...]

Used to inspect plan-versus-model comparison sheets at a readable size without opening full images.
"""
import sys
from PIL import Image, ImageDraw


def main():
    out, scale = sys.argv[1], float(sys.argv[2])
    tiles = []
    for spec in sys.argv[3:]:
        path, box = spec.rsplit(":", 1)
        x0, y0, x1, y1 = [int(v) for v in box.split(",")]
        im = Image.open(path).convert("RGB").crop((x0, y0, x1, y1))
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        ImageDraw.Draw(im).text((4, 4), "%s %d,%d" % (path.replace("\\", "/").split("/")[-1], x0, y0), fill=(255, 0, 0))
        tiles.append(im)
    W = sum(t.width for t in tiles) + 8 * (len(tiles) - 1)
    H = max(t.height for t in tiles)
    sheet = Image.new("RGB", (W, H), (60, 60, 60))
    x = 0
    for t in tiles:
        sheet.paste(t, (x, 0))
        x += t.width + 8
    if sheet.width > 1600:
        sheet = sheet.resize((1600, int(sheet.height * 1600 / sheet.width)), Image.LANCZOS)
    sheet.save(out, quality=88)
    print("wrote", out, sheet.size)


if __name__ == "__main__":
    main()
