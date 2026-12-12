"""Score the exact frozen University Church r04 visual review."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

review = Path(__file__).resolve().parent
with Path(sys.argv[1]).open('rb') as asset:
    digest = hashlib.file_digest(asset, 'sha256').hexdigest()
audit = json.loads((review / 'fresh_open.json').read_text())
prior = json.loads((review / 'prior_r03/fresh_open.json').read_text())
assert digest == audit['sha256'] == '63dd0cb91811c089fac5549087f9daa2f2c56b518c7ed0a944eb7eb0cdc3a81b'
assert prior['sha256'] == '685609da273601366d39f7186408adba9ab72d1dcf8681a749042ba67d52ae11'
assert audit['collection_reachable'] and audit['root_identity']
assert audit['bounds_min'][2] == 0 and audit['bounds_max'][2] == 33.62
assert audit['asset_types']['MESH'] == 92 and not audit['empty_meshes']
assert not audit['hidden_asset_objects'] and not audit['nonparented_asset_meshes']
assert not audit['external_libraries'] and not audit['external_images']
assert len(audit['nonmanifold_shell_edges']) == 5 and not any(audit['nonmanifold_shell_edges'].values())
assert sorted(audit['uc114_chairs_by_row'].values()) == [3] + [15] * 18
assert audit['uc114_chairs'] == audit['uc114_tablet_tops'] == 273
assert audit['uc114_left_handed_tablets'] == 36 and len(audit['uc114_wheelchair_bays']) == 5
assert len(set(audit['south_portico_step_tops_m'])) == 7 and len(set(audit['east_entrance_step_tops_m'])) == 8
assert len(prior['chancel_wall_vertices_above_roof_tolerance']) == 4
assert not audit['chancel_wall_vertices_above_roof_tolerance']
rays = audit['internal_connection_rays']
assert all(not any(rays[name].values()) for name in ('nave_to_tower', 'tower_to_connector'))
assert len(rays['connector_to_east_split_level']) == 9
assert all(all(result.values()) for result in rays['connector_to_east_split_level'].values())

exterior = {
    'windows_and_openings': ('3.00', '2.75', 'Three east arches, five west arches, tower windows, portico portals and upper sash, and the lower loggia and secondary Palladian openings are distinct. Multipane proportions, some casings and unseen opening details are simplified.'),
    'signature_architecture': ('2.50', '2.32', 'The Greek Revival portico, single spire and six-bay loggia are legible. Palladian cream infill, ornament, finer portico volutes and repeated lower stairs and rail details remain simplified.'),
    'proportions_and_roof': ('2.00', '1.91', 'The distinct LiDAR-backed masses and steeple silhouette agree with archive and current view. The protruding r03 chancel sliver is resolved; minor junction geometry and facade projections remain approximations.'),
    'materials_and_colour': ('1.50', '1.39', 'Red brick, pale stone, charcoal roofs, green copper and glazed muntins compare well. Brick variation, copper panel courses, sash depth and shade are simplified.'),
    'cross_view_consistency': ('1.00', '.89', 'Readable primary public views and coherent side and rear assets. Full current close coverage of the secondary elevations is incomplete.'),
}
interior = {
    'spatial_layout_levels': ('3.00', '2.53', 'OEP plan and the wide nave, north chancel, gallery, loggia parlor and east wing align in outline, with split-level floors and 273 fixed seats. Leased F2 layout remains inferred and the basement is omitted.'),
    'structure_and_circulation': ('2.50', '1.99', 'The gallery stairs, primary narthex and sampled nave-to-tower and tower-to-connector portals are present. The expected connector-to-east split-level doorway is blocked by both modeled shells.'),
    'signature_spaces_and_furniture': ('2.00', '1.64', 'The 2026 seat totals, AV screen, preserved sanctuary curve and gallery are recognizable. The 2021 modern photos show rounded common-rail seating, different lectern and fixture appearance, and more refined altar-area trim.'),
    'materials_and_lighting': ('1.50', '1.17', 'The pale vault, timber chancel, dark seating and carpet create the correct broad color relationships. Exact modern photos show patterns, window recess finishes and lighting different from the model.'),
    'interior_completeness': ('1.00', '.66', 'The main occupied above-grade spaces are represented. The second floor, private room furniture, documented below-grade study lounge and complete retained architectural detail are incomplete.'),
}

def grade(criteria):
    assert sum(Fraction(maximum) for maximum, _, _ in criteria.values()) == 10
    return float(sum(Fraction(award) for _, award, _ in criteria.values())), {
        name: {'max': float(maximum), 'awarded': float(award), 'finding': detail}
        for name, (maximum, award, detail) in criteria.items()
    }


exterior_score, outer = grade(exterior)
interior_score, inner = grade(interior)
record = {
    'building_id': 'massing_university_church_84b2a1b',
    'revision': 'r04', 'readme_rank': 52,
    'asset_path': 'modular/buildings/massing_university_church_84b2a1b.blend',
    'asset_sha256': digest,
    'reviewed_at': '2026-12-12T06:00:00Z',
    'reviewer': 'Independent visual reviewer (Codex availability agent)',
    'score': exterior_score, 'exterior_score': exterior_score, 'max_score': 10, 'criteria': outer,
    'interior_score': interior_score,
    'interior': {'score': interior_score, 'status': 'partial', 'criteria': inner},
    'acceptance_threshold': 10, 'threshold_approval': None,
    'accepted': False, 'overall_accepted': False, 'valid': True,
    'gates': {
        'identity': 'pass', 'reopen': 'pass', 'collection': 'pass', 'portability': 'pass',
        'sampled_shell_manifold': 'pass', 'above_grade_datum': 'pass', 'chancel_roof_clearance': 'pass',
        'seat_counts': 'pass', 'north_connector_to_east_wing': 'fail', 'interior_completeness': 'fail',
    },
    'evidence': {
        'fresh_reopen': 'fresh_open.json', 'prior_qa': 'prior_r03/fresh_open.json',
        'exterior': 'comparisons/exterior.jpg', 'interior': 'comparisons/interior.jpg',
        'modern_lecture_room': 'comparisons/modern_uc114.jpg', 'plans': 'comparisons/plans.jpg',
        'modern_2021_source': 'https://www.math.purdue.edu/academic/courses/semester/202210/ma16500/resources/MA16500-EX1-F21-ROOM-LAYOUTS.pdf#page=7',
    },
}
(review / 'result.json').write_text(json.dumps(record, indent=2, ensure_ascii=False) + '\n')
print(f'Exterior {exterior_score:.2f}, interior {interior_score:.2f}, accepted false, exact SHA {digest}')
