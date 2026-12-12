"""Record independent visual judgement; run with Python from any directory after render.py.
Scores are human assessments of the cited renders and sources, not automated fidelity measurements.
"""
import hashlib, json
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[3]
asset=root/'modular/buildings/massing_smith_hall_4c2018f.blend'
expected='9a5a9d596de27e70e1bca6bfc14dec5de5f9952278984a15077284b0e05416b5'
criteria={
'exterior':{
'massing_and_roof':{'score':2.0,'max':3,'basis':'Recognizable main hip, flat wings and roof equipment; creamery roof and wing junctions remain simplified against S01; south elevation does not match S21.'},
'facades_and_entrances':{'score':1.8,'max':3,'basis':'North portal now inscribed with cheek walls, but glazing and reveals remain schematic against S04; wing spandrels and south stair/door are inaccurate against S20/S21.'},
'footprint_and_connectivity':{'score':1.4,'max':2,'basis':'Major wings and added projections recognizable in S01 and cutaway, but orthogonal approximations and dark joints remain.'},
'materials_and_detail':{'score':0.9,'max':2,'basis':'Brick lacks the visible bond and light mortar of S04; windows, metalwork and trim are simplified.'}},
'interior':{
'plan_and_circulation':{'score':1.4,'max':3,'basis':'R03 adds partitions in three wings, but S17b is more complex and many doors/relationships are approximate; no walkthrough establishes continuous circulation.'},
'signature_spaces':{'score':1.2,'max':2,'basis':'Auditorium has central aisle and rows following S18 in broad concept; seats, tiers and teaching wall remain blocky, and classroom is generic.'},
'finish_and_furnishing':{'score':0.7,'max':2,'basis':'Counters and benches added, but lab and creamery lack the detailed equipment, finishes and lived-in character in S23/S24; some furniture intersects partitions.'},
'enclosure_and_glazing':{'score':0.8,'max':2,'basis':'More rooms enclosed, but cutaway and eye views show incomplete and schematic partitions, blank doors and ceiling issues; portal glazing remains opaque-looking.'},
'evidence_and_uncertainty':{'score':0.7,'max':1,'basis':'S17/S18 and photos support broad first-floor work; exact upper floor, room details, current rear and west elevations remain uncertain.'}}}
findings=[
'R03 improves on r02 with portal inscription, projections and many partitions, but neither exterior nor interior reaches 7.',
'South creamery facade is materially unlike S21: the photographed large exterior stair, upper door, grade entrance, bollards and infilled bays are absent or simplified in south.png.',
'North entry still reads as a flat dark glass panel: S04 shows a deep brick vestibule and distinct doors. Simplified trim, glass and missing brick bond reduce fidelity.',
'The west elevation renders as a featureless long wall. Its true openings are uncertain due to documented source gap G1, so do not invent a verified schedule; seek evidence and distinguish assumptions.',
'S17b shows a finer room and corridor network than cutaway.png; the central first floor is obscured by the upper floor. Some counters and classroom furnishings meet or intersect added partitions, and accessible route continuity is unverified.',
'Auditorium_clear.png shows rows and center aisle but seats and tiering are crude relative to S18; classroom, lab and creamery views are sparse and do not reproduce S23/S24 room character. Initial auditorium.png is camera-occluded and not used for grading.',
'Second-floor plan, exact interior finishes and west/rear modern details are incompletely documented. No master alignment was inspected.' ]
fixes=['Reconstruct the S21 creamery south face, including external stair, upper landing and door, grade door and infilled bays; reconcile roof form with S01.', 'Deepen and detail S04 vestibule, frame the actual doors and improve brick bond, mortar, trim and S20 wing window spandrels.', 'Trace S17b room boundaries and doors; test a continuous walkable circulation route and remove collisions. Investigate west openings before adding an explicitly estimated schedule.', 'Refine auditorium to S18 and furnish representative classrooms and labs using S23/S24; add ceilings, fixtures and finishes only where evidence supports them.']
def evaluate():
 actual=hashlib.sha256(asset.read_bytes()).hexdigest()
 if actual!=expected: raise RuntimeError('Unexpected asset SHA-256: '+actual)
 scores={k:round(sum(v['score'] for v in group.values()),1) for k,group in criteria.items()}
 return {'asset_sha256':actual,'exterior_score':scores['exterior'],'interior_score':scores['interior'],'score':min(scores.values()),'score_method':'minimum of separately assessed exterior and interior','target_score':7.0,'passed_7':all(x>=7 for x in scores.values()),'accepted':all(x==10 for x in scores.values()),'criteria':criteria,'findings':findings,'targeted_fixes':fixes,'evidence':{'sources':['../sources/S01_esri_2023_ortho_clean.jpg','../sources/S04_purdue_events_north_portal_original.jpg','../sources/S17b_smth_floor1_gis_registered_north_up.jpg','../sources/S18_registrar_smth_108_seating_chart.jpg','../sources/S20_oep_2026_north_front_leafoff_glazing.jpg','../sources/S21_oep_2026_south_creamery_entrance_smth6.jpg','../sources/S23_entm_student_success_studio_composite.jpg','../sources/S24_entm_teaching_lab_22810_forensics.jpg','../review_r02/result.json'], 'renders':['north_oblique.png','south_oblique.png','north.png','south.png','east.png','west.png','entrance.png','roof.png','cutaway.png','auditorium_clear.png','classroom.png','lab.png','creamery.png'], 'method':'Windows Blender 5.3.1 --background --factory-startup reopened saved asset; render.py and interior_extra.py create temporary camera and lights only, no save. Cutaway hides roof/ceiling-named meshes and is diagnostic, not a physical section. Scores are independent visual judgments, not computed geometry metrics.'}}
if __name__=='__main__':
 result=evaluate(); (here/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8'); print(json.dumps(result,indent=2))
