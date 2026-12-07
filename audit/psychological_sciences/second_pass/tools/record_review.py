"""Verify a reviewer's result.json and record it in status.json (brief section 7 step 6).

usage: python record_review.py <review_folder_name> <type primary|confirmation> <reviewer_conversation_id> <phase>
Run from the working copy root.
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

SP = Path('audit/psychological_sciences/second_pass')
folder, rtype, conv, phase = sys.argv[1:5]
res_path = SP / folder / 'result.json'
res = json.loads(res_path.read_text(encoding='utf-8'))
status_path = SP / 'status.json'
st = json.loads(status_path.read_text(encoding='utf-8'))

crit = res.get('criteria', {})
items = crit.values() if isinstance(crit, dict) else crit
awarded = [float(c.get('awarded', 0)) for c in items]
total = sum(awarded)
score = float(res['score'])
print('result.json:', res_path)
print('revision', res.get('revision'), 'sha', res.get('asset_sha256'))
print('score', score, 'sum of awards', round(total, 6), 'match', abs(total - score) < 1e-6)


def gate_ok(v):
    if isinstance(v, dict):
        v = v.get('result', v.get('status', v.get('pass')))
    if isinstance(v, bool):
        return v
    return str(v).lower() in ('pass', 'passed', 'true')


gates = res.get('gates', {})
if isinstance(gates, list):
    gates = {g.get('gate', g.get('name', str(i))): g for i, g in enumerate(gates)}
gstate = {k: gate_ok(v) for k, v in gates.items()}
print('gates', gstate)
gates_passed = all(gstate.values()) and len(gstate) >= 7
sha_ok = res.get('asset_sha256') == st['current_asset_sha256']
print('sha matches status current_asset_sha256:', sha_ok, '| accepted', res.get('accepted'),
      '| valid', res.get('valid', True), '| interior', (res.get('interior') or {}).get('presence'))
if not sha_ok:
    raise SystemExit('SHA mismatch: not recorded')

entry = {
    'review': folder, 'revision': res.get('revision'), 'asset_sha256': res.get('asset_sha256'),
    'score': score, 'interior_score': None, 'accepted': bool(res.get('accepted')), 'interior_accepted': None,
    'gates_passed': gates_passed, 'type': rtype, 'reviewer_conversation_id': conv,
    'result': str(res_path).replace('\\', '/'),
}
st['reviews'] = [r for r in st.get('reviews', []) if r.get('review') != folder] + [entry]
scores = [r['score'] for r in st['reviews'] if r.get('score') is not None]
st['best_score'] = max(scores) if scores else None
st['best_interior_score'] = None
st['phase'] = phase
st['updated_at'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
status_path.write_text(json.dumps(st, indent=2) + '\n', encoding='utf-8')
print('RECORDED', json.dumps(entry))
