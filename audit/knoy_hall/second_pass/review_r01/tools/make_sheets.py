"""Side-by-side comparison sheets (reference | reviewer render), JPEG <= 2 MB.

python make_sheets.py <pairs.json> <out_dir>
pairs.json: [{"name": "cmp_x", "ref": path, "render": path, "title": str,
              "ref_crop": [l, t, r, b] (optional), "render2": path (optional),
              "render_crop" / "render2_crop": [l, t, r, b] (optional),
              "render_label" / "render2_label": str (optional, e.g. for overlay evidence)}]
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

H = 620
PAD = 8
BAR = 30


def font(sz):
    for f in ("arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            continue
    return ImageFont.load_default()


F1, F2 = font(18), font(15)


def fit(im, h):
    w = int(round(im.width * h / im.height))
    return im.resize((w, h), Image.LANCZOS)


def sheet(p, out_dir):
    ims, labels = [], []
    r = Image.open(p["ref"]).convert("RGB")
    if p.get("ref_crop"):
        r = r.crop(tuple(p["ref_crop"]))
    ims.append(fit(r, H))
    labels.append("REFERENCE: " + os.path.basename(p["ref"]))
    for key in ("render", "render2"):
        if p.get(key):
            if not os.path.exists(p[key]):
                print("missing", p[key])
                continue
            im = Image.open(p[key]).convert("RGB")
            if p.get(key + "_crop"):
                im = im.crop(tuple(p[key + "_crop"]))
            ims.append(fit(im, H))
            labels.append(p.get(key + "_label", "MODEL r01 (reviewer render)") + ": " + os.path.basename(p[key]))
    W = sum(i.width for i in ims) + PAD * (len(ims) + 1)
    canvas = Image.new("RGB", (W, H + BAR * 2 + PAD * 2), (24, 24, 24))
    d = ImageDraw.Draw(canvas)
    d.text((PAD, 6), p.get("title", p["name"]), fill=(255, 255, 255), font=F1)
    x = PAD
    for im, lab in zip(ims, labels):
        canvas.paste(im, (x, BAR + PAD))
        d.text((x + 4, BAR + PAD + H + 6), lab, fill=(230, 230, 120), font=F2)
        x += im.width + PAD
    if canvas.width > 3000:
        s = 3000 / canvas.width
        canvas = canvas.resize((3000, int(canvas.height * s)), Image.LANCZOS)
    path = os.path.join(out_dir, p["name"] + ".jpg")
    q = 88
    while True:
        canvas.save(path, quality=q, optimize=True)
        if os.path.getsize(path) <= 2_000_000 or q <= 50:
            break
        q -= 8
    print(path, canvas.size, os.path.getsize(path))


def main():
    pairs = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for p in pairs:
        sheet(p, out)


if __name__ == "__main__":
    main()
