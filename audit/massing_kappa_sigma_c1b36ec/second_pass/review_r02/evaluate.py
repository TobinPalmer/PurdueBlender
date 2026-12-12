"""Reproduce the recorded independent visual judgment; does not infer fidelity automatically."""
import hashlib, json
from pathlib import Path
root = Path(__file__).resolve().parents[4]
asset = root / 'modular/buildings/massing_kappa_sigma_c1b36ec.blend'
expected = 'cf91ad68c907793d17a05c657991dc38a0371a98f077d083f5246a92c8e2701e'
hash_now = hashlib.sha256(asset.read_bytes()).hexdigest()
if hash_now != expected:
    raise SystemExit(f'Asset superseded: expected {expected}, got {hash_now}')
criteria = {
 'exterior': {'massing_and_roof': {'score': 1.5, 'max': 2.5}, 'windows_and_entrance': {'score': 1.5, 'max': 2.5}, 'signature_architecture': {'score': 1.5, 'max': 2.5}, 'materials_and_evidence': {'score': 1.5, 'max': 2.5}},
 'interior': {'photographed_rooms_and_finishes': {'score': 1.0, 'max': 3}, 'theatre': {'score': 1.2, 'max': 2.5}, 'circulation_and_layout': {'score': 0.8, 'max': 2.5}, 'furnishings_and_openings': {'score': 0.9, 'max': 2}}
}
e = sum(x['score'] for x in criteria['exterior'].values())
i = sum(x['score'] for x in criteria['interior'].values())
result = {'asset_sha256': hash_now, 'exterior_score': e, 'interior_score': i, 'score': min(e,i), 'target_score': 7.0, 'passed_7': e >= 7 and i >= 7, 'accepted': e == 10 and i == 10, 'criteria': criteria,
 'findings': ['Roof junctions are simplified and visible dark end faces remain.', 'Front entrance and arched windows lack source detail and glazing depth; east gable is diagrammatic.', 'Dining and billiards have furnishings and ceiling grids but miss photographic finish, window and furniture detail; the library view does not establish the photographed pine room.', 'Theatre has a framed wood vault but differs in proportion, openings and finish; its placement is uncertain.', 'Only a conjectural west stair is shown; other connections remain unmodeled. Private floor plan and rear exterior openings are uncertain.'],
 'evidence': ['hero_southwest.png', 'hero_southeast.png', 'entrance.png', 'roof.png', 'rear.png', 'interior_billiards.png', 'interior_dining.png', 'interior_library.png', 'interior_theatre.png', 'interior_stairs.png', 'cutaway.png', 'reopen.json', '../sources/308north_exterior_02_south_elevated.jpg', '../sources/308north_exterior_05_portal_terrace_closeup.jpg', '../sources/308north_interior_01_dining_hall_north_windows.jpg', '../sources/308north_interior_07_billiards_arched_window.jpg', '../sources/308north_interior_08_knotty_pine_library.jpg', '../sources/308north_interior_09_vaulted_theatre_south.jpg']}
Path(__file__).with_name('result.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result, indent=2))
