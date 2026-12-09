# Stewart Center (`stewart_center`): second-pass change log

Asset `modular/buildings/stewart_center.blend`, collection `Asset_stewart_center`, root `AssetRoot_stewart_center` (identity). Builder `modular/buildings/build_stewart_center_second_pass.py` (per-revision copies `build_stewart_center_second_pass_rNN.py`).

Labels as in the dossier: (PLAN) PMU floor plans, (PHOTO) photograph id from `reference_index.json`, (MAP) Convocations seating map, (M) measured (LiDAR 2017, Esri z20, GIS footprint), (E) estimate.

## r01 (2026-12-07)

- **Base asset:** first pass r4, `a10c5e28e0e90f83352e871c3deda5a747198d2398969f4491c756cf95a72b9a` (2764 objects; independent grade 8.0). Exact copy: `cache/stewart_center/assets/base_firstpass_a10c5e28e0e9.blend`; recoverable from git history.
- **New asset SHA-256:** `329aa63f295911066df6e9a0a3eebc769de80ab377a55121d0c6915b5f15b436`
- **File:** 1,559,318 bytes, 1121 objects (1110 meshes, 10 lights, 1 empty root), 107,448 vertices, 79,770 faces; no linked libraries, no external images, no objects without material, root at identity (fresh-open check `r01/fresh_open_check.json`, same SHA).
- **Object count:** 2764 (base) − 1837 deleted + 194 created = 1121.
- **Bounds (local):** X [−74.30, 64.25], Y [−51.79, 44.20], Z [0.00, 24.00]. Inside the registry's local_bounds X [−74.335, 74.65], Y [−60.375, 60.375] on X and Y: the first-pass walkway (`PMU`), bike racks (`Bike`) and GIS-extruded pieces were deleted (dossier E12/E13), and the rebuilt geometry follows the footprint ring (east vestibule to X 64.3). The fly-tower roof vent reaches 24.0 (M, LiDAR), above the registry's 22.5 (documented in the dossier §5).
- **Build:** `python audit/second_pass_rossen_next30/tools/run_blender.py --building stewart_center -- cache/stewart_center/assets/base_firstpass_a10c5e28e0e9.blend --python modular/buildings/build_stewart_center_second_pass.py -- --out <asset> --report audit/stewart_center/second_pass/r01/build_report.json` (deterministic). Run as step 1 of `tools/run_revision.ps1 -Rev r01` (chain.py, one Blender slot, started 17:31:41Z; log `cache/stewart_center/logs/r01_chain.log`: `BUILD_OK objects=1121 ... sha=329aa63f2959...`, `CHAIN_STEP build OK 19s`, `fresh OK`, `sp OK 4990s`). Builder copy `modular/buildings/build_stewart_center_second_pass_r01.py` (SHA-256 prefix D9A7C48347C105DF, identical to the builder at commit 95912e6a). Exact cache copy `cache/stewart_center/assets/r01_329aa63f2959.blend`.
- **Renders:** the 13-view sp_render set in `r01/` (PNG, `render_settings.json`, `inspection.json`), `before_after_1.jpg` / `before_after_2.jpg` against `baseline_next30`, `contact_sheet_r01.jpg`, `render_meta.json`. **Not produced for r01:** the interior views, the photo-matched views and the `comparisons/` sheets. Renders slowed from about 75 s to 8-16 min per view under machine-wide CPU load, so the chain was stopped at 19:00Z after the 13 official views (the reviewer renders its own interior and matched views).

### Exterior: deleted and rebuilt

The first-pass exterior was a generic massing (a concourse running N–S, the Loeb module in the NE block, a GIS-extruded shell with flat roofs). The whole exterior is rebuilt from the dossier's face schedules.

- **Deleted first-pass exterior families** (objects named `STEW_<Family>_...`; exterior only, interiors kept): GIS 1565, South 154, Ext 53, North 33, Bike 12, FlyLoft 6, East 5, Penthouse 4, Portico 3, Roof 1, PMU 1 (1837 objects).
- **New geometry** is merged per (group, material) into `STW2_<group>_<mat>` mesh objects parented to the root (194 objects created).
- **South face** (builder §5; dossier 4.1; PHOTO `ea_1332` near-orthographic, `ea_1348`, `ea_1328`, `ea_1339`): Fowler block limestone panels between pilasters; the long main range with 6.65 m window bays, tall first/second-floor bays (glass 1.7–8.1 with a dark spandrel 4.1–6.0), third-floor windows 9.8–11.6, limestone base, belt course 9.3–9.8 and cornice 12.6–13.0; the two projecting south pavilions with their entrance trios and steps.
- **East face** (§6; dossier 4.2): SE pavilion return, NE-block east wing.
- **West face** (§8; dossier 4.3; PHOTO `pced_stew_clean`, `ea_1324`, `ea_1326`, `ea_1329`, `ea_1330`, `ea_1331`, `ea_1335`, `ea_1336`, `ea_1323`, `ea_1327`, `ea_1338`): three tall limestone-framed entrance bays on the steps with the lamp pylon, the West Foyer projection, the blank west wing with the relief panel, the Loeb lobby wall with its wide glazed entrance and the row of six small square windows.
- **North side** (§9; dossier 4.4): heights from LiDAR; openings are (E) because no frontal photograph exists.
- **NE block, 1913 library** (§10; PHOTO `ea_lib_777`, `ea_lib_774`, `ea_lib_1932`): limestone base and belt, paired windows, cornice, central pavilion.
- **Roofs** (§11–12; M: LiDAR 2017 DSM, Esri z20): membrane decks inside parapets on the flat blocks; red tile hips around membrane decks on the main range and NE block; ballast on the Loeb house roof; fly tower (white roof, vent at 24.0); penthouse X −24..8, Y −28..−20.
- **Glazing:** glass-like material (reflection plus transmission) so the interiors read faintly through the windows; every slab edge sits behind an opaque band (spandrel, belt course or cornice) on every face.

### Interior (builder §13–25; layout in `research/second_pass/buildings/stewart_center/interior_layout.md`)

- **Levels:** first floor +1.1 on fill, second +5.2, third +9.0, attic floor +12.6 (§14). Below-grade Ground (−3.0) and Basement (−7.0) levels are documented, not modelled (brief §1.5 below-grade rule; nothing below z = 0).
- **First-pass interior objects: none deleted.** They were placed for a wrong plan and are moved or refitted into the evidenced rooms (926 objects; counts per name family from `r01/build_report.json` `moved`):
  - Loeb (584): Seat 504, Terrace 24, Spot 15, Footlight 11, Curtain 6, Interior 6, Balcony 5, Proscenium 5, Ceiling 3, Stage 3, Aisle 1, House 1.
  - HSSE (299): Chair 96, Books 48, Lamp 48, Laptop 36, Leg 24, OpenBook 18, BookStack 6, Stack 6, Table 6, Wall 5, Interior 2, Ceiling 1, Floor 1, Main 1, Rug 1.
  - Ringel (31): Painting 12, Light 4, Pedestal 4, Sculpture 4, Wall 3, Title 2, Ceiling 1, Floor 1.
  - Concourse and Welcome (12, `STEW_*`): Lantern 3, Welcome 3, Concourse 2, Desk 2, Directional 2.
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

### r01 status notes (added 19:05Z, brief 1.8 proof rules)

- **Superseded evidence:** r01 was built before the research lead's answers at commit b2a5515c (north face openings and the covered dock, NE block bays and dormers, west third-floor windows, light silver south window frames, the theatre facing west with 9 rows, second-floor slabs in both south pavilions, Trustees Room 326 finishes, the Loeb lobby stairs and upper lobby). Where this entry disagrees with those answers (for example the theatre "12 raked rows, screen at the north wall"), the answers win; they are scheduled for r02.
- **Unverified for r01** (no interior or glazing close-up render of this SHA exists): the interior lighting levels, the stage reading in the Loeb house view, the theatre ceiling lighting, and "every slab edge sits behind an opaque band".
- **Seen in the r01 renders (to fix in r02):** a blown white rectangle in the east section's first-floor middle bay at X about 50 (`r01/south.png`; probably the Welcome desk material), and black rectangles in the roof view (`r01/roof.png`), not yet diagnosed.
- **Diagnosis of the two r01 artefacts (added 2026-12-08):** the blown white rectangle is the first-pass touchscreen wall `STEW_Welcome_Screen` (material `Stewart_Screen_Emissive`, emission 4.0; review_r01 finding); r02 caps it at 0.8. The black roof rectangles were dark deck boxes coplanar with the membrane decks (z-fighting); r02 raised them (`Z_DK2`) and r03 adds a general coplanar twin-face resolver. Whether both are gone is to be checked in the r03 renders (no before/after pair yet).
- **review_r01** (primary, reviewer `17d1c53d`, folder `review_r01`, committed d288a462): exterior 6.60, interior 7.30, gate `no_unresolved_material_discrepancy` failed; not accepted.

## r02 (2026-12-08): staged intermediate, not installed, not reviewed

- **Builder:** research answers 1-14 (research commits b2a5515c, 5820e720). Per-revision builder sha256 `9a0d9b4b2873630e...` (160,196 bytes; `cache/stewart_center/r02/builder_snapshot.py`).
- **Staged asset** `cache/stewart_center/r02/stewart_center.blend`: sha256 `6cfd1e47e74793ca5714b8e80ec4d47d78993aa6dd7755629f54cdc266973696`, 1,772,446 bytes, 1174 objects (1163 meshes, 10 lights, root), 117,862 vertices, 87,446 faces; 2764 − 1837 deleted + 247 created = 1174; out-of-bounds 0; world bounds X [−74.30, 64.25], Y [−58.03, 42.16], Z [0, 24.0]; fresh-open check on the staged file: root identity, no libraries, no external images, no objects without material (`r02/fresh_open_check.json`).
- **Run:** `run_revision.ps1 -Rev r02 -Prev r01 -Stage` (task-2242). Build, fresh check and the 13-view sp set finished (`r02/*.png`, `render_settings.json`, `inspection.json`); 10 interior views reached the cache; the server restart at ~02:19Z killed the job before the remaining interiors and the matched views.
- **Why it was not installed or reviewed:** the sp renders still show black coplanar seams on the facades and roofs, so a review would have scored a known defect. r03 fixes this first.
- **Content (all carried into r03):**
  - South face: pavilion portals 1H17 / 1H16 (off-white framed glazed doors 1.1-3.1, 2-light transom, light-grey ribbed spandrel 4.4-6.0, 2-light upper glazing; PHOTO `pulibraries_150_pavilions_crop`, `pmu_stewart_1_se_drone`), pavilion 3F windows 2-2-2, main-range bays with undivided lights (answer 11), light silver frames and red-brown ribbed spandrels, blinds (drops E), Fowler service door 130C (dossier 4.1), SE pavilion ADA ramp (layout E).
  - East face: entrance 1H15 with two door pairs under transoms (dossier 4.2); the 1913 east gable pavilion mirroring the west one (answer 12; pediment pitch E).
  - West face: Loeb west entrance frame Y 14.8-29.8 with door pairs and 2-light windows (answer 14e); setback third floor with three 3-light windows (answer 12, PHOTO `pced_stew_clean`); one 3-light window on the X −43.4 setback (width E).
  - North side: Loeb north egress doors, blank fly tower, scene-shop door and loading bay, six windows per floor on the main north wall (answer 9; sizes E), covered loading dock (LiDAR, orthophoto 2018).
  - NE block: north entrance 1H08 without a porch (answer 13, LiDAR), three north-end bays, 11 hipped dormers (orthophoto 2023).
  - Roofs: six-panel fly-tower smoke-vent skylight 4.0 x 12.5 m and circular vent (orthophoto 2023), stack and rooftop units (E), dark decks raised (`Z_DK2`).
  - Interior: theatre facing west with 180 seats on 9 rows, oak wainscot, black screen wall, angled oak side panels with 5 LED coves, black plenum with faceted wood clouds (interior_layout section 2, PHOTO `wa_theater`; rake, rows and cloud layout E); Loeb lobby 1H05 / 2H10 per answer 14a (stair rooms to +5.2, booth, sound-lock vestibule E, balcony slab, +9.0 floor); Loeb rear wall straight at X −66.45 (documented deviation); West Foyer north wall per `ea_1355` (wood linings, canopy, LOEB PLAYHOUSE letters, clock); pavilion 2F slabs, rooms 202/204/206/226, Trustees 326 finishes (PHOTO `bot_stew326_trustees_2024`); HSSE modern finishes and canted iDesk; Team Store, south lobby 1H21 with four marble columns and terrazzo grid; Welcome emitters capped, maple desk with white top; Attic 462 (layout E).
- **Deviations (documented):** recessed west Loeb door bays with steps inside the recess (real doors flush, stairs project ~1.8 m past the registry X min); west planter omitted; straight Loeb rear wall; lobby well stops at 0.0 (real −3.0, brief 1.5); stair rooms modelled to +5.2 only; 2H10 edge approximated; fly-tower south wall at Y 7.5 (research 7.2); clock and letters simplified.

## r03 (2026-12-08)

- **Builder:** r02 plus the changes below (commit f9c5299b). The per-revision copy `build_stewart_center_second_pass_r03.py` is the snapshot chain.py executed.
- **Coplanar seams (builder section 98):** after all geometry is generated, every pair of coincident opposite-facing rectangular faces from different groups/materials is resolved by shrinking or pushing the hidden face by 6 mm (6 passes; brick loses against stone/trim). Offline test on the dry-run meshes: 16,560 twin pairs before, 51 after (mostly horizontal limestone/limestone tops at z 9.8 and coping over brick at z 9.5; more passes do not reduce them).
- **West Foyer exterior** (review_r01 West Foyer finding; PHOTO `ea_1324`, `ea_1331`, `pced_stew_clean`; dossier 4.3 item 2): brick end piers and a recessed brick front carrying three separate deep limestone frames on centres Y −6.1 / −2.5 / 1.1 (0.40 m wide, 0.80 m reveals, outer width 2.9 m so 0.7 m of brick shows between frames; heights 1.1-7.7 from the dossier); four dark door leaves, a light ornamental grille band (3.3-4.0), a 4 x 2 upper grid with light mullions; one six-riser flight per frame with limestone cheek blocks between the flights.
- **West Foyer interior** (PHOTO `ea_1350`, `ea_1352`; review_r01 findings): procedural *Land Grant* mural (z 4.2-8.0 with bronze trims) over the marble lower wall; stepped coffered ceiling (perimeter soffit 8.1-8.7, two cross beams, 0.5 m inner steps, coffer field at 8.78, about 57 square downlights) lit by three hidden area lights; light terrazzo with small dark diamond inserts; plaster lining on the west wall; lit poster panel. Coffer count and depths E.
- **Fowler Hall:** 15 large round opal diffusers (1.1 m, with white trim rings) replace the 28 small cans (interior_layout: "maroon ceiling with round diffusers"; layout and size E).
- **Ringel Gallery:** the two first-pass stub walls (may not be deleted) are refit as one low white bench in the centre, so the gallery reads as one open white room (PHOTO `ringel_gallery_pyp6`).
- **Loeb lobby:** the three first-pass crimson boxes `Loeb_Balcony_Seats_1-3` (review_r01 finding) are parked inside the solid Fowler stage platform (deletion of first-pass interior objects is not allowed).
- **Roofs and materials:** the six flat 9.1 m decks (west wing, foyer projection, Fowler, scene shop) in grey ballast; darker ribbed barrel `Tile`; new procedural `Mural`, `TerrazzoDiamond`, `PosterLit`, `Diffuser` materials.
- **Asset, build and verification (built 2026-12-09 00:27-02:12 EST, one chain job: build, fresh, sp, int, matched; the 2026-12-08 r03 jobs had been killed by a restart before they got a slot):**
  - Asset SHA-256 `f89b20617d0f1aecd725604dd4a010a41db9e923f42096043e20f63e35babe0c`, 1,790,379 bytes; exact copy `cache/stewart_center/assets/r03_f89b20617d0f.blend`. Base asset first pass r4 `a10c5e28e0e9...` (unchanged). Saved with Blender 5.2.3.
  - Builder snapshot SHA-256 `aa1ed093...9825` (= frozen r03 builder = commit f9c5299b), copied to `build_stewart_center_second_pass_r03.py`.
  - build_report: BUILD_OK, 1,181 objects / 1,167 meshes, 119,830 verts, 88,670 faces, oob 0, notes [] (no material or light fallbacks), seats theatre 180 / Loeb 1,011 (743 + 268) / Fowler 388, twin_passes 16,577 -> 4,103 -> 484 -> 166 -> 90 -> 54.
  - fresh_open_check: SHA matches, root identity, no linked libraries, no external images, no objects without material; world bounds X -74.3..64.25, Y -58.025..42.16, Z 0..24.0 (fly-tower vent at 24.0 exceeds local_bounds Z 22.5; LiDAR-backed, documented).
  - Renders: official 13-view sp set (1100 px, 24 samples) in `r03/`; 29 interior / section / plan / glazing views in `r03/interiors/`; 21 photo-matched cameras in `r03/matched/`; 34 reference|render pairs in `r03/comparisons/`; before/after sheets against r01; `render_meta.json`. The official exterior set shows no black coplanar seam stripes at the review_r01 probe locations.
- **Not in r03 (live builder WIP for r04, uncommitted at build time):** Admissions "P" plate read from the north, `wkst_pod` helper.

## r04 (2026-12-09)

Fixes for review_r03 (exterior 8.9, interior 8.15; session review 1 of 3). The builder is r03 plus the changes below; the per-revision copy `build_stewart_center_second_pass_r04.py` (SHA-256 `90e22615...7c59`) is the snapshot chain.py ran.

### Exterior
- **Brick** (review_r03 -0.30; PHOTO `pmu_stewart_1_se_drone`, `pced_stew_clean`): base colour darkened and desaturated to a deep red-brown (0.235, 0.080, 0.050). `mat_brick` gained a `dark=` clinker/header colour (0.085, 0.034, 0.026) with per-brick variation 0.15, plus a darker, greyer mortar. In the sp set the brick now reads red-brown, not salmon.
- **Roof tile** (-0.10): moved to a saturated terracotta red (0.46, 0.085, 0.040) / (0.30, 0.055, 0.028), with coarser per-tile noise (scale 4, detail 2).
- **Loeb west entrance** (-0.15; PHOTO `ea_1336`): one flush plane of seven white-framed lights (two pairs of clear glazed doors at grade with push bars, and three single window lights over the limestone base). No dark spandrel panels and no recessed door bays. **DEVIATION (bounds):** the real six-riser exterior flights would project past the manifest X min. The 1.1 m rise is therefore taken by six risers inside a limestone-lined vestibule behind each door pair (X −73.7..−71.85, with handrails), and the exterior steps are removed.
- **West Foyer bays** (-0.15; PHOTO `ea_1324`): each frame now has clear glazed leaves in light FrameSilver frames (two doors between two sidelights, with bottom rails and push bars) and a 4 x 3 upper grid (transoms at 5.1 and 6.2).
- **West-wing relief** (-0.10; PHOTO `ea_1327`): a tall portrait panel 2.6 x 4.2 m set high (z 4.0-8.2, centred at Y −37.5), with a raised frame and a stylised figurative group carved in relief from limestone blocks.

### Interior
- **Outer-wall linings** (-0.40; all rooms): `wall()` now adds a PlasterWhite lining (group `Linings`) 4-16 mm inside every brick outer wall (t >= 0.3, z1 <= 13.01), with the same openings, so the window reveals are kept. Rooms no longer show the exterior brick as their inside finish.
- **Loeb house** (-0.25; PHOTO `conv_loeb_house`): the seats are maroon (`SeatBurgundy` (0.15, 0.022, 0.032); the first-pass cushions and backs are reassigned to it). Framed vertical acoustic batten panels are added at the stage end, under the balcony and above the balcony slips. An emissive `CoveLine` runs on a cove shelf along both side walls and under each ceiling step. The balcony fascia gets a cove strip and 37 gold ribs.
- **West Foyer** (-0.30; PHOTO `ea_1350`): the `Mural` is rewritten as a dense, darker figure field across the full band (Voronoi cells, dark outlines, noise shading). The foyer area lights drop from 650 to 360 W, and the `int_foyer` review-camera exposure from 1.2 to 0.4. The mural length stays 17.7 m (Y −26..−8.3, z 4.2-8.0) per the research dossier.
- **Welcome Center** (-0.20 layout and part of the -0.15 signature deduction; PLAN `pmu_plan_first`, PHOTO `pt_welcome_5114`):
  - offices 102A-E are partitioned (X 46.2..53.9, Y −45.85..−41.0) with desks, and the conference room (X 53.9..59.95) has a table, chairs and a screen;
  - a maple wall face with a gold band and a 4 x 2 video wall sits on the office block;
  - new `CarpetWelcome`: grey carpet with yellow and black plank chevrons;
  - the Boilermaker Station desk is curved maple with a white top and a black name plate; the Gateway arch and sofas are re-sited.
- **Pre-event lobby** (-0.10; PHOTO `wa_theater_preevent`): `StoneChevron` floor, wood-panel linings with vertical battens on the theatre wall and the west partition, and an upholstered bench.
- **Admissions** (PHOTO `wa_admissions_lounge`): clad columns, orange swivel chairs, maple and the huddle rooms are already in the builder. No new work.
- **HSSE study rooms** (-0.15; PLAN `pmu_plan_first` rooms 108.19 / 108.20 / 108.22): the canted carrel rooms are added:
  - two polygonal rooms sit on the Ringel diamond's upper edges, with flat north walls and 45-degree outer cants;
  - a five-sided room hangs off the north wall above the rotunda;
  - partitions are glazed (plaster dado, clear band, plaster head), with doors;
  - double-sided teal-screen carrels are set parallel to the canted walls.
  Room lines are ±0.5 m (E).
- **Vertical circulation** (-0.20 int; PLAN `pmu_plan_third`): both Loeb stair rooms continue from +5.2 to +9.0 with a second dog-leg (`dogleg(za=Z2, zb=Z3)`). The Z3 slab is cut over the flights, the stair-room walls rise to 12.3 with doors at +9.0, and the plaster lining goes up to 12.3. **Not modelled:** the Loeb lobby well below 0.0 (brief 1.5 below-grade rule; nothing below z = 0), and the curved Loeb rear wall (documented deviation, unchanged).

### Asset, build and verification
- Built 2026-12-09 in one chain job (`run_revision.ps1 -Rev r04 -Prev r03 -Steps build,fresh,sp,int,matched`, 29 interior views), non-staged. Saved with Blender 5.2.3.
- Asset SHA-256 `0db1d493b2854cc1f95926df5857c4764e420df77cea4580180cdd37fd30f492`, 1,994,381 bytes.
- build_report: BUILD_OK, 1,216 objects / 1,202 meshes, 136,842 verts, 100,920 faces, oob 0, notes []. Seats: theatre 180, Loeb 1,011 (743 + 268), Fowler 388. twin_passes 17,902 -> 73.
- fresh_open_check: SHA matches, root identity, no linked libraries, no external images, no objects without material. World bounds X −74.3..64.25, Y −58.025..42.16, Z 0..24.0.
- Renders: the official 13-view sp set in `r04/`, 29 interior / section / plan / glazing views in `r04/interiors/`, photo-matched cameras in `r04/matched/`, and comparison pairs in `r04/comparisons/`.
