"""Reproduce recorded human visual rubric; hash guards the reviewed asset, not an automated visual grader."""
import hashlib, json
from datetime import datetime, timezone
from pathlib import Path
root = Path(__file__).resolve().parents[4]
id = 'massing_alpha_kappa_lambda_88dda6c'
asset = root / 'modular/buildings' / (id + '.blend')
expected = 'c2f1ae603aa30e226a0593fd7cc0edd161af1696308ecee9e875d487f8bdb545'
actual = hashlib.sha256(asset.read_bytes()).hexdigest()
if actual != expected: raise SystemExit('Asset hash differs; this review is invalid for that asset: ' + actual)
# Each entry: category, maximum, visually awarded points, source, model view, deduction.
rows = [
('exterior', 2, 1.6, 'A1, A2, D1', 'hero_ne.png, roof.png', 'Three-volume mass and roof steps recognizable; details and exact dimensions not verified.'),
('exterior', 3, 1.9, 'P1, P2, H2, A1', 'east.png, west.png, entrance.png', 'Spandrel stacks added; portico, entrance, sign and chimney remain simplified; glazing looks opaque.'),
('exterior', 2, 1.2, 'P1, A2, D1', 'south.png, roof.png', 'Cross-gable added but pitched roof reads smooth and glossy; rooftop detail is sparse.'),
('exterior', 2, 1.0, 'P1, P2, H2', 'entrance.png, hero_ne.png', 'Brick bond and color variation, shingles, CMU and rail proportions lack photographic fidelity.'),
('exterior', 1, 0.6, 'P1, P2, H2, A1, A2', 'north.png, south.png, east.png, west.png', 'Useful broad coverage but north and rear sources remain limited, historical or oblique.'),
('interior', 3, 1.6, 'I1, P3', 'foyer.png', 'Door, sidelights and clerestory now suggested; real trim, door and surrounding openings remain simplified, with slab edges intruding visually.'),
('interior', 3, 1.5, 'I2', 'reception.png', 'Ceiling grid and wainscot added but bare walls, sparse furniture and finish differ materially from photograph; location inferred.'),
('interior', 2, 0.8, 'I3, I4, I5, I6', 'living.png, cutaway.png', 'Interior is sparse, furniture appears to float, and basement and historic functions are absent; present plan unverified.'),
('interior', 2, 0.8, 'I3, interior_layout.md', 'study.png, cutaway.png', 'Study furniture and rooms are block-like; private room layout and circulation are inferred, not verified.'),
]
criteria=[dict(category=c, maximum=m, awarded=a, sources=s, views=v, deduction=d) for c,m,a,s,v,d in rows]
scores={c:round(sum(r['awarded'] for r in criteria if r['category']==c),2) for c in ('exterior','interior')}
result={'building_id':id,'revision':'r02','asset_path':str(asset.relative_to(root)),'asset_sha256':actual,'reviewer':'independent review agent','reviewed_at':datetime.now(timezone.utc).isoformat(),'exterior_score':scores['exterior'],'interior_score':scores['interior'],'score':min(scores.values()),'max_score':10,'target_score':7.0,'passed_7':all(x>=7 for x in scores.values()),'acceptance_threshold':10.0,'threshold_approval':'User requested 7.0 pass target separately; accepted reserved for 10/10','accepted':all(x==10 for x in scores.values()),'criteria':criteria,'findings':['Rebuild the entrance, monument and terrace details against P1/P2, including legible sign and correct white railings.','Improve brick bond, shingle roughness, CMU texture and glazing against P1/P2.','Refine reception and foyer geometry, openings, trim and finishes against I1/I2.','Correct floating furniture and develop furnished, connected rooms; label unsupported layout as inferred.','Investigate whether historic basement functions can be modeled from reliable evidence.'],'evidence':['audit/'+id+'/second_pass/sources/','research/second_pass/buildings/'+id+'/README.md','research/second_pass/buildings/'+id+'/interior_layout.md','audit/'+id+'/second_pass/review_r01/review.md'],'reviewed_views':['hero_se.png','hero_ne.png','east.png','west.png','north.png','south.png','entrance.png','roof.png','foyer.png','reception.png','living.png','study.png','cutaway.png'],'uncertainties':['Northern and west-return elevations are poorly documented; several exterior references are historical or aerial.','Private-room layout and reception location are inferred; historic basement configuration and present use are unknown.','No placement, master integration, dimensional survey or asset portability validation was performed.','Cameras are approximate rather than matched source camera positions; lighting is artificial.'],'gates':{'hash_before_after_match':True,'factory_startup_reopen':'Windows Blender 5.3.1','master_and_alignment':'not evaluated'}}
Path(__file__).with_name('result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('asset_sha256','exterior_score','interior_score','score','passed_7','accepted')},indent=2))
