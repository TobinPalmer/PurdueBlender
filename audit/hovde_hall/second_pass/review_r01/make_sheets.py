"""Build reference | render comparison sheets (JPEG, kept under 2 MB).

python make_sheets.py spec.json
spec.json: list of {"out", "left", "right", "left_label", "right_label",
                    optional "left_crop" [x0,y0,x1,y1] (fractions 0..1), "right_crop", "height" (px)}
"""
import json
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


def load(p, crop):
    im = Image.open(p).convert("RGB")
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    return im


def label_bar(w, text, f):
    bar = Image.new("RGB", (w, 30), (24, 24, 24))
    d = ImageDraw.Draw(bar)
    d.text((6, 6), text, fill=(240, 240, 240), font=f)
    return bar


def build(s):
    h = int(s.get("height", 720))
    a = load(s["left"], s.get("left_crop"))
    b = load(s["right"], s.get("right_crop"))
    a = a.resize((max(1, int(a.width * h / a.height)), h), Image.LANCZOS)
    b = b.resize((max(1, int(b.width * h / b.height)), h), Image.LANCZOS)
    f = font(15)
    gap = 8
    W = a.width + b.width + gap
    out = Image.new("RGB", (W, h + 30), (255, 255, 255))
    out.paste(label_bar(a.width, s.get("left_label", "reference"), f), (0, 0))
    out.paste(label_bar(b.width, s.get("right_label", "render"), f), (a.width + gap, 0))
    out.paste(a, (0, 30))
    out.paste(b, (a.width + gap, 30))
    q = 88
    while True:
        out.save(s["out"], quality=q, optimize=True)
        if os.path.getsize(s["out"]) <= 2_000_000 or q <= 50:
            break
        q -= 8
    print("%s %dx%d %.0f KB q%d" % (os.path.basename(s["out"]), out.width, out.height,
                                    os.path.getsize(s["out"]) / 1024, q))


def main():
    with open(sys.argv[1], encoding="utf-8-sig") as fh:
        spec = json.load(fh)
    if isinstance(spec, dict):
        spec = [spec]
    for s in spec:
        if not (os.path.isfile(s["left"]) and os.path.isfile(s["right"])):
            print("SKIP (missing input) %s" % s["out"])
            continue
        build(s)


if __name__ == "__main__":
    main()
