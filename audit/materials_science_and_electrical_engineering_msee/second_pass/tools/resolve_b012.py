"""Resolve the search-grounding redirects for the MSEE B012 registrar lead and
snapshot the public Purdue page (cache only). Prints a short summary."""
import os, re, sys, json, datetime
import requests
from bs4 import BeautifulSoup

UA = {'User-Agent': 'PurdueBlender-research/1.0 (second-pass building model; contact via repo) python-requests'}
CACHE = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee\sources'
os.makedirs(CACHE, exist_ok=True)
REDIRS = [
    'https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEf9DeIwLsGXcD6NrvltGzFQsE9F1r63z7uhEe3Bj63v63E3dPcre-RTdOqvD8nPlhbGpgPacbIOp8oyBVxxvVnLh38n1i_CHlQK43I6-SsMnSr-MFTZO1HQRKfSV9S6lRfqmaxApdhprtoUspMwS3jH_1F3xLTyX5sBQ==',
    'https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGATy_Hpo-qbSgSx8XoAXMSaDF2F4NyadvdKHBz0sJRzvt4uSFcxt42lXfVoBx5Ej0hkmr6AdY_rcIlyy4C2IYzwH6R-I1xLJ3jR8AKMVQSPGgJ9YChlS1PAv_rhrOZqG7gfR5_uL9ORkzDGvSjaygaYv5itnLIrv2u33o=',
]
out = {'retrieved': datetime.datetime.utcnow().isoformat() + 'Z', 'pages': []}
seen = set()
for r in REDIRS:
    try:
        h = requests.get(r, headers=UA, allow_redirects=False, timeout=30)
        loc = h.headers.get('Location')
    except Exception as e:
        print('REDIR_FAIL', e); continue
    print('REDIRECT ->', loc)
    if not loc or loc in seen:
        continue
    seen.add(loc)
    try:
        p = requests.get(loc, headers=UA, timeout=40)
    except Exception as e:
        print('FETCH_FAIL', e); continue
    print('STATUS', p.status_code, 'final', p.url, 'bytes', len(p.content))
    name = 'registrar_' + re.sub(r'[^A-Za-z0-9]+', '_', p.url.split('//', 1)[-1])[:80] + '.html'
    with open(os.path.join(CACHE, name), 'wb') as f:
        f.write(p.content)
    soup = BeautifulSoup(p.text, 'html.parser')
    txt = ' '.join(soup.get_text(' ').split())
    hits = []
    for kw in ['B012', 'Station', 'station', 'tier', 'Tier', 'whiteboard', 'Whiteboard', 'screen', 'Screen', 'left']:
        for m in re.finditer(kw, txt):
            s = txt[max(0, m.start() - 120): m.end() + 160]
            if s not in hits:
                hits.append(s)
    imgs = [i.get('src') for i in soup.find_all('img') if i.get('src')]
    links = [a.get('href') for a in soup.find_all('a') if a.get('href') and ('MSEE' in a.get('href') or 'B012' in a.get('href') or '.pdf' in a.get('href').lower())]
    out['pages'].append({'url': p.url, 'status': p.status_code, 'cache_file': name, 'title': soup.title.string if soup.title else None,
                         'hits': hits[:12], 'imgs': imgs[:30], 'links': links[:30]})
    print('TITLE', soup.title.string if soup.title else None)
    for s in hits[:8]:
        print('HIT:', s[:300])
    print('IMGS', imgs[:15])
    print('LINKS', links[:15])
with open(os.path.join(CACHE, 'registrar_b012_summary.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=1)
print('DONE')
