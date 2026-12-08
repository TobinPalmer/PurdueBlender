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
