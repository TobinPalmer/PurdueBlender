"""research_fetch9.py - targeted public-photo search for PSYC faces that have no reference
(east face, south courtyard face, stem east/west/south faces).

Sources (documented public APIs only, rate limited, descriptive UA, no HTML scraping):
  * Nominatim (OSM) search - PSYC / Purdue Bell Tower centroids (1 request per >=1.5 s)
  * Wikimedia Commons API - geosearch on camera (primary) and object (secondary)
    coordinates, category members, file search; imageinfo with author/licence (>=3 s)
  * Openverse API - CC-licensed images (Flickr etc.), metadata + thumbnails (>=1.2 s)
Writes thumbnails, index.json and contact sheets to <cache>/research/fetch9/.
Camera positions are converted to asset-local metres with an equirectangular
approximation anchored on the PSYC footprint centroid (estimate, +-5 m).
"""
import json, math, os, re, sys, time, urllib.request, urllib.parse, urllib.error
from PIL import Image, ImageDraw

CACHE = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences'
OUT = os.path.join(CACHE, 'research', 'fetch9')
TH = os.path.join(OUT, 'thumbs')
UA = 'PurdueBlender-research/1.0 (contact via repo)'
PSYC_LOCAL_CENTROID = (8.35, 7.0)   # area-weighted footprint centroid in asset-local m (estimate)
CAPI = 'https://commons.wikimedia.org/w/api.php'
_last = {}


def get(url, gap, binary=False, tries=3):
    host = urllib.parse.urlparse(url).netloc
    for k in range(tries):
        wait = _last.get(host, 0) + gap - time.time()
        if wait > 0:
            time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                data = r.read()
            _last[host] = time.time()
            return data if binary else json.loads(data.decode('utf-8'))
        except urllib.error.HTTPError as e:
            _last[host] = time.time()
            if e.code in (429, 502, 503, 504) and k < tries - 1:
                time.sleep(25 * (k + 1))
                continue
            print('HTTP', e.code, url[:150])
            return None
        except Exception as e:
            _last[host] = time.time()
            print('ERR', type(e).__name__, str(e)[:80], url[:150])
            if k < tries - 1:
                time.sleep(6)
                continue
            return None


def capi(**p):
    p.update(format='json', formatversion='2')
    return get(CAPI + '?' + urllib.parse.urlencode(p), 3.0) or {}


def nomi(q):
    u = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(dict(q=q, format='jsonv2', limit=5))
    return get(u, 1.6) or []


def main():
    os.makedirs(TH, exist_ok=True)
    log = {'queries': [], 'notes': []}
    # ---- anchor ---------------------------------------------------------
    psyc = None
    for q in ('Psychological Sciences Building, West Lafayette', 'Psychological Sciences Building, Purdue University',
              '703 Third Street, West Lafayette, Indiana'):
        res = nomi(q)
        log['queries'].append({'nominatim': q, 'n': len(res), 'top': [(r.get('display_name', '')[:90], r.get('lat'), r.get('lon'), r.get('category'), r.get('type')) for r in res[:3]]})
        for r in res:
            if 'sycholog' in r.get('display_name', ''):
                psyc = r
                break
        if psyc:
            break
    bell = nomi('Purdue Bell Tower, West Lafayette')
    log['queries'].append({'nominatim': 'Purdue Bell Tower', 'top': [(r.get('display_name', '')[:90], r.get('lat'), r.get('lon')) for r in bell[:3]]})
    if not psyc:
        print('PSYC not found by Nominatim; abort'); json.dump(log, open(os.path.join(OUT, 'index.json'), 'w'), indent=1); return
    LAT0, LON0 = float(psyc['lat']), float(psyc['lon'])
    kx = math.cos(math.radians(LAT0)) * 111320.0
    ky = 111030.0

    def to_local(lat, lon):
        return (PSYC_LOCAL_CENTROID[0] + (lon - LON0) * kx, PSYC_LOCAL_CENTROID[1] + (lat - LAT0) * ky)

    log['psyc_anchor'] = {'lat': LAT0, 'lon': LON0, 'name': psyc.get('display_name'), 'local_centroid_assumed': PSYC_LOCAL_CENTROID}
    if bell:
        log['bell_tower_local'] = to_local(float(bell[0]['lat']), float(bell[0]['lon']))
    print('anchor', LAT0, LON0, 'bell local', log.get('bell_tower_local'))

    # ---- Commons title collection ------------------------------------------
    files = {}

    def add(title, why):
        files.setdefault(title, {'title': title, 'why': []})['why'].append(why)

    r = capi(action='query', list='geosearch', gscoord=f'{LAT0}|{LON0}', gsradius=400, gsnamespace=6, gslimit=500, gsprimary='primary')
    for g in r.get('query', {}).get('geosearch', []):
        add(g['title'], 'geo_cam')
    r = capi(action='query', list='geosearch', gscoord=f'{LAT0}|{LON0}', gsradius=90, gsnamespace=6, gslimit=500, gsprimary='secondary')
    for g in r.get('query', {}).get('geosearch', []):
        add(g['title'], 'geo_obj_at_psyc')
    cats = ['Purdue Bell Tower', 'Psychological Sciences Building (Purdue University)', 'Peirce Hall (Purdue University)',
            'Elliott Hall of Music', 'Purdue Memorial Mall', 'Hovde Hall', 'Stanley Coulter Hall']
    for c in cats:
        r = capi(action='query', list='categorymembers', cmtitle='Category:' + c, cmtype='file|subcat', cmlimit=500)
        mem = r.get('query', {}).get('categorymembers', [])
        log['queries'].append({'cat': c, 'n': len(mem)})
        for m in mem:
            if m.get('ns') == 6:
                add(m['title'], 'cat:' + c)
            elif m.get('ns') == 14 and c == 'Purdue Bell Tower':
                r2 = capi(action='query', list='categorymembers', cmtitle=m['title'], cmtype='file', cmlimit=500)
                for m2 in r2.get('query', {}).get('categorymembers', []):
                    add(m2['title'], 'cat:' + m['title'])
    for q in ('Purdue Bell Tower', 'Psychological Sciences Building Purdue', 'Peirce Hall Purdue', 'Purdue Memorial Mall',
              'Purdue psychology building', 'Purdue University Third Street'):
        r = capi(action='query', list='search', srsearch=q, srnamespace=6, srlimit=100)
        hits = r.get('query', {}).get('search', [])
        log['queries'].append({'search': q, 'n': len(hits)})
        for h in hits:
            add(h['title'], 'search:' + q)
    print('commons titles', len(files))

    # ---- imageinfo + coordinates ---------------------------------------------
    titles = list(files)
    for i in range(0, len(titles), 40):
        chunk = titles[i:i + 40]
        r = capi(action='query', prop='imageinfo|coordinates', titles='|'.join(chunk), iiprop='url|extmetadata|size',
                 iiurlwidth=320, iiextmetadatafilter='Artist|LicenseShortName|DateTimeOriginal|ImageDescription|ObjectName',
                 coprimary='all', colimit='max')
        for p in r.get('query', {}).get('pages', []):
            f = files.get(p.get('title'))
            if f is None:
                continue
            ii = (p.get('imageinfo') or [{}])[0]
            em = ii.get('extmetadata', {})
            f.update(page=ii.get('descriptionurl'), thumb=ii.get('thumburl'), w=ii.get('width'), h=ii.get('height'),
                     author=re.sub('<[^>]+>', '', em.get('Artist', {}).get('value', ''))[:120],
                     license=em.get('LicenseShortName', {}).get('value', ''),
                     date=em.get('DateTimeOriginal', {}).get('value', '')[:40],
                     desc=re.sub('<[^>]+>', '', em.get('ImageDescription', {}).get('value', ''))[:200])
            for c in p.get('coordinates', []) or []:
                key = 'cam' if c.get('primary') else 'obj'
                f[key] = to_local(c['lat'], c['lon'])

    # ---- Openverse -------------------------------------------------------------
    ov = {}
    for q in ('purdue bell tower', 'purdue psychological sciences', 'peirce hall purdue', 'purdue memorial mall',
              'purdue elliott hall of music', 'purdue psychology'):
        for page in (1, 2):
            u = 'https://api.openverse.org/v1/images/?' + urllib.parse.urlencode(dict(q=q, page_size=20, page=page))
            r = get(u, 1.3) or {}
            res = r.get('results', [])
            log['queries'].append({'openverse': q, 'page': page, 'n': len(res)})
            for it in res:
                if it.get('source') == 'wikimedia':
                    continue
                ov.setdefault(it['id'], {'title': it.get('title'), 'why': [], 'page': it.get('foreign_landing_url'), 'thumb': it.get('thumbnail'),
                                          'author': it.get('creator'), 'license': f"{it.get('license')} {it.get('license_version')}",
                                          'source': it.get('source'), 'url': it.get('url'), 'w': it.get('width'), 'h': it.get('height')})['why'].append('ov:' + q)
            if len(res) < 20:
                break
    print('openverse items', len(ov))

    # ---- classify + select ---------------------------------------------------------
    def faces(x, y):
        f = []
        if x > 36 and -15 < y < 45: f.append('E')
        if y < -4 and -3 < x < 70: f.append('S')
        if x > -3 and -45 < y < -3: f.append('stemE')
        if x < -14 and -45 < y < 5: f.append('stemW')
        if y < -25 and -30 < x < 15: f.append('stemS')
        if y > 25: f.append('N')
        if x < -14 and y > -3: f.append('W')
        return f

    cand = []
    for f in files.values():
        f['src'] = 'commons'
        pri = None
        if f.get('obj') and math.dist(f['obj'], PSYC_LOCAL_CENTROID) < 60:
            pri = 0
        if f.get('cam'):
            x, y = f['cam']
            f['dist'] = round(math.dist((x, y), PSYC_LOCAL_CENTROID))
            f['faces'] = faces(x, y)
            if f['dist'] < 320 and set(f['faces']) & {'E', 'S', 'stemE', 'stemW', 'stemS'}:
                pri = min(pri if pri is not None else 9, 1 + f['dist'] / 400.0)
        txt = (f['title'] + ' ' + f.get('desc', '')).lower()
        if re.search(r'psych|peirce|third street|bell tower', txt) and pri is None:
            pri = 2.5
        if pri is not None and f.get('thumb'):
            cand.append((pri, f))
    for k, f in ov.items():
        f['src'] = 'openverse:' + str(f.get('source'))
        f['ov_id'] = k
        cand.append((3.0, f))
    cand.sort(key=lambda t: t[0])
    cand = cand[:176]
    print('candidates', len(cand))
    sel = []
    for n, (pri, f) in enumerate(cand):
        tag = f'C{n:03d}'
        # thumbnail file keyed by URL hash: run 1 reused C###.jpg names from a different ordering
        import hashlib
        path = os.path.join(TH, 'u_' + hashlib.sha1((f.get('thumb') or tag).encode('utf-8')).hexdigest()[:16] + '.jpg')
        if not os.path.exists(path):
            gap = 3.0 if 'wikimedia' in (f.get('thumb') or '') else 1.3
            data = get(f['thumb'], gap, binary=True)
            if not data:
                continue
            try:
                from io import BytesIO
                im = Image.open(BytesIO(data)).convert('RGB')
                im.thumbnail((320, 320))
                im.save(path, quality=85)
            except Exception as e:
                print('IMG ERR', tag, e); continue
        f['tag'] = tag; f['pri'] = round(pri, 3); f['thumb_path'] = path
        sel.append(f)
    # ---- contact sheets ---------------------------------------------------------------
    cw, chh, lab = 320, 240, 30
    for s in range(0, len(sel), 16):
        sheet = Image.new('RGB', (cw * 4, (chh + lab) * 4), (30, 30, 30))
        d = ImageDraw.Draw(sheet)
        for j, f in enumerate(sel[s:s + 16]):
            im = Image.open(f['thumb_path'])
            x0, y0 = (j % 4) * cw, (j // 4) * (chh + lab)
            im.thumbnail((cw, chh))
            sheet.paste(im, (x0 + (cw - im.width) // 2, y0))
            l1 = f"{f['tag']} {f['src'][:18]} d{f.get('dist', '-')} {','.join(f.get('faces', []))[:22]}"
            d.text((x0 + 3, y0 + chh + 2), l1, fill=(255, 255, 0))
            d.text((x0 + 3, y0 + chh + 15), (f.get('title') or '')[5:52], fill=(220, 220, 220))
        sheet.save(os.path.join(OUT, f'sheet_{s // 16:02d}.jpg'), quality=82)
    log['selected'] = sel
    log['all_commons'] = list(files.values())
    json.dump(log, open(os.path.join(OUT, 'index.json'), 'w'), indent=1, default=str)
    summ = [{k: f.get(k) for k in ('tag', 'src', 'dist', 'faces', 'cam', 'obj', 'title', 'license', 'author', 'page', 'why')} for f in sel]
    json.dump(summ, open(os.path.join(OUT, 'selected_summary.json'), 'w'), indent=1, default=str)
    print('FETCH9_OK sheets', (len(sel) + 15) // 16, 'selected', len(sel))


if __name__ == '__main__':
    # run 1 (16:50Z) ended silently after the anchor line; log everything line-buffered to a file
    os.makedirs(OUT, exist_ok=True)
    _logf = open(os.path.join(OUT, 'run.log'), 'w', encoding='utf-8', buffering=1)
    sys.stdout = _logf
    sys.stderr = _logf
    try:
        main()
    except BaseException:
        import traceback
        traceback.print_exc()
        raise
    finally:
        _logf.flush()
