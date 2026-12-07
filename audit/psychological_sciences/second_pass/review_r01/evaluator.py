"""Evaluator for the PSYC second-pass primary review r01 (exterior-only mode, brief 1.6).
Sums awarded points UNROUNDED from the criteria data below and writes result.json next to this file.
Usage (from the working copy): python audit/psychological_sciences/second_pass/review_r01/evaluator.py
"""
import hashlib, json, os, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
ASSET_REL = 'modular/buildings/psychological_sciences.blend'
ASSET = os.path.join(WC, ASSET_REL)
EXPECTED_SHA = '3e2648a40998623975a577ac57243449a93e7eb2928f2a05831184567c3c3c28'

from review_data import CRITERIA, GATES, FINDINGS, EVIDENCE, REVIEWED_VIEWS, UNCERTAINTIES, INTERIOR  # noqa: E402

ACCEPTANCE_THRESHOLD = 9.5
THRESHOLD_APPROVAL = ("User (Rossen) /goal instruction, 2026-12-07: 'Follow the guidance of the agent.md file to figure out "
                      "how to grade models ... Don't stop until every Rossen assigned building gets a 10 out of 10, or the "
                      "highest you can make, including the interior.' Target 10/10; the AGENT.md user direction of 2026-11-03 "
                      "sets 9.5/10 as the acceptance bar for this upgrade run; a building that plateaus below 9.5 is finished "
                      "as 'best achievable' (not accepted) per the same instruction.")


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    sha = sha256(ASSET)
    crit = {}
    total = 0.0
    for name, c in CRITERIA.items():
        ded = sum(d['points'] for d in c['deductions'])
        awarded = c['max'] - ded
        if awarded < 0:
            awarded = 0.0
        crit[name] = {'max': c['max'], 'awarded': awarded, 'deductions': c['deductions']}
        if 'supported_max' in c:
            crit[name]['supported_max_note'] = c['supported_max']
        total += awarded
    gates_pass = all(g['pass'] for g in GATES.values())
    accepted = (total >= ACCEPTANCE_THRESHOLD) and gates_pass and sha == EXPECTED_SHA
    res = {
        'building_id': 'psychological_sciences',
        'revision': 'r01',
        'asset_path': ASSET_REL,
        'asset_sha256': sha,
        'expected_sha256': EXPECTED_SHA,
        'reviewer': 'Independent second-pass visual review agent (primary, exterior-only mode)',
        'reviewed_at': datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
        'review_type': 'primary',
        'review_mode': 'exterior-only (AGENT_BRIEF 1.6)',
        'score': total,
        'max_score': 10,
        'criteria': crit,
        'evidence': EVIDENCE,
        'reviewed_views': REVIEWED_VIEWS,
        'findings': FINDINGS,
        'uncertainties': UNCERTAINTIES,
        'gates': GATES,
        'failed_gates': [k for k, g in GATES.items() if not g['pass']],
        'acceptance_threshold': ACCEPTANCE_THRESHOLD,
        'threshold_approval': THRESHOLD_APPROVAL,
        'accepted': accepted,
        'interior': INTERIOR,
        'overall_accepted': accepted,
        'status': 'accepted' if accepted else 'not accepted (best achievable only if the modeler plateaus; see review.md)',
    }
    if sha != EXPECTED_SHA:
        res['valid'] = False
        res['invalid_reason'] = 'asset SHA-256 changed during review'
    with open(os.path.join(HERE, 'result.json'), 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    print('score', total, 'accepted', accepted, 'sha_ok', sha == EXPECTED_SHA, 'failed_gates', res['failed_gates'])


if __name__ == '__main__':
    main()
