"""One-off provenance probe for I03 (FRNY second pass). Plain Python; read-only except printing.
Lists the cache photo/research folders, matches the committed I03 snapshot to its cache original,
searches cached HTML for the dedication story URL and resolves the search_web redirect for that story."""
import os, re, sys, hashlib
import requests
from PIL import Image

BID = 'massing_forney_hall_of_chemical_engineering_frny_d94ba3a'
HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
CACHE = os.path.abspath(os.path.join(WC, '..', 'cache', BID))
SRC = os.path.join(WC, 'audit', BID, 'second_pass', 'sources')
UA = {'User-Agent': 'PurdueBlender-research/1.0 (Purdue campus model second pass; provenance check)'}
REDIRECT = sys.argv[1] if len(sys.argv) > 1 else None


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def isize(p):
    try:
        with Image.open(p) as im:
            return im.size
    except Exception:
        return None


i03 = [f for f in os.listdir(SRC) if f.startswith('I03')]
ref = {}
for f in i03:
    p = os.path.join(SRC, f)
    ref[f] = (sha(p), isize(p))
    print('I03 snapshot', f, os.path.getsize(p), ref[f])
for sub in ('photos/interior', 'photos', 'research'):
    d = os.path.join(CACHE, sub)
    if not os.path.isdir(d):
        print('missing', d); continue
    for f in sorted(os.listdir(d)):
        p = os.path.join(d, f)
        if os.path.isdir(p):
            print(sub, f + '/', len(os.listdir(p))); continue
        line = '%s %s %d' % (sub, f, os.path.getsize(p))
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
            s, z = sha(p), isize(p)
            line += ' %s %s' % (z, s[:12])
            if any(s == v[0] or z == v[1] for v in ref.values()):
                line += '  <== I03 candidate (sha %s)' % s
        print(line)
        if f.lower().endswith(('.html', '.htm', '.txt', '.json')):
            try:
                t = open(p, 'r', encoding='utf-8', errors='ignore').read()
            except Exception:
                continue
            if re.search(r'Henson|dedicat|Separations Area', t, re.I):
                urls = sorted(set(re.findall(r'https?://[^\s"\'<>)]+', t)))
                hits = [u for u in urls if re.search(r'dedicat|li-family|separation|henson|/news/', u, re.I)]
                print('   mentions Henson/dedication; candidate urls:', hits[:15])
if REDIRECT and REDIRECT != '-':
    try:
        r = requests.get(REDIRECT, headers=UA, allow_redirects=True, timeout=40)
        print('REDIRECT ->', r.status_code, r.url)
        m = re.search(r'<title>(.*?)</title>', r.text, re.I | re.S)
        print('title:', (m.group(1).strip() if m else None))
        imgs = re.findall(r'<img[^>]+src="([^"]+)"', r.text, re.I)
        print('imgs:', [i for i in imgs if not i.endswith('.svg')][:30])
        for k in ('og:image', 'twitter:image'):
            m = re.search(r'<meta[^>]+(?:property|name)="%s"[^>]+content="([^"]+)"' % k, r.text, re.I)
            print(k, m.group(1) if m else None)
    except Exception as e:
        print('redirect failed', e)
FETCH = sys.argv[2:]
if FETCH:
    out = os.path.join(CACHE, 'photos', 'news')
    os.makedirs(out, exist_ok=True)
    for u in FETCH:
        try:
            r = requests.get(u, headers=UA, timeout=40)
            p = os.path.join(out, u.rstrip('/').split('/')[-1])
            with open(p, 'wb') as f:
                f.write(r.content)
            s, z = sha(p), isize(p)
            print('FETCH', r.status_code, u, os.path.getsize(p), z, s, ' <== I03 match' if any(s == v[0] for v in ref.values()) else '')
        except Exception as e:
            print('fetch failed', u, e)
