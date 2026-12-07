"""Search Wikimedia Commons (MediaWiki API) for Forney Hall files; print metadata; optionally download thumbs.

usage: python commons_probe.py search "<query>" [more queries...]
       python commons_probe.py get "File:Name.jpg" [...]   (saves 2000 px thumbs to cache/<id>/photos/commons/)
"""
import json
import sys
from pathlib import Path

import requests

ID = 'massing_forney_hall_of_chemical_engineering_frny_d94ba3a'
CACHE = Path(r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache') / ID / 'photos' / 'commons'
API = 'https://commons.wikimedia.org/w/api.php'
S = requests.Session()
S.headers['User-Agent'] = 'PurdueBlender-second-pass-research/1.0 (campus model research; contact: repo owner)'


def info(titles, width=2000):
    r = S.get(API, params={'action': 'query', 'format': 'json', 'titles': '|'.join(titles), 'prop': 'imageinfo',
                           'iiprop': 'url|user|size|extmetadata|timestamp', 'iiurlwidth': width}, timeout=60)
    out = []
    for p in r.json().get('query', {}).get('pages', {}).values():
        ii = (p.get('imageinfo') or [{}])[0]
        em = ii.get('extmetadata', {})
        g = lambda k: (em.get(k, {}).get('value') or '')[:220].replace('\n', ' ')
        out.append({'title': p.get('title'), 'size': (ii.get('width'), ii.get('height')), 'user': ii.get('user'),
                    'date': g('DateTimeOriginal'), 'license': g('LicenseShortName'), 'artist': g('Artist'),
                    'desc': g('ImageDescription'), 'gps': (g('GPSLatitude'), g('GPSLongitude')),
                    'url': ii.get('url'), 'thumb': ii.get('thumburl'), 'page': ii.get('descriptionurl')})
    return out


def search(q):
    r = S.get(API, params={'action': 'query', 'format': 'json', 'list': 'search', 'srnamespace': 6, 'srlimit': 40,
                           'srsearch': q}, timeout=60)
    return [h['title'] for h in r.json().get('query', {}).get('search', [])]


if __name__ == '__main__':
    mode, args = sys.argv[1], sys.argv[2:]
    if mode == 'search':
        seen = []
        for q in args:
            for t in search(q):
                if t not in seen and t.lower().rsplit('.', 1)[-1] in ('jpg', 'jpeg', 'png', 'tif', 'tiff', 'webp'):
                    seen.append(t)
        print(len(seen), 'files')
        for i in range(0, len(seen), 20):
            for rec in info(seen[i:i + 20]):
                print(json.dumps({k: rec[k] for k in ('title', 'size', 'date', 'license', 'artist', 'desc', 'gps')}, ensure_ascii=False))
    elif mode == 'cat':
        for c in args:
            r = S.get(API, params={'action': 'query', 'format': 'json', 'list': 'categorymembers', 'cmtitle': c,
                                   'cmlimit': 200}, timeout=60).json()
            for m in r.get('query', {}).get('categorymembers', []):
                print(c, '|', m['ns'], '|', m['title'])
    elif mode == 'sheet':
        import io
        import time
        from PIL import Image, ImageDraw
        CACHE.mkdir(parents=True, exist_ok=True)
        big = bool(args) and args[0] == '--big'
        if big:
            args = args[1:]
        recs = []
        for i in range(0, len(args), 20):
            recs += info(args[i:i + 20], width=1200 if big else 480)
        tw, th, cols = (800, 520, 2) if big else (400, 300, 4)
        rows = (len(recs) + cols - 1) // cols
        sheet = Image.new('RGB', (cols * tw, rows * (th + 28)), 'white')
        d = ImageDraw.Draw(sheet)
        for k, rec in enumerate(recs):
            x, y = (k % cols) * tw, (k // cols) * (th + 28)
            print(k, json.dumps({kk: rec[kk] for kk in ('title', 'size', 'date', 'license', 'artist', 'gps')}, ensure_ascii=False))
            if not rec.get('thumb'):
                continue
            for _ in range(3):
                rr = S.get(rec['thumb'], timeout=120)
                if rr.status_code == 200:
                    break
                time.sleep(5)
            try:
                im = Image.open(io.BytesIO(rr.content)).convert('RGB')
            except Exception as e:
                print('  fail', rr.status_code, e)
                continue
            im.thumbnail((tw - 6, th - 6))
            sheet.paste(im, (x + 3, y + 3))
            d.text((x + 4, y + th + 4), '%d %s' % (k, rec['title'][5:60]), fill='black')
        out = CACHE / ('commons_candidates_big.jpg' if big else 'commons_candidates.jpg')
        sheet.save(out, quality=85)
        print('sheet', out, sheet.size)
    elif mode == 'get':
        CACHE.mkdir(parents=True, exist_ok=True)
        for rec in info(args):
            print(json.dumps(rec, ensure_ascii=False))
            if rec.get('thumb'):
                fn = CACHE / rec['title'].split(':', 1)[1].replace(' ', '_')
                b = S.get(rec['thumb'], timeout=120).content
                fn.write_bytes(b)
                print('saved', fn, len(b))
