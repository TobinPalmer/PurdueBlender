# Stewart Center (`stewart_center`): second-pass change log

Asset `modular/buildings/stewart_center.blend`, collection `Asset_stewart_center`, root `AssetRoot_stewart_center` (identity). Builder `modular/buildings/build_stewart_center_second_pass.py` (per-revision copies `build_stewart_center_second_pass_rNN.py`).

Labels as in the dossier: (PLAN) PMU floor plans, (PHOTO) photograph id from `reference_index.json`, (MAP) Convocations seating map, (M) measured (LiDAR 2017, Esri z20, GIS footprint), (E) estimate.

## r01 (2026-12-07)

- **Base asset:** first pass r4, `a10c5e28e0e90f83352e871c3deda5a747198d2398969f4491c756cf95a72b9a` (2764 objects; independent grade 8.0). Exact copy: `cache/stewart_center/assets/base_firstpass_a10c5e28e0e9.blend`; recoverable from git history.
- **New asset SHA-256:** `{SHA}`
- **File:** {BYTES} bytes, {OBJS} objects ({MESHES} meshes, {LIGHTS} lights), {VERTS} vertices; no linked libraries, no external images (fresh-open check `r01/fresh_open_check.json`).
- **Bounds (local):** X {BX}, Y {BY}, Z {BZ}. The fly-tower roof vent reaches 24.0 (M, LiDAR), above the registry's 22.5 (documented in the dossier §5).
- **Build:** `python audit/second_pass_rossen_next30/tools/run_blender.py --building stewart_center -- cache/stewart_center/assets/base_firstpass_a10c5e28e0e9.blend --python modular/buildings/build_stewart_center_second_pass.py -- --out <asset> --report audit/stewart_center/second_pass/r01/build_report.json` (deterministic).

### Exterior: deleted and rebuilt

The first-pass exterior was a generic massing (a concourse running N–S, the Loeb module in the NE block, a GIS-extruded shell with flat roofs). The whole exterior is rebuilt from the dossier's face schedules.

- **Deleted first-pass exterior families** (objects named `STEW_<Family>_...`; exterior only, interiors kept): GIS 1565, South 154, Ext 53, North 33, Bike 12, FlyLoft 6, East 5, Penthouse 4, Portico 3, Roof 1, PMU 1 (1837 objects).
- **New geometry** is merged per (group, material) into `STW2_<group>_<mat>` mesh objects parented to the root ({CREATED} objects created).
- **South face** (builder §5; dossier 4.1; PHOTO `ea_1332` near-orthographic, `ea_1348`, `ea_1328`, `ea_1339`): Fowler block limestone panels between pilasters; the long main range with 6.65 m window bays, tall first/second-floor bays (glass 1.7–8.1 with a dark spandrel 4.1–6.0), third-floor windows 9.8–11.6, limestone base, belt course 9.3–9.8 and cornice 12.6–13.0; the two projecting south pavilions with their entrance trios and steps.
- **East face** (§6; dossier 4.2): SE pavilion return, NE-block east wing.
- **West face** (§8; dossier 4.3; PHOTO `pced_stew_clean`, `ea_1324`, `ea_1326`, `ea_1329`, `ea_1330`, `ea_1331`, `ea_1335`, `ea_1336`, `ea_1323`, `ea_1327`, `ea_1338`): three tall limestone-framed entrance bays on the steps with the lamp pylon, the West Foyer projection, the blank west wing with the relief panel, the Loeb lobby wall with its wide glazed entrance and the row of six small square windows.
- **North side** (§9; dossier 4.4): heights from LiDAR; openings are (E) because no frontal photograph exists.
- **NE block, 1913 library** (§10; PHOTO `ea_lib_777`, `ea_lib_774`, `ea_lib_1932`): limestone base and belt, paired windows, cornice, central pavilion.
- **Roofs** (§11–12; M: LiDAR 2017 DSM, Esri z20): membrane decks inside parapets on the flat blocks; red tile hips around membrane decks on the main range and NE block; ballast on the Loeb house roof; fly tower (white roof, vent at 24.0); penthouse X −24..8, Y −28..−20.
- **Glazing:** glass-like material (reflection plus transmission) so the interiors read faintly through the windows; every slab edge sits behind an opaque band (spandrel, belt course or cornice) on every face.

### Interior (builder §13–25; layout in `research/second_pass/buildings/stewart_center/interior_layout.md`)

- **Levels:** first floor +1.1 on fill, second +5.2, third +9.0, attic floor +12.6 (§14). Below-grade Ground (−3.0) and Basement (−7.0) levels are documented, not modelled (brief §1.5 below-grade rule; nothing below z = 0).
- **First-pass interior objects: none deleted.** They were placed for a wrong plan and are moved or refitted into the evidenced rooms:
{MOVED}
- **Loeb Playhouse** (§16; MAP `conv_loeb_seating_map`, PHOTO `ea_1355`–`ea_1360`, `conv_loeb_house`, `pced_loeb_IMG_9719`): fan-shaped orchestra on curved rows A–Z without I in three blocks with two aisles, balcony AA–NN without II; 743 + 268 = 1,011 seats (published capacity); proscenium with side and top grilles; flown red house curtain (so the stage reads in the house view); stepped curved cove ceiling; lobby with wood-panelled house wall, clock and canopy; stage house with brick walls and fly gallery.
- **Fowler Hall** (§17; MAP `conv_fowler_seating_map`, PHOTO `pced_fowler_IMG_0953`): 388 seats in 20 straight rows A–U without I with a centre aisle; stage at the west with a black proscenium; pink plaster walls, maroon ceiling with round diffusers, wood-slat wainscot; ceiling lighting.
- **West Foyer** (§18; PHOTO `ea_1350`, `ea_1352`): ticket booths, the Savage *Land Grant* mural band over a light marble lower wall, stepped ceiling with square downlights.
- **Main E–W corridor** (§19; PHOTO `ea_1344`, `ea_1345`, `ea_1325`): terrazzo with dark grid strips, marble wainscot, acoustic ceiling with troffers; lounges with stone-clad columns (PHOTO `ea_1346`, `ea_1347`).
- **HSSE Library** (§20; PLAN, PHOTO `ea_1340`): oval rotunda, reading room, stacks; Ringel Gallery (diamond plan) off the corridor.
- **South rooms** (§21–22; PHOTO `wa_admissions_desk`, `wa_admissions_lounge`, `pmu_admissions_01`, `pt_welcome_5114`, `pt_welcome_5070`, `pt_welcome_5128`): Admissions lounge and desk (terrazzo with red and green inlay, stone-clad columns), Team Store, south entrance lobby, Boilermaker Station Welcome Center (wood-slat and gold walls, chevron carpet, linear lights, desk, Gateway arch).
- **Theatre** (§23; PHOTO `wa_theater`, `wa_theater_preevent`; PLAN `pmu_plan_second`): single storey, about 300 seats on 12 raked rows down to a low stage and screen at the north wall; folded wood ceiling (8 panels, alternate heights 4.25/4.75) with light slots and 40 downlight cans in the folds; pre-event lobby. The second-floor plan shows a meeting room directly above it (modelled, with tables and troffers).
- **Second and third floors** (§25; PLAN `pmu_plan_second`, `pmu_plan_third`): corridors between the south room wall (Y −31.6 / −32.2) and the library wall (Y −27.775); 8 per-bay meeting rooms plus 3 east rooms on the second floor; the Trustees Meeting Room in the SW pavilion (vestibule between two stair cores, wood panelling, boardroom table, screen), two classrooms joined by an operable partition and three meeting rooms on the third floor; group-study rooms, commons, a canted-corner conference room and lounges north of the corridor; the HSSE upper levels (column grid, stack rows, study tables, a row of offices along the north wall).
- **Lighting** (emission and point-light energies tuned so rooms neither blow out nor go black; exterior renders unaffected): corridor lanterns 80 W, `HSSE_Main_Light` 300 W, Ringel lights 40 W; the Loeb house wash and stage key kept.

### Evidence used

`pmu_plan_basement`, `pmu_plan_ground`, `pmu_plan_first`, `pmu_plan_second`, `pmu_plan_third`; `lidar2017`, `esri_world_imagery_z20`; the e-Archives exterior set `ea_1321`–`ea_1339`, `ea_1348`, `ea_34`; the interior set `ea_1325`, `ea_1340`, `ea_1344`–`ea_1347`, `ea_1350`, `ea_1352`, `ea_1355`–`ea_1360`; `ea_1945`–`ea_1947`; the 1913 library set `ea_lib_*`; `pced_*`, `conv_*`, `wa_*`, `pt_welcome_*`, `pmu_*` interior photographs. Full list with URLs and licences in `reference_index.json`.

### Remaining uncertainties

- North side openings (no frontal photograph; heights from LiDAR).
- Below-grade levels are documented only (sp_render ground constraint).
- Upper-floor partitions (±0.5–1 m), all upper-floor furniture, the theatre seat count and rake, the house rakes and stage heights are estimates (E).
- Colours beyond those visible in the photographs.
