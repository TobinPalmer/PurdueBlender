"""List unique URLs found in first-pass Knoy source records (read-only helper)."""
import glob
import io
import json
import re
import sys

files = [
    'audit/batch4_knoy/purdue_campus_knoy_feature189_r23.json',
    'audit/complete_knoy/purdue_archives_item_1125_r22.json',
    'audit/complete_knoy/purdue_archives_item_1126_r22.json',
    'audit/complete_knoy/source_research_r22.md',
] + sorted(glob.glob('audit/complete_knoy/evidence_round1*.json'))
pat = re.compile(r'https?://[^\s"\'<>()\[\]]+')
seen = set()
for f in files:
    try:
        t = io.open(f, encoding='utf-8', errors='replace').read()
    except Exception as e:  # noqa
        print('ERR', f, e)
        continue
    us = [u for u in pat.findall(t) if u not in seen]
    seen.update(us)
    print('==', f, len(t))
    for u in us[:16]:
        print('   ', u[:170])
try:
    d = json.load(open(files[0], encoding='utf-8'))
    print(json.dumps(d, indent=0)[:1400])
except Exception as e:  # noqa
    print('ERR json', e)
