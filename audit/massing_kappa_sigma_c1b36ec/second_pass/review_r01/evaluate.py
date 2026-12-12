"""Run from repository root: python3 audit/massing_kappa_sigma_c1b36ec/second_pass/review_r01/evaluate.py.
Scores are independent visual judgments, not automatic geometry verification. Run render.py with Blender 5.3 as documented in review.md before reevaluating.
"""
import hashlib,json,pathlib
p=pathlib.Path('modular/buildings/massing_kappa_sigma_c1b36ec.blend')
h=hashlib.sha256(p.read_bytes()).hexdigest()
expected='8d098b5e252d2c18750acb3a4779b523aca11b51339f6f36b1c9a17759e3564f'
if h!=expected: raise SystemExit('Asset differs from reviewed revision: '+h)
criteria={
 'exterior':{
  'identity_and_mass':{'score':1.6,'max':2,'note':'Multiple wings, prominent front gables and twin chimneys read as the building; footprint not independently surveyed.'},
  'roof':{'score':1.0,'max':2,'note':'Pitched roof and dormers present; intersections, hips and clipped gable simplified, with conspicuous black intersection.'},
  'openings_and_entrance':{'score':1.2,'max':2,'note':'Facade rhythm and portal represented; segmental five-light windows are rectangular, entry arch and dormers are crude.'},
  'materials_and_detail':{'score':0.9,'max':2,'note':'Brick is untextured, sash/glazing opaque and half-timber detailing simplified.'},
  'coverage_and_rear':{'score':1.1,'max':2,'note':'Deck and rear wings present; shadowed rear/alley details remain uncertain and modeled schematically.'}},
 'interior':{
  'program_and_layout':{'score':0.7,'max':2,'note':'First floor suggests common rooms and dining, but open partitions and estimated upper floor do not establish coherent room circulation.'},
  'distinctive_rooms':{'score':0.5,'max':2,'note':'Billiards, dining and library have placeholder furniture; photographed vault theatre and detailed library paneling are missing.'},
  'construction_and_circulation':{'score':0.3,'max':2,'note':'Floors and crude partial stair exist; full connected stairwells, doors, upper partitions and baths are absent.'},
  'finishes_and_furnishings':{'score':0.5,'max':2,'note':'Objects are simple blocks; ceiling grids, wainscot, correct floors, kitchen fittings and photo-specific furnishings largely absent.'},
  'windows_and_lighting':{'score':0.4,'max':2,'note':'Opaque window panels prevent real exterior connection; views required temporary review lights; no reliable interior lighting.'}}}
ex=round(sum(x['score'] for x in criteria['exterior'].values()),1); ins=round(sum(x['score'] for x in criteria['interior'].values()),1)
r={'asset_sha256':h,'exterior_score':ex,'interior_score':ins,'score':min(ex,ins),'score_definition':'Lower of exterior and interior scores, so both must meet target.','target_score':7.0,'passed_7':ex>=7 and ins>=7,'accepted':ex==10 and ins==10,'criteria':criteria,
'findings':['Recognizable massing does not compensate for simplified roof junctions and inaccurate arched openings.','The photographed theatre vault, bathrooms, residential partitions and complete stairs are not modeled; room furniture is schematic.','No reliable evidence establishes exact rear openings or unphotographed interior partitions. The omitted basement is also undocumented.','Review uses temporary lighting and hides upper objects for the cutaway only; asset was never saved.'],
'evidence':['hero_southwest.png','hero_southeast.png','rear.png','entrance.png','roof.png','interior_billiards.png','interior_dining.png','interior_library.png','cutaway.png','../sources/308north_exterior_05_portal_terrace_closeup.jpg','../sources/308north_interior_07_billiards_arched_window.jpg','../sources/308north_interior_08_knotty_pine_library.jpg','../sources/308north_interior_09_vaulted_theatre_south.jpg','../../../../research/second_pass/buildings/massing_kappa_sigma_c1b36ec/interior_layout.md'],
'concrete_targeted_fixes':['Rebuild roof intersections, clipped/hipped ends and connector dormer against orthos and measured roof schedule.','Replace both five-light rectangular front openings with segmental arched windows; refine portal fanlight, dormers, sills, timberwork and brick materials from closeups.','Model the photographed dining room, billiards, library, night kitchen and theatre vault with appropriate finishes, ceiling grids, fixtures and furniture.','Add coherent upper-floor rooms, bathrooms and connected stairs while labeling unverified placements as estimates; replace opaque glazing with credible window assemblies.']}
out=pathlib.Path(__file__).with_name('result.json'); out.write_text(json.dumps(r,indent=2)+'\n'); print(json.dumps({'exterior':ex,'interior':ins,'passed_7':r['passed_7']}))
