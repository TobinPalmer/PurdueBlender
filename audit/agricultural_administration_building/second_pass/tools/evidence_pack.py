"""Copy modeler diagnostic crops into second_pass/<rev>/evidence/ as labelled JPEGs (diagnostic, not renders).

usage: python evidence_pack.py <out_dir> <src.png>=<name>=<caption> [...]
Each image gets a dark banner: 'DIAGNOSTIC crop (not a render): <caption>'.  Writes index.json next to the images.
"""
import json
import os
import sys

from PIL import Image, ImageDraw


def main(argv):
    out = argv[0]
    os.makedirs(out, exist_ok=True)
    index = []
    for item in argv[1:]:
        src, name, cap = item.split('=', 2)
        im = Image.open(src).convert('RGB')
        if max(im.size) > 1600:
            s = 1600.0 / max(im.size)
            im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        band = 22
        canvas = Image.new('RGB', (im.width, im.height + band), (16, 16, 16))
        canvas.paste(im, (0, band))
        ImageDraw.Draw(canvas).text((6, 5), 'DIAGNOSTIC crop (not a render): ' + cap, fill=(255, 220, 90))
        dst = os.path.join(out, name + '.jpg')
        canvas.save(dst, quality=88)
        index.append({'file': name + '.jpg', 'source_crop': os.path.basename(src), 'caption': cap,
                      'size': list(canvas.size)})
        print(dst, canvas.size)
    with open(os.path.join(out, 'index.json'), 'w', encoding='utf-8') as fh:
        json.dump({'note': 'Modeler diagnostic crops of research reference photos (pixel grids are source-image '
                           'coordinates). Diagnostic only; not renders, not review evidence of the model.',
                   'images': index}, fh, indent=1)


if __name__ == '__main__':
    main(sys.argv[1:])
