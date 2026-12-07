"""Contact sheets and side-by-side comparison sheets (plain Python + PIL).

python sheets.py contact <out.jpg> <width> <cols> <img1> [img2 ...]
python sheets.py pairs <out_dir> <left_label> <right_label> <left_dir> <right_dir> <name1> [name2 ...]
python sheets.py match <out.jpg> <reference.jpg> <render.png> <ref_label> <render_label>
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont


def font(size):
    for f in ("arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def label(im, text, size=18):
    d = ImageDraw.Draw(im)
    f = font(size)
    box = d.textbbox((0, 0), text, font=f)
    d.rectangle((0, 0, box[2] + 12, box[3] + 10), fill=(0, 0, 0))
    d.text((6, 4), text, fill=(255, 255, 255), font=f)
    return im


def contact(out, width, cols, imgs):
    cols = int(cols)
    cw = int(width) // cols
    tiles = []
    for p in imgs:
        im = Image.open(p).convert("RGB")
        im = im.resize((cw, int(im.height * cw / im.width)))
        tiles.append(label(im, os.path.splitext(os.path.basename(p))[0], 14))
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    H = sum(max(t.height for t in r) for r in rows)
    sheet = Image.new("RGB", (cw * cols, H), (30, 30, 30))
    y = 0
    for r in rows:
        for i, t in enumerate(r):
            sheet.paste(t, (i * cw, y))
        y += max(t.height for t in r)
    sheet.save(out, quality=85)
    print("contact", out, sheet.size)


def side(a, b, la, lb, out, width=2000):
    A = Image.open(a).convert("RGB")
    B = Image.open(b).convert("RGB")
    h = min(A.height, B.height, 900)
    A = A.resize((int(A.width * h / A.height), h))
    B = B.resize((int(B.width * h / B.height), h))
    S = Image.new("RGB", (A.width + B.width + 8, h), (255, 255, 255))
    S.paste(label(A, la), (0, 0))
    S.paste(label(B, lb), (A.width + 8, 0))
    if S.width > width:
        S = S.resize((width, int(S.height * width / S.width)))
    q = 88
    S.save(out, quality=q)
    while os.path.getsize(out) > 2_000_000 and q > 50:
        q -= 8
        S.save(out, quality=q)
    print("sheet", out, S.size)


def main():
    cmd = sys.argv[1]
    if cmd == "contact":
        contact(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])
    elif cmd == "pairs":
        od, la, lb, da, db = sys.argv[2:7]
        os.makedirs(od, exist_ok=True)
        for n in sys.argv[7:]:
            a, b = os.path.join(da, n + ".png"), os.path.join(db, n + ".png")
            if os.path.exists(a) and os.path.exists(b):
                side(a, b, f"{la} {n}", f"{lb} {n}", os.path.join(od, f"before_after_{n}.jpg"))
    elif cmd == "match":
        side(sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6], sys.argv[2])


if __name__ == "__main__":
    main()
