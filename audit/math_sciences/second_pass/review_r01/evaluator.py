"""Independent second-pass exterior evaluator for math_sciences r01 (primary review, exterior-only mode).

Reads the reviewer's criterion deductions, findings and manual gate decisions from scores_input.json
(same folder), recomputes the automated gates from the reviewer's own fresh-open inspection of an
unsaved cache copy (reopen_inspection_review.json, copied here from the reviewer's Blender run) and
the manifest, sums the awarded points WITHOUT rounding and writes result.json.

awarded(criterion) = max - sum(deduction points)  (never below 0)
score = sum(awarded)              (unrounded)
accepted = score >= acceptance_threshold and every gate == "pass"

Run from anywhere:  python evaluator.py
"""
import datetime
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
BUILDING = 'math_sciences'
REVISION = 'r01'
ASSET_REL = 'modular/buildings/math_sciences.blend'
EXPECTED_SHA = '604fd8fde85ff247fceafd373f29cf74bb493bf40f1da2fca6e84abe5e292a77'
COLLECTION = 'Asset_math_sciences'
ROOT_OBJ = 'AssetRoot_math_sciences'
TOL = 0.05  # m, bounds tolerance


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def load(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return json.load(f)


def manifest_bounds():
    with open(os.path.join(ROOT, 'modular', 'manifest.json'), encoding='utf-8') as f:
        man = json.load(f)
    entry = None
    for it in man.get('assets', []):
        if isinstance(it, dict) and it.get('id') == BUILDING:
            entry = it
            break
    if entry is None:
        return None
    lb = entry['local_bounds_m']  # per-axis pairs [[xmin, xmax], [ymin, ymax], [zmin, zmax]]
    return [[lb[0][0], lb[1][0], lb[2][0]], [lb[0][1], lb[1][1], lb[2][1]]]


def auto_gates(insp, inp):
    g = {}
    copy_ok = insp.get('sha256_copy') == EXPECTED_SHA
    g['reopen'] = {
        'status': 'pass' if (copy_ok and insp.get('collection_present') and insp.get('objects_total', 0) > 0) else 'fail',
        'evidence': 'Reviewer fresh open (run_blender, Blender 5.2.3, factory startup) of the unsaved cache copy '
                    'cache/math_sciences/review_r01/math_sciences_r01_copy.blend: copy SHA %s (%s expected); scenes %s; '
                    '%d objects in %s; type counts %s; evaluated polygons %s. The copy was never saved.' % (
                        insp.get('sha256_copy'), 'matches' if copy_ok else 'DOES NOT MATCH', insp.get('scenes'),
                        insp.get('objects_total', 0), COLLECTION, insp.get('type_counts'), insp.get('evaluated_polys'))}
    coll_ok = bool(insp.get('collection_present') and insp.get('root_present') and insp.get('root_identity')
                   and insp.get('root_in_collection') and insp.get('objects_not_under_root_count', 1) == 0
                   and insp.get('root_parent') is None)
    g['collection'] = {
        'status': 'pass' if coll_ok else 'fail',
        'evidence': '%s present=%s; %s present=%s, in collection=%s, parent=%s, matrix_world identity=%s; objects not under '
                    'the root: %s; collection linked in scene=%s. Objects in the scene outside the asset collection (not '
                    'exported): %d listed, e.g. %s' % (
                        COLLECTION, insp.get('collection_present'), ROOT_OBJ, insp.get('root_present'),
                        insp.get('root_in_collection'), insp.get('root_parent'), insp.get('root_identity'),
                        insp.get('objects_not_under_root_count'), insp.get('collection_linked_in_scene'),
                        len(insp.get('scene_objects_outside_collection', [])),
                        insp.get('scene_objects_outside_collection', [])[:3])}
    port_ok = (not insp.get('libraries')) and (not insp.get('external_images')) and (not insp.get('linked_ids')) \
        and (not insp.get('fonts_external')) and (not insp.get('sounds')) and (not insp.get('cache_files')) \
        and (not insp.get('volumes'))
    g['portability'] = {
        'status': 'pass' if port_ok else 'fail',
        'evidence': 'libraries=%s; linked ids=%s; images=%d (external unpacked=%s); external fonts=%s; sounds=%s; '
                    'cache files=%s; volumes=%s' % (
                        insp.get('libraries'), insp.get('linked_ids'), len(insp.get('images', [])),
                        insp.get('external_images'), insp.get('fonts_external'), insp.get('sounds'),
                        insp.get('cache_files'), insp.get('volumes'))}
    mb = manifest_bounds()
    bmin, bmax = insp.get('bounds_all_min'), insp.get('bounds_all_max')
    vmin, vmax = insp.get('bounds_render_visible_min'), insp.get('bounds_render_visible_max')
    fp = inp.get('footprint_check', {})
    within = covers = None
    if mb and bmin and bmax:
        within = all(bmin[i] >= mb[0][i] - TOL and bmax[i] <= mb[1][i] + TOL for i in range(2))
        # structural footprint must still reach the verified GIS ring extents (no shrinkage)
        ring = fp.get('gis_ring_bounds_xy')
        if ring:
            covers = (vmin[0] <= ring[0] + TOL and vmin[1] <= ring[1] + TOL and vmax[0] >= ring[2] - TOL
                      and vmax[1] >= ring[3] - TOL)
    fp_ok = bool(within) and bool(covers) and fp.get('visual_overlay_ok', False)
    g['no_footprint_regression'] = {
        'status': 'pass' if fp_ok else 'fail',
        'evidence': 'All-object world bounds %s..%s and render-visible bounds %s..%s vs manifest local bounds %s '
                    '(xy within +-%.2f m: %s); render-visible bounds reach the GIS ring extents %s: %s. %s' % (
                        bmin, bmax, vmin, vmax, mb, TOL, within, fp.get('gis_ring_bounds_xy'), covers,
                        fp.get('visual_overlay_note', ''))}
    return g


def main():
    inp = load('scores_input.json')
    insp = load('reopen_inspection_review.json')
    asset_path = os.path.join(ROOT, ASSET_REL)
    sha = sha256(asset_path)
    criteria = {}
    total = 0.0
    for key, c in inp['criteria'].items():
        ded = sum(float(d['points']) for d in c.get('deductions', []))
        awarded = max(0.0, float(c['max']) - ded)
        cc = dict(c)
        cc['deducted'] = ded
        cc['awarded'] = awarded
        criteria[key] = cc
        total += awarded
    gates = {}
    for k in ('identity', 'reference_coverage', 'no_unresolved_material_discrepancy'):
        gates[k] = inp['gates'][k]
    gates.update(auto_gates(insp, inp))
    failed = [k for k, v in gates.items() if v['status'] != 'pass']
    thr = float(inp['acceptance_threshold'])
    accepted = bool(total >= thr and not failed)
    result = {
        'building_id': BUILDING,
        'revision': REVISION,
        'asset_path': ASSET_REL,
        'asset_sha256': sha,
        'expected_sha256': EXPECTED_SHA,
        'reviewer': inp['reviewer'],
        'reviewed_at': inp.get('reviewed_at') or datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'review_type': 'primary',
        'review_mode': 'exterior-only (AGENT_BRIEF.md 1.6)',
        'score': total,
        'score_display': round(total, 2),
        'max_score': 10,
        'criteria': criteria,
        'evidence': inp['evidence'],
        'reviewed_views': inp['reviewed_views'],
        'window_counts': inp.get('window_counts'),
        'findings': inp['findings'],
        'uncertainties': inp['uncertainties'],
        'gates': gates,
        'failed_gates': failed,
        'acceptance_threshold': thr,
        'target_score': inp.get('target_score', 10.0),
        'threshold_approval': inp['threshold_approval'],
        'accepted': accepted,
        'interior': inp['interior'],
        'interior_accepted': None,
        'overall_accepted': accepted,
        'what_separates_score_from_10': inp.get('what_separates_score_from_10'),
    }
    if sha != EXPECTED_SHA:
        result['valid'] = False
        result['validity_note'] = 'asset SHA changed during the review; this result does not apply to the current file'
    with open(os.path.join(HERE, 'result.json'), 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print('score %.4f / 10  accepted=%s  failed_gates=%s  sha_ok=%s' % (total, accepted, failed, sha == EXPECTED_SHA))
    for k, c in criteria.items():
        print('  %-40s %.3f / %.1f' % (k, c['awarded'], c['max']))


if __name__ == '__main__':
    main()
