# evaluator.py - lawson_hall r01, PRIMARY review, exterior-only mode (AGENT_BRIEF 1.6 / section 10).
# Sums the awarded points exactly (Fractions, no rounding) and writes result.json next to this file.
# Usage: python evaluator.py   (re-hashes the asset; valid=false if it no longer matches the reviewed SHA)
import os, json, hashlib, datetime
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
ASSET_REL = 'modular/buildings/lawson_hall.blend'
ASSET = os.path.join(WC, *ASSET_REL.split('/'))
REVIEWED_SHA = 'd403c2ca0d69d88a21b8f9228255b28947a4f2c899e916310119d6557a25e23e'
CACHE = 'C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/lawson_hall/review_r01'
# CRITERIA, GATES, FINDINGS, EVIDENCE, REVIEWED_VIEWS, UNCERTAINTIES, INTERIOR, WINDOW_COUNTS,
# SEPARATES, HYGIENE, THRESHOLD_APPROVAL are defined in evaluator_data.py (same folder).
exec(open(os.path.join(HERE, 'evaluator_data.py'), encoding='utf-8').read())


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


crit_out, total = {}, F(0)
for key, c in CRITERIA.items():
    ded = sum((F(d['points']) for d in c['deductions']), F(0))
    awarded = F(c['max']) - ded
    assert awarded >= 0, key
    total += awarded
    crit_out[key] = {'label': c['label'], 'max': float(F(c['max'])), 'awarded': float(awarded),
                     'supported_by': c.get('supported_by', []),
                     'deductions': [{'points': float(F(d['points'])), 'reason': d['reason'],
                                     'evidence': d['evidence'], 'view': d['view']} for d in c['deductions']]}
assert sum((F(c['max']) for c in CRITERIA.values()), F(0)) == 10

now_sha = sha256(ASSET) if os.path.exists(ASSET) else None
valid = (now_sha == REVIEWED_SHA)
score = float(total)
gates_pass = all(g['result'] == 'pass' for g in GATES.values())
accepted = bool(valid and total >= F('9.5') and gates_pass)

result = {
    'building_id': 'lawson_hall',
    'building_name': 'Lawson Computer Science Building (Lawson Hall)',
    'revision': 'r01',
    'asset_path': ASSET_REL,
    'asset_sha256': REVIEWED_SHA,
    'asset_sha256_at_evaluation': now_sha,
    'asset_collection': 'Asset_lawson_hall', 'asset_scene': 'Building_lawson_hall', 'asset_root': 'AssetRoot_lawson_hall',
    'reviewer': 'Independent second-pass visual review agent (Antigravity subagent 11ecfda2-0ddb-477c-95cf-460027ad825c)',
    'reviewed_at': datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
    'review_type': 'primary',
    'review_mode': 'exterior-only (AGENT_BRIEF section 1.6)',
    'score': score,
    'score_exact_fraction': str(total),
    'max_score': 10,
    'criteria': crit_out,
    'evidence': EVIDENCE,
    'reviewed_views': REVIEWED_VIEWS,
    'window_counts': WINDOW_COUNTS,
    'findings': FINDINGS,
    'uncertainties': UNCERTAINTIES,
    'gates': GATES,
    'failed_gates': [k for k, g in GATES.items() if g['result'] != 'pass'],
    'acceptance_threshold': 9.5,
    'threshold_approval': THRESHOLD_APPROVAL,
    'accepted': accepted,
    'interior': INTERIOR,
    'overall_accepted': accepted,
    'valid': valid,
    'what_separates_from_10': SEPARATES,
    'hygiene_notes_unscored': HYGIENE,
}
if not valid:
    result['invalid_reason'] = 'asset SHA-256 at evaluation (%s) differs from the reviewed SHA' % now_sha
with open(os.path.join(HERE, 'result.json'), 'w', encoding='utf-8') as f:
    json.dump(result, f, indent=1, ensure_ascii=False)
print('score', score, '(%s)' % total, 'accepted', accepted, 'valid', valid, 'failed gates', result['failed_gates'])
for k, c in crit_out.items():
    print('  %-28s %.3f / %.1f' % (k, c['awarded'], c['max']))
