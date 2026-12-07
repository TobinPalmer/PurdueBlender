"""Query the public KartaView (OpenStreetCam) API v2 (documented at kartaview.org, no key for reads; imagery CC BY-SA 4.0)
for street-level photos around MSEE, place each camera in the F'' frame and flag views of the NE face and the end walls.

Usage: python kartaview_near.py <cache_out_dir>
"""
import json, math, os, sys, time
import numpy as np, requests
from PIL import Image, ImageDraw

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
UA = {'User-Agent': 'PurdueBlender-MSEE-research/1.0 (Rossen second-pass building model) python-requests'}
PTS = [(-86.9121634, 40.4290144, 55.4, 9.9), (-86.912456, 40.4287521, 62.2, -27.7), (-86.9136853, 40.4296054, -76.7, -48.2),
       (-86.912936, 40.4295895, -35.2, -0.3), (-86.9125614, 40.4294715, -5.0, 15.9), (-86.9124018, 40.4290909, 36.1, -0.4),
       (-86.912879, 40.4296372, -36.3, 6.8), (-86.9123071, 40.4291381, 37.1, 9.2), (-86.9130175, 40.4297671, -54.8, 6.8)]
A = np.array([[p[0], p[1], 1.0] for p in PTS])
cx, *_ = np.linalg.lstsq(A, np.array([p[2] for p in PTS]), rcond=None)
cy, *_ = np.linalg.lstsq(A, np.array([p[3] for p in PTS]), rcond=None)
M = np.array([[cx[0], cx[1]], [cy[0], cy[1]]]); T = np.array([cx[2], cy[2]]); Mi = np.linalg.inv(M)
AX, BXv = (0.63204, -0.77481), (0.77237, 0.63501)
fpp = lambda lon, lat: tuple(M @ np.array([lon, lat]) + T)
geo = lambda x, y: tuple(Mi @ (np.array([x, y]) - T))     # -> lon, lat


def faces_seen(x, y, hd, sphere):
    out = []
    d = None
    if hd is not None and not sphere:
        e, n = math.sin(math.radians(hd)), math.cos(math.radians(hd)); d = (e * AX[0] + n * AX[1], e * BXv[0] + n * BXv[1])
    for name, cond, samples in (('NE', y > 17.34, [(t, 17.34) for t in np.linspace(-37.5, 37.5, 9)]),
                                ('SW', y < -17.34, [(t, -17.34) for t in np.linspace(-37.5, 37.5, 9)]),
                                ('SE', x > 37.5, [(37.5, t) for t in np.linspace(-17.3, 17.3, 5)]),
                                ('NW', x < -37.5, [(-37.5, t) for t in np.linspace(-17.3, 17.3, 5)])):
        if not cond:
            continue
        if d is None:
            out.append(name + ('*' if sphere else '?')); continue
        for sx, sy in samples:
            vx, vy = sx - x, sy - y; L = math.hypot(vx, vy)
            if L > 1 and (vx * d[0] + vy * d[1]) / L > math.cos(math.radians(38)):
                out.append(name); break
    return out


photos, raw_first = {}, None
for tag, (x, y) in {'NE_mid': (0, 40), 'NE_nw': (-30, 40), 'NE_se': (30, 40), 'corner_n': (-55, 40), 'corner_e': (55, 40),
                    'SE_end': (62, 0), 'NW_end': (-62, 0)}.items():
    lon, lat = geo(x, y)
    try:
        r = requests.get('https://api.openstreetcam.org/2.0/photo/', params={'lat': '%.7f' % lat, 'lng': '%.7f' % lon, 'radius': 45,
                         'itemsPerPage': 200}, headers=UA, timeout=60)
        js = r.json()
    except Exception as e:
        print(tag, 'request failed', e); continue
    data = (js.get('result') or {}).get('data') or []
    print(tag, 'status', r.status_code, (js.get('status') or {}).get('apiMessage', ''), 'n=', len(data))
    for p in data:
        raw_first = raw_first or p
        photos[p.get('id')] = p
    time.sleep(1.0)
if raw_first:
    print('KEYS', sorted(raw_first.keys()))
rows = []
for pid, p in photos.items():
    try:
        lat, lon = float(p.get('lat')), float(p.get('lng'))
    except Exception:
        continue
    hd = p.get('heading'); hd = float(hd) if hd not in (None, '', 'null') else None
    sphere = str(p.get('projection', '')).upper().startswith('SPH') or str(p.get('fieldOfView', '')) == '360'
    x, y = fpp(lon, lat)
    rows.append({'id': pid, 'lat': lat, 'lon': lon, 'Xpp': round(x, 1), 'Yp': round(y, 1), 'heading': hd, 'sphere': sphere,
                 'date': p.get('shotDate') or p.get('dateAdded'), 'seq': p.get('sequenceId'), 'idx': p.get('sequenceIndex'),
                 'faces': faces_seen(x, y, hd, sphere),
                 'th': p.get('fileurlLTh') or p.get('fileurlTh') or p.get('fileurlProc') or p.get('fileurl'),
                 'proc': p.get('fileurlProc') or p.get('fileurl')})
json.dump({'rows': rows, 'raw_first': raw_first}, open(os.path.join(OUT, 'kartaview_hits.json'), 'w'), indent=1, default=str)
seqs = sorted({(r['seq'], str(r['date'])[:10]) for r in rows}, key=str)
print('photos', len(rows), 'sequences', seqs[:30])
want = [r for r in rows if any(f[:2] in ('NE', 'SE', 'NW') for f in r['faces'])]
want.sort(key=lambda r: (str(r['date']), r['seq'] or 0, r['idx'] or 0))
print('candidates', len(want))
for r in want[:60]:
    print(json.dumps({k: r[k] for k in ('id', 'Xpp', 'Yp', 'heading', 'sphere', 'date', 'seq', 'idx', 'faces')}, default=str))
pick = want[::max(1, len(want) // 32)][:32]
tiles = []
for k, r in enumerate(pick):
    if not r['th']:
        continue
    url = r['th'] if str(r['th']).startswith('http') else 'https://' + str(r['th']).lstrip('/')
    fn = os.path.join(OUT, 'kv_%02d_%s.jpg' % (k, r['id']))
    try:
        if not os.path.isfile(fn):
            open(fn, 'wb').write(requests.get(url, headers=UA, timeout=60).content); time.sleep(0.4)
        im = Image.open(fn).convert('RGB')
    except Exception as e:
        print('thumb fail', r['id'], url[:90], e); continue
    im.thumbnail((400, 300)); c = Image.new('RGB', (400, 322), 'white'); c.paste(im, (0, 22))
    ImageDraw.Draw(c).text((3, 3), '%02d id%s (%.0f,%.0f) h%s %s %s' % (k, r['id'], r['Xpp'], r['Yp'], r['heading'], ','.join(r['faces']),
                                                                    str(r['date'])[:10]), fill='black')
    tiles.append(c)
if tiles:
    cols = 4; n = (len(tiles) + cols - 1) // cols
    sh = Image.new('RGB', (400 * cols, 322 * n), 'white')
    for i, t in enumerate(tiles):
        sh.paste(t, ((i % cols) * 400, (i // cols) * 322))
    sh.save(os.path.join(OUT, 'contact_kartaview.jpg'), quality=85); print('SHEET', sh.size)
