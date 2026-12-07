"""List every MSEE general-assignment classroom on the public Purdue Registrar
location pages and snapshot each room page (and room photos, if any) to the
cache. Cache only; prints a compact summary."""
import os, re, time, json
import requests
from bs4 import BeautifulSoup

UA = {'User-Agent': 'PurdueBlender-research/1.0 (second-pass building model; contact via repo) python-requests'}
CACHE = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee\sources\registrar'
os.makedirs(CACHE, exist_ok=True)
BASE = 'https://www.purdue.edu/registrar/location/west-lafayette/'
rooms = {}
for pg in range(1, 16):
    url = BASE if pg == 1 else BASE + 'page/%d/' % pg
    try:
        r = requests.get(url, headers=UA, timeout=40)
    except Exception as e:
        print('FAIL', url, e); break
    if r.status_code != 200:
        print('STOP', pg, r.status_code); break
    soup = BeautifulSoup(r.text, 'html.parser')
    for a in soup.find_all('a'):
        href = a.get('href') or ''
        t = ' '.join(a.get_text(' ').split())
        if 'msee' in href.lower() or t.upper().startswith('MSEE'):
            # climb to a container that holds the room summary
            box = a
            for _ in range(4):
                if box.parent is not None:
                    box = box.parent
                if len(box.get_text(' ')) > 120:
                    break
            summ = ' '.join(box.get_text(' ').split())[:400]
            key = href or t
            if key not in rooms:
                rooms[key] = {'text': t, 'href': href, 'page': pg, 'summary': summ}
    time.sleep(1.0)
print('MSEE_ENTRIES', len(rooms))
for k, v in rooms.items():
    print('ROOM', v['text'], '|', v['href'], '| p', v['page'])
    print('   ', v['summary'][:300])
# fetch each distinct room page
done = set()
for k, v in rooms.items():
    href = v['href']
    if not href.startswith('http') or href in done:
        continue
    done.add(href)
    time.sleep(1.0)
    try:
        p = requests.get(href, headers=UA, timeout=40)
    except Exception as e:
        print('ROOMFAIL', href, e); continue
    slug = re.sub(r'[^A-Za-z0-9]+', '_', href.rstrip('/').split('/')[-1])[:60]
    with open(os.path.join(CACHE, 'room_%s.html' % slug), 'wb') as f:
        f.write(p.content)
    soup = BeautifulSoup(p.text, 'html.parser')
    main = soup.find('main') or soup
    imgs = []
    for im in main.find_all('img'):
        s = im.get('src') or ''
        ss = im.get('srcset') or ''
        if 'theme' in s or s.endswith('.svg'):
            continue
        best = s
        if ss:
            cands = [c.strip().split(' ')[0] for c in ss.split(',') if c.strip()]
            if cands:
                best = cands[-1]
        imgs.append({'src': best, 'alt': im.get('alt')})
    txt = ' '.join(main.get_text(' ').split())
    print('PAGE', p.status_code, href, 'imgs', len(imgs))
    print('   TEXT', txt[:500])
    for i, im in enumerate(imgs[:6]):
        print('   IMG', im)
        try:
            b = requests.get(im['src'], headers=UA, timeout=60)
            ext = os.path.splitext(im['src'].split('?')[0])[1] or '.jpg'
            fn = os.path.join(CACHE, 'room_%s_img%d%s' % (slug, i, ext))
            with open(fn, 'wb') as f:
                f.write(b.content)
            print('   SAVED', fn, len(b.content))
        except Exception as e:
            print('   IMGFAIL', e)
        time.sleep(1.0)
with open(os.path.join(CACHE, 'msee_rooms.json'), 'w', encoding='utf-8') as f:
    json.dump(rooms, f, indent=1)
print('DONE')
