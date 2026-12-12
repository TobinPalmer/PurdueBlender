"""Reproduce the recorded human visual rubric; verify asset hash and evidence exist.
Run from any directory with Python 3. Scores are judgments, not automated measurements.
"""
import hashlib, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ASSET = ROOT / 'modular/buildings/massing_the_moosehead_lounge_f81529e.blend'
EXPECTED = '8891c1db6c0e88bd235c0b2198dddd5d4d5b0f83791f59142abc3396a140163d'
RENDERS = ['hero_sw.png','hero_ne.png','entrance.png','roof.png','interior_main.png','interior_wing.png','interior_upper.png','stairs.png','cutaway.png']
def evaluate():
    digest = hashlib.sha256(ASSET.read_bytes()).hexdigest()
    if digest != EXPECTED: raise RuntimeError('Asset superseded: ' + digest)
    for name in RENDERS:
        if not (HERE / name).is_file(): raise FileNotFoundError(name)
    criteria = {
      'exterior': {
        'massing_roof': {'score':1.7,'max':2.5,'reason':'Roof, lower eaves, dormers and low bulkhead improved, but roof intersections and bulkhead location differ from source constraints.'},
        'openings_architecture': {'score':1.6,'max':3.0,'reason':'Two south gable windows and multiple door openings; most remaining fenestration and porch are inferred, and detailing is schematic.'},
        'materials_detail': {'score':1.0,'max':2.0,'reason':'Brown roof and blue-gray gable now match broad aerial colors; flat surfaces, crude trim and unarticulated chimney lack convincing detail.'},
        'identity_footprint': {'score':1.1,'max':1.5,'reason':'Main house, porch and wing recognizable; simplified shape and mislocated bulkhead.'},
        'evidence_reopen': {'score':0.7,'max':1.0,'reason':'Exact file cleanly reopened; aerial and LiDAR evidence useful but ground-level facade views are unavailable.'}},
      'interior': {
        'layout_circulation': {'score':1.1,'max':3.0,'reason':'Added stair, landing and partitions; continuous ceiling crosses stair, several bathroom fittings lack enclosure, and furnishings obstruct each other.'},
        'program_furnishings': {'score':1.4,'max':2.5,'reason':'Beds, kitchens and bath objects represent program but pieces intersect and room privacy and clearance are unresolved.'},
        'construction_finish': {'score':0.8,'max':2.5,'reason':'Ceilings and stair rails added; primitive opaque glazing, interior-facing exterior siding and collisions remain.'},
        'evidence_uncertainty': {'score':0.8,'max':2.0,'reason':'Assessor supports aggregate program; no direct interior photos or floor plans; comparables cannot establish this interior.'}}}
    exterior = round(sum(x['score'] for x in criteria['exterior'].values()),1)
    interior = round(sum(x['score'] for x in criteria['interior'].values()),1)
    return {'asset_sha256':digest,'exterior_score':exterior,'interior_score':interior,'score':min(exterior,interior),'score_definition':'lower of exterior and interior','target_score':7.0,'passed_7':exterior>=7 and interior>=7,'accepted':exterior==10 and interior==10,'criteria':criteria,
      'findings':['r01 roof color, eave height, dormer glazing, bulkhead and stair/ceiling details improved, but are not a full correction.','Bulkhead modeled approximately X 299.5–301.5 versus research X 302.23–304.05; verify source alignment before moving. Roof dormer shapes and porch remain simplified.','Dining table and chairs overlap the sofa in main interior; upper wardrobe intersects bed and roof; wing furniture also crowds circulation. Exterior siding appears on inner wall faces, glazing is opaque.','Stair view shows ceiling across upper flight, apparently blocking headroom; verify by section and cut a proper opening. Bath fittings are not consistently enclosed and rooms are schematic.','No direct house interior photographs or as-built plan; S15 is another property. Basement excluded by prior brief, so whole-building interior is incomplete.'],
      'targeted_fixes':['Reconcile bulkhead position and roof/dormer intersections against source orthophoto and LiDAR; refine porch and openings when unobscured images become available.','Cut continuous stair and landing clearance through ceiling and floor; check headroom, rail connections and circulation in section.','Separate sofa, dining set and fixtures; enclose bathrooms, connect rooms with usable doors and apply interior wall finishes.','Obtain actual on-site interior and facade evidence; identify all inferred details and basement scope.'],
      'evidence':{'source_aerial':'../sources/s01_esri_z20_2023_ortho_clean.jpg','source_lidar':'../sources/s02_lidar_3dep_2018_elevation_sections.jpg','source_comparable_not_subject':'../sources/s15_weida_lutz_chauncey_interior_palette.jpg','prior_review':'../review_r01/result.json','research':'research/second_pass/buildings/massing_the_moosehead_lounge_f81529e/README.md','renders':RENDERS,'method':'Windows Blender 5.3.1 factory startup reopening exact saved asset; temporary camera, world and inspection lights; cutaway hides roof, gables, dormers, selected upper floors and ceilings in memory. Cutaway may combine levels; asset never saved. No master or alignment verification.'}}
if __name__ == '__main__':
    result=evaluate()
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
