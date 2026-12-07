"""Contact sheet: python contact_sheet.py <out.jpg> <cols> <tile_w> <img|glob> [...]  (labels = file stems)."""
import glob, os, sys
from PIL import Image, ImageDraw


def main():
    out, cols, tw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    files = []
    for a in sys.argv[4:]:
        files.extend(sorted(glob.glob(a)) if any(c in a for c in '*?[') else [a])
    files = [f for f in files if os.path.exists(f)]
    if not files:
        print('contact_sheet: no images for', out)
        return
    tiles = []
    for f in files:
        im = Image.open(f).convert('RGB')
        h = int(im.height * tw / im.width)
        tiles.append((os.path.splitext(os.path.basename(f))[0], im.resize((tw, h), Image.LANCZOS)))
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    lab = 18
    H = sum(max(t[1].height for t in r) + lab for r in rows)
    sheet = Image.new('RGB', (cols * tw, H), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    y = 0
    for r in rows:
        rh = max(t[1].height for t in r)
        for i, (name, im) in enumerate(r):
            sheet.paste(im, (i * tw, y + lab))
            d.text((i * tw + 4, y + 3), name, fill=(0, 0, 0))
        y += rh + lab
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    sheet.save(out, quality=88)
    print('contact sheet', out, sheet.size, len(tiles), 'images')


if __name__ == '__main__':
    main()
