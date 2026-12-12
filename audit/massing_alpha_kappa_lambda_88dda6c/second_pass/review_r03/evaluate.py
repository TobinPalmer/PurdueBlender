"""Reproduce recorded visual judgment; this is not an automated fidelity assessment."""
import hashlib, json
from pathlib import Path
root=Path(__file__).resolve().parents[4]
id='massing_alpha_kappa_lambda_88dda6c'
asset=root/'modular/buildings'/f'{id}.blend'
expected='cbd08bdf013d439d5008f296c52b97415c8d8994cc4627a57d764ff53da0656b'
actual=hashlib.sha256(asset.read_bytes()).hexdigest()
if actual != expected: raise SystemExit('Superseded asset; review is for '+expected+'; current '+actual)
rows=[
('exterior',2,1.6,'A1 A2 D1','hero_ne.png roof.png','Recognizable three-volume mass and stepped decks; dimensions not certified.'),
('exterior',3,2.0,'P1 P2 H2 A1','entrance.png east.png west.png','White pickets and inscription improve r02, but entrance, chimney shoulder, monument and window details remain simplified.'),
('exterior',2,1.2,'P1 A2 D1','south.png roof.png','Cross-gable and white decks present; pitched roof is visibly glossy and lacks shingle detail.'),
('exterior',2,1.2,'P1 P2 H2','entrance.png hero_se.png','Brick bond now visible; CMU, glazing, trim and shingles remain schematic.'),
('exterior',1,0.6,'P1 H2 A1 A2','north.png south.png','Coverage includes all sides but north and west return lack reliable clear source views.'),
('interior',3,1.6,'I1 P3','foyer.png','Tall foyer and sidelights suggested, but the door, openings, trim and prominent slab edges differ from the image.'),
('interior',3,1.6,'I2','reception.png','Wainscot, furniture and ceiling grid are present, but finishes, walls and furnishing are crude; location inferred.'),
('interior',2,0.9,'I3 I4 I5 I6','living.png cutaway.png','Sofa grounding improved but living area is sparse, mostly bare brick and historic basement is absent.'),
('interior',2,0.9,'I3 interior_layout.md','study.png cutaway.png','Desks and partitions remain block-like; layout and circulation are inferred.'),
]
criteria=[dict(category=c,maximum=m,awarded=a,sources=s,views=v,deduction=d) for c,m,a,s,v,d in rows]
scores={c:round(sum(r['awarded'] for r in criteria if r['category']==c),2) for c in ('exterior','interior')}
result=dict(building_id=id,revision='r03',asset_path=str(asset.relative_to(root)),asset_sha256=actual,exterior_score=scores['exterior'],interior_score=scores['interior'],score=min(scores.values()),max_score=10,target_score=7.0,passed_7=all(v>=7 for v in scores.values()),accepted=all(v==10 for v in scores.values()),criteria=criteria,findings=['Refine entrance, white rails, sign, CMU and chimney shoulder against P1/P2.','Replace glossy roof appearance with rough shingle material; refine glazing and trim.','Develop foyer door, openings and trim and remove intrusive slab edges against I1.','Develop reception finishes and furnishings against I2; improve living and study furniture and circulation.','Seek reliable current basement and private-room evidence; retain inference labels.'],evidence=['audit/'+id+'/second_pass/sources/','research/second_pass/buildings/'+id+'/README.md','research/second_pass/buildings/'+id+'/interior_layout.md','audit/'+id+'/second_pass/review_r02/review.md'],reviewed_views=['hero_se.png','hero_ne.png','east.png','west.png','north.png','south.png','entrance.png','roof.png','foyer.png','reception.png','living.png','study.png','cutaway.png'],uncertainties=['North elevation and west short return lack clear coverage; H2 and other interior sources are historical.','Private room plan, reception location, and current basement use are unverified.','Cameras are approximate with artificial lighting; no measured dimensional survey, portability, master or alignment verification.'],gates={'hash_before_after_match':True,'factory_startup_reopen':'Windows Blender 5.3.1','master_and_alignment':'not evaluated'})
Path(__file__).with_name('result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('asset_sha256','exterior_score','interior_score','score','passed_7','accepted')},indent=2))
