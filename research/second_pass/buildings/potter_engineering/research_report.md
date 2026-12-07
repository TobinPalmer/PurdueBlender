STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/potter_engineering/research_report.md: initial ranked evidence gap list on joining running building (brief 1.7 / 1.8)

Verified:
- Read dossier (`research/second_pass/buildings/potter_engineering/README.md`, `interior_layout.md`), `audit/potter_engineering/second_pass/{reference_index.json,coverage_matrix.md,viewpoint_log.json,discrepancy_checklist.md,status.json,HANDOFF.md,change_log.md,lidar_face_calibration.json,lidar_edges.json}`, and `sources/*_index.json`.
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building potter_engineering --status` -> confirmed zero `review_r*` folders exist yet (`status.json` `reviews: []`, `r02` currently building/rendering).

Unverified:
- All 12 ranked evidence gaps listed below remain open at initial handover prior to gap-closing research passes.

Skipped (out of scope):
- Re-sourcing facts already backed by primary evidence in the existing first-pass and Opus modeler second-pass dossier (settled per brief 1.7 "Joining a building already in progress").
- Editing `audit/potter_engineering/second_pass/{coverage_matrix.md,viewpoint_log.json,discrepancy_checklist.md}` (owned by the modeler per handover `8f2946d5`; research findings go into `research/second_pass/buildings/potter_engineering/`, `audit/potter_engineering/second_pass/sources/`, and `audit/potter_engineering/second_pass/reference_index.json`).

Concerns:
- Initial `RESEARCH READY` handover checkpoint: 12 evidence gaps (including modeler `RESEARCH REQUEST 1..6`) remain queued for active investigation below.

---

## Ranked Evidence Gap List (Highest Visual / Score Impact First)

No independent review (`review_r*`) has run yet (`HANDOFF.md:74`, `status.json:15`). Gaps are compiled from the dossier (`README.md`, `interior_layout.md`), `coverage_matrix.md`, `discrepancy_checklist.md` (items 1-20), `reference_index.json`, `HANDOFF.md`, and `change_log.md`.

### Gap 1: West facade (`x = 8.7`, `y = -7.5..42`) and south-projection west return — no ground or oblique photo
- **Face / feature:** Main west precast run (`y = -4.62..19.15`, 14 modules, 6 F1 brick windows + 1 blank bay), west brick run (`y = 19.15..42`, 3+3 upper small windows at `y = 29.1..30.9`, 7 F1 small windows including 6 for Room 141 at estimated `y = 23.75..36.25`), and west face of south projection (`y = -7.5..2.15`).
- **Missing or doubtful:** Zero photographs of the west elevation (two Street View queries resolved inside WALC; `context_download_index.json`). Opening counts, F1 window positions, blank bay location, and brick/precast transitions rely solely on 2016 floor-plan wall ticks and 2018 LiDAR.
- **Where flagged:** `README.md:41-43,75,105,178`; `interior_layout.md:70`; `coverage_matrix.md:20,47`; `discrepancy_checklist.md` items 5, 14; `change_log.md:77`.
- **Likely score impact:** High (0.5-1.5 pts exterior under *Windows and openings* 3.0 and *Consistency across views* 1.0; `reference_coverage` gate risk).

### Gap 2: East precast facade (`x = 58.3`, `y = 2.67..51.19`) — oblique-only photos, module count (`30` vs `29`), and GIS vs LiDAR face line (`x = 58.3` vs `~59.1`)
- **Face / feature:** Full east elevation (`x = 58.3`), precast module rhythm, 15 F1 brick windows, and east building line.
- **Missing or doubtful:** (a) Seen only at steep obliques (`purdue_exterior`, `sv_north_entry_2017`, `sv_southeast_entry_2017`) with tree occlusion; module count (`30`, `+/-1` module, `<=1.5%` spacing difference vs `5'-4"`) comes from plan ticks. (b) Discrepancy item 19: GIS footprint places east face at `x = 58.3`, whereas 2018 LiDAR roof returns reach `x ~ 59.0-59.14` (`lidar_face_calibration.json` fits east edge `+0.84 m` and west edge `+0.38 m` outside GIS, `main_block_fit` `+1.22 m` wider than GIS; first pass had `x_max = 58.872`). Cause of the ~0.6-0.8 m difference is unresolved.
- **Where flagged:** `HANDOFF.md:75`; `README.md:178-179`; `coverage_matrix.md:14,48`; `discrepancy_checklist.md` items 13, 19; `change_log.md:22-23,75`; `lidar_face_calibration.json:6-58,423-426`.
- **Likely score impact:** High (0.3-1.0 pts exterior under *Windows and openings* 3.0 and *Proportions, massing and roof* 2.0; `no_unresolved_material_discrepancy` gate risk).

### Gap 3: West plaza deck (`x = 0.42..8.7`, `y = 19.3..45.4`) and rounded SW stair `1S05` (`x = 3.4..8.7`, `y = -0.6..2.6`) — estimated heights, railings, and deck details
- **Face / feature:** Elevated plaza deck over basement rooms `B047-B049` (parapet/rail, skylights/planters, paving) and rounded above-grade stair headhouse `1S05`.
- **Missing or doubtful:** No close-up photos; LiDAR on `1S05` and plaza rail is partially obscured by trees (`rail height +/-0.5 m`, `1S05` height/door/roof details estimated, deck finish estimated). `potter_supplemental_study.pdf` (92 pages, 2017 food-service/WALC-side options) has not yet been fully inspected for existing-condition west-plaza drawings or photos.
- **Where flagged:** `coverage_matrix.md:21-22,50`; `discrepancy_checklist.md` items 4, 15; `interior_layout.md:40,47,113`; `change_log.md:37-38,76`.
- **Likely score impact:** Medium-High (0.3-0.8 pts exterior in `west`, `northwest`, `southwest`, `eye_west` under *Signature architecture* 2.5 and *Proportions, massing and roof* 2.0).

### Gap 4: Signature interior spaces (`Malott Commons`, `K.S. Fu Room 234`, `Room 141`, `Lobby 1H01`) — zero interior photos and estimated Malott Commons location
- **Face / feature:** Interior F1-F3 public/signature spaces, Malott Commons placement, ceiling height (`2.75 m` above slab), and furnishings.
- **Missing or doubtful:** (a) Malott Commons (dedicated 2012) is unlabelled on the 2016 floor plans and placed in `1H01` east lobby as an `[Est]` estimate (`discrepancy_checklist.md` item 11). (b) No interior photographs found yet for Malott Commons, K.S. Fu Room 234, Room 141 (Siegesmund Library / post-2017 SMART "POTR lab"), or terrazzo corridors; SMART Lab video frame and uninspected pages of `potter_study.pdf` (282 pp.) / `potter_supplemental_study.pdf` (92 pp.) / Purdue 2012 dedication news not yet exhausted. (c) Ceiling height `2.75 m` and room furnishings/present occupant of Room 141 are `[Est]`.
- **Where flagged:** `README.md:170-175,179`; `interior_layout.md:18,21,36,67,70,81,89,102,118-131`; `coverage_matrix.md:38,42-43,51`; `discrepancy_checklist.md` items 10, 11; `change_log.md:50-52,78`.
- **Likely score impact:** Medium-High (0.4-1.2 pts interior under *Layout follows evidence* 3.0 and *Signature interior spaces* 2.0 if study PDFs or Purdue archives show actual location/appearance).

### Gap 5: Window sill/head heights (`+/-0.3 m`), sash profiles, precast panel relief, and south F1 7-bay storefront divisions
- **Face / feature:** Repetitive precast modules (`P`), upper window openings (`0.85 x 0.60 m`, sills `5.65 / 9.90 m`), `1'-4"` hoods, sloped sills, F1 square windows (`0.75 x 0.75 m`), and south F1 7-bay storefront (`S-G1..G7`, head `3.30 m`).
- **Missing or doubtful:** Vertical heights derived from oblique Street Views (`+/-0.3 m`) and text area (`5.4 sf`); exact panel recess depth (`0.41-0.71 m`), sloped sill profile, and south storefront mullion/transom spacing not checked against section/elevation drawings in `potter_study.pdf` (e.g., p. 64 `"ELEVATION"`, pp. 117-199) or `potter_supplemental_study.pdf` (p. 25 `"ELEVATION"`).
- **Where flagged:** `README.md:49-51,77,87-89,97,99,164-166,178`; `coverage_matrix.md:49`; `discrepancy_checklist.md` item 12; `change_log.md:76`.
- **Likely score impact:** Medium (0.2-0.6 pts exterior under *Windows and openings* 3.0 and *Signature architecture* 2.5; also governs interior ceiling clearance).

### Gap 6: Public corner entrances (`1H03` NE, `1H02` SE), `study_2016_ramp.jpeg` corner registration, and conflicting study compass labels
- **Face / feature:** NE and SE recessed brick portals, projecting precast canopies and square supports, concrete stairs/ramps/rails, and door/transom divisions.
- **Missing or doubtful:** `study_2016_ramp.jpeg` has `viewpoint: null` (`unregistered` in `reference_index.json:220-224` and `viewpoint_log.json:144-148`); 2016 study text conflicts on main-entrance direction (printed p. 48 "southwest" vs p. 52 "southeast"); NE canopy LiDAR height (`~3.5-4 m`) is marked uncertain; post-2017 accessible ramp/step changes around WALC/Grant St unverified.
- **Where flagged:** `README.md:22,27,53,76,102`; `reference_index.json:218-224`; `viewpoint_log.json:144-151`; `coverage_matrix.md:12,15`.
- **Likely score impact:** Medium (0.2-0.5 pts exterior in `northeast`, `southeast`, `eye_north`, `eye_south` under *Signature architecture* 2.5).

### Gap 7: NE and SE rounded "D" brick stair towers (`1S02`, `1S01`) — vertical slot counts and hidden curve faces
- **Face / feature:** Convex outer brick walls and straight returns of NE (`x = 48.2..52.7, y = 51.75..59.4`) and SE (`x = 48.35..52.7, y = -5.46..2.15`) stair towers.
- **Missing or doubtful:** Complete vertical slot count per floor/landing and angular placement on tree-obscured/unseen curve segments (`discrepancy_checklist.md` item 16; `README.md:100-101,162` models 2 slots/floor F1-F3 on NE east curve and SE south curve). Ground/F1 slot presence behind canopies/trees needs verification on F1/F2/F3 plan strips and leaf-off imagery.
- **Where flagged:** `README.md:100-101,162`; `discrepancy_checklist.md` item 16; `change_log.md:32,77`.
- **Likely score impact:** Medium (0.2-0.5 pts exterior under *Signature architecture* 2.5 and *Windows and openings* 3.0).

### Gap 8: North-face window AC / louver inserts (`P-X`, discrepancy item 20) and post-2017 facade exceptions
- **Face / feature:** F3 window AC units on north precast face (modules 1 and ~6 from west) and potential louvers/inserts behind tree-obscured bays (modules 2-3, 7-18) or other faces.
- **Missing or doubtful:** East AC unit position has `+/-1` module uncertainty; modules hidden by summer trees in 2017 Street View and post-2017 permanence of AC units are unverified.
- **Where flagged:** `README.md:51,98`; `HANDOFF.md:10-12,76`; `discrepancy_checklist.md` item 20; `change_log.md:76`.
- **Likely score impact:** Low-Medium (0.1-0.3 pts exterior in matched north comparisons).

### Gap 9: NW loading dock (`1H04`) and red sloped metal enclosure (`NW-R`, `x = 18.5..22.5`, `y = 51.75..55.1`)
- **Face / feature:** One-storey NW loading dock canopy/recess (`x = 6..18.3, y = 42..46.5`) and adjacent red standing-seam sloped enclosure over basement areaway `B038A`.
- **Missing or doubtful:** Dock canopy depth (`+/-0.3 m`), deep-shadow service door configuration (`1H04`), dock apron depression (`~0.3 m` omitted per `sp_render` ground rule), and exact roof slope, side-wall openings, function, and post-2017 permanence of the red metal lean-to.
- **Where flagged:** `README.md:55,103-104`; `interior_layout.md:50,54,60`; `coverage_matrix.md:23-24`; `discrepancy_checklist.md` items 6, 7; `change_log.md:76`.
- **Likely score impact:** Low-Medium (0.1-0.3 pts exterior in `northwest` and matched dock view).

### Gap 10: Penthouse "T" (`401`/`401A`/`4S04`) cladding/openings and rooftop mechanical equipment
- **Face / feature:** T-shaped mechanical penthouse (`strip x = 27.3..39.9, y = 11..43, roof 18.3 m`; `west arm x = 15..27.3, y = 31..39, roof 17.2 m`) and main/penthouse roof equipment.
- **Missing or doubtful:** Plan-vs-LiDAR outline offset (`+/-0.3 m` on 1 m LiDAR grid, `discrepancy_checklist.md` item 1); north, east, and west penthouse wall cladding/louvers/windows lack close oblique photos; rooftop units/vents are unresolved beyond coarse Esri World Imagery / 2018 LiDAR blobs (IndianaMap higher-res leaf-off orthophotos and study mechanical/roof pages pp. 58, 62, 65, 117, 141, 189 not yet cross-checked).
- **Where flagged:** `README.md:56,71,110`; `coverage_matrix.md:26-27,41`; `discrepancy_checklist.md` item 1; `change_log.md:21-22,33`.
- **Likely score impact:** Low-Medium (0.15-0.4 pts exterior in `roof` and distant obliques under *Proportions, massing and roof* 2.0).

### Gap 11: Interior partition hand-tracing (`+/-0.5 m`), door placements, and below-grade mezzanine `M060` registration (`+/-1 m`)
- **Face / feature:** F1-F3 interior wall lines, corridor doors, and documented below-grade mezzanine `M060` (`interior_layout.md`).
- **Missing or doubtful:** Partitions were hand-traced (`+/-0.5 m`) from small-scale 2016 space plans; corridor door positions are estimated; mezzanine `M060` page registration has `3-4 m` raw shift (`+/-1 m` fitted to `B060A`). Larger-scale architectural/renovation base plans in `potter_study.pdf` (pp. 68-199) and `potter_supplemental_study.pdf` (pp. 16-80) have not yet been checked for vector walls, door swings, and column grids.
- **Where flagged:** `interior_layout.md:8-9,61`; `status.json:8`; `discrepancy_checklist.md` items 14, 18; `change_log.md:48,78`.
- **Likely score impact:** Low-Medium (0.1-0.3 pts interior under *Layout follows evidence* 3.0).

### Gap 12: Material/colour specification cross-check and canonical dossier file placement
- **Face / feature:** Exterior precast cream vs overcast grey-green appearance, brick/mortar spec, canopy fascia, interior terrazzo/VCT/carpet finishes, and dossier completeness in `research/second_pass/buildings/potter_engineering/`.
- **Missing or doubtful:** Material/finish specifications in uninspected assessment pages of `potter_study.pdf` / `potter_supplemental_study.pdf` not yet extracted; `coverage_matrix.md:28` mislabels `archives_166` as `b/w` (it is a colour photo); `coverage_matrix.md`, `viewpoint_log.json`, and `discrepancy_checklist.md` are missing from `research/second_pass/buildings/potter_engineering/`.
- **Where flagged:** `README.md:60-63,112-113,121-125`; `coverage_matrix.md:28,42`; `AGENT_BRIEF.md:140,375-379`.
- **Likely score impact:** Low (0.1-0.25 pts under *Materials and colour* 1.5 and reviewer traceability).
