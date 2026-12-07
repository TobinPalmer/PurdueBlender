# Plain-Python (PIL) sheet helpers for massing_yue_kong_pao_hall_a3cb766 second pass.
#   python sheets.py contact <out.jpg> <max_width> <cols> <img1> [<img2> ...]   (labels = file stems)
#   python sheets.py pair <out.jpg> <height> <left_img> <left_label> <right_img> <right_label> [--crop l,t,r,b (left, fractions)]
#   python sheets.py downscale <out.jpg> <long_edge> <img>
import sys, os
from PIL import Image, ImageDraw, ImageFont

try:
    FONT = ImageFont.truetype("arial.ttf", 18)
except OSError:
    FONT = ImageFont.load_default()


def label(im, text):
    d = ImageDraw.Draw(im)
    w = d.textlength(text, font=FONT)
    d.rectangle((0, 0, w + 10, 24), fill=(0, 0, 0))
    d.text((5, 2), text, fill=(255, 255, 255), font=FONT)
    return im


def contact(out, max_w, cols, files):
    ims = [Image.open(f).convert("RGB") for f in files]
    cw = max_w // cols
    tiles = []
    for f, im in zip(files, ims):
        h = int(im.height * cw / im.width)
        tiles.append(label(im.resize((cw, h), Image.LANCZOS), os.path.splitext(os.path.basename(f))[0]))
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    H = sum(max(t.height for t in r) for r in rows)
    sheet = Image.new("RGB", (cw * cols, H), (40, 40, 40))
    y = 0
    for r in rows:
        for k, t in enumerate(r):
            sheet.paste(t, (k * cw, y))
        y += max(t.height for t in r)
    sheet.save(out, quality=88)
    print("SHEET", out, sheet.size)


def pair(out, h, a, la, b, lb, crop=None):
    A = Image.open(a).convert("RGB")
    if crop:
        l, t, r, bt = crop
        A = A.crop((int(l * A.width), int(t * A.height), int(r * A.width), int(bt * A.height)))
    B = Image.open(b).convert("RGB")
    A = label(A.resize((int(A.width * h / A.height), h), Image.LANCZOS), la)
    B = label(B.resize((int(B.width * h / B.height), h), Image.LANCZOS), lb)
    s = Image.new("RGB", (A.width + B.width + 8, h), (255, 255, 255))
    s.paste(A, (0, 0)); s.paste(B, (A.width + 8, 0))
    if s.width > 2048:
        s = s.resize((2048, int(s.height * 2048 / s.width)), Image.LANCZOS)
    s.save(out, quality=88)
    print("PAIR", out, s.size)


def downscale(out, edge, f):
    im = Image.open(f).convert("RGB")
    k = edge / max(im.size)
    if k < 1:
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    im.save(out, quality=88)
    print("DOWN", out, im.size)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "contact":
        contact(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5:])
    elif cmd == "pair":
        crop = None
        if "--crop" in sys.argv:
            crop = [float(v) for v in sys.argv[sys.argv.index("--crop") + 1].split(",")]
        pair(sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6], sys.argv[7], crop)
    elif cmd == "downscale":
        downscale(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    else:
        raise SystemExit("unknown command " + cmd)
