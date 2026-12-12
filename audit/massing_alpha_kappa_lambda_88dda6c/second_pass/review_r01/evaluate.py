"""Record the reviewer's visual judgments; run from any directory with Python 3.
Re-render using the Windows Blender command documented in review.md first.
Scores are human-assigned and cannot be inferred automatically from geometry.
"""
import hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent
root=p.parents[3]
asset=root/'modular/buildings/massing_alpha_kappa_lambda_88dda6c.blend'
hash_expected='f1743ea3eb3fb9c5aa49da0673c4518719aa2b017252d6dcd6b372927cc237f1'
digest=hashlib.sha256(asset.read_bytes()).hexdigest()
if digest!=hash_expected: raise RuntimeError('Asset hash differs from reviewed revision: '+digest)
criteria={
'exterior': {
'massing_and_roof': {'score':1.5,'max':2,'note':'Recognizable three-volume hierarchy and white decks; missing south cross-gable, roof junctions simplified.'},
'facades_and_openings': {'score':1.5,'max':3,'note':'East and west rhythm approximated, but white spandrel stacks absent, courtyard storefront simplified and fenestration generic.'},
'signature_architecture': {'score':1.4,'max':2.5,'note':'Portico, sign and chimney identifiable; entrance lacks transom/sidelights, chimney shoulder, detailed sign and flagpole.'},
'materials': {'score':0.5,'max':1.5,'note':'Flat uniform masonry and roof; opaque-looking glazing and no visible mortar, shingles or CMU.'},
'view_consistency': {'score':0.9,'max':1,'note':'Three volumes read consistently across views, but several surfaces are sparsely detailed.'}},
'interior': {
'layout_and_circulation': {'score':0.8,'max':2.5,'note':'Some floor plates, partitions and stairs present, but partitions and stairs are estimates; no surveyed plan or below-grade program.'},
'photographed_spaces': {'score':0.5,'max':3,'note':'Foyer lacks the photographed clear transom, side lights, light plaster and moulding; reception and gallery not convincingly recreated.'},
'rooms_and_furnishings': {'score':0.8,'max':2,'note':'Primitive sofas, desks and bunks present; generic unverified study and dorm assumptions.'},
'finishes_and_buildability': {'score':0.5,'max':1.5,'note':'Bare brick interior faces, simplified floors and trim; some room features obstructed.'},
'evidence_and_uncertainty': {'score':0.6,'max':1,'note':'Interior source photos exist, but most room layouts and present-day finishes remain undocumented.'}}}
ext=round(sum(x['score'] for x in criteria['exterior'].values()),1)
inte=round(sum(x['score'] for x in criteria['interior'].values()),1)
result={'asset_sha256':digest,'exterior_score':ext,'interior_score':inte,'score':min(ext,inte),'max_score':10,'target_score':7.0,'passed_7':ext>=7 and inte>=7,'accepted':ext==10 and inte==10,'criteria':criteria,
'findings':['West and courtyard glazing lacks the continuous white inter-floor spandrel bands visible in H2 and aerial A1; compare west.png and hero_ne.png.','Foyer entrance is rendered as an opaque wood panel without photographed sidelights or transom, against I1 and P2; brown wall and slab edges replace the white double-height foyer.','Exterior brick, roof, terrace and window glazing are uniform untextured color fields; the source shows masonry, shingles, CMU and detailed frames.','The hipped front roof lacks the south cross-gable; the middle wing chimney lacks its stepped shoulder, and the flagpole is absent.','The room plan and furniture outside the few photographed spaces are inferred, and the historic below-grade kitchen/dining has not been modeled.'],
'evidence':['hero_se.png','hero_ne.png','west.png','entrance.png','roof.png','foyer.png','living.png','study.png','cutaway.png','../sources/P1_insideakl_2022_east_mansard_chimney_and_sign.jpg','../sources/P2_insideakl_2022_east_portico_and_steps.jpg','../sources/H2_purdue_debris_1977_1979_northeast_courtyard_facades.jpg','../sources/A1_igio_2013_3in_ortho_west_windows_and_grid.jpg','../sources/I1_insideakl_2022_winter_cover_east_foyer_full_height.jpg','../sources/I2_insideakl_2022_spring_chapter_reception_room_and_storefront.jpg'],
'concrete_targeted_fixes':['Rebuild the two-story entry with the photographed wood door, sidelights, rectangular and triangular transoms, white wall and cornice, while removing slab obstructions.','Add white opaque spandrel panels and correct mullion stacks to the west and courtyard elevations, plus a glazed re-entrant storefront.','Add south cross-gable, stepped chimney shoulder, flagpole, portico rails and faithful inscribed sign; check dimensions against P1/P2 and D1.','Replace flat shaders with properly scaled variegated brick/mortar, shingle and CMU materials; provide plausible glazing and interior backing.','Model photographed reception wainscot, ceiling grid and storefront and central gallery; resolve connectivity and floor plate clashes. Mark speculative bedrooms and inaccessible basement clearly and research further.']}
(p/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
