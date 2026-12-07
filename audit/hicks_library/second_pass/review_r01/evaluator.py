# evaluator.py - hicks_library r01, PRIMARY review, exterior-only mode (AGENT_BRIEF 1.6 / section 10).
# Sums the awarded points exactly (Fractions, no rounding) and writes result.json next to this file.
# Usage: python evaluator.py   (re-hashes the asset; valid=false if it no longer matches the reviewed SHA)
import os, json, hashlib, datetime
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
ASSET_REL = 'modular/buildings/hicks_library.blend'
ASSET = os.path.join(WC, *ASSET_REL.split('/'))
REVIEWED_SHA = 'c8fefc15785e5308c9db92a72a73533572d97f37cb05df5b62541c0220d2faa8'
CACHE = 'C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/cache/hicks_library/review_r01'
exec(open(os.path.join(HERE, 'evaluator_data.py'), encoding='utf-8').read())  # CRITERIA, GATES, FINDINGS, ... (same folder)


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
                     'citations': c['citations'],
                     'deductions': [{'points': float(F(d['points'])), 'reason': d['reason'], 'evidence': d['evidence'],
                                     'view': d['view']} for d in c['deductions']]}
assert F(sum((F(c['max']) for c in CRITERIA.values()), F(0))) == 10

now_sha = sha256(ASSET) if os.path.exists(ASSET) else None
valid = (now_sha == REVIEWED_SHA)
score = float(total)
gates_pass = all(g['result'] == 'pass' for g in GATES.values())
accepted = bool(valid and total >= F('9.5') and gates_pass)

result = {
    'building_id': 'hicks_library',
    'building_name': 'Hicks Undergraduate Library',
    'revision': 'r01',
    'asset_path': ASSET_REL,
    'asset_sha256': REVIEWED_SHA,
    'asset_sha256_at_evaluation': now_sha,
    'asset_commit': 'd738235df9907ba7311005d0eb8ecd280524ee3d (branch second-pass-rossen-next30)',
    'reviewer': 'Independent second-pass visual review agent (Antigravity subagent 1206cd2b-db37-4104-b1ff-9618bd8c5a19)',
    'reviewed_at': datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
    'review_type': 'primary',
    'review_mode': 'exterior-only (AGENT_BRIEF section 1.6)',
    'score': score,
    'score_exact_fraction': str(total),
    'max_score': 10,
    'criteria': crit_out,
    'evidence': EVIDENCE,
    'reviewed_views': REVIEWED_VIEWS,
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
    print('  %-28s %.2f / %.1f' % (k, c['awarded'], c['max']))
