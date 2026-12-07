"""Find geotagged Wikimedia Commons photos near MSEE (MediaWiki GeoData API), place each camera in the F'' frame
and flag the ones that can see the NE face or the SE / NW end walls. Thumbnails + contact sheet go to the cache.

Usage: python commons_geo.py <cache_out_dir> [radius_m]
"""
import json, math, os, re, sys, time
import numpy as np, requests
from PIL import Image, ImageDraw

OUT = sys.argv[1]; RAD = int(sys.argv[2]) if len(sys.argv) > 2 else 320
os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'PurdueBlender-MSEE-research/1.0 (Rossen second-pass building model; contact via repo) python-requests'}
API = 'https://commons.wikimedia.org/w/api.php'
# GIS accessible-entry points (reference_index GIS_ACCESSIBLE_ENTRIES): lon, lat -> X'', Y'
PTS = [(-86.9121634, 40.4290144, 55.4, 9.9), (-86.912456, 40.4287521, 62.2, -27.7), (-86.9136853, 40.4296054, -76.7, -48.2),
       (-86.912936, 40.4295895, -35.2, -0.3), (-86.9125614, 40.4294715, -5.0, 15.9), (-86.9124018, 40.4290909, 36.1, -0.4),
       (-86.912879, 40.4296372, -36.3, 6.8), (-86.9123071, 40.4291381, 37.1, 9.2), (-86.9130175, 40.4297671, -54.8, 6.8)]
A = np.array([[p[0], p[1], 1.0] for p in PTS]); BX = np.array([p[2] for p in PTS]); BY = np.array([p[3] for p in PTS])
cx, *_ = np.linalg.lstsq(A, BX, rcond=None); cy, *_ = np.linalg.lstsq(A, BY, rcond=None)
res = np.hypot(A @ cx - BX, A @ cy - BY)
print('affine fit residual max %.2f m' % res.max())
AX, BXv = (0.63204, -0.77481), (0.77237, 0.63501)      # F'' axes in local (E, N)


def fpp(lon, lat):
    v = np.array([lon, lat, 1.0]); return float(v @ cx), float(v @ cy)


def faces_seen(x, y, hd):
    """Faces of the 75.0 x 34.67 rectangle whose outward side the camera is on and which fall inside +-40 deg of heading."""
    out = []
    if hd is None:
        d = None
    else:
        e, n = math.sin(math.radians(hd)), math.cos(math.radians(hd)); d = (e * AX[0] + n * AX[1], e * BXv[0] + n * BXv[1])
    for name, cond, samples in (('NE', y > 17.34, [(t, 17.34) for t in np.linspace(-37.5, 37.5, 9)]),
                                ('SW', y < -17.34, [(t, -17.34) for t in np.linspace(-37.5, 37.5, 9)]),
                                ('SE', x > 37.5, [(37.5, t) for t in np.linspace(-17.3, 17.3, 5)]),
                                ('NW', x < -37.5, [(-37.5, t) for t in np.linspace(-17.3, 17.3, 5)])):
        if not cond:
            continue
        if d is None:
            out.append(name + '?'); continue
        for sx, sy in samples:
            vx, vy = sx - x, sy - y; L = math.hypot(vx, vy)
            if L > 1 and (vx * d[0] + vy * d[1]) / L > math.cos(math.radians(40)):
                out.append(name); break
    return out


r = requests.get(API, params={'action': 'query', 'list': 'geosearch', 'gscoord': '40.42934|-86.91267', 'gsradius': RAD,
                              'gsnamespace': 6, 'gslimit': 500, 'format': 'json'}, headers=UA, timeout=60).json()
hits = r.get('query', {}).get('geosearch', [])
print('geosearch hits', len(hits))
titles = [h['title'] for h in hits]
info = {}
for i in range(0, len(titles), 40):
    chunk = titles[i:i + 40]
    q = requests.get(API, params={'action': 'query', 'titles': '|'.join(chunk), 'prop': 'imageinfo|revisions', 'iiprop': 'url|extmetadata|size',
                                  'iiurlwidth': 640, 'rvprop': 'content', 'rvslots': 'main', 'format': 'json'}, headers=UA, timeout=90).json()
    for p in q.get('query', {}).get('pages', {}).values():
        info[p['title']] = p
    time.sleep(1.0)
rows = []
for h in hits:
    p = info.get(h['title'], {})
    txt = ''
    try:
        txt = p['revisions'][0]['slots']['main']['*']
    except Exception:
        pass
    m = re.search(r'\{\{\s*(?:Location|Camera location)[^}]*?heading\s*:\s*([0-9.]+|[NSEW]{1,3})', txt, re.I)
    hd = None
    if m:
        val = m.group(1).upper()
        comp = {'N': 0, 'NNE': 22.5, 'NE': 45, 'ENE': 67.5, 'E': 90, 'ESE': 112.5, 'SE': 135, 'SSE': 157.5, 'S': 180, 'SSW': 202.5,
                'SW': 225, 'WSW': 247.5, 'W': 270, 'WNW': 292.5, 'NW': 315, 'NNW': 337.5}
        hd = comp.get(val) if val in comp else float(val)
    ii = (p.get('imageinfo') or [{}])[0]; em = ii.get('extmetadata', {})
    g = lambda k: re.sub('<[^>]+>', '', str(em.get(k, {}).get('value', '')))[:80]
    x, y = fpp(h['lon'], h['lat'])
    fs = faces_seen(x, y, hd)
    rows.append({'title': h['title'], 'lat': h['lat'], 'lon': h['lon'], 'Xpp': round(x, 1), 'Yp': round(y, 1), 'heading': hd, 'faces': fs,
                 'thumb': ii.get('thumburl'), 'url': ii.get('descriptionurl'), 'artist': g('Artist'), 'license': g('LicenseShortName'),
                 'date': g('DateTimeOriginal'), 'desc': g('ImageDescription'), 'size': (ii.get('width'), ii.get('height'))})
json.dump(rows, open(os.path.join(OUT, 'commons_geo_hits.json'), 'w'), indent=1)
want = [r for r in rows if any(f.rstrip('?') in ('NE', 'SE', 'NW') for f in r['faces'])]
print('candidates (NE/SE/NW possibly visible):', len(want))
for r in sorted(want, key=lambda r: r['title']):
    print(json.dumps({k: r[k] for k in ('title', 'Xpp', 'Yp', 'heading', 'faces', 'license', 'date', 'artist')}, ensure_ascii=False))
others = [r for r in rows if r not in want]
print('others:', len(others), '| e.g.', [o['title'][5:60] for o in others[:25]])
tiles = []
for k, r in enumerate(sorted(want, key=lambda r: r['title'])[:36]):
    if not r['thumb']:
        continue
    fn = os.path.join(OUT, 'thumb_%02d.jpg' % k)
    if not os.path.isfile(fn):
        try:
            b = requests.get(r['thumb'], headers=UA, timeout=60).content; open(fn, 'wb').write(b); time.sleep(0.7)
        except Exception as e:
            print('thumb fail', r['title'], e); continue
    try:
        im = Image.open(fn).convert('RGB')
    except Exception as e:
        print('bad thumb', fn, e); continue
    im.thumbnail((400, 300)); c = Image.new('RGB', (400, 322), 'white'); c.paste(im, (0, 22))
    ImageDraw.Draw(c).text((3, 3), '%02d %s %s h=%s' % (k, r['title'][5:40], ','.join(r['faces']), r['heading']), fill='black')
    tiles.append(c)
if tiles:
    cols = 4; rows_n = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (400 * cols, 322 * rows_n), 'white')
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * 400, (i // cols) * 322))
    sheet.save(os.path.join(OUT, 'contact_commons_geo.jpg'), quality=85); print('SHEET', sheet.size)
