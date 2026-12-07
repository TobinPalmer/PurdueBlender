"""Contact sheets for every JPEG/PNG in a folder (chunked).

python sheet_dir.py <dir> <out_prefix> [cols=8] [thumb_w=190] [per_sheet=56]
Writes <out_prefix>_01.jpg, _02.jpg, ... with file names as captions.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw


def main():
    src, pre = Path(sys.argv[1]), sys.argv[2]
    cols = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    tw = int(sys.argv[4]) if len(sys.argv) > 4 else 190
    per = int(sys.argv[5]) if len(sys.argv) > 5 else 56
    files = sorted([p for p in src.iterdir() if p.suffix.lower() in ('.jpg', '.png')])
    th = int(tw * 0.75)
    for k in range(0, len(files), per):
        chunk = files[k:k + per]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * tw, rows * (th + 14)), (255, 255, 255))
        d = ImageDraw.Draw(sheet)
        for i, p in enumerate(chunk):
            try:
                im = Image.open(p).convert('RGB')
            except Exception:
                continue
            im.thumbnail((tw - 4, th - 2))
            x, y = (i % cols) * tw, (i // cols) * (th + 14)
            sheet.paste(im, (x + 2, y))
            d.text((x + 2, y + th), p.stem[:30], fill=(0, 0, 0))
        out = Path('%s_%02d.jpg' % (pre, k // per + 1))
        out.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out, quality=85)
        print('wrote', out, len(chunk))


if __name__ == '__main__':
    main()
