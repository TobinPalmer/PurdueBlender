"""Compute the independent visual review grades for the frozen NACC r05 asset."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

review = Path(__file__).resolve().parent
with Path(sys.argv[1]).open('rb') as asset:
    digest = hashlib.file_digest(asset, 'sha256').hexdigest()
audit = json.loads((review / 'reopen_report.json').read_text())
assert digest == audit['sha256'] == '47869e33eeb142ebd6085cc45397634ba6acce8ef3824766e379cb58b9ed1304'
assert audit['collection_reachable'] and audit['local_origin'] == [0, 0, 0]
assert audit['geometry_count'] == 340 and not audit['empty_geometry']
assert not audit['external_links'] and not audit['unpacked_images']
assert audit['footprint_baseline_ring_count'] == 20 and audit['footprint_max_nearest_vertex_m'] < 0.00002
expected_open_edges = {'University Street white siding gable end': 3, 'Broad long-ridge dark roof': 6}
assert len(audit['main_shell_topology']) == 9
for name, shell in audit['main_shell_topology'].items():
    assert shell['nonmanifold_edges'] == expected_open_edges.get(name, 0)
for name, result in audit['room_and_threshold_probes'].items():
    probes = result if isinstance(result, list) else [result]
    assert all(probe['hit'] == (' present' in name) for probe in probes), name

exterior = {
    'windows_and_openings': ('3.00', '2.70', 'The photographed northern four-wide lower sash, three upper sash and eastern wraparound banks are represented. Sash subdivisions, depth and tone vary, and the private elevations are inferred.'),
    'signature_architecture': ('2.50', '2.31', 'The gabled Fifth Street bay, arched door, main steps and glazed wing capture the front photo. Door molding, light and grade details are simplified.'),
    'proportions_and_roof': ('2.00', '1.84', 'The foundation matches the Purdue GIS outline. The east gable slab and rake now read correctly, with a dark under-rake band and simplified junction detail remaining.'),
    'materials_and_colour': ('1.50', '1.30', 'Pale lap siding now fills the east gable and dark shingles, trim and foundation remain differentiated. The source shows more variation in the siding, roof and shade contrasts.'),
    'cross_view_consistency': ('1.00', '0.76', 'Registered wings, parking ramp and three physical entrance zones are present. South and west opening details, garage placement and the site grade are incomplete or uncertain.'),
}
interior = {
    'spatial_layout_levels': ('3.00', '2.40', 'Two occupied levels and a basement carry the directory’s main functions. The relocated conference room matches the tour’s perpendicular tall sash arrangement. The new placement, map room location and private partitions remain inferred.'),
    'structure_and_circulation': ('2.50', '2.10', 'The main entrance, kitchen-side basement stair and left arched living-room opening suit the sources. Private door layouts and the adjoining rooms remain representative.'),
    'signature_spaces_and_furniture': ('2.00', '1.70', 'The exposed TV, open dark firebox, right arched shelves and conference table reproduce distinctive source details. Fireplace insert, cultural objects, wall art, and period furniture profiles remain partial.'),
    'materials_and_lighting': ('1.50', '1.13', 'Running-bond hearth masonry and timber conference sash trim improve the comparison. A duplicated ceiling globe, missing blinds and the map room’s pale wall and timber ceiling remain clear deltas.'),
    'interior_completeness': ('1.00', '0.62', 'Multiple public rooms, representative private rooms and a basement furnace are modeled. The smaller closets, artwork and room-by-room dimensions and finishes remain incomplete or unverified.'),
}


def grade(criteria):
    assert sum(Fraction(maximum) for maximum, _, _ in criteria.values()) == 10
    return float(sum(Fraction(award) for _, award, _ in criteria.values())), {
        name: {'max': float(maximum), 'awarded': float(award), 'finding': detail}
        for name, (maximum, award, detail) in criteria.items()
    }


exterior_score, exterior_criteria = grade(exterior)
interior_score, interior_criteria = grade(interior)
record = {
    'building_id': 'native_american_educational_and_cultural_center_nacc',
    'revision': 'r05',
    'asset_path': 'modular/buildings/native_american_educational_and_cultural_center_nacc.blend',
    'asset_sha256': digest,
    'reviewed_at': '2026-12-12T05:54:00Z',
    'reviewer': 'Independent visual reviewer (Codex availability agent)',
    'score': exterior_score,
    'exterior_score': exterior_score,
    'max_score': 10,
    'criteria': exterior_criteria,
    'interior_score': interior_score,
    'interior': {'score': interior_score, 'status': 'partial', 'criteria': interior_criteria},
    'acceptance_threshold': 10,
    'threshold_approval': None,
    'previous_revision': {'revision': 'r04', 'exterior_score': 8.66, 'interior_score': 7.26},
    'accepted': False,
    'overall_accepted': False,
    'valid': True,
    'gates': {
        'identity': 'pass', 'reopen': 'pass', 'collection': 'pass', 'portability': 'pass',
        'footprint': 'pass', 'sampled_wall_and_foundation_manifold': 'pass', 'roof_and_gable_manifold': 'fail', 'sampled_openings': 'pass',
        'exterior_source_fidelity': 'fail', 'interior_completeness': 'fail',
    },
    'evidence': {
        'fresh_reopen': 'reopen_report.json', 'fresh_reopen_log': 'fresh_open.log',
        'exterior': 'comparisons/exterior.jpg', 'interior': 'comparisons/interior.jpg',
        'tour': 'https://www.youtube.com/watch?v=DDTBffO3YEo',
        'purdue_directory': 'https://www.purdue.edu/operations/emergency-preparedness/nacc/',
    },
}
(review / 'result.json').write_text(json.dumps(record, indent=2, ensure_ascii=False) + '\n')
print(f'Exterior {exterior_score:.2f}, interior {interior_score:.2f}, accepted false; exact SHA {digest}')
