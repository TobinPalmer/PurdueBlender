#!/usr/bin/env python3
"""Evaluator for the PRIMARY independent second-pass visual review of
massing_union_club_hotel_0d22460 (Union Club Hotel), revision r01.

Review mode: exterior-only (AGENT_BRIEF 1.6). The exterior is scored with the
official rubric; the interior is recorded as an unscored presence note.

The hand-written review data lives in eval_criteria.py (criteria/deductions)
and eval_findings.py (findings, gates, uncertainties, evidence, views).
This script sums the awarded points (unrounded), re-hashes the asset and
writes result.json next to itself.

Usage:  python evaluator.py
"""
import datetime
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import eval_criteria as C  # noqa: E402
import eval_findings as F  # noqa: E402

WC = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
BUILDING_ID = 'massing_union_club_hotel_0d22460'
REVISION = 'r01'
ASSET_REL = 'modular/buildings/massing_union_club_hotel_0d22460.blend'
EXPECTED_SHA = '38af9560ffef6ab9321268c17716687a01b5d3dffa2fa9e8ed5892b188e1e885'
ACCEPTANCE_THRESHOLD = 9.5
THRESHOLD_APPROVAL = (
    "User (Rossen) /goal instruction, 2026-12-07: 'Follow the guidance of the "
    "agent.md file to figure out how to grade models ... Don't stop until every "
    "Rossen assigned building gets a 10 out of 10, or the highest you can make, "
    "including the interior.' Target 10/10; the AGENT.md user direction of "
    "2026-11-03 sets 9.5/10 as the acceptance bar for this upgrade run; a "
    "building that plateaus below 9.5 is finished as 'best achievable' (not "
    "accepted) per the same instruction.")
RUBRIC_MAX = {
    'windows_and_openings': 3.0,
    'signature_architecture': 2.5,
    'proportions_massing_roof': 2.0,
    'materials_and_colour': 1.5,
    'consistency_across_views': 1.0,
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def build_criteria():
    out = {}
    total = 0.0
    for key, mx in RUBRIC_MAX.items():
        c = C.CRITERIA[key]
        if abs(c['max'] - mx) > 1e-9:
            raise SystemExit('rubric max mismatch for %s' % key)
        for d in c['deductions']:
            for f in ('points', 'reason', 'evidence', 'view'):
                if f not in d:
                    raise SystemExit('deduction in %s lacks %s' % (key, f))
        lost = sum(float(d['points']) for d in c['deductions'])
        awarded = max(0.0, mx - lost)
        out[key] = {
            'max': mx,
            'awarded': awarded,
            'deductions': c['deductions'],
            'supported_by': c.get('supported_by', ''),
            'what_separates_from_max': c.get('to_max', ''),
        }
        total += awarded
    return out, total


def main():
    asset = os.path.join(WC, ASSET_REL)
    sha_now = sha256(asset)
    valid = sha_now == EXPECTED_SHA
    criteria, score = build_criteria()
    gates = F.GATES
    for name in ('identity', 'reference_coverage',
                 'no_unresolved_material_discrepancy', 'reopen', 'collection',
                 'portability', 'no_footprint_regression'):
        if gates.get(name, {}).get('result') not in ('pass', 'fail'):
            raise SystemExit('gate %s missing or not pass/fail' % name)
    failed = sorted(k for k, g in gates.items() if g['result'] != 'pass')
    accepted = bool(valid and score >= ACCEPTANCE_THRESHOLD and not failed)
    interior = dict(F.INTERIOR)
    interior['scored'] = False
    result = {
        'building_id': BUILDING_ID,
        'revision': REVISION,
        'asset_path': ASSET_REL,
        'asset_sha256': sha_now,
        'expected_sha256': EXPECTED_SHA,
        'valid': valid,
        'reviewer': 'Independent second-pass visual review agent (primary)',
        'reviewed_at': datetime.datetime.now(datetime.timezone.utc)
        .replace(microsecond=0).isoformat().replace('+00:00', 'Z'),
        'review_type': 'primary',
        'review_mode': 'exterior-only (AGENT_BRIEF 1.6)',
        'score': score,
        'score_display': round(score, 2),
        'max_score': 10,
        'criteria': criteria,
        'evidence': F.EVIDENCE,
        'reviewed_views': F.REVIEWED_VIEWS,
        'window_counts': F.WINDOW_COUNTS,
        'findings': F.FINDINGS,
        'uncertainties': F.UNCERTAINTIES,
        'gates': gates,
        'failed_gates': failed,
        'acceptance_threshold': ACCEPTANCE_THRESHOLD,
        'threshold_approval': THRESHOLD_APPROVAL,
        'accepted': accepted,
        'interior': interior,
        'overall_accepted': accepted,
        'notes': F.NOTES,
    }
    if not valid:
        result['validity_note'] = ('Asset SHA-256 changed during the review '
                                   '(now %s); this result is not valid.' % sha_now)
    out = os.path.join(HERE, 'result.json')
    with open(out, 'w', encoding='utf-8') as fh:
        json.dump(result, fh, indent=2, ensure_ascii=False)
    print('score=%.4f accepted=%s valid=%s failed_gates=%s -> %s'
          % (score, accepted, valid, failed, out))


if __name__ == '__main__':
    main()
