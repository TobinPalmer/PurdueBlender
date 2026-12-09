# Potter Engineering (potter_engineering): second-pass change log (Rossen batch)

Coordinates are asset-local metres (+X east, +Y north, z above grade; F1 at +0.61). Evidence labels per object are stored
in the custom property `rossen_sp_evidence` and summarised in `r01/build_report.json`.

## r01 (2026-12-07)

- **Asset SHA-256:** `13f74122cf42d254cd7c7dcdd4c749ffd827da8e69ffee6980b120a7954817ef` (1,662,306 bytes, compressed).
  Exact copy: `cache/potter_engineering/assets/r01_13f74122cf42.blend` (SHA verified after the copy).
- **Base asset:** first pass, SHA-256 `db9c22c8cd12012120e3a020dd0d901db4248feed1156f0235ddf4a2ce92dc3f` (first-pass grade 8.0),
  recoverable from git history; the builder opens it, keeps the scene `Building_potter_engineering`, the collection
  `Asset_potter_engineering`, the root `AssetRoot_potter_engineering` (identity) and the 33-object room-205 lab vignette
  (re-parented to the root, world transform kept, raised 3 mm onto the new level-2 slab), and **replaces** every other
  first-pass object (466 objects removed, including the first-pass `POTR_Official_864_Structural_Envelope` object).
- **Builder:** `modular/buildings/build_potter_engineering_second_pass.py` with the modules in
  `modular/buildings/second_pass/` (`_lib`, `_ext_a`, `_ext_b`, `_int_a`, `_int_b`, `_int_c`); per-revision single-file
  snapshot `modular/buildings/build_potter_engineering_second_pass_r01.py`. Deterministic, headless, Cycles-safe materials.
- **Linked libraries:** none to remove (the base had none). No external images. Fresh-open check: `r01/fresh_open.json`.
- **Result:** 174 objects (140 second-pass objects, the 33 kept vignette objects and the root; 172 meshes),
  227,058 vertices, 57,607 faces, 44 materials. World bounds x 0.36..58.804, y -8.065..59.37, z -4.36..19.4
  (manifest: x 0.015..58.872, y -8.037..59.395, z -4.064..15.5). The z maximum is the LiDAR penthouse (parapet 18.9 m)
  and its rooftop equipment, which the first pass did not have (item 1); z min is the basement slab underside. x max is
  the SE entrance canopy; the east fins sit on the GIS face line x 58.3 (item 19).

### Exterior (what changed and why)

| Part | r01 construction | Evidence |
| --- | --- | --- |
| Precast facades N/E/S/W | Deep cream precast fins on the face line, horizontal bands and a coping (14.2-14.3), panels recessed 0.41-0.71 m; module counts N 18, E 30, S 14, W 14 + south-projection strip 2 (spacing = span / count) | plan fin ticks (registered 2016 plans), study text 5'-4" modules, street-view obliques (items 3, 13) |
| Windows | Two rows only (F2 5.65-6.25, F3 9.90-10.50), 0.85 x 0.60 m units with dark bronze frames, glass 0.51 m behind the face, precast hoods above | study text (5.4 sf windows), sv_north_panels_2017, archives_166 (items 3, 12) |
| F1 storey | Red-brown brick with small square windows on N/E/W; storefront on the south face; brick piers on the F1 bay rhythm | photos, 2016 first-floor plan |
| Stair towers | D-shaped brick towers NE and SE, 3 floors, roof 13.5, coping 14.3; narrow vertical slots NE at 20/45 deg, SE at 300/330 deg | LiDAR 2018 heights, photos (items 2, 16) |
| Roof and penthouse | Membrane at 13.41; T-shaped penthouse from LiDAR (strip x 27.3-39.9, y 11.0-43.0, roof 18.3, parapet 18.9; west arm x 15.0-27.3, y 31-39, roof 17.2, parapet 18.0); rooftop equipment | LiDAR 2018, 2016 penthouse plan (item 1) |
| Entrances | NE entrance 1H03: full-height brick bay x 52.7-58.3 with thick precast canopy over dark glazed doors and steps; SE entrance 1H02 with canopy, storefront, steps and rails | archives_166, sv_north_entry_2017, sv_southeast_entry_2017, plans (item 8) |
| NW loading dock | One-storey canopy (roof 4.8-4.9, parapet 5.3) with deep paneled cream fascia over an open dock, yellow bollards; full-height wall at y 42 | LiDAR, study photo study_loading_dock (item 7) |
| NW lean-to | Red standing-seam sloped metal enclosure x 18.5-22.5, y 51.75-55.1 (~2.4 m at the wall to ~1.2 m) | sv_north_panels_2017, sv_northwest_loading_2017, LiDAR (item 6) |
| West plaza deck | At-grade deck over basement rooms B047-B049 with parapet rail and skylight/planter boxes (GIS footprint kept) | LiDAR, 2016 basement plan (items 4, 15) |
| SW stair 1S05, foundations | Rounded SW stair; below-grade concrete walls around the basement | plans, GIS footprint |
| Planting | Low procedural shrub beds along the base (never in front of the facade openings) | photos (beds visible); sizes estimated |

### Interior

- **Levels:** basement -4.06, mezzanine -1.72, F1 0.61, F2 4.88, F3 9.14, roof 13.41 (ceilings 2.75 m above each floor).
- **Structure:** slabs per level clipped to the walls, acoustic ceilings with light panels (emission 1.2; extra panels on the
  0.61 m ceiling module in corridors and narrow rooms), mezzanine M060 steel deck in B060A with library stack shelving,
  stairs in both D towers (landing and door lights) and in the plan shafts 1S03, 1S04, 1S05 and 4S04, the basement-to-
  mezzanine stair MS04, elevator shafts with doors (1E01 basement-F3, 1E02 basement-mezzanine-F1).
- **Partitions:** hand-traced from the registered 2016 plans (about +/-0.5 m), one door per room on its corridor wall (door
  positions estimated). See `research/second_pass/buildings/potter_engineering/interior_layout.md`.
- **Signature spaces:** K. S. Fu Room 234 (50 seats at tables facing a projection screen on the west wall), Malott Commons (lounge in the east lobby 1H01; location is
  an estimate, item 11), room 141 POTR lab (12 workstations and a meeting table; item 10), the kept room-205 lab vignette,
  and furnished rooms behind the windows. Furnishing is an estimate except where the sources name the use.

### QA

- **Coplanar faces:** new resolver in `_lib` clips coincident same-facing faces between boxes. Float32 vertex noise tilts a
  thin face's normal, so the plane offset was measured with an area-weighted float64 mean normal per normal group
  (tolerance 0.5 mm). Coplanar same-facing overlap pairs (Cycles black-patch source): 188 (first build) -> 27 -> 9 -> 8 in r01
  (`coplanar_analyze.py`; the NW lean-to end caps were moved inside the side walls in the builder).
  Remaining: downward faces at z 0.61 (invisible) and sub-0.03 m2 overlaps between sloped rail sides and their posts.
- **Fresh open:** SHA matches; scene, collection and root present, root at identity; 174 objects (172 meshes); no linked
  libraries, no external images, no objects without a material.
- **Renders:** planned for `r01/` (13 official views, a `grade/` copy, `details/`, `comparisons/`, `before_after/`,
  `render_meta.json`), but never finished. The r01 render session was killed at ~13:07Z (user cancel of all agents) after 5
  official views, which stay in the cache only. r01 was superseded by r02 (brief 1.5) before any review.

### Evidence used

2016 Potter Center study (floor plans registered to the local frame, text: modules, window size, mezzanine heights),
LiDAR 2018 (heights, penthouse, dock, deck), Esri World Imagery, the verified GIS footprint (FID 864), six 2017 street-view
screenshots, Purdue e-Archives photo 166, the Purdue exterior photo, the 2016 study photos (terrace panels, ramp, loading
dock) and the SMART Lab facilities page. Index: `reference_index.json`; viewpoints: `viewpoint_log.json`.

### Remaining uncertainties

- East face line x 58.3 vs LiDAR returns to ~59.2 (item 19); module spacing <= 1.5%, east count +/-1 module (item 13).
- Window heights +/-0.3 m (item 12); lean-to slope (item 6); dock canopy depth +/-0.3 m (item 7); deck rail height +/-0.5 m (item 4).
- West face of the south projection and hidden tower sides have no photo (items 5, 16).
- Partitions +/-0.5 m, door positions, furnishing, Malott Commons location and the present use of room 141 are estimates.

## r02 (2026-12-07) - built, not reviewed (superseded by r03)

- **Why:** brief section 1.5 below-grade ruling (coordinator commit 2ef0d01). `scripts/second_pass/sp_render.py`
  `add_ground()` puts `SP_Ground` at the asset's lowest z, so the r01 basement (elevator pits at -4.36) put the review
  ground ~4 m below grade and showed the foundation walls as a plinth that does not exist (item 17). Everything below
  z = 0 is removed and documented in `research/second_pass/buildings/potter_engineering/interior_layout.md`
  ("Below grade (not modelled: sp_render ground constraint)").
- **Asset SHA-256:** `15f3a42e3e02f6e5f745159010dcfcde8776ab09ed5c8e1a0de8a362beef096e` (1,345,904 bytes, compressed).
  Exact copy: `cache/potter_engineering/assets/r02_15f3a42e3e02.blend` (copied 22:51Z from the working tree, SHA
  verified after the copy). The same bytes are in git: commit 27d4dd29 (coordinator WIP after the 22:10Z restart; the
  Git LFS pointer oid is this SHA).
- **Builder:** same modules as r01, built again from the first-pass base (SHA `db9c22c8cd12...`); per-revision snapshot
  `modular/buildings/build_potter_engineering_second_pass_r02.py`. One Blender session runs
  `tools/plans/build_final.json`: build, fresh-open check, coplanar export, official renders, detail renders.
- **Result:** 161 objects (159 meshes; 127 second-pass objects, the 33 kept vignette objects and the root), 171,238
  vertices, 43,826 faces, 46 materials. World bounds x 0.36..58.804, y -8.065..59.37, z 0.0..19.4.

### Removed (below grade, brief 1.5)

| Part | r01 | r02 |
| --- | --- | --- |
| Basement slab, partitions, ceilings and lights (BH01/BH02, B060/B060A, B047-B049 and the other B rooms) | modelled at -4.06 | documented only |
| Mezzanine M060 deck, rails and stack shelving | modelled at -1.72 | documented only |
| Exterior foundation walls (precast and brick faces, towers, 1S05, south projection) | down to -4.2 | start at grade (`ZF = 0`) |
| Plaza-deck walls around basement rooms B047-B049 | down to -4.2 | above-grade deck plinth only |
| B044 dock walls, areaway B038A, sunken dock apron (`build_foundation_extras`) | modelled | not built |
| Stairs 1S04 (B-F1), MS04 (B-M), the 1S05 flights and the tower flights B-F1 | modelled | not built; each D tower gets a floor at the F1 landing, 1S05 keeps its above-grade enclosure |
| Elevators 1E01 / 1E02 | pits at -4.36, basement and mezzanine stops | shafts start at grade, stops at F1 and above |
| F1 slab opening for 1S04 | open | closed |
| Safety net | none | `lib.clip_below_grade()` drops or clips any face below z 0; counts in `r02/build_report.json` (`below_grade`) |

### Added and changed

- **North-face window AC units (new item 20):** two white through-window units (0.64 x 0.40 m chassis with a darker
  front grille, ~0.13 m proud of the panel face) on the bottom frames of the F3 windows in north modules 1 and 6 counted
  from the west (x ~19.2 and ~27.5). Evidence: `streetview_north_panels_service_2017`,
  `streetview_northwest_loading_2017`. New materials `POTR_SP_AC_Unit_White`, `POTR_SP_AC_Unit_Grille`.
- **Room 141 (POTR lab):** the plain 1.4 m equipment block at x 23-25, y 30.5-32 became a tool bench with a shelf and
  three stools (furnishing estimate, item 10).
- **Detail views:** the mezzanine view is replaced by `int_area160_workshop_F1`; plan cuts F1/F2/F3 only. No `grade/`
  render copy is needed any more (the official ground is at grade).
- **Item 19 (east face line):** re-checked with a tower-calibrated LiDAR edge fit (`tools/lidar_face_calibration.py`,
  `lidar_face_calibration.json`); the model keeps the GIS line x 58.3.

### QA

- **Below grade:** `r02/build_report.json` `below_grade`: grade_z 0.0, `faces_dropped` and `faces_clipped` both empty
  (nothing reached the safety net); world z min 0.0.
- **Coplanar faces:** resolver: 39,793 faces checked, 3,296 clipped, 2,530 removed, 4,718 pieces added. Export
  `faces_r02.json` (43,826 faces) -> `coplanar_analyze.py --ground -0.02` (run 22:58Z): 7 overlapping same-facing
  pairs left: 3 groups of downward faces at z 0.61 (bottoms of Malott furniture and partitions resting on the F1 floor,
  not visible) and
  4 groups of sub-0.03 m2 overlaps between rail posts and rail sides (stairs 1S03/4S04, NE/SE towers, entrance rails).
- **Fresh open (`r02/fresh_open.json`):** SHA matches; scene, collection and root present, root at identity; 161
  objects (159 meshes); no linked libraries, no external images, no objects without a material. Evidence tags: M 43,
  E 33, Est 51, kept first-pass vignette 33.

### Renders and why r02 was not reviewed

The single r02 session (build_final pipeline, started 18:46Z) built the asset, passed the fresh-open check, exported the
faces and saved 8 of the 13 official views (north, south, east, west, northeast, northwest, southeast, southwest; cache
only, `cache/potter_engineering/renders/r02/official/`). Its log has no output after 19:49Z, and the 22:10Z server
restart stopped it. Meanwhile the research lead's RA7 and new photo evidence (2015/2020 webcams, the 2023 ortho, the
full-resolution SE photo) showed changes worth making first, so r02 was superseded by r03 without a review (brief 1.5).
The r02 renders were not finalized or committed.

### Remaining uncertainties (as of r02)

- Item 19: the east and west precast roof edges may each sit ~0.3 m further out than modelled (LiDAR, no photo).
- Item 20: the east AC unit could be +/-1 module off; units behind the trees, or added or removed after 2017, are unknown.
- Unchanged from r01: module spacing and east count (item 13), window heights (item 12), lean-to slope (item 6), dock
  canopy depth (item 7), deck rail height (item 4), no photo of the south projection's west face or the hidden tower
  sides (items 5, 16), partitions +/-0.5 m, door positions, furnishing, Malott Commons location, present use of room 141.

## r03 (2026-12-07)

- **Why:** first revision with the research lead's answers (RA7, commit 0ee6353a) and the new evidence in
  `reference_index.json`: ECN webcam crops (cam18 2015 west, cam68 2020 NE), the IndianaMap 2023 ortho, the
  full-resolution SE photo DSCF1157, civil plan p.67, the 2016 CAD sheets (p.175), the SMART-lab sheet for room 141 and
  the 2016 lab photos (`interior_layout.md`). Labels: M = measured from registered plans/ortho, E = shown in a photo or
  named in a source, Est = estimate.
- **Asset SHA-256:** 0d24efae659cf49a2068bbe862b475338b885b87de06126b770ed5cc8268558a (1,476,837 bytes; exact copy
  `cache/potter_engineering/assets/r03_0d24efae659c.blend`)
- **Builder:** snapshot `modular/buildings/build_potter_engineering_second_pass_r03.py` (written 22:48Z, re-written
  ~23:15Z after the brick material change below, at ~23:27Z after the penthouse fin pitch change, at ~23:41Z after the
  west-face fin rhythm and room 141 pool/arena changes, at ~23:44Z after the roof hatch/vent change, at ~23:53Z after
  the west precast zone change and at ~00:48Z on 2026-12-08 after the "r03b" changes below (NW core re-trace, room 141
  arena and pool moved per RA10 c, two room 141 cameras, arm roof door per RA10 b) and at ~02:59Z after the "r03c"
  corridor and partition re-trace below (job still at queue position 2), all while
  the job was still waiting for a slot; the module sha256 values are in its docstring and matched the live files after
  each rewrite), built from the first-pass base in one Blender session with
  `tools/plans/build_final.json` (build, fresh-open check, coplanar export, 13 official views, details; plans and
  sections now render at 12 samples in a second details step). Queued 22:54Z.
- **Result:** built in the 2026-12-07 22:17 local session (build 42.7 s, then reopen and fresh-open check); that session
  stopped during the coplanar export, so the asset was committed in 9fdb16aa and the post-build half ran as a separate
  Blender session on the saved asset (`tools/plans/renders_after_build.json`, 2026-12-08 00:21-02:33 local, exit 0,
  logs `cache/diag/blender_r03_renders2.log`, `pipe_r03_renders2.log`; a first attempt at 00:09 stopped after 6
  official views with no error in its log; the process was gone at 00:16, cause not recorded). 167 objects (133 second-pass + 33 kept room-205 vignette + root), 165 meshes,
  186,718 verts, 47,583 faces; world bounds x 0.36..58.80, y -8.07..59.37, z 0.0..18.98; no fallback materials;
  below_grade nothing dropped or clipped. Fresh-open check (`r03/fresh_open.json`): SHA matches, collection, root at
  identity, no linked libraries, no external images, no objects without material. Review set: 13 official views, 34
  details (9 interiors, 6 glazing/entrance, 12 matched, 3 plan cuts, 4 sections; `r03/render_meta.json`), 15
  comparisons, 13 before/after pairs (against r02 official where present, else the baseline), 4 contact sheets.
  Not reviewed yet.

### Exterior changes

| Part | r02 | r03 | Evidence |
| --- | --- | --- | --- |
| West brick zone (x 8.7, y 19.15-42) | one F1 window at y ~40, 6 single windows on F1-F3, 3 small windows at y 29.1-30.9 | two triplets of narrow windows (0.5 m wide, ~1.05 m tall, heads at the precast heads) at y 23.63/24.55/25.48 and 28.55/29.46/30.37 on each of F1-F3; solid wall north of y 31 | M: registered 2016 plans pp. 53-55; E: cam18 2015 (both triplets on F2/F3, tops of F1); Est: heights from cam18 proportions |
| West precast zone (x 8.7, y -4.62..19.15) | fin, hood and cornice faces on x 8.70, flush with the brick zone; panels recessed to x 9.11; F1 brick wall face x 8.95, pier faces x 8.77 | panels and spandrels on the x 8.70 line; fins, hoods and cornice 0.406 m proud of them (outer face x 8.294); F1 brick wall face x 8.70 with piers 0.20 m proud (x 8.50); the inner faces stay at x 9.30-9.42, so slabs, partitions, perimeter furniture, 1S05 and the plaza did not move | M: 2016 CAD via RA9 c (a659c95d), LiDAR west roof edge x 8.32 (checklist item 19); Est: the F1/F2 base band stays flush with the fins, as on the other precast faces |
| East F1, room 102 | a small square window in every bay | bays k1-k3 are full-bay storefronts (z 0.75-2.5 above grade, mid mullion, sill); k0, k4, k13, k14 blank | E: DSCF1157 (RA7 c), plan p.53; Est: storefront heights |
| D-tower openings | slots on the curves (NE 20/45 deg, SE 300/330 deg) | no slots on the curves; on each straight east wall one F2/F3 slot stack and the F1 egress door pair in a dark frame (NE y 52.0-53.46, SE y 0.46-2.0) | M: plan p.53 door openings; E: cam68 2020, DSCF1157; E: paired leaves, 1.48 m opening, CAD p.175 (RA8 b, commit a659c95d) |
| NE canopy | x 53.0-57.0 on two precast posts, west fascia, west guard rail | from the tower east wall (x 52.6, embedded 0.1 m) to one brick pier at the east end; 3 north fascia panels; no west fascia; landing reaches the tower door | E: cam68 2020 NE crop |
| SE canopy | x 54.0-58.8 on two precast posts on the landing edge, west fascia | abuts the SE tower east wall (x 52.6-58.8); 3 south and 2 east fascia panels; no west fascia; one brick pier at the SE corner | E: DSCF1157 (RA7 f); RA8 c (a659c95d): the canopy bears on the tower wall, no west posts or SW pier |
| NW dock canopy | 8 north fascia panels (pitch 1.55) | 6 north panels (pitch 2.05); west return keeps 3 | E: study_2016_loading_dock (RA7 f); Est: west return (RA8 d: no evidence found) |
| Penthouse walls | windowed walls (Est) | strip: cream precast band with vertical fins (S/N 7 bays of 1.8 m, 6 interior fins each; E and W 18 bays of 1.778 m, 17 interior fins each; on the west face one continuous rhythm across the three wall segments: 2 fins north of the arm, 4 above it, 11 south of it) between a sill band and a plain cornice over a dark brick base, no windows; 4S04 arm: windowless red-brown brick with a pale coping | E: cam18 2015 (west face); M/Est: pitch from cam18 autocorrelation (19 px period on the west face at ~10.4-11.7 px/m, 10-11 px on the ~70 px south face); RA9 a (a659c95d): ~1.80-1.83 m, west 18 bays / 19 fins incl. corners, south 7 bays / 8 fins (supersedes the README's 15 W / 6 S); Est: east and north faces assumed to match |
| Roof equipment | first-pass boxes, hatch and small vents | 20 lab exhaust fans on curbs with round stacks, one larger fan, 2 small fans at the north edge, 3 mushroom vents near the west edge, an expansion-joint curb at y 32.2, 3 small hatches at the research lead's ortho fit ((24.1, 36.6) and (26.0, 35.5) on the arm roof; the third at (28.1, 36.1) on the strip roof, 0.4 m east of the fit to clear the parapet), a small curb vent at (45.3, 8.1) and a tiny round vent at (21.0, 4.1) | E: IndianaMap ortho 2023 (positions +/-0.7 m), cam18; RA9 b (a659c95d): all 26 modelled units confirmed in the ortho, plus the vents and hatches; Est: heights from shadow lengths, vent and hatch sizes |
| West plaza | planter x 6.7-8.7, y 23.3-32.5; benches at y 27/36/40 | planter x 7.1-8.7, y 22.8-31.0 (raised: RA8 a, a659c95d - basement B049 runs to the x 8.7 wall with no areaway); E-W brick curb with coping at y 26.45-26.75; three small trees in pits at (3.0, 21.3), (5.7, 22.7), (3.3, 24.9); bench moved to y 28.6 | E: civil plan p.67 "West Plaza 3-Tree Planter", ortho 2023, cam18 2015; Est: sizes, tree form |
| Brick material (every brick face) | `POTR_SP_Brick_RedBrown`: deep red bricks, `Mortar Size` 0.012. Blender draws the mortar band on each side of a brick, so the joint was 24 mm (43 % mortar). r02 renders read mauve-grey: lit south face of the west block, mean sRGB (123,105,99), hue 13 deg, sat 0.19 | 9.6 mm joint (`Mortar Size` 0.0048 on the 203 x 67.7 mm modular grid, 19 % mortar); orange-red bricks (0.31,0.125,0.062)/(0.26,0.103,0.052); mortar (0.38,0.36,0.32). Expected lit-face hue ~20 deg, sat ~0.37 (Est: scaled from the r02 lighting ratio; to be checked in the r03 renders) | M: mean sRGB of crops of archives_166 (boxes 600,60,760,580 and 370,140,555,450: hue 20-21 deg, sat 0.34-0.39, linear ratio 1:0.55:0.38) and r02 `south.png` (box 345,285,435,415); Est: standard 3/8 in joint |
| Penthouse arm (4S04) north wall (r03b) | blank brick wall | double roof-access door at x 24.0-25.5 in the arm's north wall (y 39): dark hollow-metal pair in a dark frame, 2.2 m high, vertical pulls; the arm's north air handler inside moved from y 35.8-38.3 to y 35.9-37.4 to keep 1.2 m clear behind the door | RA10 b (commit b724f5c8; research README line 157: "double roof door on N wall x ~ 24.8, y = 39", study p.57); Est: leaf type, colour, height |
| D-tower F1 egress doors (r03b) | - | no geometry change: the r03 leaves were already opaque dark hollow-metal pairs (only the ext_a docstring now cites RA10 d) | RA10 d (commit b724f5c8; research README line 156: "double-leaf (~1.48 m) flush dark-bronze hollow-metal egress door") |

### Interior changes

| Space | r02 | r03 | Evidence |
| --- | --- | --- | --- |
| Lobby 1H01 / room 102 (COE Flex Space, Malott Commons) | slanted wall with a door between lobby and 102; one table with 2 chairs | no wall: 102 is open to the lobby; terrazzo west of the diagonal (51.5, 17.2)-(53.5, 6.0), carpet tile east of it; laptop counter along the east storefronts (x 57.1-57.65, y 6.5-15.5) with 8 stools; five 0.9 m teaming tables with 2 chairs each; lounge, donor wall and planters kept | M: registered F1 plan (0-based p.53); E: study pp. 61, 128, 143 (terrazzo and carpet tile, interior_layout.md line 128); E: p.271 item 16 "laptop space; little tables"; Est: furniture layout (RA8 e: no photo of 102/1H01 found) |
| Room 141 (SMART lab) | 12 workstations at benches, library shelves, a tool bench | tan carpet tile; two long desks under the west window triplets (3 monitors and chairs each); 6 grey fabric cubicles (1.4 m panels); whiteboard on the south wall; 3D-printer table with 4 printers; 3 steel workbenches with pegboard uprights and bin rails on the east wall and an island workbench with stools; meeting table kept. **r03b (RA10 c):** a black-netted arena 2.5 m high with a netted roof in the NW corner (x 9.25-13.2, y 30.9-35.15), open on its west side to the blank wall, with the west-wall pilaster (y 31.7-32.2) and a white projection screen inside it; an Intex frame pool 2.0 x 3.0 x 0.84 m (x 13.35-15.33, y 30.25-33.25; grey-white frame and legs, light-blue liner, water at 0.68 m) between the arena's east net and the stair wall, with a file cabinet and a whiteboard on the y 34.2 wall behind it; two more workbenches on the corridor wall of the NE part (x 21.2-24.2 and 25.0-28.0). Earlier r03 drafts had the pool and arena at the east wall (x 24.9-30.8) | E: smartlab_potr141 sheet (pool frame and liner colours, black netting beside the pool, screen); RA8 e (a659c95d): sizes from the SMART Lab facilities page; RA10 c (b724f5c8, interior_layout.md line 70): arena in the NW corner against the west and north walls (x ~8.7-13.7, y ~30.7-35.4) enclosing the y 31.8 pilaster with a projection screen, pool immediately east of it (x ~13.8-15.8, y ~31.5-34.5); M: pilaster on plan p.53; Est: fitted sizes (arena ~3.95 x 4.25 m, the same ~17 m2 as 5.0 x 3.5 m; pool 0.45 m west of the RA10 c position to clear the stair wall at x 15.5 and 1.25 m south to leave room for the cabinet), other furniture positions |
| NW core (r03b): stair 1S03/2S03/3S03/4S04, elevator 1E01-3E01, 146, vestibule 1H04, F2/F3 rooms west of the elevator | stair enclosure y 33.6-40.1 and elevator y 36.5-40.1, ~1.65 m north of the plans | stair enclosure x 15.5-18.3, y 31.95-38.45 and elevator x 13.4-15.5, y 35.3-38.45 on every level; flights start 1.65 m further south; 146 door into 1H04 at y 40.75; chase y 35.3-36.4; room 141's NW part ends at y 35.3 / 34.2; F2/F3: toilet 247/347A (y 31.95-35.3) and a 1.9 m corridor at x 11.5-13.4 to the elevator lobby (`NW_UPPER`); 1H04 terrazzo and terrazzo base on the stair north wall and the 146 east wall; roof hole and 4S04 rails moved to x 15.5-18.3, y 31.95-36.25 | M: registered 2016 plans pp. 53-56 (`plan2016_{first,second,third,penthouse}_registered_local.jpg`), traced on a 1 m grid overlay; stair x kept at 15.5-18.3 (the plans give ~15.5-18.9) |
| Corridors and partitions, F1-F3 (r03c) | main corridor walls y 40.1 / 42.6 on every level; east corridor walls x 47.8 / 50.3 on F1 and x 49.5 / 52.3 on F2/F3; F2 offices x 26.6 / 31.0 / 34.5 / 37.9 / 41.3 with their south wall at y 33.6; the other partitions east of x 18.3 from the r01/r02 trace (+/-0.5 m) | corridor walls y 39.0 / 41.65 and x 48.35 / 50.95 on every level; F2 offices x 28.45 / 31.85 / 34.95 / 38.3 / 41.6, south wall y 32.95. Re-traced: F1 north rooms (136/136A-C, 138, 127/127A/B, 122/118/114/114A-C), room 141 east wall (x 31.0 -> 31.4), the band x 40.8-48.35 south of the corridor, the 135A/169/167 cluster and the east rooms; F2 north rooms, core block, south band (with the small room 205A in the SW corner of 205) and east offices; F3 north rooms, core block, the 3H01 corridor, the south and east offices and room 370 (x 18.3-24.45). The corridor terrazzo, the terrazzo wall base (`BASE_RUNS`), the carpet areas, the SKIP box, the K. S. Fu screen and the room 141 / 205 / corridor workbenches follow the new lines; cameras `int_corridor_F1_east` (x 49.05 -> 49.6) and `int_corridor_F1_north` (y 41.35 -> 40.3) moved to the new corridor centre lines | M: registered 2016 first/second/third-floor sheets (`plan2016_{first,second,third}_registered_local.jpg`); each wall taken at the centre of the dark run of the plan's wall line (agent scratch tool `scan_walls.py`) and checked with model-over-plan overlays, +/-0.15-0.3 m; door positions Est |
| D-tower stairwells | painted walls | exposed-aggregate walls (tower inner walls and the stair spine wall) | E: study2016 pp. 159, 188 (interior_layout.md) |
| Doors | grey frames, dark leaves | flush medium-oak leaves in dark hollow-metal frames (F1-F3 doors, tower-mouth frames) | E: interior_layout.md |
| F1 wall base | none | terrazzo base on the corridor faces (y 40.1, 42.6, x 47.8, 50.3; r03c: y 39.0, 41.65, x 48.35, 50.95), dark cove base in room 141 (south and west walls); strips stop at door frames | E: study2016 photos, smartlab sheet; Est: height 0.1 m |
| Room 205 casework | grey | red-orange (bench helper in the room-205 spine) | E: study2016 room 205/337 photos (interior_layout.md) |

New materials: Carpet_TanTile, CoveBase_Dark, Pegboard, Whiteboard, Metal_Blue, Cubicle_Fabric, Water, Net,
Cabinet_RedOrange, Metal_DarkFrame, ExposedAggregate, Pool_Liner, Pool_Frame (`POTR_SP_Interior_*`) and
`POTR_SP_Tree_Bark`; DoorWood lighter; Water is a blue-grey (0.30, 0.50, 0.62) with low roughness.
Detail cameras: `int_malott_commons_F1` now looks from 1H01 across the diagonal into room 102;
`int_room141_potr_lab_F1` (r03b) looks from the SE part of room 141 (25.5, 24.2, eye 1.75 m, 18 mm) north-west over the
cubicles and the meeting table toward the netted arena and the stair wall; the new `int_room141_pool_arena_F1` (16.6, 29.9,
eye 1.7 m, 16 mm) looks over the pool into the arena (screen inside), with the window desk and the file cabinet. Matched
views added: `study_ramp` (registered by the research lead), `ecn_cam18_west_2015`, `ecn_cam68_ne_2020` (pitch and FOV
are estimates chosen to frame the saved crops).

### QA

- Pre-build geometry check of the west precast zone change (dry-run geometry from `tools/dryrun_build.py`'s stubs,
  not the Blender build): `python audit/potter_engineering/second_pass/tools/geo_slice.py <wc> <out.png> 6 -6 12 21 1.5,8.0 40`,
  run at 23:57Z on the modules at 60e56263 (before) and at 75e6a61b (after). Faces running along y, as x:
  z 8.00 (spandrel level) before 8.700 (fins) and 9.106 (panels), after 8.294 (fins) and 8.700 (panels);
  z 1.50 (F1) before piers 8.770, wall 8.950, glass 9.100, after piers 8.500, wall 8.700, glass 8.850.
  The interior faces at x 9.20-9.41 are the same in both. Plan slices and the full lists:
  `qa/r03_west_precast_geo_slice.png` and `.txt`.
- r03b pre-build checks (~00:30-00:48Z on 2026-12-08; none of them is the Blender build):
  - Plan overlays of the model walls (red) on the registered 2016 plans, NW core, F1-F3:
    `python audit/potter_engineering/second_pass/tools/plan_overlay.py <wc> F1 <plan.jpg> <out.png> 4 5 21 20 43`,
    before (modules at 75e6a61b) and after (live r03b modules): `qa/r03b_nw_core_overlay_F{1,2,3}_before_after.jpg`.
    After the change the stair and elevator walls sit on the plan walls (y 31.95-38.45); residuals are listed under
    Remaining uncertainties.
  - Roof slice of the arm at z 14.41 (`geo_slice.py`): door frame at x 24.0-25.5 in the y 39 wall, air handlers at
    y 32.0-34.9 and 35.9-37.4: `qa/r03b_roof_arm_geo_slice_z14.41.png`.
  - `python audit/potter_engineering/second_pass/tools/dryrun_build.py <wc> --buckets <out>` on the live modules ->
    exit 0, problems 0, 54 materials used; bucket list identical to the run on the scratch copy (0 diff lines).
  - `python audit/potter_engineering/second_pass/tools/sha_check.py <wc> modular/buildings/build_potter_engineering_second_pass_r03.py`
    -> ALL MATCH (lib 1b3f4a7cf771, ext_a b83e90c77c16, ext_b 0fd16cc5f594, int_a 1ade20cbce1d, int_b f6a54ab043e1,
    int_c 90b2bfb8569e, main e1f61dafc416).
  - `tools/ray_preview.py` (numpy ray cast of the dry-run geometry through the render_details cameras, flat material
    colours, no Blender): the two new room 141 views are `qa/r03b_ray_preview_int_room141_{potr_lab,pool_arena}_F1.jpg`;
    the F1 north corridor and west room 141 glazing views showed the same geometry before and after the change, except
    the deeper 1H04 vestibule at the corridor's end.

- r03c pre-build checks (~02:30-03:05Z on 2026-12-08; none of them is the Blender build), on the live modules
  (int_b 55ae151cfc56, int_c 2b1eeed789c4, the other modules unchanged) unless noted:
  - Plan overlays, model walls (red) over the registered sheets, the same windows before (r03b modules from git HEAD
    be9060a1) and after: `qa/r03c_overlay_F{1,2,3}_{north,south,sestrip}_before_after.jpg`
    (`plan_overlay.py <wc> <F> <plan.jpg> <out.png> 3 17 59 22 52`, `... 3 17 52 0 26`, `... 4 46 59 0 24`).
    After the change the corridor walls and the re-traced partitions lie on the plan's wall lines; residuals are listed
    under Remaining uncertainties.
  - `python audit/potter_engineering/second_pass/tools/dryrun_build.py . --buckets <out>` -> exit 0, problems 0,
    133 objects, 186462 verts, 47391 faces, z min 0.0, 54 materials used; bucket list identical to the run on the
    scratch copy (0 diff lines). Compared with the r03b run (182042 verts, 46286 faces) only the F1-F3 Partitions,
    Doors, LightPanels and Perimeter_Furniture buckets, F1_Wall_Base and F1_Floor_Slab change; none added or removed.
  - `python audit/potter_engineering/second_pass/tools/door_check.py . audit/potter_engineering/second_pass/tools`
    (applies int_b's `clip` and door rule to the specs through the dry-run stubs) -> F1 65 walls / 42 doors kept,
    F2 75 / 69, F3 79 / 78; dropped 0, door holes within 0.05 m of a crossing wall 0, collinear overlaps 0, walls
    too short 0. On the r03b modules: 1 door hole against a crossing wall (F1 x 54.80, door at y 22.75, wall y 22.5).
  - `sha_check.py` -> ALL MATCH (snapshot re-written ~02:59Z).
  - `tools/ray_preview.py <wc> <out> all_int` (9 interior cameras): `qa/r03c_ray_preview_interior_cameras.jpg`. No
    camera sits in or against a wall; the room 205 view now has the corner of the new 205A enclosure near its
    centre (two other targets tried in scratch also showed it; camera kept).

- Post-build checks (2026-12-08):
  - `coplanar_analyze.py cache/diag/faces_r03.json --ground -0.02` -> 5 overlapping coplanar pairs: roof equipment
    curb tops 3.05 m2 at z 17.01 (same material, same object, seen only from above), and four rail pairs of
    0.018-0.022 m2 (same object and material). No pair between different materials.
  - `sha_check.py` against the r03 snapshot reports MISMATCH on the raw bytes because the 2026-12-08 checkout to
    master wrote the modules with CRLF line endings; the LF-normalised sha256 of lib (1b3f4a7cf771), int_b
    (55ae151cfc56) and main (e1f61dafc416) equal the snapshot headers (checked with Python), so the content is the
    one that was built.
  - Official contact sheet looked at (`r03/contact_official.jpg`): ground at grade in every view, no plinth.

### Not changed on purpose

- Exposed waffle slabs in rooms 254/256/337: not in any review camera; documented in `interior_layout.md`, not modelled.
- Below grade: as r02 (brief 1.5).

### Remaining uncertainties

- RR8 and RR9 were answered by the research lead (RA8/RA9, commit a659c95d, 23:32Z) while the job was still queued;
  the snapshot was re-written for RA8 e (room 141 pool and arena), RA9 a (one fin rhythm on the west face) and RA9 b
  (hatches, vents). RA8 a-c confirmed the r03 plaza strip, tower doors and SE canopy.
- Still open: dock west return (RA8 d: no evidence, 3 panels kept, Est); room 102/1H01 and K. S. Fu 234 furniture has
  no photo (RA8 e, Est). The west precast zone follows RA9 c since ~23:53Z (frame moved 0.406 m west with the inner
  faces kept). RA10 a (commit b724f5c8, research README line 159) settles the base band: the z 2.7-3.5 F1/F2 belt band
  and the z 13.2-14.2 cornice band both sit flush on the outer fin line, as modelled.
- Penthouse east and north faces (no photo); roof equipment heights; room 141 furniture other than the pool, arena and
  screen (Est).
- NW core residuals after r03b, read on the plan overlays (M, +/-0.3 m): stair east wall (corridor west wall)
  x 18.3 vs plan ~18.7-18.9; the F2/F3 `NW_UPPER` wall y 35.3 vs ~35.0; chase west edge x 13.4 vs 12.9. The corridor
  walls and the F2 offices listed here at r03b were re-traced in r03c.
- Residuals after r03c, read on the r03c overlays (M, +/-0.3 m), not changed: F1 160/1H01 boundary is one wall at
  x 46.4, where the plan has glazing at x ~48.1 (y 2.2-7.5) and the small rooms 161/103 (x 46.8-48.3, y 7.5-12.5);
  a plan wall at y ~12.25, x 38.6-48.1 is not modelled; the 165/135 outline is simplified; the room 102/1H01 finish
  diagonal (r03, study pp. 128/143) sits ~0.6-1.3 m east of the pink zone of the registered sheet (kept); toilet block
  171-173 and stair 1S04 are coarse (r01/r02); F1 158 (SW wing, not re-traced): model west wall x 20.0, plan ~22.0
  (the r03 note had the two values the other way round); F2 238/238A-C cluster is coarse, and the plan's 236 west
  wall jogs to x ~24.9 for y 41.65-48 where the model has one wall at x 23.2.
- Unchanged: items 4, 5, 6, 7, 12, 13, 16, 19, 20 (see r02), partitions +/-0.5 m, door positions.

## r04 (2026-12-09) - fixes for review_r03 (independent review rev-w1-b, exterior 7.80, interior 8.85)

- **Why:** review_r03 (`review_r03/result.json`, from the Tobin-run commit bdd5bec9e, the first review of
  this session; failed gate `no_unresolved_material_discrepancy`). Every finding was evidence-checked against the
  reference photos it cites and fixed below. Labels: M = measured, E = shown in a photo or named in a source, Est = estimate.
- **Asset SHA-256:** 6d082f19a8f1907c0590a22f1e930e2c3b3b83f476d01e047a9ac60e6eab809c (1,571,407 bytes; exact copy `cache/potter_engineering/assets/r04_6d082f19a8f1.blend`),
  saved by Blender 5.2.3 LTS. Base: the first-pass asset db9c22c8cd12 (as for r03).
- **Builder:** snapshot `modular/buildings/build_potter_engineering_second_pass_r04.py`. Its header holds the
  LF-normalised module sha256 values; they match the committed (LF) files. Raw-byte `sha_check.py` reports MISMATCH
  only because the master checkout writes CRLF, the same as in r03.
- **Changes (finding number = review_r03 findings order):**
  1. NE/SE corners (high, E: archives_166 NE entrance, DSCF1157 SE): removed the spurious cream precast return
     bays. SE_Bay and NE_Bay are now plain brick faces from x 0.0 to 5.6 with their doors (`ext_a`). The bay-return
     precast pieces are deleted.
  2. NW loading dock (high, E: study loading-dock photo, cam18 2015): removed the intermediate canopy columns at
     x 10.3/14.3 (the x 6.35 columns are kept), plus the x 17.3 bumper and the bollard at (18.0, 44.8). Added a
     yellow platform-edge strip and a ribbed roll-up door (x 11.8-14.6, z F1 to 3.6, with head box) in a new opening
     in the y 42 wall. Added a sloped ramp at the dock's east end (x 16.9-18.25, y 44.5 to 49.0, 0.61 m to grade),
     with a rail and 3 yellow bollards. The lean-to canopy is lowered (high side 3.0, low side 0.9) (`ext_b`, `ext_a`).
  3. Room 205 (high, E: study2016 room-205 photos): the white wall panel behind the spine is replaced by red-orange
     casework (back x 42.33-44.38, end panels, dark top cap) (`int_c.room_205_spine`).
  4. Precast F2/F3 windows (high, E: archives_166, sv north panels 2017): window openings widened 0.85 to 1.20 m
     (`WIN_W`). Brow hoods now project 0.15 m (`HOOD_D`). No mullions added (none visible in the photos).
  5. NW brick wall above the dock and tower slots (medium, E: study loading-dock photo, cam68 2020): the y 42 wall now
     has a door (x 1.3-3.0), the roll-up opening, and 2 small windows per floor (c 4.1/4.75, 0.5 m wide) on F2 and F3.
     D-tower slots resized to 0.3 x 1.1 m (the reviewer asked for about 0.35 x 0.8-1.0, Est).
  6. Penthouse cladding and north red-metal enclosure (medium, E: cam68 2020, sv north 2017): precast panels rebuilt
     as recessed panels (back field 0.08 m in, 0.12 m rims) in place of the flat field with applied divider strips.
     The brick skirt under the strip wall is lowered (top z 15.4 to 14.0). The red standing-seam material is brighter
     (0.52, 0.035, 0.035), matching the photos (`ext_b.paneled`, `lib`).
  7. Embedded site foliage (medium; brief: no site landscaping): removed the west-plaza trees, trunks and planter
     shrubs and the NE-entrance shrubs. The built tree pits, curbs and mulch stay as hardscape.
  8. Interior (medium):
     - Room 141 arena: rebuilt as a 5.6 x 3.5 m net enclosure over the cubicle triplet. It runs x 9.25-12.75,
       y 28.0-33.6, with finer mesh (0.1 m pitch, 3 mm strands) and an open west side.
     - Central F2/F3 rooms: new `central_rooms()` places office desks with chairs and monitors in the south bands,
       and lab benches with stools in the north bands, on a 3.2 x 3.0 m grid. Each spot is clipped to the traced
       partitions (Est layout, E use: interior_layout.md).
     - Room 337 (F3): exposed concrete waffle soffit (0.9 m ribs) with pendant 2-lamp strip lights. Troffers are
       skipped there (E: interior_layout.md, study2016 p. 242; rib sizes Est).
     - Stair-tower exposed-aggregate walls: a new Voronoi aggregate material (E: tower stair photos).
- **Result:** one Blender session with `tools/plans/build_final.json rev=r04` (exit 0, 3164 s, log
  `cache/diag/blender_r04.log`). Build 6.9 s. 162 objects (128 second-pass + 33 kept room-205 vignette + root),
  201,782 verts, 49,976 faces. World bounds x 0.36..58.80, y -8.185..59.37, z 0.0..18.98: y min moved 0.115 m south
  because the deeper brow hoods project further; the footprint did not shrink. No fallback materials. Nothing below
  grade was dropped or clipped. Fresh-open check (`r04/fresh_open.json`): SHA matches; collection, root at identity,
  no linked libraries, no external images, and no objects without material all pass. Review set via
  `finalize_renders.py r04 --baseline baseline_next30`: 13 official views, 34 details, 15 comparisons, 13 before/after
  (vs r03), 4 contact sheets. Stub-bpy dry run before the build: exit 0, problems 0.
- **Remaining uncertainties:**
  - Room 141 arena: `interior_layout.md` puts it north of the triplet, but the reviewer's reading of dronearena.png
    has the net over the triplet. I followed the reviewer with a 5.6 x 3.5 m compromise.
  - Ramp size, slope and rail are estimated from one photo looking south.
  - Waffle rooms 254/256 could not be located on the 2016 plans, so they have no waffle ceiling.
  - Tower slot size is an estimate (1.1 x 0.3 m).
  - The NW F2/F3 window positions above the dock are estimated from one oblique photo.
- Not reviewed yet. Review folder for the next reviewer: `audit/potter_engineering/second_pass/review_r04/`.
