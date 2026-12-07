"""PSYC research fetch 8 (exterior-only): Physical Facilities travel-notice PDFs for PSYC (Wayback),
embedded-image / text extraction (no PDF renderer available), plus zoom crops of w004.

Outputs: cache/psychological_sciences/research/fetch8/*, cache/.../work/zoom/*,
         audit/psychological_sciences/second_pass/research/fetch8_summary.json
"""
import json
import re
import time
import zlib
from pathlib import Path

import requests
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
CACHE = Path(r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences')
OUT = CACHE / 'research' / 'fetch8'
ZOOM = CACHE / 'work' / 'zoom'
OUT.mkdir(parents=True, exist_ok=True)
ZOOM.mkdir(parents=True, exist_ok=True)
UA = {'User-Agent': 'PurdueBlenderSecondPass/1.0 (non-commercial Purdue campus 3D model research; '
                    'reference discovery for one building; python-requests)'}
S = requests.Session()
S.headers.update(UA)
summ = {'retrieved': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'cdx': {}, 'pdfs': [], 'zoom': [], 'errors': {}}
last = [0.0]


def get(url, **kw):
    dt = time.time() - last[0]
    if dt < 1.5:
        time.sleep(1.5 - dt)
    last[0] = time.time()
    for k in range(3):
        try:
            r = S.get(url, timeout=60, **kw)
            if r.status_code in (429, 503, 504):
                time.sleep(8 * (k + 1))
                continue
            return r
        except Exception as e:  # noqa: BLE001
            summ['errors'][url] = repr(e)
            time.sleep(5)
    return None


rows = []
for pref in ('www.purdue.edu/physicalfacilities/travel/pdf/', 'www.purdue.edu/physicalfacilities/construction/pdf/',
             'www.purdue.edu/physicalfacilities/travel/'):
    r = get('http://web.archive.org/cdx/search/cdx', params={
        'url': pref, 'matchType': 'prefix', 'output': 'json', 'collapse': 'urlkey', 'limit': '5000',
        'filter': ['statuscode:200', 'original:.*(?i)(psyc|psych|peirce|bell).*']})
    st = r.status_code if r is not None else None
    data = []
    if r is not None and r.status_code == 200 and r.text.strip():
        try:
            data = r.json()[1:]
        except Exception as e:  # noqa: BLE001
            summ['errors']['cdx ' + pref] = repr(e)
    summ['cdx'][pref] = {'status': st, 'n': len(data), 'rows': [[d[1], d[2], d[3]] for d in data[:60]]}
    rows += [(d[1], d[2], d[3]) for d in data]

seen = set()
for ts, orig, mime in rows:
    if orig in seen or 'pdf' not in (mime + orig).lower():
        continue
    seen.add(orig)
    if len(seen) > 12:
        break
    r = get(f'http://web.archive.org/web/{ts}id_/{orig}')
    rec = {'ts': ts, 'url': orig, 'status': r.status_code if r is not None else None}
    if r is None or r.status_code != 200:
        summ['pdfs'].append(rec)
        continue
    stem = re.sub(r'[^A-Za-z0-9]+', '_', orig.rsplit('/', 1)[-1])[:60]
    pdf = OUT / f'{stem}_{ts}.pdf'
    pdf.write_bytes(r.content)
    rec.update(file=str(pdf), bytes=len(r.content), images=[], text=[])
    b = r.content
    # embedded JPEG streams
    for k, m in enumerate(re.finditer(rb'/DCTDecode', b)):
        s0 = b.find(b'stream', m.end())
        if s0 < 0:
            continue
        s0 = b.find(b'\xff\xd8', s0)
        e0 = b.find(b'endstream', s0)
        if s0 < 0 or e0 < 0:
            continue
        jp = OUT / f'{stem}_{ts}_img{k:02d}.jpg'
        jp.write_bytes(b[s0:e0].rstrip(b'\r\n'))
        try:
            with Image.open(jp) as im:
                rec['images'].append({'file': str(jp), 'size': im.size})
        except Exception as e:  # noqa: BLE001
            rec['images'].append({'file': str(jp), 'error': repr(e)})
    # flate text streams (text operators only)
    txt = []
    for m in re.finditer(rb'stream\r?\n', b):
        e0 = b.find(b'endstream', m.end())
        try:
            d = zlib.decompress(b[m.end():e0])
        except Exception:  # noqa: BLE001
            continue
        for t in re.findall(rb'\(((?:[^()\\]|\\.)*)\)\s*Tj|\[((?:[^\]])*)\]\s*TJ', d):
            s = (t[0] or b''.join(re.findall(rb'\(((?:[^()\\]|\\.)*)\)', t[1]))).decode('latin-1', 'replace')
            if s.strip():
                txt.append(s)
    rec['text'] = txt[:200]
    (OUT / f'{stem}_{ts}_text.txt').write_text('\n'.join(txt), encoding='utf-8')
    summ['pdfs'].append(rec)

# zoom crops of w004 (Building2.jpg, 400x188 native): far end and upper middle
src = CACHE / 'research' / 'fetch7' / 'k7_002.jpg'
if not src.exists():
    src = REPO / 'audit' / 'psychological_sciences' / 'second_pass' / 'sources' / 'wayback_2001_psych_dept_building2_w004.jpg'
with Image.open(src) as im:
    im = im.convert('RGB')
    W, H = im.size
    for nm, box, z in (('w004_farend_x8', (0.55, 0.0, 0.80, 0.70), 8), ('w004_middle_x6', (0.30, 0.0, 0.70, 0.75), 6)):
        bx = (int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H))
        c = im.crop(bx)
        c = c.resize((c.width * z, c.height * z), Image.LANCZOS)
        p = ZOOM / f'{nm}.jpg'
        c.save(p, quality=90)
        summ['zoom'].append({'file': str(p), 'src': str(src), 'box_px': bx, 'zoom': z})

dst = REPO / 'audit' / 'psychological_sciences' / 'second_pass' / 'research' / 'fetch8_summary.json'
dst.write_text(json.dumps(summ, indent=1), encoding='utf-8')
print(json.dumps({'cdx': {k: (v['status'], v['n']) for k, v in summ['cdx'].items()},
                  'pdfs': [(p['url'].rsplit('/', 1)[-1], p.get('status'), len(p.get('images', [])),
                            len(p.get('text', []))) for p in summ['pdfs']],
                  'zoom': [z['file'] for z in summ['zoom']], 'errors': summ['errors']}, indent=0))
