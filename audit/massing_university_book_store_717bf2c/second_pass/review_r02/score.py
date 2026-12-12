"""Reproduce the reviewer-assigned scores; judgments require inspection of cited images."""
import json, pathlib
p=pathlib.Path(__file__).parent
criteria={
'exterior':[
('Identity, silhouette and footprint',1.4,2,'Recognizable corner lantern and stepped wings; simplified outline relative to dossier.'),
('Facades and openings',1.1,3,'S01-S03, S06-S08 versus entrance and northwest: west rhythm approximate; south entry is shallow with straight returns, dark panes and undersized sign.'),
('Details and materials',0.8,2,'S02-S08 versus hero and entrance: seams improved but overscale; brick appears broad vertical stripes, signage and lantern framing simplified.'),
('Roof and rear',1.0,1.5,'Roof tiers, chimney and additional equipment present; details approximate and rear poorly observed.'),
('Integrity and evidence',1.0,1.5,'Clean reopen, hash, collection and packed image check; no master/alignment review; remaining source gaps.')],
'interior':[
('Spatial layout and circulation',1.4,2.5,'Hall, spine, annex and stair are present; upper and service spaces are sparse, stair is an estimate.'),
('Furnishing and functions',1.4,3,'S17/S22-S27 versus eye-level views: more fixtures but repeated block merchandise and sparse, schematic racks; checkout and totem not convincing.'),
('Openings and exterior connection',0.7,1.5,'Corner glazing exists; dark entrance glass and straight shallow vestibule do not match S06-S07.'),
('Surfaces and lighting',0.7,1.5,'Plain floor and ceiling, weak tile/grid and troffer detail versus S17/S22-S25; review lights supplement saved scene.'),
('Evidence and unresolved spaces',0.9,1.5,'Interior photographs support main hall; annex, upper floor, stair and back of house remain unverified.')]
}
c={k:[dict(criterion=n,score=v,max_score=m,evidence=e) for n,v,m,e in rows] for k,rows in criteria.items()}
a={k:round(sum(x['score'] for x in v),1) for k,v in c.items()}
r={'asset_sha256':'0c45ab23f27e142424911e23620b95470d040283984e88d598658c5592c5ad75','exterior_score':a['exterior'],'interior_score':a['interior'],'score':min(a.values()),'score_definition':'minimum of exterior and interior','target_score':7.0,'passed_7':all(v>=7 for v in a.values()),'accepted':all(v==10 for v in a.values()),'criteria':c,
'findings':[
'R01 canopy seams are now generally attached and roof plant, retail fixtures, a stair and a corner display have been added.',
'S01-S03 and S06-S08 show finer masonry and larger legible dimensional serif lettering. Rendered masonry presents conspicuous vertical bands and signage is small and dark; west opening rhythm remains approximate. Sun direction makes the entrance dark and limits material assessment.',
'The south entry remains shallow and straight-sided, with less apparent porch depth and framing than the photographed splayed entry. Glazing is dark in these views; the corner window does show some interior.',
'S17 and S22-S27 show varied merchandise, garments, signs, lighting and checkout; the model is dominated by repeated simple boxes and near-identical shelving, without a convincing photographed totem or retail atmosphere.',
'The stair and annex fixtures are plausible inventions, not verified layouts. The upper/service room remains bare; no claim of historical accuracy is justified.',
'Bounding-box min Z is -0.005 m, slightly below the dossier ground constraint; evaluated mesh vertices were not measured. Footprint and master placement were not verified.' ],
' targeted_fixes'.strip():[
'Rebuild west openings and south vestibule to S01-S08 bay schedule, including splayed returns, porch and transparent readable entry.',
'Correct brick mapping and scale to running bond; improve sign size, placement and legibility, awning rib proportions, cupola framing and trim against sources.',
'Develop source-matched merchandise variety, clothing, signs, checkout, totem and ceiling/floor details; use the photographs to place them.',
'Check stair clearance and landing, ground minimum and actual footprint; keep stair, annex and hidden service areas clearly labeled estimates until sources establish them.' ],
'evidence':{'sources':'../sources/ and research/second_pass/buildings/massing_university_book_store_717bf2c/README.md and interior_layout.md','prior_review':'../review_r01/result.json','renders':sorted(x.name for x in p.glob('*.png')),'geometry':'geometry.json','method':'Fresh factory-startup Windows Blender 5.3.1 reopen; review cameras and lights added in memory; roof/ceiling hidden only for cutaway; no save. Scores are visual judgments, not geometry certification. Rear lower walls, eastern frontage, annex and stair lack adequate direct views.'}}
(p/'result.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({'exterior':a['exterior'],'interior':a['interior'],'passed_7':r['passed_7']}))
