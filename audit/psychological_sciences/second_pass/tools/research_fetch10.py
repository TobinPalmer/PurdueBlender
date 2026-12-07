# research_fetch10.py: Purdue Events (Localist API v2, public read endpoints documented at
# developer.localist.com) place photos of PSYC and its neighbours (Peirce Hall, Bell Tower, ...).
# Lists all places, keeps those within MAX_DIST m of the PSYC anchor, downloads their place
# photos to the cache, makes labelled contact sheets and writes a summary JSON to the WC.
import json, math, os, sys, time, traceback, urllib.request, urllib.parse

WC = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30'
CACHE = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences\research\fetch10'
OUT = os.path.join(WC, r'audit\psychological_sciences\second_pass\research\fetch10_summary.json')
API = 'https://events.purdue.edu/api/2/'
UA = 'PurdueBlender-research/1.0 (Purdue campus model second-pass audit; low-rate, public API)'
LAT0, LON0 = 40.4269542, -86.9149791  # PSYC anchor (Nominatim), approx. local origin
MAX_DIST = 320.0
os.makedirs(CACHE, exist_ok=True)
LOG = open(os.path.join(CACHE, 'run.log'), 'w', encoding='utf-8', buffering=1)


def log(*a):
    s = ' '.join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + '\n')


_last = [0.0]


def get(url, binary=False):
    wait = 1.3 - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.time()
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': '*/*'})
    with urllib.request.urlopen(req, timeout=40) as r:
        data = r.read()
        return (data if binary else json.loads(data.decode('utf-8'))), r.status


def local_xy(lat, lon):
    x = (lon - LON0) * math.cos(math.radians(LAT0)) * 111320.0
    y = (lat - LAT0) * 110574.0
    return x, y


def main():
    summary = {'retrieved': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'api': API, 'method':
               'Localist API v2 GET places (pp=100, all pages) then place photo_url download',
               'places_total': 0, 'near': [], 'errors': {}}
    # prior-work check: did earlier research already use Localist for PSYC?
    prior = []
    for root in [os.path.join(WC, r'audit\psychological_sciences\second_pass'),
                 os.path.join(WC, r'research\second_pass\buildings\psychological_sciences')]:
        for dp, dn, fn in os.walk(root):
            for f in fn:
                if f.endswith(('.json', '.md', '.txt', '.py')) and 'fetch10' not in f:
                    p = os.path.join(dp, f)
                    try:
                        t = open(p, encoding='utf-8', errors='ignore').read().lower()
                    except OSError as e:
                        summary['errors'][p] = repr(e)
                        continue
                    if 'localist' in t or 'events.purdue.edu' in t:
                        prior.append(os.path.relpath(p, WC))
    summary['prior_mentions'] = prior
    log('prior mentions:', prior)
    places, page, total = [], 1, 1
    while page <= total and page <= 40:
        url = API + 'places?' + urllib.parse.urlencode({'pp': 100, 'page': page})
        try:
            d, st = get(url)
        except Exception as e:  # recorded, not hidden
            summary['errors'][url] = repr(e)
            log('ERR', url, repr(e))
            break
        for it in d.get('places', []):
            places.append(it.get('place', it))
        total = int(d.get('page', {}).get('total', 1) or 1)
        log('page', page, 'of', total, 'n', len(places))
        page += 1
    summary['places_total'] = len(places)
    near = []
    for p in places:
        g = p.get('geo') or {}
        try:
            lat, lon = float(g.get('latitude')), float(g.get('longitude'))
        except (TypeError, ValueError):
            continue
        x, y = local_xy(lat, lon)
        dist = math.hypot(x, y)
        name = p.get('name', '')
        if dist <= MAX_DIST or any(k in name.lower() for k in ('psych', 'peirce', 'bell tower')):
            near.append({'id': p.get('id'), 'name': name, 'urlname': p.get('urlname'),
                         'localist_url': p.get('localist_url'), 'address': g.get('street'),
                         'lat': lat, 'lon': lon, 'local_xy_m': [round(x, 1), round(y, 1)],
                         'dist_m': round(dist, 1), 'photo_url': p.get('photo_url'),
                         'photo_id': p.get('photo_id')})
    near.sort(key=lambda r: r['dist_m'])
    log('near places:', len(near))
    for r in near:
        pu = r.get('photo_url') or ''
        if not pu or 'placeholder' in pu or 'default' in pu.split('/')[-1]:
            r['photo_file'] = None
            log('no photo', r['dist_m'], r['name'])
            continue
        fn = os.path.join(CACHE, 'p%s.jpg' % r['id'])
        try:
            data, st = get(pu, binary=True)
            open(fn, 'wb').write(data)
            r['photo_file'] = fn
            r['photo_bytes'] = len(data)
        except Exception as e:
            summary['errors'][pu] = repr(e)
            r['photo_file'] = None
            log('ERR photo', pu, repr(e))
            continue
        if r.get('photo_id'):
            try:
                pd, st = get(API + 'photos/%s' % r['photo_id'])
                ph = pd.get('photo', pd)
                r['photo_meta'] = {k: ph.get(k) for k in ('caption', 'credit', 'width', 'height', 'created_at', 'updated_at') if k in ph}
            except Exception as e:
                summary['errors'][API + 'photos/%s' % r['photo_id']] = repr(e)
        log('photo', r['dist_m'], r['name'], r.get('photo_bytes'), r.get('photo_meta'))
    summary['near'] = near
    sheets = make_sheets([r for r in near if r.get('photo_file')])
    summary['sheets'] = sheets
    json.dump(summary, open(OUT, 'w', encoding='utf-8'), indent=1)
    log('FETCH10_OK places', len(places), 'near', len(near), 'photos',
        sum(1 for r in near if r.get('photo_file')), 'sheets', len(sheets), 'errors', len(summary['errors']))


def make_sheets(rows):
    from PIL import Image, ImageDraw
    out, per, tw, th = [], 9, 420, 300
    for s in range(0, len(rows), per):
        chunk = rows[s:s + per]
        sheet = Image.new('RGB', (3 * tw, ((len(chunk) + 2) // 3) * (th + 30)), 'white')
        dr = ImageDraw.Draw(sheet)
        for i, r in enumerate(chunk):
            im = Image.open(r['photo_file']).convert('RGB')
            r['photo_px'] = list(im.size)
            im.thumbnail((tw - 6, th - 6))
            cx, cy = (i % 3) * tw, (i // 3) * (th + 30)
            sheet.paste(im, (cx + 3, cy + 3))
            dr.text((cx + 4, cy + th + 4), ('%s %dm %s' % (r['id'], r['dist_m'], r['name']))[:60], fill='black')
        fn = os.path.join(CACHE, 'sheet_%02d.jpg' % (s // per))
        sheet.save(fn, quality=88)
        out.append(fn)
    return out


if __name__ == '__main__':
    try:
        main()
    except Exception:
        log(traceback.format_exc())
        raise
