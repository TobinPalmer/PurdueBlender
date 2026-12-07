STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/knoy_hall/research_report.md: initial ranked evidence-gap audit upon joining running building knoy_hall (Split research mode, brief 1.7/1.8)

Verified:
- Read `research/second_pass/buildings/knoy_hall/README.md` (lines 1-152) and `interior_layout.md` (lines 1-96) -> existing second-pass exterior and interior dossier reviewed
- Read `audit/knoy_hall/second_pass/reference_index.json` (18 sources, 8 logged negative searches) and listed `audit/knoy_hall/second_pass/sources/` (20 JPEGs) -> provenance inventory confirmed
- Read `audit/knoy_hall/second_pass/status.json`, `HANDOFF.md`, `change_log.md`, `coverage_matrix.md`, `viewpoint_log.json`, `discrepancy_checklist.md`, `lidar_zones.json`, and `audit/batch4_knoy/independent_grade_r23.json` -> no second-pass `review_r*` folders exist yet (`reviews: []` in `status.json`); r01 (`2dfb059bc7f3...`) awaits primary review; first-pass grade was 8.1/10
- Inspected downscaled contact sheets (`cache/knoy_hall/renders/photos_sheet_a.jpg`, `photos_sheet_b.jpg`) and plan crops (`gateway2018_p24_highres_crop.jpg`, `rea_gateway_site_plan_knoy_crop.jpg`) -> confirmed untapped CAD base-map and plan-wall window/solid evidence to extract next

Unverified:
- S, W, N, and NW exterior opening schedules: no registered exterior photographs verified yet (marked `evidence_unobtainable` in `status.json`; next step in gap hunt)
- Exact building identity in `bsa_dudley_highbay_44` window view: unconfirmed whether brick facade seen through Dudley high-bay window is Knoy West face

Skipped (out of scope):
- Asset, builders, renders, `status.json`, `HANDOFF.md`, and `change_log.md`: owned by the Opus modeler (`a13ac93f-37d1-4e5b-b2b7-fd857a1ca218`) under brief 1.7

Concerns:
- `status.json` currently lists a blocker (`evidence_unobtainable` for S, W, N, NW faces), and no second-pass `review_r01` exists yet (`reviews: []`), so reviewer-flagged defects on r01 are not yet available; gap ranking below uses `status.json`, `HANDOFF.md`, `discrepancy_checklist.md`, `coverage_matrix.md`, the dossier, and first-pass `independent_grade_r23.json`.
- Preliminary inspection of `gateway2018_p24_highres_crop.jpg` and `archives_PPBUC01785_cdm1125_exterior.jpg` indicates that solid-wall vs window-band extents on S, W, NW, and NE terrace faces can be constrained much more tightly from the high-res PDF vector/raster plans, historic aerials, and neighbor-building archives (Lambertus, Dudley, Potter, Electrical Engineering, MGL).

---

# Ranked Evidence Gap List (`knoy_hall`, Mode: Exterior and Interior)

Ranked highest visual and rubric-score / gate impact first.

### Gap 1 — South (`S`), West (`W3`, `W_3_4`, `W_4_Pw`, `W_8_9`), North-West (`NW_13_14`, `NW_9_10`, `TW_*` tower), and North faces: missing photographic coverage and estimated opening schedules
- **Face / feature:** Exterior `S` (32.35 m), `W3` (32.21 m), `W_3_4` (17.19 m), `W_4_Pw` (9.26 m), `W_8_9` (11.31 m), `NW_13_14` (21.65 m), `NW_9_10` (5.42 m), and `TW_10_11..12_13` tower faces.
- **What is missing or doubtful:** Zero confirmed ground or oblique photographs; L1–L4 ribbon-window runs, solid brick interruptions (e.g., at the west stair/washroom core and SE stair core C), mullion bays, and operable hopper sashes are currently extrapolated estimates. Also `bsa_dudley_highbay_44` is unconfirmed.
- **Where flagged:** `status.json` lines 18–22 (`evidence_unobtainable` blocker); `HANDOFF.md` line 29; `discrepancy_checklist.md` item #10 (line 16); `coverage_matrix.md` lines 17–22, 46; `README.md` lines 113, 128–130, 152; first-pass `independent_grade_r23.json` line 60.
- **Likely effect on score:** **Critical (Gate `reference_coverage` + Exterior `Windows and openings` [3.0 max] and `Consistency across views` [1.0 max], ~1.0–2.0 pt risk).** Unverified multi-face schedules cap supported exterior points below 9.5 unless backed by oblique/background photos (neighbor buildings, historic MGL/EE/Potter/Grant St aerials, Flickr, Indiana historic ortho/oblique) and high-res plan-wall window extraction from `2018-05-31_knoy_massing_studies.pdf` p. 24 and `Xiaoyu_Liu.pdf`.

### Gap 2 — NE stepped wing ends (`NE14`, `NE16`, `NE18`, `NE20`), SE return jogs (`J15`, `J17`, `J19`), and 1-storey diagonal (`SED`): uncertain window presence, pane counts, and strip endpoints
- **Face / feature:** Stepped NE wing end faces `NE14` (4-storey), `NE16` (3-storey), `NE18` (2-storey), `NE20` (1-storey), SE-facing jogs `J15`/`J17`/`J19`, and `SED` (17.76 m 1-storey diagonal).
- **What is missing or doubtful:** `coverage_matrix.md` marks `NE14..20` pane counts as estimated, `J15/17/19` as estimated blank, and `SED` north-end strip extent/pane count as approximate. Close inspection of `archives_PPBUC01785_cdm1125_exterior.jpg`, `archives_PPBUC01786_cdm1126_exterior_winter.jpg`, `purdue_campus_bldg75_historic_photo.jpg`, Street View pano `37BzxutMJc4KJ68n5M55xw` metadata, and Gateway p. 24 perimeter wall lines is needed to verify which of `NE14..20` and `J15..19` are blank brick vs fenestrated and exact `SED` bay divisions.
- **Where flagged:** `README.md` lines 48–49, 111–112; `coverage_matrix.md` lines 10, 14–15; `change_log.md` line 22.
- **Likely effect on score:** **High (Exterior `Windows and openings` [3.0 max] & `Consistency across views` [1.0 max], ~0.4–0.8 pt risk).** Visible in `northeast`, `east`, `southeast`, and matched views (`match_1125`, `match_1126`, `match_bldg75`).

### Gap 3 — West-face 1-storey GIS bumps (`v4-v8`, `v27-v1`) and west service entrances / loading dock (`discrepancy_checklist.md` items #15, #16)
- **Face / feature:** West bumps `R1_Wbump` (`v4..v7..P_w`) and `R1_SWbump` (`v27..v28..v0..v1`), plus west service doors at local `y ≈ +25..+28` and `y ≈ -29`.
- **What is missing or doubtful:** Discrepancy #15 remains `KEPT (documented uncertainty)`: the verified GIS footprint includes two 1-storey west projections (LiDAR roof 4.40 m in 2018), whereas the 2019–21 REA Gateway plan and post-2020 Esri orthophoto show a straight west wall after Michael Golden Laboratories demolition, plus CAD linework for stairs/loading dock at `07 Service Area`. Door positions, widths, canopies/stoops, and pre- vs post-2020 connector history lack exact measurements or historic MGL-junction photos.
- **Where flagged:** `discrepancy_checklist.md` items #15–16 (lines 21–22); `README.md` lines 142–147; `change_log.md` lines 27–28, 52.
- **Likely effect on score:** **High (Gate `no_unresolved_material_discrepancy` / `no_footprint_regression` & Exterior `Signature architecture` [2.5 max], ~0.3–0.6 pt risk).** Needs reconciled historical aerials (pre-2020 vs 2023 IndianaMap) and scaled CAD extraction from the REA site plan so reviewers see an unambiguous, documented resolution.

### Gap 4 — Main East Entrance (`ENT`) porch, storefront, fascia lettering, and SE approach ramp/walk geometry
- **Face / feature:** `ENT` (v22–v23, 13.44 m), recessed porch, bronze storefront, `"KNOY HALL OF TECHNOLOGY"` serif lettering, and SE approach ramp/stairs/planter walls.
- **What is missing or doubtful:** Porch width/depth, storefront mullion/transom divisions, letter height/kerning, and approach-walk bearing (estimated at 35° S of E), length (12.5 m), stair/ramp split, and retaining-wall curves are currently multi-photo estimates, though detailed grey CAD survey linework is visible on `rea_gateway_site_plan_knoy_crop.jpg` and perspective cues exist in `featured`, `hist152_2018`, `p38`, `1125`, and `1126`.
- **Where flagged:** `README.md` lines 50–51, 59, 72; `interior_layout.md` lines 48–51; `change_log.md` lines 23–24, 50.
- **Likely effect on score:** **Medium-High (Exterior `Signature architecture` [2.5 max], ~0.3–0.5 pt risk).** Primary focal point of `east`, `southeast`, `eye_east`, and four matched photo comparisons.

### Gap 5 — Rooftop equipment, mechanical penthouse/tower details, and current PV + solar-thermal array layout
- **Face / feature:** Roof zones `R4_south`, `R4_north`, `R3_terrNE`, `R3_strip`, `R2_terr`, `R1_NE`, `R5_PH`, `R5_T`.
- **What is missing or doubtful:** Exact positions, footprints, and heights of white rooftop mechanical units (one visible in `gateway2018_p38`), exhaust vents, paver walkways, solar-thermal collector count/tilt, and verification of the 2017 28-panel PV array in 2023+ orthophotos and 2018 QL2 LiDAR point clusters.
- **Where flagged:** `README.md` lines 39, 60, 73, 75; `change_log.md` line 51; `independent_grade_r23.json` line 47.
- **Likely effect on score:** **Medium (Exterior `Proportions, massing and roof` [2.0 max], ~0.2–0.4 pt risk).** Directly visible in `roof` and oblique `southeast`/`southwest`/`northeast`/`northwest` views.

### Gap 6 — Exterior material and colour calibration (brick, mortar, limestone/precast coping, walk concrete, bronze frames)
- **Face / feature:** All masonry walls, parapet copings, bronze window frames/spandrels, and plaza/ramp concrete.
- **What is missing or doubtful:** Exact brick course module/bond, sunlit vs shaded chromaticity comparison across independent photos (`featured`, `hist152_2018`, `p38`, `1125`, `1126`), coping material/drip-edge profile, and ramp concrete value (`HANDOFF.md` notes r02 brick-colour tweak pending).
- **Where flagged:** `README.md` lines 56–58, 76; `HANDOFF.md` lines 11, 30.
- **Likely effect on score:** **Medium (Exterior `Materials and colour` [1.5 max], ~0.2–0.4 pt risk).**

### Gap 7 — Interior layout registration, classroom/lab/atrium photo evidence, and L1 entrance/elevator/stair details
- **Face / feature:** Interior L1–L4 room layouts, L1 entrance vestibule/lobby, elevator core, stair cores A/B/C, and signature teaching labs / classrooms.
- **What is missing or doubtful:** Only one post-construction interior photo (`psd4198_knoy_hallway_2009.jpg`) is in `reference_index.json`. Room numbers from `gateway2018_p24` (`201`–`289`), Purdue Polytechnic lab/classroom pages (e.g., Knoy classrooms, AT/CIT/ECET/MET/CGT labs, Knoy lobby/atrium), L1 plan details in `Xiaoyu_Liu.pdf` / `cerias_2012_fig3_3` / `BEP_2019.pdf` (pages 3–6 in cache!), and exact elevator/vestibule positions remain partially estimated.
- **Where flagged:** `interior_layout.md` lines 42, 51–58, 68–69, 85–96; `coverage_matrix.md` lines 34–42; `independent_grade_r23.json` line 61.
- **Likely effect on score:** **Medium (Interior `Layout follows evidence` [3.0 max], `Signature interior spaces` [2.0 max], `Interior materials, ceilings and lighting` [2.0 max], ~0.3–0.6 pt risk).** Needed to ensure interior >= 9.5 under brief 1.1/1.5.

### Gap 8 — Below-grade levels (`UPPER BASEMENT` / `LOWER BASEMENT`) and high-bay polar-crane lab (`earchives_pbuildings_4`) verification
- **Face / feature:** Basement levels (`B0xx` / `G0xx` rooms) and windowless double-height high-bay lab (`pbuildings` item 4).
- **What is missing or doubtful:** Confirm room-number prefixes (`B` vs `G` in Knoy room directories / Purdue classroom schedules) and verify that `G0xx` / high-bay lab has no above-grade exterior expression or walk-out/areaway, solidifying the brief 1.5 below-grade scope exclusion.
- **Where flagged:** `interior_layout.md` lines 29–36, 94–95; `coverage_matrix.md` lines 40–41, 47; `README.md` lines 125, 130.
- **Likely effect on score:** **Low-Medium (Interior `scope_exclusions` defense, ~0.2–0.5 pt risk if reviewer questions omitted `G0xx` or high-bay space).**

### Gap 9 — Matched-camera viewpoint calibration (`1125`, `1126`, `p38`, `hist152`)
- **Face / feature:** `viewpoint_log.json` camera poses (`earchives_pbuildings_1126` marked `low`, `earchives_pbuildings_1125` marked `low-medium`).
- **What is missing or doubtful:** Tighter geometric Sight-Ray / vanishing-point registration of `1125` and `1126` against GIS vertices so matched renders align cleanly with archival photos.
- **Where flagged:** `viewpoint_log.json` lines 9–10; `HANDOFF.md` line 30 (`match_1125 camera`).
- **Likely effect on score:** **Low (Review presentation & `Consistency across views` [1.0 max], ~0.1–0.2 pt risk).**
