# Knoy Hall: discrepancy checklist (first-pass asset 45e8c72b... vs evidence)

Status key: OPEN = still wrong in the current asset; FIXED rNN = corrected in that revision.

| # | First-pass condition | Evidence | Required correction | Status |
| --- | --- | --- | --- | --- |
| 1 | Uniform ~20 m shell over the whole footprint: every face 4-5 storeys of ribbon glass | LiDAR roof steps (4.40/5.32/9.79/14.27/18.73/22.40), bldg75 photo, Esri | Rebuild the massing by zone: 1-storey entrance block and bumps, 2-, 3- and 4-storey stepped NE terraces, 4-storey south block and west bar, penthouse and tower | OPEN |
| 2 | L5 slab and roof deck across the whole footprint at ~18-19 m | LiDAR, Gateway p24 (4 storeys of 14'-8") | Floors only where each zone has storeys; roofs per zone at the LiDAR heights | OPEN |
| 3 | Penthouse box at x -6.9..8.1, y -16.1..3.9 | Esri/IndianaMap roof, LiDAR, bldg75 | Penthouse on the west bar flush with the D face (PH polygon); separate stair/elevator tower at the NW (T polygon) | OPEN |
| 4 | Small PV block at y -35..-27, z 19.35 | 2017 PV story photo, orthophotos | 28 panels (14 x 2) on tall A-frame racks with steep south tilt near the south parapet, plus lower solar-thermal row | OPEN |
| 5 | Entrance canopy and lettering on the south face (y -46.4) | featured, HIST152, p38 photos | Recessed porch with pale soffit on the east ENT face; silver serif letters "KNOY HALL OF TECHNOLOGY" on the brick fascia above it; approach walk/ramp with brick walls and pipe rails | OPEN |
| 6 | Basement slab at -6.71 and columns to -6.71 | sp_render places ground and eye cameras at the asset's lowest point; no public basement plan | Remove below-grade geometry; document the basement (BEP "Upper/Lower Basement") in interior_layout.md | OPEN |
| 7 | Stair core C (13.0..15.6, -46.6..-42.1) passes through the south wall | Gateway p24 (SE stair inside the corner) | Move the core inside the wall line | OPEN |
| 8 | Interior objects unparented (parent None) | asset rule: everything under AssetRoot | Parent all to AssetRoot keeping world transforms | OPEN |
| 9 | Floor levels 0.15/4.48/8.96/13.44/17.92 | entrance landing about 0.45 above the plaza; LiDAR R1 roof 5.32 = L2 + 0.40; 14'-8" floor-to-floor | FFL 0.45/4.92/9.39/13.86/18.33; move partitions, doors, fixtures and stairs to match | OPEN |
| 10 | Ribbon glass identical on every face, no setbacks, no porch | photos above | Face-by-face opening schedule (see dossier and builder) | OPEN |
| 11 | Brick dark and uniform, mortar grid conspicuous | featured/HIST152 photos | Red-brown modular brick, subdued light mortar, pale cream copings | OPEN |
| 12 | Flagpole and flags missing | p38 photo (US flag above Indiana flag above the roof line) | Flagpole on the tower roof with two flags | OPEN |
| 13 | Ground-floor trace partition 04 runs through the vestibule; partitions pass through the new porch/lobby | porch/lobby evidence | Remove partition pieces inside the vestibule/lobby; clip all partitions to the storey footprint | OPEN |
| 14 | Interior had no ceilings or lights; glazing read as dark tinted panels | brief 1.5 | Acoustic ceilings with troffers, glass-like glazing showing faint interiors | OPEN |
| 15 | Verified footprint has two 1-storey bumps on the west face (ring v4-v8, local y 2.7..13.5, and v27-v1, y -33.4..-29.3, reaching x -22.4) | REA Gateway site plan (2019-21) and current Esri z20 imagery show a straight west face with the paved service drive/yard there; history pages: Michael Golden Hall removed 1982, MGL demolished from 2020 | Keep the bumps (verified footprint, no_footprint_regression gate) as 1-storey brick volumes at the LiDAR bump height; record as an uncertainty (probably former MGL connectors) | KEPT (documented uncertainty) |
| 16 | West-face doors | REA site plan '02 KNOY Access' markers on the west face near the NW end (y about +25..+28) and near the SW end (y about -29), plus the east ENT main entrance | Door openings with simple canopies/stoops at both west-face marker positions | OPEN (check r01b) |
