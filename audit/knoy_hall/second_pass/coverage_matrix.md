# Knoy Hall: coverage matrix (second pass, 2026-12-07)

Face ids follow the builder (`build_knoy_hall_geometry.py`). Ring vertices v0..v28 are the verified GIS ring (clockwise). "Photo" means a public photo shows that face clearly enough to count openings; "partial" means it shows the face obliquely or in part.

## Exterior faces x sources

| Face | Line | Faces toward | Storeys | Photos | Plan/ortho/LiDAR | Status of schedule |
| --- | --- | --- | --- | --- | --- | --- |
| ENT (porch, letters) | v22-v23 | E | 1 | featured, HIST152, p38, 1125 (partial), bldg75 (partial) | Esri, LiDAR | evidence |
| SED | v21-v22 | SE | 1 | 1125, HIST152 (partial), bldg75 (partial) | Esri, LiDAR | evidence (pane count approximate) |
| CH_A chamfer | v23-v24 | NE | 4 | HIST152, p38, bldg75 | LiDAR | evidence |
| D diagonal (stepped) | PH_n-v23 | NE | 2-4 (+penthouse blank) | HIST152, p38, bldg75 | LiDAR, Esri | evidence |
| SB_E | v24-v25 | E | 4 | bldg75, 1126 | LiDAR | evidence (4 strips) |
| NE ends NE14/16/18/20 | v14-v15 ... v20-v21 | NE | 4/3/2/1 | bldg75 (partial), 1126 (partial) | Esri, LiDAR | evidence for massing; pane counts estimate |
| NE jogs J15/J17/J19 | v15-v16 ... v19-v20 | SE | 4/3/2 | bldg75 (partial) | Esri | estimate (blank) |
| Risers (terrace back walls) | N1-B21-S1, N3a-B32-T32, N4a-B43-T43 | E/NE | above roofs | bldg75 | LiDAR, Esri | evidence (blank brick, pale coping) |
| S | v25-v26 | S | 4 | none | LiDAR, Esri, Gateway plan (south offices) | ESTIMATE |
| W3 (south-block west) | v26-v2 | W | 4 (R4 setback S4a-S4c) | none | LiDAR, Esri, Gateway plan | ESTIMATE |
| W_3_4 / W_4_Pw / W_8_9 | v3-v4, v4-P_w, v8-v9 | W | 4 | none | LiDAR, Gateway plan (west offices) | ESTIMATE |
| SW and W 1-storey bumps | v28-v0-v1, v4-v7 | W/N/S | 1 | none | Esri, LiDAR | ESTIMATE (service doors) |
| NW_13_14, NW_9_10 | v13-v14, v9-v10 | NW | 4 | none | LiDAR, Gateway plan | ESTIMATE |
| Tower (stair/elevator) | v10-v13, T | NW | 5 | bldg75 (top only) | LiDAR | evidence for massing; blank estimate |
| Penthouse | PH | all | 5 | bldg75 | LiDAR, Esri | evidence (blank, flush with D) |
| Roof: membranes, parapets | all zones | - | - | PV story photo | LiDAR (heights), Esri, IndianaMap | evidence |
| Roof: PV (28) + solar thermal | R4 south | - | - | PV story photo | Esri, IndianaMap | evidence (count stated) |
| Flagpole (US over Indiana) | tower roof | - | - | p38 | LiDAR (pole) | evidence |

## Interior spaces x sources

| Space | Level(s) | Sources | Status |
| --- | --- | --- | --- |
| Floor levels L1-L4 (4.47 m floor-to-floor) | L1-L4 | Gateway p24 elevation datum (14'-8"), LiDAR roof steps, facade strip heights | evidence |
| Penthouse / tower level L5 | L5 | LiDAR, bldg75 photo | evidence for massing; contents estimate |
| L1 layout (corridor loop, central labs, NE wing rooms) | L1 | Liu Fig. 3.19(d), CERIAS Fig. 3.3, first-pass trace | evidence (+/-1 m registration) |
| L2-L4 typical layout | L2-L4 | Gateway p24 typical plan, first-pass trace | evidence (+/-1 m), clipped to each storey's footprint |
| Stair cores A (NE), B (W), C (SE) | L1-L4 | Gateway p24 | evidence |
| Washroom cores (W bar) | L2-L4 (L1 assumed same stack) | Gateway p24 fixtures | evidence for L2-L4; L1 estimate |
| Entrance porch, vestibule, lobby/corridor finishes | L1 | featured/HIST152/p38 (porch), psd 4198 (finishes) | evidence for finishes; vestibule depth estimate |
| Large central teaching labs | L1-L4 | Liu ("big central lab area"), Gateway p24 large rooms | evidence for location; furniture estimate |
| High-bay lab with polar crane and mezzanine | basement (assumed) | e-Archives pbuildings 4 | evidence of existence; location unknown (windowless) - not modelled, see interior_layout.md |
| Upper/Lower basement | B | BEP labels, room numbers B029/G007 | presence only - not modelled, see interior_layout.md |
| Elevator | L1 | Purdue IT KB 2428 (printer near elevators by the back entrance next to LMBS) | presence only; placed with the west stair core as an estimate |

## Gaps that limit the score

- No public photos of the S, W, NW and N faces. Their schedules are estimates continuing the east-side ribbon system.
- No public basement plan; the high-bay lab location is not documented.
