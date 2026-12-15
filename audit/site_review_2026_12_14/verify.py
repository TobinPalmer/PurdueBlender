"""Validate saved site evidence and local LFS content using standard Python."""
import csv
import hashlib
import json
from pathlib import Path
from statistics import mean

folder = Path(__file__).resolve().parent
root = folder.parents[1]
gallery = root / 'finished_site/regrade_2026_12_14'


def read(name):
    return json.loads((folder / name).read_bytes())


results = read('results.json')
groups = results['groups']
checks = read('checks.json')
geo = read('geometry.json')
assert geo['detail_pass']['placements_checked'] == 90
for name, digest in geo['detail_pass']['render_sha256'].items():
    assert hashlib.sha256((gallery / 'detail_pass' / name).read_bytes()).hexdigest() == digest, name
assert len(groups) == 29 and len(checks) == 21
assert geo['master']['missing'] == 0 and len(geo['master']['modules']) == 18
assert geo['after']['modules_present'] == 18
assert not geo['after']['pairwise_precinct_overlaps']
assert not geo['after']['precincts_with_boundary_overshoot']
for key, group in groups.items():
    path = root / group['file']
    assert hashlib.sha256(path.read_bytes()).hexdigest() == group['sha256'], path
    assert (gallery / (key + '.jpg')).is_file(), key
    if 'prior_site_review' in group:
        assert (gallery / 'detail_pass' / (key + '.jpg')).is_file(), key
        assert group['prior_site_review']['sha256'] != group['sha256'], key
    if 'criteria' in group:
        points = group['criteria']
        assert len(points) == 6 and round(sum(points), 2) == group['score']
        assert all(0 <= v <= cap for v, cap in zip(points, [2, 2.5, 2, 1.5, 1, 1]))
    if key in checks:
        audit = checks[key]
        assert audit['asset_sha256'] == group['sha256'] and audit['passed'], key
        assert all(audit['gates'].values()) and not audit['errors'], key

roads = geo['roads']
for key, stats in roads.items():
    assert stats['bad'] == stats['steep'] == 0, key
with (folder / 'ways.csv').open(encoding='utf8', newline='') as stream:
    rows = list(csv.DictReader(stream))
assert len(rows) == len({r['osm_way'] for r in rows}) == 1506
assert {r['corridor'] for r in rows} == set(roads)
assert all(0 <= int(r['within_15cm']) <= int(r['samples']) for r in rows)
assert sum(int(r['samples']) for r in rows) == 80448
assert sum(int(r['within_15cm']) for r in rows) == 78683
sets = dict(overall=groups, roads=roads, modules=checks,
            precincts=[k for k in groups if k.startswith('precinct_')],
            libraries=[k for k in groups if k.endswith('_library')],
            terrain=['campus_terrain'], landmarks=['landmarks'],
            artwork=set(groups) - set(checks) - {'landmarks'})
categories = ('roads', 'precincts', 'terrain', 'libraries', 'landmarks', 'artwork')
members = [key for category in categories for key in sets[category]]
assert sorted(members) == sorted(groups), 'Expected one category per group'
for label, keys in sets.items():
    score = round(mean(groups[k]['score'] for k in keys), 6)
    assert score == results['averages'][label], label
    if label in categories:
        assert mean(groups[k]['score'] for k in keys) > 9, label
    print(label, len(keys), score)

# Verify continuity with the prior placement snapshot without altering its report.
snapshot = read('../master_above_9/results.json')
master = root / 'purdue_campus_master.blend'
assert hashlib.sha256(master.read_bytes()).hexdigest() == snapshot['master_sha256']
revisions = {groups[k]['file']: groups[k] for k in ('Faith', 'Class')}
assert len(snapshot['buildings']) == 90
for record in snapshot['buildings']:
    asset = record['asset']
    expected = record['asset_sha256']
    if asset in revisions:
        assert revisions[asset]['previous_sha256'] == expected
        expected = revisions[asset]['sha256']
    assert hashlib.sha256((root / asset).read_bytes()).hexdigest() == expected, asset
print('Verified master and 90 placement library hashes')
