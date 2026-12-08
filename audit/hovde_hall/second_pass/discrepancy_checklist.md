# Hovde Hall discrepancy checklist: first-pass asset (r00, sha 05de9525...) against the evidence

Status column: **fixed in r01** once the second-pass builder addresses it; the r01 change log records how. Rows 24-28 compare r01 with the research update of 2026-12-07 (research commit d902de48), made after the r01 build.

| # | Area | First pass (r00) | Evidence | Required correction | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Roof | brick box with a flat slab roof | LiDAR + ortho: tile hips (about 30 deg) from the 15.05 eave to two flat membrane decks at 17.3; red-tile cross gable (ridge 19.5) over the central block with front and rear pediments; rooftop units | rebuild the whole roof | fixed in r01 |
| 2 | Vertical datum | some geometry below grade (down to z -4.85) | asset rule z >= 0; nothing below grade is visible | remove sub-grade geometry | fixed in r01 |
| 3 | Front wing F01 windows | plain openings | e-Archives 601/603/1123/2741/608, Herzog 02: stone architraves with pediment hoods alternating T,S,T,S,T outward from the portico | add surrounds and hoods | fixed in r01 |
| 4 | Wing elevation bands | simple belt courses | Herzog 02 calibrated: base course, water table 2.65-3.80, belt course 10.99-12.14, soldier course, frieze, dentils, cornice 14.67-15.05, antefixes | rebuild the elevation to the measured bands | fixed in r01 |
| 5 | Pavilions | not distinguished | 598/605/610/2253 and the 2019 rear capture: 4 limestone pilasters F01-F02, 3 bays, limestone ground storey, F03 in brick with finials | model the frontispieces front and rear | partly fixed in r01 (front G storey wrong, see 25) |
| 6 | End faces | plain brick | 604 + 2009 capture: 5 bays, limestone F01-F02 between 6 pilasters, carved spandrel panels, limestone ground storey, F03 brick | model the end faces | partly fixed in r01 (five bays, see 24) |
| 7 | Portico columns | start at ground level | Herzog 02, 195, 601: columns stand on plinths at the portico floor (3.68-3.99) | columns on plinths at F01 | fixed in r01 |
| 8 | Portico width | 14.64 m (GIS cornice outline) | Herzog 02 calibration: stone face 13.6 m, cornice 14.64 | stone face 13.6, cornice to the GIS line | fixed in r01 |
| 9 | Portico entablature height | below or level with the wing cornice | Herzog 02: the portico entablature (14.15-16.67) rises above the wing cornice (15.05) | raise the entablature, add the pediment and acroterion | fixed in r01 |
| 10 | Portico back wall | generic | Herzog 02: 5 bays, doors with diamond transoms in C2-C4, windows C1/C5, tall F02 windows, near-square F03 windows | rebuild the back wall | fixed in r01 |
| 11 | Portico side faces | none | 601: glazed window and an opening to the loggia per floor, ground door | add side-face openings | fixed in r01 |
| 12 | Grand stair | single block of steps | Herzog 02, 603, 2013 capture: three flights with two intermediate landings, cheek walls with pedestals, white picket railings, two pipe handrails | rebuild the stair | fixed in r01 |
| 13 | Interior: rotunda | circular rotunda at the centre | the window rhythm and the portico doors imply a rectangular lobby and corridor plan; no evidence of a rotunda | replace with a rectangular lobby | fixed in r01 |
| 14 | Interior: floor slabs | no intermediate slabs | GIS levels F01 3.99, F02 7.97, F03 (11.6, see 15) | add slabs at every level, clear of all windows | fixed in r01 |
| 15 | F03 level | n/a | GIS F03 12.16 is at the measured F03 sill line (12.14) | floor at 11.60 behind the belt course; document the deviation | fixed in r01 |
| 16 | Roof monitor | n/a | 598/605 show a 1940s central monitor that the 2018 LiDAR no longer shows | follow the LiDAR (current state); note it | fixed in r01 |
| 17 | Rear projection | not distinguished | 2019 capture + LiDAR: limestone projection with pilasters, rear pediment, G connector door | model it | partly fixed in r01 (see 26) |
| 18 | Elliott connector | not modelled | LiDAR shows a 7.5 m connector outside the Hovde footprint | not modelled (belongs with Elliott); documented | n/a |
| 19 | pbuildings 609 | n/a | an Italianate building, not Hovde | excluded as mis-catalogued | n/a |
| 20 | Furniture: boardroom | microphones and portfolios spread about 10 m along a 5.5 m table; head-chair backs and bases about 4.7 m from their seats | geometry check | re-place every piece on the table and under its seat | fixed in r01 |
| 21 | Furniture: flags and coffee table | flags outside the room; coffee table 2.5 m across | geometry check | flags inside the office; coffee table scaled | fixed in r01 |
| 22 | Furniture floor level | furniture at z 4.5 | F02 floor 7.97 | move furniture onto the slabs of its rooms | fixed in r01 |
| 23 | Site items | benches, bike racks, planters, urns, plaza paving inside the asset | site work is outside the building asset | remove; note in the change log | fixed in r01 |

## r01 against the research update (d902de48)

| # | Area | r01 | Evidence | Required correction | Status |
| --- | --- | --- | --- | --- | --- |
| 24 | End faces | five bays, six pilasters including corner pilasters, spandrel panels between F01 and F02 | `second_pass_findings.md` (pbuildings 405/374, e-Archives 604, 2009 Street View): six bays; outer brick bays 1 and 6 with stone architraves; limestone frontispiece over bays 2-5 with five colossal pilasters, triangular F01 hoods and finials; no corner pilasters; limestone G storey with twin doors in bays 3-4 and a bronze lantern | rebuild both end faces | fixed in r02 |
| 25 | NE front pavilions, G storey | central door with a stone surround | Debris 25666 via `second_pass_findings.md`: three G windows, no door | three windows | fixed in r02 |
| 26 | Rear central projection | limestone flanks and bump, rear pediment over the full projection width | `second_pass_findings.md`, pbuildings 404/414, 2019 rear capture: 1-bay flanks in red brick with a limestone G storey and the wing cornice; 3-bay bump with red-brick fields between four limestone pilasters; pediment over the bump only, with an oval oculus and an acroterion | rebuild the rear projection | fixed in r02 |
| 27 | Trustees' Room | two doors on the entry wall, two pendants | pada 196 via `interior_layout.md`: one centred panelled double door with fluted pilasters and an overdoor, three bowl pendants on the centreline | rebuild the entry wall and the lighting | fixed in r02 |
| 28 | F02 corridor | plain walls | `interior_layout.md`: portraits of past presidents hang along the F02 corridor | add the portrait row | fixed in r02 |
