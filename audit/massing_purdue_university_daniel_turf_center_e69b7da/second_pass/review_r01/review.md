# Independent Second-Pass Visual & Forensic Review (`review_r01`)
## R222 — William H. Daniel Turfgrass Research & Diagnostic Center (`DANL`, Building `#1352`, 1340 Cherry Lane, GIS `FID 208`)

- **Asset ID:** `massing_purdue_university_daniel_turf_center_e69b7da`
- **Reviewed Revision:** `revision_r01`
- **Asset File:** `modular/buildings/massing_purdue_university_daniel_turf_center_e69b7da.blend` (`6,396,502` bytes)
- **Verified SHA-256:** `aa5172f1c56797f8393d194f9777a6b8edf26c5edb18a2b90882d6991ec8bb60`
- **Reviewer:** `verifier-1` (Independent Visual Reviewer #1, Blender 5.3.1 fresh-open)
- **Verdict:** **NOT ACCEPTED (`accepted: false`) — REVISIONS REQUIRED (`revision_r02`)**
  - **Exterior Score:** **`9.1 / 10.0`**
  - **Interior Score:** **`6.9 / 10.0`**
  - **Overall Score:** **`8.0 / 10.0`** (Acceptance threshold: **10.0 / 10.0** on BOTH exterior and interior)

---

## 1. Independent Blender 5.3.1 Forensic Audit Summary

Fresh-opened `modular/buildings/massing_purdue_university_daniel_turf_center_e69b7da.blend` directly in `/opt/homebrew/bin/blender` (5.3.1) and ran `inspect_and_render.py` (`inspection_report.json`) plus **9 independent Cycles METAL GPU verification probes** (`renders/r01_v_*.png`):

| Forensic Gate | Independent Result | Status |
|---|---|---|
| Scene / Sole Collection / Root / Unparented | `Building_...` / `Asset_...` / `AssetRoot_...` / `0` strays / `0` cameras | **PASS** |
| World Footprint & Bounds | `X[-1409.20, -1363.776]` (`45.42 m`), `Y[1609.349, 1627.980]` (`18.63 m`), `Z[0.000, 6.490]` | **PASS** |
| Portable Packed Textures | `22 / 22` packed RGBA `//textures/danl_*.png` (`0` missing/external paths) | **PASS** |
| Material & Lighting Hygiene | `72` multi-node PBR (`0` flat 2-node, `0` `TEX_WAVE`, `0` Object-`TexBrick`), `33/33` ray-invisible AREA lights | **PASS** |
| Mesh Topology & Normals | `0` non-manifold edges, `0` inverted closed shells (shifted-origin signed volume), `0` smooth `>65°` edges | **PASS** |
| True AABB-Sweep Exact 2D-Clipped SAT | `4 mm = 0` · `6 mm = 0` | **PASS** |
| Exact Surface-to-Surface BVH BFS Floating | `18 mm = 0 / 2,719` · `25 mm = 0 / 2,719` | **PASS** |
| Interior Ray-Cast Sky Leaks | `0` leaks across 126 interior grid probes | **PASS** |
| Mirrored Image UV Winding | **`3` faces on `metal_roof`** have negative 2D UV area | **FAIL (minor)** |

---

## 2. What Already Works Strongly
- **Exterior Macro Fidelity (`S01` `daniel_center_exterior_2011_janddturf.jpg`):** The overall silhouette (`45.4 × 18.6 m`), warm putty-beige standing-ribbed steel siding, off-white/cream `4:12` ribbed metal gable roof with deep `0.55 m` eave overhang casting the authentic upper-wall shadow band, centered South gabled porch with legible dark-bronze plaque, West `3.8 × 3.0 m` overhead sectional garage door with 4 vision lites, East sheltered exit alcove with condensers, and North turf-plot overlook windows are remarkably accurate.
- **Interior Architectural Shell & Cleanliness:** Zero floating components, zero coplanar SAT collisions, zero sky leaks, clean single-story 9-zone spatial zoning, crisp ACT lay-in ceilings, exposed high-bay white steel trusses, and clear oak-cased windows with zero exterior siding bleeding indoors.

---

## 3. Actionable Findings Blocking 10.0 / 10.0

### `R01-F01` [Exterior · Major] — Blank Unlouvered Gable Vents, Faceted Blob Boxwood Hedges & 3 Mirrored-UV Roof Faces
- **Evidence:** `renders/r01_v_ext_02_west_gable_louver.png`, `renders/r01_v_ext_01_south_porch_hedges.png`, `inspection_report.json`.
- **Defect:**
  1. Both West and East gable-end attic vents are completely flat solid-grey rectangles inside white trim with zero horizontal louver slats or dark shadow depth.
  2. The South foundation boxwood hedges flanking the entry porch are crude low-poly triangulated single blobs with stark flat shading facets (`r01_v_ext_01`).
  3. `3` faces on `metal_roof` carry negative/mirrored UV winding (`mirrored_uv_faces_by_mat = {"metal_roof": 3}`).
  4. South porch posts lack base plinth shoes, exterior concrete/mulch contrast reads slightly pale/washed in sun, and the front entry door lacks visible dark/bronze lever pull contrast.
- **Required Fix:** Build recessed angled horizontal louver blades over dark backing inside both gable vents; replace boxwood blobs with organic multi-lobed subdivided foliage clusters over textured mulch; fix UV winding on the 3 `metal_roof` faces (`0` mirrored UVs); add subtle porch post base trim and contrasting front door pull hardware.

### `R01-F02` [Interior · Critical] — Blender 5.3 Concave/Stepped Ziggurat Bevel Bug on Upholstered Seating
- **Evidence:** `renders/r01_v_int_06_lobby_ziggurat_chair.png`, `renders/r01_v_int_03_classroom_chairs_doors.png`, `revision_r01/int_01`–`int_07`.
- **Defect:** Both Reception Lobby green club armchairs exhibit severe jagged concave staircase/ziggurat cutouts along the armrests, backrest, and seat base — the unmistakable Blender 5.3.1 `bmesh.ops.bevel` bug caused by omitting `profile=0.5` — and rest on solid brown wooden boxes instead of tapered legs. Classroom (`r01_v_int_03`), Conference (`int_05`), and Office (`int_06`/`int_07`) chairs likewise suffer stepped/notched thin slab edges.
- **Required Fix:** Pass `profile=0.5` with `segments >= 3` on every `bmesh.ops.bevel` call across all furniture; rebuild Lobby club armchairs with plush convex-rounded cushions, smooth armrests, and 4 tapered walnut legs; resculpt Classroom, Conference, and Office chair seats/backs with smooth convex ergonomic contours.

### `R01-F03` [Interior · Critical] — Minecraft-Blocky Riding Turf Mowers & Blank Bar-Stripe Pegboard
- **Evidence:** `renders/r01_v_int_04_mower_shop_mowers.png`, `revision_r01/int_11`, `int_12`.
- **Defect:** The West High-Bay Equipment Shop riding mowers are assembled from raw flat boxes (unrounded cube hoods/fenders, oversized flat rectangular ROPS, visibly faceted 12-sided polygon tires with flat yellow discs, and a solid flat pancake disc on a slanted rod as a steering wheel). The North wall mechanic's pegboard (`r01_v_int_04` right) consists of just 6 plain white vertical stripes on a dark slab.
- **Required Fix:** Rebuild both riding mowers with beveled/sloped hoods and fenders (`profile=0.5`), contoured operator seats, smooth 24–32-segment turf tires with lugged rims/hubs, a toroidal spoked steering wheel, tubular arched ROPS, and articulated multi-blade cutting deck with rollers & side discharge chute; populate the pegboard with recognizable tool silhouettes (wrenches, shears, screwdrivers, turf cup-cutter, coiled air hose) and benchtop tools.

### `R01-F04` [Interior · Critical] — Square-Box Commercial ADA Toilet, Colliding Dispenser Cubes, Missing Wainscot Cap & Open Doors
- **Evidence:** `renders/r01_v_int_07_ada_restroom_closeup.png`, `inspection_report.json` (`porcelain_sample_bounds`), `revision_r01/int_02`, `int_08`.
- **Defect:**
  1. Both Men's & Women's ADA Restroom toilets are literal 2-box rectangular blocks (`0.26 × 0.26 m` cube pedestal + `0.38 × 0.54 × 0.08 m` sharp rectangular slab bowl/seat).
  2. Vanity sinks are sharp 5-slab rectangular boxes.
  3. On the Men's ADA Restroom right wall (`r01_v_int_07`), the paper-towel box and soap dispenser cube visually touch/collide at their corners as plain unfeatured grey cubes (no dispensing slots, nozzles, or bevels).
  4. The subway tile wainscot ends abruptly at `Z = 1.42 m` with zero bullnose cap molding.
  5. Wide-open restroom corridor doors in `int_02` expose the restroom interior straight down the central corridor.
- **Required Fix:** Sculpt smooth 24-segment contoured commercial porcelain toilets with rounded torus seats and chrome Sloan flushometers; refine sinks with contoured recessed basins, gooseneck faucets, and wall-entering P-traps; separate and detail paper-towel/soap dispensers (slots, nozzles, rounded bezels); add continuous stone/porcelain wainscot cap trim at `Z = 1.42 m`; set restroom entry doors closed or modestly ajar (`15°–20°`).

### `R01-F05` [Interior · Major] — Faceted 12-Sided Lab Stools, Bare Drying Oven Cube & Unfeatured Fume Hood
- **Evidence:** `renders/r01_v_int_05_diag_lab_stools_oven.png`, `revision_r01/int_09`, `int_10`.
- **Defect:** Diagnostic Lab rolling stools have visibly faceted 12-sided octagonal cushions; the stainless soil-drying oven is a bare white cube with a flat grey square (no handle, control panel, or digital readout); the chemical fume hood lacks a sash pull handle, airflow gauge, utility controls, and interior lab glassware; binocular microscopes read as overly minimal blocks.
- **Required Fix:** Upgrade stool cushions to smooth 24–32-segment convex-beveled pads; add brushed stainless bezel, latch handle, digital readout, and dials to the drying oven; add sash pull handle, magnehelic airflow gauge, deck valves, and Erlenmeyer flasks/beakers inside the fume hood; refine binocular microscope eyepieces, turret objectives, and stage detail.

### `R01-F06` [Interior · Major] — Cropped Lobby Map Title, Plain Block USGA Vitrine, Uniform Striped Books, Bare Walls & Classroom Door Gap
- **Evidence:** `renders/r01_v_int_01_lobby_chair_vitrine.png`, `renders/r01_v_int_02_restroom_toilet_sink.png`, `renders/r01_v_int_03_classroom_chairs_doors.png`.
- **Defect:**
  1. The framed Lobby field map (`danl_plot_map`) header text is literally cropped on BOTH left and right sides by the walnut picture frame, reading **`"ILLIAM H. DANIEL TURFGRASS CENTE"`** (missing `"W"` and `"R"`!).
  2. The Lobby USGA turf-profile glass vitrine contains only flat solid-colored stacked rectangular blocks with no soil/gravel texture, turfgrass blades, strata labels, or specimen jars.
  3. Office bookcases repeat identical uniform alternating green/cream blocks (`r01_v_int_02`), and large drywall expanses in the Lobby, Offices, and Classroom are completely bare.
  4. Classroom West double doors (`r01_v_int_03`) show a wide vertical gap between leaves with corridor light bleed.
- **Required Fix:** Add generous horizontal padding inside `danl_plot_map` so `"WILLIAM H. DANIEL TURFGRASS CENTER"` fits cleanly with margin inside the walnut frame; enrich the USGA vitrine with textured gravel/sand/root-zone cylinders, turf canopy, strata plaques, and labeled seed jars; diversify bookcase book heights/colors/tilts, add framed Purdue turfgrass wall art, switch plates, coffee-table magazines, and desk accessories; tighten Classroom West double-door meeting clearance/astragal.

---

## 4. Scoring Breakdown

| Exterior Criterion | Score | Max |
|---|---:|---:|
| Windows & Openings | 2.8 | 3.0 |
| Signature Architecture | 2.2 | 2.5 |
| Proportions, Roof & Silhouette | 1.9 | 2.0 |
| Materials, Color & Depth | 1.3 | 1.5 |
| Whole-Building Consistency | 0.9 | 1.0 |
| **Exterior Total** | **9.1** | **10.0** |

| Interior Criterion | Score | Max |
|---|---:|---:|
| Architectural Layout & Circulation | 1.8 | 2.0 |
| Furnishings, Fixtures & Equipment Realism | 0.8 | 2.0 |
| Materials, Lighting, Trim & Signage | 1.4 | 2.0 |
| Zero Clipping, Floating & Errors | 1.7 | 2.0 |
| Cutaway & Room-by-Room Visual Polish | 1.2 | 2.0 |
| **Interior Total** | **6.9** | **10.0** |
