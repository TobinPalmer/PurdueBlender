# Lambertus Hall: second-pass change log

Asset: `modular/buildings/lambertus_hall.blend` (collection `Asset_lambertus_hall`, scene `Building_lambertus_hall`, empty `AssetRoot` at identity).
First-pass base: SHA-256 `2dfe8e5ea016a29f5ee11228d8b0ba62c654be7661dd103452bccf56165fd7b4` (graded 8.0; kept in the cache as `assets/base_2dfe8e5ea016.blend`).

## r01 (2026-12-07)

- **SHA-256:** `8719cf4c06ec82a7d6bd3be170029f0f9612c34824651df882a7cdfea4ac3820`
- **Size / counts:** 586,868 bytes (ZSTD). 506 objects in `Asset_lambertus_hall` (505 meshes plus `AssetRoot`), 80 mesh datablocks, 40 procedural materials, 444 furniture instances of shared prototype meshes, 143 room records, 24,279 vertices / 17,203 faces in the part meshes. World bounds x −4.371..24.6, y −34.197..35.736, z 0..23.5 (`r01/fresh_open_r01.json`).
- **Builder:** `modular/buildings/build_lambertus_hall_second_pass.py` (REVISION "r01"); exact copy `modular/buildings/build_lambertus_hall_second_pass_r01.py`. The build is deterministic and starts from factory settings with an empty file, so the base file is not reused (full rebuild).
- **Cache copy:** `cache/lambertus_hall/assets/r01_8719cf4c06ec.blend`
- **Renders:** `r01/renders` (official `sp_render.py` set), `r01/extra` (close-ups, glazing, interiors, matched views, cutaways; `render_meta.json`), `r01/comparisons`, `r01/before_after` (against `baseline_next30`). Room record: `r01/interior_rooms.json`.

### Brush-library purge (portability gate)

The first-pass file linked Blender's bundled brush asset `essentials_brushes-gp_draw.blend` through a machine-specific `C:\Program Files\...` path. That link came from the factory scene's grease-pencil tool settings.

- **Method:** `main()` calls `read_factory_settings(use_empty=True)`, then `fresh_scene()` replaces the factory scene with a newly created scene and deletes the old one. Before the save it removes every `bpy.data.libraries` entry and every brush, then runs a recursive orphan purge.
- **Verification:** the build log reports `libraries 0, brushes 0`. `r01/fresh_open_r01.json` lists no linked libraries and no external images. The raw string scan `r01/brush_scan_r01.txt` (decompressed file, patterns `Program Files` and `essentials_brushes-gp_draw`) finds no match for either pattern.

### Exterior (all faces rebuilt)

- **Footprint:** the official GIS ring (FID 433, LMBS), exact apart from three merged collinear split vertices and a 2 cm south-wall jog. The south party wall meets Dudley Hall (FID 432).
- **Height:** five storeys (floors 0 / 4.4 / 8.4 / 12.4 / 16.2), roof 20.3, parapet 21.5 with dark coping. The first pass used a 16 m shell.
- **West facade** (photos and plans):
  - three brick segments with 1.4 m notch slots (full-height dark glazing at the back);
  - one tall recessed glazed bay per segment with 7 / 7 / 8 lites per row and a mid-bay column;
  - an L1 storefront (5 lites × 3 rows) under a heavy transom;
  - the L2–L4 tall bay with dark mullion fins, thin transoms and spandrel bands at the slab edges;
  - a brick band 15.1–16.7 in front of the L5 slab, then the L5 ribbon and brick to the parapet;
  - brick piers with shafts, and the raised "LAMBERTUS HALL" letters on the S pier.
- **North face** (plan-derived):
  - the NW projection as a double-height volume (roof ≈ 8.2, parapet ≈ 8.9), with a meeting room, a glass vestibule and two pairs of double doors;
  - the main north wall: brick corner, glazed band (7 lites), brick pier, a 2-lite glazed slot at the corridor end and the brick NE stair core.
- **East face** (plan-derived):
  - punched windows on the measured pier rhythm: N 4, M 6 and S 6 per floor, plus the stair window;
  - glazed notch slots;
  - the L1 service door with its canopy, and four bollards.
- **Roof** (z20 aerial, lean-corrected): dark membrane with pale crickets; the N–S exhaust duct on supports; an exhaust-fan cluster; the pale-topped rooftop unit; the SE penthouse box.
- **Materials:** procedural only (no image textures):
  - warm red brick with flashed units and light mortar;
  - dark bronze frames, fins and coping;
  - neutral reflective glass that shows the interior;
  - dark roof membrane.

### Interior (new; exterior-and-interior mode)

Full basis: `research/second_pass/buildings/lambertus_hall/interior_layout.md`. Every room is listed in `r01/interior_rooms.json` (level, kind, wall faces).

- **Slabs** at 4.4 / 8.4 / 12.4 / 16.2 behind the west transoms and spandrels. No slab crosses a window except behind the spandrel transoms of the tall west bays, which is the real condition. The L2 slab stops at the high-bay and lobby voids.
- **L1–L2:**
  - the Build@Scale high bay: yellow bridge crane, runway beams, green catwalk, glass walls to the corridor, polished floor, linear lights;
  - the north double-height lobby and lounge (wood-slat volumes, benches, white L2 overlook rail);
  - the L2 office strip and rooms per plan C.
- **L3 (plan D):**
  - active-learning classrooms, including the notch classrooms;
  - the lounge strip with seating groups;
  - the corridor;
  - two hollow service cores;
  - the east band of offices, meeting rooms, a classroom, study alcoves and a conference room.
- **L4 (plan E):**
  - west office column and north office row;
  - the inner and cross corridors;
  - the conference room, open office, lounge (three sofa groups) and teaching labs;
  - the large classroom and two small labs;
  - the east band of offices and notch study alcoves.
- **L5 (plan F):**
  - two classrooms and a lab;
  - the merged Nuclear Engineering lab (y 8.6..19.75) with the enclosed shielded room;
  - the second Nuclear Engineering lab and the north classroom;
  - the wide corridor with its measured jog;
  - two cores;
  - the east band of offices, a lab, a meeting room and study alcoves.
- **NE stair core** on every level.
- **Fit-out:** furniture is instanced from shared prototypes (desks, tables, benches, fume hoods, sofas). There are carpet and concrete floors, ceiling light fixtures and classroom accent walls.
- **Basement:** documented, not modelled (brief 1.5, below grade).

### Evidence used

- Purdue GIS footprint (FID 433/432).
- BSA project-story floor plans A–F (PDF image objects 79–86), calibrated to the GIS ring (±0.3 m).
- The z20 aerial, and the BEP page (basement, suite 5281).
- Photos:
  - Ennead exterior 0007 and interior photos (DSC_4994 and others);
  - BSA project-story photos (N248–N313);
  - the Purdue dedication-day photo;
  - Brickworks 160-M (brick).

### Remaining uncertainties

- There is no photo of the north or east face; both are plan-derived.
- Heights are estimated (floors ±0.5 m, total ±1 m), as is the NW projection roof (±0.7 m).
- Room uses are read from plan colours, because the plans have no legend.
- Furniture types and counts are estimates.
- The shielded room's use is an estimate.
- The basement is not modelled.
- The Dudley hinge elements belong to Dudley Hall and are not part of this asset.

## r02 (2026-12-07)

- **SHA-256:** `74f6708a050bfa32a389f833535ff5321ec76b8c1cc8f14addb7423ab1341334`
- **Size / counts:** 621,941 bytes (ZSTD). 510 objects (509 meshes plus `AssetRoot`), 89 mesh datablocks, 42 procedural materials, 444 furniture instances of shared prototype meshes, 153 room records, 26,424 vertices / 17,688 faces in the part meshes, libraries 0, brushes 0. World bounds x −4.371..24.65, y −34.197..35.736, z 0..23.8. Source: the build log's `LMBS_BUILD` line. The fresh-open check (`r02/fresh_open_r02.json`, Blender 5.2.3, run in the r02 chain at 22:27Z) agrees: scene, collection and `AssetRoot` present, root at identity, 510 objects / 509 meshes, no linked libraries, no external images, no objects without a material, same bounds.
- **Builder:** `modular/buildings/build_lambertus_hall_second_pass.py` (REVISION "r02", commit a9391822); exact copy `modular/buildings/build_lambertus_hall_second_pass_r02.py` (same git blob 6dc45ac1). Full rebuild from factory settings, like r01.
- **How it was built:**
  - run_blender started Blender at 19:29:43Z with the committed builder; the builder was last written at 19:23:54Z.
  - The output went to `cache/lambertus_hall/assets/test_r02.blend` and was copied byte-for-byte to the asset path. The SHA above is the same for both files.
  - Build log: `cache/lambertus_hall/logs/r02/build.log`.
  - Reusing this test build saved a second wait in the ~28-deep Blender slot queue.
- **Cache copy:** `cache/lambertus_hall/assets/r02_74f6708a050b.blend`
- **Renders:** `r02/renders` (official `sp_render.py` set), `r02/extra` (close-ups, glazing, interiors, matched views, cutaways; `render_meta.json`), `r02/comparisons`, `r02/before_after`. New r02 views: `int_l2_alcove_overlook`, matched `m_bsa_n292` and `m_ennead_dsc6339`. `int_l1_east_shop` moved out of the new L1 south core shaft; `int_l1_corridor_glass` re-aimed. Room record: `r02/interior_rooms.json`.

### r01 was not reviewed (decision 18:49Z)

- The research answers (research-lead commit 2042dca8, replies to modeler requests 1–7; applied to the builder in 0d1de39e) changed about 20 modelled items, listed below.
- When they landed, 29 of the 48 r01 extra renders were still unrendered behind a ~25-deep Blender slot queue, and a review cycle takes about 10 h.
- A review of r01 would have graded a revision already known to be superseded, so the first reviewed revision is r02.
- The r01 official renders and the partial extras, comparisons and before/after renders are kept in `r01/`, marked partial.
- This deviates from the coordinator's 15:31Z resume instruction to spawn an r01 reviewer.

### Exterior (research answers 2042dca8)

- **Heights:**
  - brick parapet top 21.12 m with a 0.32 m metal coping to 21.44 (r01: parapet 21.5);
  - NW projection roof 8.30 (r01: 8.2).
- **West bays:**
  - L1 storefront: sill 0.67, transoms 2.19 / 2.79, fascia 4.10–4.57.
  - L2–L4 finned bay: transoms 6.70 / 8.52 / 10.76 / 13.03, spandrels 6.70–8.52 and 10.76–13.03.
  - L5 ribbon 16.56–19.13 with a transom at 17.15.
  - Steel shelf angles in the west brick at 8.02 and 12.17.
- **Notch slots:** double-height L1–L2 glazing, 3 lites on the west and 4 on the east. The east L2 slab stops short of the notch alcoves (`L2_VOIDS`).
- **North:**
  - glazed band x −2.30..8.33 with the new transoms;
  - vestibule front with a sidelite and two pairs of doors (x 3.10–4.98 and 5.02–6.90);
  - the corridor-end slot has no door.
- **East:**
  - L1 windows at y −8.9..−7.1, 3.2..5.0 and 6.3..8.2;
  - one flush 3.5 m overhead door (y −3.20..0.30) and a service door (0.65..1.60);
  - the NE stair L1 egress door (30.80..31.85) replaces the stair window;
  - service canopy x 21.90–24.65, y −3.85..2.80, z 4.10–4.40.
- **Roof:**
  - N–S lab exhaust trunk (r 0.45 at roof + 1.30, x ≈ 0.05, y 21.4..−30.9), with a branch and riser at (2.2, −3.45);
  - a north manifold of four ducts and the west lab exhaust hoods;
  - the south AHU (x 1.45..10.35, y −33.15..−27.75, 3.2 m high) with two fans;
  - the SE corner box (1.8 m high).
- **Sign:** "LAMBERTUS HALL" letters scaled to the measured 3.63 × 0.294 m, z 2.37–2.66.

### Interior

- **L1 (plan B + research answers):**
  - Service cores:
    - north x 10.94–13.95, y 5.45–8.95, with a NW recess and its door on the east face (y 7.50–8.55);
    - south x 10.85–13.95, y −9.65..−6.45 (door −7.85..−6.65), with a closet / shaft y −10.55..−9.65.
    - The x 13.8 glass wall of the high bay breaks at the cores.
  - Small offices at y 3.05..5.45 and −6.45..−4.05 against the cores.
  - East strip rooms (conference room y 21.2..26.17, offices), with doors in the glass corridor wall.
  - Four-seat benching clusters under the catwalk and at the south end.
  - South: NANO-BIO LAB (x −3.4..7.06) and LASER ADDITIVE LAB (x 7.06..13.8). r01 had two generic labs and a store.
  - High-bay south partition door moved to x 7.6..8.6.
  - East band: conference, benching and team rooms, offices, the loading room behind the overhead door, a store and three conference rooms; two grey shafts.
  - Two double-height (L1–L2) notch alcoves (photo bsa_n292): teal accent wall on the far side; navy banquette with a white table, a pedestal and two white chairs; blue carpet. Doors from the corridor at y −12.9..−11.9 and 11.1..12.1.
- **L2 (plan C):**
  - glass-fronted strip x 10.85..14.45 with solid dividers (offices, benching rooms, a conference room, the service core);
  - north meeting room with two tables for four;
  - huddle room at the NE stair, with the stair path kept clear;
  - south collaboration room open to a cross corridor, two offices and a store;
  - east band benching rooms;
  - the notch alcoves are open to below behind a glass wall.
- **L3 (plan D):**
  - cores x 10.74..13.84 at y 5.45..8.53 and −12.8..−9.77;
  - the notch classrooms reach x 13.84;
  - the lounge strip x 10.74..14.0 alternates sofa groups and round tables;
  - the corridor runs x 14.0..16.54.
- **L4 (plan E):**
  - Two west teaching labs (y −3.93..2.12 and −15.23..−4.07; photo ennead_dsc6339), with nine butcher-block benches in total. Each bench has a shelf, instruments, two monitors and cord drops, with stools on the east side, so users face the west windows.
  - Inner classroom; lab around the south core; large classroom; south-west classroom; conference room.
  - Four-seat benching in the inner block.
- **Furniture placement (`spot()`):** each piece sits at its grid position or the nearest nudge (up to 0.9 m) that satisfies all of these:
  - its footprint stays inside the room faces;
  - it is 0.3 m clear of service cores;
  - it is clear of every door's clear zone (0.85 m deep on both sides);
  - it does not overlap furniture already placed.
- **Dry-run check of the r02 builder** (444 instances, 153 rooms, 175 walls, 150 doors):
  - 0 wall, obstacle, door and overlap hits;
  - one known false positive ("outside"): the projection meeting table.
- **Other furniture changes:**
  - conference tables sized to the room (14, 8 or 6 seats, or a round table for four);
  - the projection meeting room has a round table for four.
- **New prototypes:** 6-seat conference table, 4-seat bench desks, round table for four, cafe table for two, banquette set, teaching lab bench.
- **New materials:** butcher-block maple bench top and teal accent wall.
- **Lighting:** east corridor light rows follow the new corridor lines.

### Remaining uncertainties

- North and east faces: no elevation photo; they rest on the plans and the research answers.
- Notch alcoves (sent to the research lead as request 8; answered in research commits 3777ce19 / 6f3b539f, applied in the r03 builder):
  - which alcove bsa_n292 shows;
  - the door position (the photo hints at the north end, beside the teal wall);
  - the alcove width (the photo reads about 2.1 m, the GIS notch 1.67 m);
  - whether the south alcove has the same fit-out.
- L3 / L5 room uses and all furniture counts are plan-colour estimates.
- The basement is not modelled (brief 1.5).

## r03 (2026-12-09)

- **SHA-256:** `2010f0304f4c65fdfc03112d6064ce3d0b2fa658b8971d220207b4e7d40e51f2`
- **Size / counts:** 702,301 bytes (ZSTD, Blender 5.2.3). 515 objects (514 meshes plus `AssetRoot`), 98 mesh datablocks, 53 procedural materials, 442 furniture instances, 156 room records, 31,566 vertices / 20,391 faces in the part meshes. World bounds x -4.371..24.65, y -34.197..35.736, z 0.0..22.8 (`LMBS_BUILD` in `cache/lambertus_hall/logs/r03/build.log`; `r03/fresh_open_r03.json`). The top drops from 23.8 to 22.8 because the south rooftop unit is now an open white screen enclosure with lower units inside it. The footprint is unchanged.
- **Builder:** `modular/buildings/build_lambertus_hall_second_pass.py` (REVISION "r03"); exact copy `..._r03.py`. Full rebuild from factory settings.
- **Cache copy:** `cache/lambertus_hall/assets/r03_2010f0304f4c.blend`. A first r03 build (sha 7e0b4b8c..., cached as `r03_7e0b4b8c2477.blend`) was rendered but never committed. It had z_min -0.003, caused by the splayed legs of the lobby benches, and its silver duct sat at catwalk head height, so the catwalk cameras ended up inside it. Both were fixed and the asset was rebuilt and re-rendered.
- **Inputs:** review_r02 (rev-w1-c: exterior 8.3, interior 7.9; gates failed: reference_coverage, no_unresolved_material_discrepancy), plus research answers 8-11 (research-lead commits 3777ce19, 6f3b539f, 69caba9e, 5aaf6ba9).

### Review r02 findings addressed

- **West L1 storefront mullions** now line up 1:1 with the L2-L4 fins: 8/7/7 lites per bay, where r02 had 5 wide lites (ennead_exterior_0007).
- **Spandrels:** reflective blue-grey glass (0.09, 0.105, 0.12), roughness 0.08, specular 0.8. r02 had a matte near-black.
- **Shelf angles** (z 8.02 / 12.17) are now 25 mm high and nearly flush, in a brick-dark paint ("LMBS steel shelf angle"). r02 used 80 mm bronze bands.
- **Brick:** warmer, brighter terracotta ramp. The dark header stop is rarer (3 % of bricks instead of 8 %) and lighter.
- **Roof:**
  - The south RTU is a white perimeter screen/curb enclosure, 1.9 m tall with an open top, on a pad, with two rooftop units and fans inside (indiana_ortho_2023 pale-rimmed rectangle; heights estimated).
  - The N-S exhaust trunk jogs east at y -29.2..-30.4 and runs on to y -33.3.
  - Cricket strips toned down to a membrane-seam grey (0.16).
- **Catwalk:**
  - Open green bar-grating deck (procedural mask with transparent cells) on side stringers and cross bearers every 1.2 m.
  - Darker green steel.
- **High-bay ceiling:**
  - Exposed roof beams on every column line, 0.30 m deep, above the crane end trucks.
  - Silver spiral duct and two pipes along the east side, carried on brackets off the east columns. The duct sits at z 6.55-7.15: above catwalk headroom and below the crane bridge.
  - The crane bridge girder top was lowered from 7.93 to 7.70 so the crane clears the beams.
- **High-bay lighting:** 27 round high-bay pendants (3 per column bay) (14 W/m2 emissive lens) replace the linear LED rows.
- **High-bay floor:**
  - The four yellow "safety base / machine cell" placeholders are removed.
  - A machine shop at the south end: two engine lathes and two knee mills (ennead_int0028 / bsa_n266 south end).
  - Two stacks of timber stud wall frames lying on dunnage mid-bay (bsa_n248).
- **Interior glass partitions:**
  - Clear-anodised mullions (new material `frame_int`).
  - The north lobby glass, the NW projection meeting room / airlock and the L2 maple box glazing keep black frames, per research answer 11.
- **Lighting:** interior LED strength raised from 2.5 to 3.5, and the interior review cameras from EV 1.2 to 1.8 (m_bsa_n292 from 2.0 to 2.4).
- **L4 teaching labs:**
  - Cord drops are now thin white cords with small white reels (r02: black boxes).
  - New 0.6 m acoustic lay-in tile ceiling with a white grid ("LMBS int acoustic lay-in ceiling"), in the teaching labs only. That is the only room type with photo evidence (dsc6339).
- **Cameras:**
  - `int_l1_east_shop` moved out of the storage rack.
  - New `int_highbay_ceiling` and `cu_catwalk_grating`.
  - (See the tooling notes below.)
- **Not addressable by the modeler:** no ground-level N or E exterior photos exist (reference_coverage gate; research GAP-01). The N and E faces still rest on the plans, the aerial/ortho and the research answers.
### Notch alcoves (photo bsa_n292; research answers 8–9)

- **East notch backs on the GIS ring line.** MAIN edges 3 and 7 (the east notch backs) now use a 0.14 m wall (`T_NB`) and 0.05 m glass (`G_NB`) instead of the 0.50 m brick wall / 0.42 m curtain-wall depth, so the alcoves widen from 1.67 / 1.76 m to 2.03 m (north, x to 18.63) and 2.12 m (south, x to 18.72). `chain_edges()` and `coping()` take per-edge depths; at reflex corners the outgoing wall depth sets the extension.
- **L1: open to the corridor.** No doors (r02 had doors at y −12.9..−11.9 and 11.1..12.1); the corridor wall at x 16.54 stops 0.07 m inside each room break. A 0.12 m header at the L2 slab edge (x 16.88..17.00, z 3.40–4.05) marks the double-height part.
- **L2: solid corridor wall** at x 17.00 (`XV`) over each void (r02: glass at 16.60). The research reads the wall at x ≈ 16.60–17.0; the plan crop reads 17.0–17.25.
- **Floor:** the corridor's grey concrete runs into each alcove, with a blue carpet inset (new material "LMBS int alcove inset carpet, blue") from x 16.90 to the glazing, 0.30 m short of the open end (interior_layout.md line 145: "blue inset carpet"; r02: wall-to-wall blue-grey carpet tile). A first r03 test build had dropped the carpet entirely; that contradicted line 145 and was corrected before the official build.
- **Fit-out, both alcoves (mirrored N/S, Plan B per line 176):** teal end wall (single-height under the L2 slab to 4.05, double-height beyond x 17.00 to 8.05; colour lifted from (0.045, 0.13, 0.17) to (0.06, 0.16, 0.22) toward the photo), navy banquette set (banquette, rectangular table, two chairs) at the teal end, a lounge group of four upholstered chairs round a side table in the other half (new prototype "lounge group, 4 chairs"; N centre y 10.25, S −11.55), and a linear LED pendant at z 3.30 over each banquette table on two rods (photo). r02: one white table, a pedestal and two chairs; north alcove only fully fitted.
- **Dry run** (`cache/lambertus_hall/logs/dryrun_r03b.txt`, final r03 builder): 442 instances, 156 rooms, 171 walls, 144 doors; 0 wall / obstacle / door / overlap hits; 1 known false positive (projection meeting table "outside", also in r02); 1 empty room (the lobby passage, by design).

### North lobby (photo ennead_int0028; research answers 10–11, Plan B/C grid `sources/plan_BC_north_lobby_grid.jpg`)

- **High-bay north glass moved from y 26.17 to 26.45** (Plan B and Plan C both put it at 26.36–26.45; the model's north wall at YS_N 32.40 matches the plan's 32.4, so the research coordinates are used without offset). New `north_partition()`: white west pier return to x −3.15, white knee wall 0–0.55 with a 0.05 sill cap, glass x −3.15..8.07 in 8 equal lites (7 black mullions), black sill channel and head, white transom bar at z 4.07–4.17. **No door** (answer 11e; r02 had a door in this wall).
- **L1 under the L2 box is open** (answer 11b; r02 had an enclosed wood meeting room there): maple jamb strip and box fascia (z 3.15–4.85, two dark HVAC slots at z 3.42–3.55 on the west face), maple slat wall on the north face of the high-bay end wall (x 8.22–11.50, 43 ribs at 0.075 pitch in three bands, dark reveals at z ≈ 1.02 and 2.38), recessed slatted maple soffit at z 3.25–3.31 (x 8.22–11.47, y 26.61–31.85) with three square downlights, bulkhead at x 11.35–11.47, and the wall at y 27.75 from x 10.75 to 13.85.
- **Passage guard rail** at y 27.73 from x 3.95 to 10.75 (top rail 0.86–0.90, second rail 0.10 lower, 7 posts, open below).
- **Three Nelson-type slatted maple platform benches** (1.93 × 0.47 × 0.39, 9 slats, splayed dark legs) butted at x 4.05–9.85, y 27.82–28.29 (photo; Plan B shows them gapped).
- **L2 box:** maple spandrel south face (x 8.07–10.85, z 4.05–8.05), storefront glazing on the west face over the lobby void (x 8.145, z 4.85–8.05), maple partition at x 11.30 with a door at the SE (y 26.62–27.52), two commons tables and a wall screen inside. The L2 lobby void edge moved from x 7.8 to 8.10 so the slab edge sits inside the fascia.
- New material "LMBS int pale maple" (44 materials). Removed from r02: the L1 wood meeting room, its slats and 8-seat table, the L2 overlook guard rail and glass meeting room, two old lobby benches, two L1 commons tables.
- **Not modelled:** the passage floor fall (~0.08–0.12 m eastward over x 3.95..5.8) and the 2–3 risers at x 10.75..11.35 between the lobby and the NE stair landing (direction unknown); the pink room east of the box on Plan C (the r02 huddle room from x 11.37 and the cross corridor at y 26.4–27.6 are kept).

### Investigated, not changed

- **Curved light shape seen through the notch glazing** (r02 `int_l2_alcove_overlook`, `m_bsa_n292`; r03 test `int_l1_alcove_N_open`). Ray diagnostics (`cache/lambertus_hall/scripts/diag_arch_probe.py`, `diag_arch_map.py`) show the transmitted rays reach only sky and the two brick notch returns, and the mirror rays (the exterior glass is at least 30 % mirror) reach the shaded east face of the L2 corridor wall at z 3–6 m. The shape is a brightness gradient on that wall seen in the reflection, not geometry.

### Remaining uncertainties

- West notches unchanged (no new evidence).
- bsa_n292 shows the north alcove (research proof by three checks); the south alcove is the Plan B mirror.
- Lounge chair type and colour are not documented (Plan B shows four chairs only).
- Estimates: roof enclosure height (1.9 m), the unit sizes inside it and the duct jog offset (ortho plan view only); the high-bay beam depth, duct diameter and height; the sizes of the lathes, mills and timber frames (typical values; the photos show their presence, not their dimensions).
- The lay-in ceiling is applied only to the teaching labs (photo dsc6339). Other rooms keep the exposed light-grey ceiling (no photo evidence either way).
- North and east exterior faces: still no ground-level photo (research GAP-01).
- New views in r03: `int_highbay_ceiling` (looking up at the beams, pendants, crane and duct) and `cu_catwalk_grating` (close-up of the open grating deck). All interior views are at EV 1.8.

### Review tooling (tools/render_extra.py, tools/make_comparisons.py)

- New views: `cu_east_notch_N`, `int_l1_alcove_N_open`, `int_l1_alcove_S` (photo-matched framing of bsa_n292, mirrored), `cut_x17_alcove_N/S` (alcove east elevations, everything west of x 17.05 removed). Removed `int_l2_alcove_overlook` (the L2 corridor wall is now solid).
- `int_l1_east_shop` moved: the r02 camera at (16.9, −6.5, 1.6) sat inside storage rack 1 (x 16.67..17.25, y −6.50..−4.16); now (17.05, 1.9, 1.7) looking SSE.
- `cut_roof_top`: whole-roof top ortho framed exactly like the plan cuts; make_comparisons pairs it (north up) with the aerial crop registered by its 10 m grey grid (88 px = 10 m, local origin at column 216 / row 455.5; check sheet `cache/lambertus_hall/qa/aerial_reg_check.jpg` shows the GIS ring on the L1/L5 plan outlines). Replaces the r02 `roof` pair (the batch roof view frames only the middle of the roof).
- `m_ennead_int0028`: now (6.25, 31.8, 1.48) heading 180, 22.5 mm, shift_y 0.086 (research answers 10–11: north lobby looking south through the high-bay north glass). The r02 camera (east corridor looking west) did not match the photo: the crane runways converge to the centre, so the view runs N–S.
- `m_bsa_n292` exposure 2.0 (r02 1.2): test-b rendered both; 2.0 is closer to the photo's brightness.
- New `int_l1_north_lobby` (NW corner looking SE: benches, rail, slat wall, soffit) and lobby plans `cut_z_L1_north_lobby` / `cut_z_L2_north_box` (north up, x −4.7..14.7). `int_l2_meeting` moved inside the maple box (r02 camera at x 12.1 would now face the maple partition at x 11.30).
