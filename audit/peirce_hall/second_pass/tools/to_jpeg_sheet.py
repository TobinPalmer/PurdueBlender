"""PNG -> JPEG converter + labelled contact sheet (peirce_hall second pass).

Usage:
  python to_jpeg_sheet.py <src_dir> <dst_dir> [--sheet NAME.jpg] [--quality 90]
                          [--max 1600] [--copy-json] [--cols 4] [--thumb 400]
                          [--only a,b,c] [--title TEXT]

* Every *.png in <src_dir> (non-recursive) is written to <dst_dir>/<stem>.jpg
  (RGBA is composited on white). --max limits the long edge (0 = keep size).
* A contact sheet (thumbnails with file-name labels) is written to
  <dst_dir>/<sheet>.  --sheet none disables it.
* --copy-json copies every *.json from <src_dir> to <dst_dir>.
Plain Python (PIL).  Absolute paths recommended.
"""
import argparse
import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont


def load_font(size):
    for name in ("arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            pass
    return ImageFont.load_default()


def to_rgb(im):
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        return bg
    return im.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--sheet", default="contact_sheet.jpg")
    ap.add_argument("--quality", type=int, default=90)
    ap.add_argument("--max", type=int, default=1600)
    ap.add_argument("--copy-json", action="store_true")
    ap.add_argument("--cols", type=int, default=4)
    ap.add_argument("--thumb", type=int, default=400)
    ap.add_argument("--only", default="")
    ap.add_argument("--title", default="")
    a = ap.parse_args()

    if not os.path.isdir(a.src):
        print("missing src", a.src)
        return 2
    os.makedirs(a.dst, exist_ok=True)
    only = [s.strip() for s in a.only.split(",") if s.strip()]
    pngs = sorted(f for f in os.listdir(a.src) if f.lower().endswith(".png"))
    if only:
        pngs = [f for f in pngs if os.path.splitext(f)[0] in only]
    done = []
    for f in pngs:
        im = to_rgb(Image.open(os.path.join(a.src, f)))
        if a.max and max(im.size) > a.max:
            im.thumbnail((a.max, a.max), Image.LANCZOS)
        name = os.path.splitext(f)[0] + ".jpg"
        outp = os.path.join(a.dst, name)
        im.save(outp, "JPEG", quality=a.quality, optimize=True)
        done.append((name, im))
        print("jpg", name, im.size, os.path.getsize(outp))
    if a.copy_json:
        for f in sorted(os.listdir(a.src)):
            if f.lower().endswith(".json"):
                shutil.copy2(os.path.join(a.src, f), os.path.join(a.dst, f))
                print("json", f)
    if done and a.sheet.lower() != "none":
        tw = a.thumb
        thumbs = []
        for name, im in done:
            t = im.copy()
            t.thumbnail((tw, tw), Image.LANCZOS)
            thumbs.append((name, t))
        th = max(t.size[1] for _, t in thumbs)
        cols = max(1, min(a.cols, len(thumbs)))
        rows = (len(thumbs) + cols - 1) // cols
        lab = 22
        top = 30 if a.title else 0
        sheet = Image.new("RGB", (cols * (tw + 8) + 8, top + rows * (th + lab + 8) + 8), (40, 40, 40))
        d = ImageDraw.Draw(sheet)
        font = load_font(15)
        if a.title:
            d.text((10, 6), a.title, fill=(255, 255, 255), font=load_font(18))
        for i, (name, t) in enumerate(thumbs):
            c, r = i % cols, i // cols
            x = 8 + c * (tw + 8)
            y = top + 8 + r * (th + lab + 8)
            sheet.paste(t, (x + (tw - t.size[0]) // 2, y + lab))
            d.text((x + 2, y + 2), name, fill=(255, 230, 120), font=font)
        sp = os.path.join(a.dst, a.sheet)
        sheet.save(sp, "JPEG", quality=88, optimize=True)
        print("sheet", sp, sheet.size, os.path.getsize(sp))
    return 0


if __name__ == "__main__":
    sys.exit(main())
