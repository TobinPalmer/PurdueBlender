"""Extract embedded raster images from a PDF without third-party PDF libraries.

python pdf_images.py <file.pdf> <out_dir> [min_px=200]

Handles DCTDecode (JPEG), JPXDecode (JPEG 2000, if PIL can read it) and plain
FlateDecode RGB/Gray/CMYK images (PNG predictors supported). Writes one file per image
plus index.json (object number, size, filter). Also writes the decompressed text of
every content stream that mentions a search word (argument 4, default 'Hicks') to
text_hits.txt, with simple Tj/TJ string extraction.
"""
import io
import json
import re
import sys
import zlib
from pathlib import Path

from PIL import Image


def num(d, key, default=None):
    m = re.search(rb'/' + key + rb'\s+(\d+)', d)
    return int(m.group(1)) if m else default


def unpredict(raw, w, bpp, rowbytes):
    out = bytearray(); prev = bytearray(rowbytes); i = 0
    while i < len(raw):
        ft = raw[i]; row = bytearray(raw[i + 1:i + 1 + rowbytes]); i += 1 + rowbytes
        if len(row) < rowbytes:
            break
        for x in range(rowbytes):
            a = row[x - bpp] if x >= bpp else 0
            b = prev[x]; c = prev[x - bpp] if x >= bpp else 0
            if ft == 1:
                row[x] = (row[x] + a) & 255
            elif ft == 2:
                row[x] = (row[x] + b) & 255
            elif ft == 3:
                row[x] = (row[x] + (a + b) // 2) & 255
            elif ft == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                row[x] = (row[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        out += row; prev = row
    return bytes(out)


def main():
    pdf, out = Path(sys.argv[1]), Path(sys.argv[2])
    minpx = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    word = (sys.argv[4] if len(sys.argv) > 4 else 'Hicks').encode()
    out.mkdir(parents=True, exist_ok=True)
    data = pdf.read_bytes()
    index = []; texthits = []
    for m in re.finditer(rb'(\d+)\s+0\s+obj', data):
        objn = int(m.group(1))
        s = data.find(b'stream', m.end()); e = data.find(b'endobj', m.end())
        if s < 0 or (0 <= e < s):
            continue
        d = data[m.end():s]
        st = s + 6
        if data[st:st + 2] == b'\r\n':
            st += 2
        elif data[st:st + 1] in (b'\n', b'\r'):
            st += 1
        en = data.find(b'endstream', st)
        raw = data[st:en].rstrip(b'\r\n')
        if b'/Image' in d and b'/Subtype' in d:
            w, h = num(d, rb'Width', 0), num(d, rb'Height', 0)
            if min(w, h) < minpx and max(w, h) < minpx * 2:
                continue
            filt = re.findall(rb'/(DCTDecode|FlateDecode|JPXDecode|CCITTFaxDecode|JBIG2Decode|LZWDecode)', d)
            filt = [f.decode() for f in filt]
            name = None
            try:
                if 'DCTDecode' in filt:
                    if 'FlateDecode' in filt:
                        raw = zlib.decompress(raw)
                    im = Image.open(io.BytesIO(raw))
                    if im.mode == 'CMYK':
                        if b'/Decode' in d:
                            im = Image.eval(im, lambda v: 255 - v)
                        im = im.convert('RGB')
                    name = 'obj%05d_%dx%d.jpg' % (objn, w, h)
                    im.convert('RGB').save(out / name, quality=90)
                elif 'JPXDecode' in filt:
                    im = Image.open(io.BytesIO(raw)).convert('RGB')
                    name = 'obj%05d_%dx%d.jpg' % (objn, w, h)
                    im.save(out / name, quality=90)
                elif filt == ['FlateDecode']:
                    bpc = num(d, rb'BitsPerComponent', 8)
                    if bpc != 8:
                        raise ValueError('bpc %s' % bpc)
                    if b'/DeviceRGB' in d:
                        mode, nc = 'RGB', 3
                    elif b'/DeviceGray' in d:
                        mode, nc = 'L', 1
                    elif b'/DeviceCMYK' in d:
                        mode, nc = 'CMYK', 4
                    elif b'/ICCBased' in d or b'/Indexed' not in d:
                        mode, nc = 'RGB', 3
                    else:
                        raise ValueError('indexed')
                    buf = zlib.decompress(raw)
                    pred = num(d, rb'Predictor', 1)
                    if pred and pred >= 10:
                        buf = unpredict(buf, w, nc, w * nc)
                    if len(buf) < w * h * nc:
                        if len(buf) == w * h:
                            mode, nc = 'L', 1
                        else:
                            raise ValueError('short buffer %d vs %d' % (len(buf), w * h * nc))
                    im = Image.frombytes(mode, (w, h), buf[:w * h * nc]).convert('RGB')
                    name = 'obj%05d_%dx%d.jpg' % (objn, w, h)
                    im.save(out / name, quality=90)
            except Exception as ex:  # keep going
                index.append({'obj': objn, 'w': w, 'h': h, 'filters': filt, 'error': str(ex)[:120]})
                continue
            if name:
                index.append({'obj': objn, 'w': w, 'h': h, 'filters': filt, 'file': name, 'offset': m.start()})
        elif b'/FlateDecode' in d and b'/Image' not in d:
            try:
                txt = zlib.decompress(raw)
            except Exception:
                continue
            if word in txt or word.lower() in txt or word.upper() in txt:
                strs = re.findall(rb'\(((?:\\.|[^\\)])*)\)', txt)
                texthits.append('--- obj %d (%d bytes): %s' % (objn, len(txt), b' '.join(strs)[:4000].decode('latin-1')))
    (out / 'index.json').write_text(json.dumps(index, indent=1))
    (out / 'text_hits.txt').write_text('\n'.join(texthits), encoding='utf-8')
    ok = [i for i in index if 'file' in i]
    print('images written', len(ok), 'errors', len(index) - len(ok), 'text hits', len(texthits))


if __name__ == '__main__':
    main()
