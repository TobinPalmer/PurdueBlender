# Mechanical Engineering second pass (Rossen batch): change log

Agent: Rossen second-pass agent, conversation 39cc46f6-be52-46b7-8f55-e8f13170cd6d. Mode: exterior and interior
(brief section 1.5). Source ids (M.., I.., T..) refer to `reference_index.json` in this folder.

## r05 (2026-12-09)

- **Asset:** SHA-256 `23c40401fa483cfd5065b3ee82f44c72f1d4231762b03a18ac74c3f25ffaeb13` (3,627,088 bytes, Blender 5.2.3),
  300 objects / 290 meshes. Cache copy `cache/mechanical_engineering/assets/r05_23c40401fa48.blend`.
- **Base:** Tobin r02 `e8439df6be09...` (restored from the local LFS object, byte copy), edited in the stage copy by
  `modular/buildings/build_mechanical_engineering_second_pass_r05.py` (assembled from `tools/r05_parts/`; it was
  `tools/r04_parts/` + the changes below). Build + 13 official views + 42 me_views in one job (1980 s), stage file
  byte-copied to the official path; new-process fresh-open on the official path (`r05/fresh_open_r05.json`).
- **Input:** independent review_r04 (exterior 8.05, interior 8.70, not accepted; failed gates reference_coverage,
  no_unresolved_material_discrepancy). One fix per finding:
  - E1 1932 attic triple window: three 0.70 m lights (were 0.44) between 0.25 m stone mullions, continuous stone
    head and sill 2.9 m wide (M01, M21, ren22_p01; widths estimated on the 2.10 m door frame).
  - E2 1932 crest: portrait chamfered octagon, outer border 1.40 x 1.60 m (was 1.72 x 1.04 landscape), centre
    lowered 9.42 -> 8.80 so it sits close over the keystone; shield and scrolls rescaled (estimates, ren22_p01/M01).
  - E3 1932 portal fanlight radius 0.92 -> 1.02 m (fills the 2.10 m door frame, gallery_10/12), wall void top
    6.04 -> 6.17. The "shouldered door head" was not modelled.
  - E4 copper gutters/downpipes/fascia now dark bronze-patina (0.07, 0.10, 0.085); 1932 crown membrane darkened
    (0.10 -> 0.04 grey); 1932 roof tile slightly darker/browner.
  - E5 Gatewood brick deeper and more variegated (0.21/0.14 red-brown, was 0.27/0.20 orange).
  - E6 Gatewood F2/F3/F4 windows: narrow side lights (mullions at 0.2 / 0.8 of the width) and two transoms
    = 3 columns x 3 rows (scholer 0727-35 close-up); `window()` now accepts mullion fractions.
  - E7 1929 roof: red gable band widened 11.7 m -> 15.5 m (u 29.6-45.1, symmetric about the ridge) with a new darker
    brown-red tile. NOT made full width: research README (M13) describes a central red band with flanking grey
    zones, which contradicts the reviewer's "full width" reading; this is a compromise, flagged as uncertain.
  - E8 1932 NE end ground-level row: glass-block panels (new gridded `Glass_Block_Grid` material). Evidence M05
    (2015); research notes they may not have survived later renovations.
  - E9 Gatewood: '2011' carved on the SW corner stone (M02), plaque lettering larger and in brighter bronze.
    Right vestibule glazing not widened (segment is only 4.96 m wide; left as r04).
  - I1 interior light panels 1.0 -> 2.4, LED slots 3.0 -> 5.0; balustrade glass lighter tint and weaker glancing
    reflection.
  - I2 classroom 1130: one 14 m dark slate-blue chalkboard with tray (replaces two whiteboards) and horizontal grey
    panel reveals on the front and aisle walls (I15).
  - I4 room 1057 (and twin): second whiteboard on the opposite partition. Window wall still not green.
- **Not addressed in r05 (still open):** E10 penthouse detailing; I3 atrium ground storefront glazing (wall identity
  in I18 not resolved); portal-stair openness (I27); the 6 behind-glass drycheck hits (unchanged: floor-slab edges
  behind Gatewood door glass, a 1929 partition end behind a window jamb, two chairs 0.57 m behind Gatewood glass);
  the 1932 bar partition shift vs the 2025 plans.
- **Renders:** `r05/` 13 official views, `r05/interior/` 42 views, `r05/comparisons/` 79 sheets (before r04).

## r04 (2026-12-08)

### Identity

- **Asset:** `modular/buildings/mechanical_engineering.blend`, SHA-256
  `bd651d9006e5c55939c5a9f9fd7900458cea290ab17d12b271deafbfa9d9a608`, 3,536,785 bytes (exact copy:
  `cache/mechanical_engineering/assets/r04_bd651d9006e5.blend`, same SHA).
- **Builder:** `modular/buildings/build_mechanical_engineering_second_pass_r04.py` (sha256 CEBE2519...; identical copy:
  `build_mechanical_engineering_second_pass.py`), assembled by `tools/assemble_r03.py --rev r04` from the r5 base plus
  `tools/r04_parts/` (ext, ext_r04, portal_r04, int_core, int_bar, int_wings, int_gw, int_gw2, int_atrium, clock_r04,
  main). Base asset: Tobin r02 `e8439df6be09...` (byte copy `cache/.../assets/base_tobin_r02_e8439df6be09.blend`).
- **How it was built:** `tools/rev_job.py --rev r04 --build` on a byte copy of the base in
  `cache/.../stage_r04/me_r04_stage.blend` (job 2026-12-08 00:09 EST, log
  `blender_mechanical_engineering_20261208_000935_22240.log`: build 3 s, in-process reopen, fresh-open check clean).
  That job was killed after 5 views; the stage file was then byte-copied to the official path (SHA checked) and all
  renders were made from the official asset in a new process (`rev_job.py --rev r04 --sp --views 0.45 10`, which also
  re-ran `post_check.py` = fresh-open check: `r04/fresh_open_r04.json`).
- **Renders:** 13 official views (`sp_render.py`, 1100 px, 24 samples) in `r04/`; 42 interior, glazing, matched and
  cutaway views (`tools/me_views.py`, scale 0.45, 10 samples) in `r04/interior/`; contact sheets `r04/contact_*.jpg`;
  71 sheets in `r04/comparisons/` (matched `match_*` / `plan_*`, before/after against the Tobin r02 base
  `before_after_<view>`, before/after against r03 `before_after_test_*`); settings in `r04/render_meta.json`.
- **r03 was never reviewed** (its reviewer vanished during the 2026-12-07 pause; `review_r03/` holds partial notes
  only). r04 supersedes it. Research inputs: ANSWER 10 (1932 bay rhythm) and research request 12 a-i (lead commit
  cb3aa35f).

### Exterior

- **1932 north wing rhythm** re-spaced to ANSWER 10 (court piers EK(k) = 1.7 + 3.4911 k, mall piers
  PK(j) = 3.6875 + 3.515 j); partitions and stair halls moved onto the new piers.
- **Portal (12a/b/d/f):** portal and crest rebuilt; 0.78 m flanking windows (G 0.40-2.15, F1 4.05-6.35, F2 with the
  keystone/crest; no F3 flank); the floor-2 slab edge is slotted behind the flanking windows with guard rails; R3 arch
  2.15 m with a smooth extrados. Heights tied to the eave and slab levels (photo estimates, M01/M11).
- **Roof:** five pyramid skylights with a coffer below; duct run, roof hatches and exhaust per the study photos.
- **FID108 annex (12e)** and the SE-end openings G044 / G044B / GS03 with the annex canopy (heights estimated).
- **1929 NE facade (12c):** paired 1.775 m sashes between 1.15 m pilasters on all three rows (G/F1 17 pairs, F2 15).
- **I25 clock:** twin round-tube arches with mesh numerals, steel bezel, pulley weight and pendulum bob in its vitrine.

### Interior

- **1932 bar F1 (12g, I11 p13, I38, I40):** court-side stair EK3-4, classrooms, lab, connector 1023 (EK11-12; level
  step to the 1929 wing not modelled), restroom core 1062 / 1064 (EK12-15) with the navy-tiled entry alcove of I40,
  donor wall u 54.2-58.2, flag sign u 44.0, room 1057, G corridor observation windows. Rooms snapped to the exterior
  piers (about 1.2-1.5 m off the lead's plan read; uncertainty).
- **1929 wing F1 (12h/i, I28, I31):** pods 1034 and 1044 with storefronts on both long walls, NW oak door, royal-blue
  inner faces; pod 1044 table, yellow chairs and wall TV (I31); lab storefront; slate-painted brick window wall re-cut
  to the paired sashes; grey riser pipes in place of the earlier free-standing columns (I28).
- **1929 / 1942 finishes** per I28/I31/I35; 1942 cross walls and SW stair hall on the facade piers; SE vestibule.
- **Partitions off the glass:** walls that ended behind exterior glass moved onto piers or solid wall.
- **Clock (I25)** in the Gatewood floor-2 landing.

### Checks

- 296 objects, 287 meshes (188 interior objects; 42 superseded first-pass interior objects kept hidden); world bounds
  x [-55.176, 62.785], y [-33.895, 58.600], z [0, 23.3] m; no linked libraries, no external images, no objects without
  material, root at identity (stage `fresh_open_r04.json` in-process and official new-process `r04/fresh_open_r04.json`).
- Drycheck (`tools/drycheck_builder.py`, code check only): the 6 behind-glass hits that predate r04 remain (Gatewood
  skirtings behind door glass, Gatewood W floor-3 board and chairs, 1929 SE stair wall 0.06 m sliver).

### Remaining uncertainties

- Room positions in the bar are snapped to the exterior piers; storefront, pod, corridor, alcove and clock dimensions
  are photo estimates (I25, I28, I31, I40); G044B / SE-end opening and annex canopy heights estimated.
- Portal heights follow the eave and slab levels; slab fascia 0.6 m vs ~0.38-0.45 m in photos.
- Gatewood floor-1 level vs I22; connector 1023 level change and the 1929 H-columns not modelled.

## r03 (2026-12-07)

### Identity

- **Asset:** `modular/buildings/mechanical_engineering.blend`, SHA-256
  `fc9eb2ff2530a6fd20f86a7f8ec2473e27c595d138d48c4e99661156985e3dab`, 3,228,379 bytes
  (exact copy: `cache/mechanical_engineering/assets/r03_fc9eb2ff2530.blend`, same SHA). Build and reopen record:
  `r03/build_record.json`, `r03/fresh_open_r03.json`, `r03/fresh_open_r03_new_process.json`, `r03/diag_bounds_r03.json`.
- **Renders:** 13 official views (`scripts/second_pass/sp_render.py`, 1100 px, 24 samples) in `r03/`; interior,
  glazing, matched and cutaway views (`tools/me_views.py`, scale 0.45, 10 samples) in `r03/interior/`; contact sheets
  `r03/contact_*.jpg`; 56 sheets in `r03/comparisons/` (matched `match_*`, before/after against the Tobin r02 base
  `before_after_<view>`, before/after against the unreviewed r03 test build `before_after_test_*`); settings in
  `r03/render_meta.json` and `r03/render_settings.json`.
- **Builder:** `modular/buildings/build_mechanical_engineering_second_pass_r03.py` (identical copy:
  `build_mechanical_engineering_second_pass.py`). It is assembled by `tools/assemble_r03.py` from the Rossen local r5
  builder (the 2026-10-30 exterior work, see `rossen_local_2026-10-30/`) plus the override parts in
  `tools/r03_parts/` (`ext`, `int_core`, `int_bar`, `int_wings`, `int_gw`, `int_gw2`, `int_atrium`, `main`); every
  top-level name in a part replaces the r5 definition. `tools/build_rev.py --rev r03 --base <sha>` restores the base,
  assembles, builds, saves, reopens and records the checks.
- **Base asset:** Tobin r02, SHA-256 `e8439df6be091ad681ee535df571e692758734c0f6e50d8cfba9bda6ba569bc9`, restored
  byte-for-byte from git LFS before every build. First-pass asset: `06dd926bcd5c71edcb54a9f7a2073f88048b31664e7e423b9b64bcfed54d561b`.
- **Kept from the base:** scene `Building_mechanical_engineering`, collection `Asset_mechanical_engineering`, root
  `AssetRoot_mechanical_engineering` at identity, and the 42 first-pass interior objects
  (`ME_Official_857_Estimated_Floor*`, `ME_Official_108_Estimated_Floor*`, `ME_Slide12_Partition*`). Those are moved,
  hidden, into `ME_FirstPass_Interior_Superseded_r03` under the root, with their transforms baked into the mesh data
  (max vertex delta 2e-06 m), so nothing is deleted. Every other object in the collection is removed and rebuilt.
- **Not built:** the detached American Railway Building block that the local r5 added at the user's direction. It is a
  separate manifest asset (`american_railway_building`), so building it here would duplicate it.

### Exterior (relative to the reviewed Tobin r02 / Rossen local r1 states)

Carried from the local r1-r5 work (evidence M01, M02, M10-M13, LiDAR, GIS):

- separate 1932 bar, 1929 wing, 1942/1948 wing and Gatewood volumes at LiDAR heights on the 0/45/90 degree plan;
- hipped tile roofs with a dark crown (1932), central gable (1929), flat parapets (1942/1948), hipped ring roofs with
  sunken light wells (Gatewood), west-wing pentagon light well;
- per-wing window families; historic portal in the pavilion bay with surround, fanlight, name panel and crest;
  Gatewood portal with piers, lintel and tympanum; 1932 piers, herringbone spandrels, stone water table, cornice,
  copper downpipes; west side entrance and loading dock from LiDAR boxes.

New in r03 (`tools/r03_parts/ext.py`):

- **Glazing:** Fresnel mix of a lightly tinted transparent BSDF and a sharp reflection (brief 1.5), so the lit
  interior reads faintly through the windows.
- **Window rows re-estimated** from the facade photos (M01, M02, M05-M07, M11) per wing and floor (photo estimates,
  not survey measurements); sills and heads match the interior slab levels below.
- **Gatewood:** limestone bands and soldier-course heads per M02/M03; portal rebuilt with the porch, side door, upper
  wall and the bronze name plaque (M02, M03).
- **1932 pavilion** details (M01, M11, study p65 photos), skylights from study p46, rooftop enclosure, metal box and
  exhaust stacks placed and sized from LiDAR (stack tops 23.3 m).
- **Gatewood NE facade** fix (g1), and the court-side windows behind classroom 1130 shown bricked, as in the
  evidence.
- **Two-layer walls** (this build): every facade and Gatewood portal wall is an outer brick layer (0.20 m) plus an
  inner layer with the interior finish. Window reveals, jambs and sill steps therefore show the interior finish
  inside and brick outside; run ends facing a neighbouring volume get the interior finish only where that volume
  covers them. This removes the brick-red strips seen inside the earlier unreviewed r03 test build (before/after:
  `r03/comparisons/before_after_test_int_g3_f3_lab.jpg` and `before_after_test_int_east_f1.jpg`, right side).
- **Light-well bulkhead** (Gatewood courtyard block, floor 3): the 19.4 m ceiling hole, the 17.5 m well ceiling and
  a white bulkhead (17.5-19.4 m) now use a footprint offset 0.12 m outside the well walls, removing a z-fight
  (before/after: `r03/comparisons/before_after_test_int_g3_f3_lab.jpg`, top right).

### Interior (new in r03; layout and evidence in `research/second_pass/buildings/mechanical_engineering/interior_layout.md`)

- **Levels:** bar G 0.05 / F1 3.45 / F2 7.9 / F3 12.45 / attic 15.75; Gatewood 0.15 (double-height floor 1) /
  7.9 / 12.5; 1929 wing 1.2 / 5.0 / 8.5; 1942/1948 wing 1.3 / 4.5. Every slab sits between the window heads and
  sills of its wing (no slab crosses a window).
- **Signature spaces:** Hollander Atrium with both floor-2 voids, glass balcony rails and skylit roof (I03, I04,
  I12, I14, I18); the Heavilon Hall clock on the floor-2 landing (I18); tiered classroom 1130 (I15); portal hall with
  the switch-back stair and elevator (I10-I13); 1929 Project Machine Shop; Research Lab 1164 with crane runway
  (equipment estimated).
- **Layout:** corridors, rooms, stairs, restrooms and lab/office layouts per wing from the 2015 plans (I01-I06,
  to scale) and the 2025 evacuation plans (I10-I13, schematic); room uses and furniture are labelled estimates.
- **Materials and light:** procedural terrazzo/vinyl/carpet/concrete floors, painted walls, rotated 0.6 m ceiling
  tile grids, emissive ceiling panels (strength 1.0), linked-duplicate furniture.
- **Below grade:** the basement (study p42) is documented, not modelled (brief 1.5 coordinator ruling).

### Checks (`r03/build_record.json`)

- 250 objects, 233 meshes; world bounds x [-55.176, 62.785], y [-33.895, 58.600], z [0, 23.3] m.
- Reopen 1: the saved file reopened from disk (`bpy.ops.wm.open_mainfile`) in the build process, then
  `fresh_open_check.py` (`r03/fresh_open_r03.json`). Reopen 2: a new Blender process (express lane, 2026-12-07
  23:25Z, `r03/fresh_open_r03_new_process.json`). Both: SHA fc9eb2ff2530..., collection and scene present, root at
  identity, no linked libraries, no external images, no objects without material.
- Checks true: sha_matches_fresh_open, z_min_ge_0, size_under_25MB, no_geometry_below_ground. Check false:
  xy_within_manifest_bounds, because the eaves overhang the manifest bounds (see below).

### Remaining uncertainties

- Brick colour is matched by eye to photos (no calibrated colour); carved portal ornament is approximated.
- The exact 1942 east-entrance position, post-2025 ramps and rails (site features, not modelled).
- Faces marked estimated or unseen in `coverage_matrix.md`; matched camera poses are estimates.
- Interior: room uses, furniture and lab equipment are estimates; level changes between the 1929 wing and the
  bar/Gatewood are not modelled (doors shown closed); the 1929 elevator stops under the roof (no penthouse visible).
- Eaves overhang the manifest local bounds by at most about 0.85 m (x min) and 0.57 m (y max); the stacks reach
  23.3 m (LiDAR) above the manifest z max of 18.75 m. Manifest updates are listed in `TODO_handoff.md` at the end.
