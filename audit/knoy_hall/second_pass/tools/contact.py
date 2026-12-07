"""Labelled contact sheet (PIL), max 1600 px wide.

    python contact.py OUT.jpg [--cols N] [--width W] IMG_OR_DIR [IMG_OR_DIR ...]

Directories expand to their *.png / *.jpg files (sorted by name).
"""
import os
import sys

from PIL import Image, ImageDraw

RS = getattr(Image, "Resampling", Image)


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    out = argv[0]
    cols, width, items = 3, 1600, []
    i = 1
    while i < len(argv):
        a = argv[i]
        if a == "--cols":
            cols = int(argv[i + 1])
            i += 2
            continue
        if a == "--width":
            width = min(1600, int(argv[i + 1]))
            i += 2
            continue
        if os.path.isdir(a):
            items += sorted(os.path.join(a, f) for f in os.listdir(a)
                            if f.lower().endswith((".png", ".jpg", ".jpeg")))
        elif os.path.exists(a):
            items.append(a)
        else:
            print("missing:", a)
        i += 1
    if not items:
        print("no images")
        return 1
    cols = max(1, min(cols, len(items)))
    cw = width // cols
    thumbs = []
    for p in items:
        im = Image.open(p).convert("RGB")
        h = max(1, int(round(im.height * cw / float(im.width))))
        thumbs.append((os.path.splitext(os.path.basename(p))[0], im.resize((cw, h), RS.LANCZOS)))
    rows = (len(thumbs) + cols - 1) // cols
    lab = 16
    rh = [max(t[1].height for t in thumbs[r * cols:(r + 1) * cols]) + lab for r in range(rows)]
    sheet = Image.new("RGB", (cw * cols, sum(rh)), (28, 28, 28))
    d = ImageDraw.Draw(sheet)
    y = 0
    for r in range(rows):
        for c, (name, im) in enumerate(thumbs[r * cols:(r + 1) * cols]):
            sheet.paste(im, (c * cw, y + lab))
            d.text((c * cw + 4, y + 2), name[:70], fill=(255, 230, 0))
        y += rh[r]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sheet.save(out, quality=88)
    print("wrote", out, sheet.size, len(thumbs))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
