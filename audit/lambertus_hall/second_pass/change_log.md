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
