"""Contact sheets and PNG->JPEG conversion for Lambertus Hall second-pass renders (plain Python + PIL).

Usage (from the working-copy root):
  python audit/lambertus_hall/second_pass/tools/contact_sheet.py sheet <dir> <out.jpg> [--cols 3] [--width 1600] [--names a,b,c] [--labels]
  python audit/lambertus_hall/second_pass/tools/contact_sheet.py tojpg <dir> [--quality 88] [--keep-png]
  python audit/lambertus_hall/second_pass/tools/contact_sheet.py pair <left.jpg> <right.jpg> <out.jpg> [--height 700] [--titles "A|B"]
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw, ImageFont


def font(sz):
    for f in ("arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def sheet(a):
    exts = (".png", ".jpg", ".jpeg")
    if a.names:
        files = []
        for n in a.names.split(","):
            for e in exts:
                p = os.path.join(a.dir, n + e)
                if os.path.exists(p):
                    files.append(p)
                    break
    else:
        files = sorted(os.path.join(a.dir, f) for f in os.listdir(a.dir) if f.lower().endswith(exts) and not f.startswith("contact"))
    if not files:
        print("no images")
        return 1
    cols = max(1, min(a.cols, len(files)))
    rows = (len(files) + cols - 1) // cols
    cw = a.width // cols
    ims = []
    for p in files:
        im = Image.open(p).convert("RGB")
        r = cw / im.width
        ims.append((os.path.splitext(os.path.basename(p))[0], im.resize((cw, max(1, int(im.height * r))), Image.LANCZOS)))
    ch = max(im.height for _, im in ims)
    out = Image.new("RGB", (cw * cols, ch * rows), (30, 30, 30))
    d = ImageDraw.Draw(out)
    ft = font(max(12, cw // 28))
    for i, (nm, im) in enumerate(ims):
        x, y = (i % cols) * cw, (i // cols) * ch
        out.paste(im, (x, y))
        if a.labels:
            d.rectangle([x, y, x + len(nm) * ft.size * 0.6 + 8, y + ft.size + 6], fill=(0, 0, 0))
            d.text((x + 4, y + 2), nm, fill=(255, 255, 255), font=ft)
    out.save(a.out, quality=86)
    print("sheet", a.out, out.size, len(files))
    return 0


def tojpg(a):
    n = 0
    for f in sorted(os.listdir(a.dir)):
        if f.lower().endswith(".png"):
            p = os.path.join(a.dir, f)
            Image.open(p).convert("RGB").save(os.path.splitext(p)[0] + ".jpg", quality=a.quality)
            if not a.keep_png:
                os.remove(p)
            n += 1
    print("converted", n)
    return 0


def pair(a):
    L = Image.open(a.left).convert("RGB")
    R = Image.open(a.right).convert("RGB")
    h = a.height
    L = L.resize((int(L.width * h / L.height), h), Image.LANCZOS)
    R = R.resize((int(R.width * h / R.height), h), Image.LANCZOS)
    top = 34 if a.titles else 0
    out = Image.new("RGB", (L.width + R.width + 8, h + top), (20, 20, 20))
    out.paste(L, (0, top))
    out.paste(R, (L.width + 8, top))
    if a.titles:
        d = ImageDraw.Draw(out)
        ft = font(20)
        t = a.titles.split("|")
        d.text((6, 6), t[0], fill=(255, 255, 255), font=ft)
        if len(t) > 1:
            d.text((L.width + 14, 6), t[1], fill=(255, 255, 255), font=ft)
    out.save(a.out, quality=86)
    print("pair", a.out, out.size)
    return 0


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd")
    s = sp.add_parser("sheet")
    s.add_argument("dir")
    s.add_argument("out")
    s.add_argument("--cols", type=int, default=3)
    s.add_argument("--width", type=int, default=1600)
    s.add_argument("--names", default="")
    s.add_argument("--labels", action="store_true")
    t = sp.add_parser("tojpg")
    t.add_argument("dir")
    t.add_argument("--quality", type=int, default=88)
    t.add_argument("--keep-png", action="store_true")
    p = sp.add_parser("pair")
    p.add_argument("left")
    p.add_argument("right")
    p.add_argument("out")
    p.add_argument("--height", type=int, default=700)
    p.add_argument("--titles", default="")
    a = ap.parse_args()
    if a.cmd == "sheet":
        return sheet(a)
    if a.cmd == "tojpg":
        return tojpg(a)
    if a.cmd == "pair":
        return pair(a)
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
