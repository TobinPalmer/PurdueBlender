"""Post-job verification for one revision (read-only except the cache byte copy).
usage: python post_job_check.py <rev> [--copy]
Checks: official asset SHA-256 + size (< 25 MB), <rev>/fresh_open_<rev>.json gates and SHA agreement,
<rev>/inspect_<rev>.json counts (objects, parents, materials without image nodes), official 13-view set,
matched views listed in <rev>/cams.json, interior_status cutaways for <rev>. With --copy, byte-copies the
asset to cache/<id>/assets/<rev>_<sha12>.blend (verified by re-hashing). Exit 1 if any check fails."""
import hashlib
import json
import os
import shutil
import sys

BID = 'massing_ralph_bettye_bailey_hall_406c4db'
HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(SP, '..', '..', '..'))
ASSET = os.path.join(REPO, 'modular', 'buildings', BID + '.blend')
CACHE = os.path.abspath(os.path.join(REPO, '..', 'cache', BID, 'assets'))
VIEWS = ['north', 'south', 'east', 'west', 'northeast', 'northwest', 'southeast', 'southwest', 'roof',
         'eye_south', 'eye_north', 'eye_east', 'eye_west']


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


rev = sys.argv[1]
d = os.path.join(SP, rev)
bad = []
s, n = sha(ASSET), os.path.getsize(ASSET)
print('asset sha256 %s size %d bytes (%.2f MB)' % (s, n, n / 1e6))
if n >= 25e6:
    bad.append('asset >= 25 MB')
fo = json.load(open(os.path.join(d, 'fresh_open_%s.json' % rev)))
for k in ('scene_present', 'collection_present', 'root_present', 'root_is_identity'):
    if fo.get(k) is not True:
        bad.append('fresh_open %s = %r' % (k, fo.get(k)))
for k in ('linked_libraries', 'external_images', 'objects_without_material'):
    if fo.get(k):
        bad.append('fresh_open %s = %r' % (k, fo.get(k)))
if fo.get('asset_sha256') != s:
    bad.append('fresh_open sha %s != current asset sha' % fo.get('asset_sha256'))
print('fresh_open: objects %s meshes %s bounds %s' % (fo.get('object_count'), fo.get('mesh_count'), fo.get('world_bounds')))
ins = json.load(open(os.path.join(d, 'inspect_%s.json' % rev)))
if ins.get('sha256') != s:
    bad.append('inspect sha %s != current asset sha' % ins.get('sha256'))
objs = ins['objects']
orphans = [o['name'] for o in objs if o['name'] != 'AssetRoot' and o.get('parent') != 'AssetRoot']
if orphans:
    bad.append('objects not parented to AssetRoot: %s' % orphans)
imgmats = [m['name'] for m in ins['materials'] if m.get('image_nodes')]
if imgmats or ins.get('images') or ins.get('libraries'):
    bad.append('images/libraries present: %s %s %s' % (imgmats, ins.get('images'), ins.get('libraries')))
print('inspect: %d objects, %d materials, collections %s' % (len(objs), len(ins['materials']), ins['collections']))
missing = [v for v in VIEWS if not os.path.isfile(os.path.join(d, v + '.png'))]
if missing:
    bad.append('official views missing: %s' % missing)
cams = json.load(open(os.path.join(d, 'cams.json')))['cams']
mm = [c['id'] for c in cams if not os.path.isfile(os.path.join(d, 'matched', c['id'] + '.png'))]
if mm:
    bad.append('matched views missing: %s' % mm)
cut = [f for f in os.listdir(os.path.join(SP, 'interior_status')) if f.startswith(rev)]
if not cut:
    bad.append('no interior_status cutaways for %s' % rev)
print('official views %d/13, matched %d/%d, cutaways %s' % (13 - len(missing), len(cams) - len(mm), len(cams), cut))
if '--copy' in sys.argv and not bad:
    dst = os.path.join(CACHE, '%s_%s.blend' % (rev, s[:12]))
    if not os.path.isfile(dst):
        shutil.copyfile(ASSET, dst)
    if sha(dst) != s:
        bad.append('cache copy hash mismatch: %s' % dst)
    else:
        print('cache copy ok:', dst)
print('RESULT', 'FAIL' if bad else 'OK')
for b in bad:
    print('  -', b)
sys.exit(1 if bad else 0)
