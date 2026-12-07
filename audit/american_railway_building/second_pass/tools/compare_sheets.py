# Comparison sheets (plain Python + PIL + numpy).
#   python compare_sheets.py pair  <out.jpg> <ref.jpg> <render.png> [label] [--overlay] [--h 640]
#       reference | render  (+ reference with render edges overlaid when --overlay; same framing needed)
#   python compare_sheets.py sheet <out.jpg> <cols> <img1> <img2> ...   (labelled contact sheet, <=1600 px wide)
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

try:
    FONT = ImageFont.truetype("arial.ttf", 18)
except Exception:
    FONT = ImageFont.load_default()


def edges(im, thr=0.16):
    g = np.asarray(im.convert("L"), dtype=np.float32) / 255.0
    gx = np.zeros_like(g); gy = np.zeros_like(g)
    gx[:, 1:-1] = g[:, 2:] - g[:, :-2]
    gy[1:-1, :] = g[2:, :] - g[:-2, :]
    return np.hypot(gx, gy) > thr


def label(im, text):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, min(im.width, 12 + 10 * len(text)), 26], fill=(0, 0, 0))
    d.text((6, 3), text, fill=(255, 255, 255), font=FONT)
    return im


def pair(out, ref, ren, lab="", overlay=False, H=640):
    a = Image.open(ref).convert("RGB")
    b = Image.open(ren).convert("RGB")
    a2 = a.resize((int(a.width * H / a.height), H), Image.LANCZOS)
    b2 = b.resize((int(b.width * H / b.height), H), Image.LANCZOS)
    panels = [label(a2, "reference " + lab), label(b2.copy(), "render (model)")]
    if overlay:
        bo = b.resize(a2.size, Image.LANCZOS)
        e = edges(bo)
        arr = np.asarray(a2, dtype=np.uint8).copy()
        arr[e] = (255, 40, 40)
        panels.append(label(Image.fromarray(arr), "model edges on reference"))
    Wt = sum(p.width for p in panels) + 8 * (len(panels) - 1)
    sheet = Image.new("RGB", (Wt, H), (255, 255, 255))
    x = 0
    for p in panels:
        sheet.paste(p, (x, 0))
        x += p.width + 8
    if sheet.width > 2400:
        s = 2400 / sheet.width
        sheet = sheet.resize((2400, int(H * s)), Image.LANCZOS)
    sheet.save(out, quality=88)
    print("wrote", out, sheet.size, os.path.getsize(out))


def sheet(out, cols, files):
    ims = [Image.open(f).convert("RGB") for f in files]
    cw = 1600 // cols
    tiles = []
    for f, im in zip(files, ims):
        t = im.resize((cw, int(im.height * cw / im.width)), Image.LANCZOS)
        tiles.append(label(t, os.path.splitext(os.path.basename(f))[0]))
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    Ht = sum(max(t.height for t in r) for r in rows)
    sh = Image.new("RGB", (cw * cols, Ht), (255, 255, 255))
    y = 0
    for r in rows:
        for k, t in enumerate(r):
            sh.paste(t, (k * cw, y))
        y += max(t.height for t in r)
    sh.save(out, quality=88)
    print("wrote", out, sh.size, os.path.getsize(out))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "pair":
        args = [a for a in sys.argv[2:] if not a.startswith("--")]
        H = 640
        if "--h" in sys.argv:
            H = int(sys.argv[sys.argv.index("--h") + 1])
            args = [a for a in args if a != str(H)]
        pair(args[0], args[1], args[2], args[3] if len(args) > 3 else "", "--overlay" in sys.argv, H)
    elif cmd == "sheet":
        sheet(sys.argv[2], int(sys.argv[3]), sys.argv[4:])
