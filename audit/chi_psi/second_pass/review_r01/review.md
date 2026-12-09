# R204 Chi Psi Fraternity Lodge (`chi_psi`) — Independent Visual Review (`review_r01`)

- **Reviewer:** `verifier-1` (Independent Visual Reviewer #1, Gemini)
- **Target Asset:** `modular/buildings/chi_psi.blend` (`5,667,685` bytes)
- **Verified SHA-256:** `255a83228f7afe95d623ab480af9bf79d277477c53b8652ee11591fabd2191bd` (fresh-opened in Blender 5.3.1)
- **Revision Reviewed:** `revision_r01` (20 builder renders + 11 independent Cycles METAL GPU verification probes + 5 primary photographic/aerial sources)
- **Scores:** **Exterior `9.7 / 10.0`** · **Interior `6.8 / 10.0`** · **Overall `8.25 / 10.0`**
- **Acceptance Status:** **`REJECTED` (`accepted: false`)** — strict `10.0 / 10.0` (both exterior & interior) + all technical gates required.

---

## 1. Fresh-Open Blender 5.3.1 Technical Audit Summary (`inspection_report.json`)

| Gate | Independent Result | Status |
|---|---|---|
| Scene / Collection / Root Contract | `Building_chi_psi`, `Asset_chi_psi`, `local_coordinates: true`, `Z_min = 0.000 m`, `Z_max = 10.874 m` | **PASS** |
| Zero `massing` Datablock Leaks | `0` leaks | **PASS** |
| Stray Cameras / Fonts / Curves / Libraries | `0 / 0 / 0 / 0` | **PASS** |
| Packed RGBA Textures | `16 / 16` packed (`0` unpacked, `0` broken) | **PASS** |
| Non-Flat PBR Shaders | `47 / 47` multi-node (`0` flat 2-node) | **PASS** |
| Invisible Native Cycles AREA Lights | `26 / 26` invisible (`camera/glossy/transmission = False`) | **PASS** |
| Centroid-Referenced Outward Normals | `0 / 3,323` inverted closed manifold shells | **PASS** |
| Exact BVH SAT Coplanar Overlaps (`4 mm` / `6 mm`, `dot >= 0.994`, `>= 1 cm²`) | `4 mm: 0/0/0` · `6 mm: 0/0/0` | **PASS** |
| Visible Mirrored UVs | `0` visible negative-UV faces | **PASS** |
| Exterior Shell Glazing Clear | `0 / 170` blocked exterior glass panes | **PASS** |
| Direct Sky Leaks (64 upward rays × 26 lights) | `0 / 26` lights leaking to sky | **PASS** |
| **Floating Islands `> 18 mm` (Component-Graph BFS from `Z <= 0.12 m`)** | **`14` floating islands (`28–135 mm`)** | **FAIL (`R01-F02`)** |

---

## 2. Exterior Assessment (`9.7 / 10.0`)

| Criterion | Score | Max | Assessment |
|---|---:|---:|---|
| Windows & Openings | **3.0** | 3.0 | Exact 8-bay NW front rhythm matching `chipsi_lodge_front_2024_native.jpg`, crisp white casings, limestone sills, dark bronze 1-over-1 sashes, 4 solid white semicircular arched lunettes, right-gable white vertical spandrel panels, SE French doors, `0/170` blocked exterior panes. |
| Signature Architecture | **2.5** | 2.5 | Corrected true NW `+Y` (`+147.740°`) front orientation, twin `+1.35 m` projecting gables w/ eave returns, white classical pedimented portico on twin tan columns w/ dark medallion, golden-ochre 6-panel door w/ transom & twin lanterns, 3 parallel galvanized steel pipe handrails on steps, crisp pure-mesh 3D brushed-gold staggered **`Χ Ψ` + `CHI PSI`** lettering (`0` FONT/CURVE), front slat bench/rack, and SE rear concrete hangout patio w/ picnic table, firepit & twin louvered HVAC condensers. |
| Proportions, Roof & Silhouette | **2.0** | 2.0 | Watertight 4-slope espresso-brown shingle hipped roof intersected cleanly by twin cross-gables, gutters, 4 downspouts, exact **12 evenly spaced SE roof box vents** & **3 NE plumbing stacks** verified against `google_z20_aerial.png`. |
| Materials, Color & Depth | **1.3** | 1.5 | Warm russet brick, espresso shingle, trim, and packed RGBA PBR textures look great; **`-0.2`** for smooth single-lobe green clay/potato boxwood shrub blobs (`r01_v_ext_01_nw_front_close.png`) and clear instead of frosted glass on the 3 exterior 2F Communal Bathroom windows (`R01-F06`). |
| Whole-Building Consistency | **0.9** | 1.0 | Strong 4-facade/roof/patio coherence and clean geometry (`0` SAT/normals/UV errors); **`-0.1`** for boxwood foliage simplification & clear bath glazing (`R01-F06`). |

---

## 3. Interior Assessment (`6.8 / 10.0`)

| Criterion | Score | Max | Assessment |
|---|---:|---:|---|
| Architectural Layout & Circulation | **1.2** | 2.5 | Strong 2-story lodge program (10 furnished bedrooms, Great Hall, Billiards Bay, Library, Dining Hall, Commercial Kitchen, Butler's Pantry, Laundry, Powder Room, 2F Communal Bath, Study Nook). Deducted **`-1.3`** for the completely blocked Butler's Pantry->Kitchen doorway (`R01-F01`), SE Egress Stairwell cutting diagonally across the NE window + empty 1F SE alcove (`R01-F05`), and open vertical corridor wall slit (`R01-F04`). |
| Furnishings, Fixtures & Equipment | **1.4** | 2.5 | Great Chi Psi crest/rug/composite, hollowed double-bowl kitchen sink & 3 hollowed 2F bath sinks, recessed firebox w/ logs & glowing embers (`r01_v_int_02`), billiards table, and 4 front-load washers/dryers. Deducted **`-1.1`** for monolithic doorless ~6 m upper kitchen cabinet box, exhaust hood overlapping SE window trim, bare cylinder stockpot & detergent jugs, solid plank-box Laundry folding table, bare-box boiler (`R01-F03`), and Pantry bench shelf clipping shelving (`R01-F01`). |
| Materials, Lighting, Trim & Signage | **1.6** | 2.0 | Even warm lighting (26/26 invisible AREA lights), 16/16 packed RGBA textures, zero exposed exterior brick indoors. Deducted **`-0.4`** for discontinuous crown molding & baseboard gaps (`R01-F04`), clear instead of frosted 2F bathroom windows (`R01-F06`), and horizontal oak floor-plank texture wrapped across cabinet/furniture boxes (`R01-F03`). |
| Clipping, Floating & Purity | **1.2** | 1.5 | Clean `0/0/0` SAT 4/6mm, `0` inverted shells, `0` sky leaks, `0` negative UVs. Deducted **`-0.3`** for **`14` genuinely floating islands `> 18 mm`** (`R01-F02`) and Pantry bench-to-shelf clipping (`R01-F01`). |
| Cutaway & Room-by-Room Polish | **1.4** | 1.5 | Clean uncropped cutaways and strong room compositions; deducted **`-0.1`** for 2F Stair Gallery duplicate parallel corner newel posts / cramped stub railing (`R01-F04`) and bare 1F SE alcove (`R01-F05`). |

---

## 4. Actionable Findings for `revision_r02`

### `R01-F01` (Critical — Interior): Blocked Butler's Pantry -> Commercial Kitchen Doorway & Shelf Clipping
- **Location:** 1F Butler's Pantry (`UVZ ~ (-5.95, 0.0, 1.5)`) & Commercial Kitchen north wall (`V ~ -1.8 m`).
- **Observed Defect:** In `renders/r01_v_int_04_1f_pantry.png` (far-right doorway) and `int_cut_01_floor1.png`, the Commercial Kitchen's continuous north cabinet run (base cabinets, countertop, subway-tile backsplash, and upper cabinet box) runs straight across the south Butler's Pantry doorway, completely sealing off passage between Pantry and Kitchen (confirmed by raycast at `U = -7.0, -V` hitting `ChiPsi_Bath_Tile` at `1.824 m`). In the same view (left corner), the dark-walnut coat bench upper shelf physically clips through the vertical side upright of the dry-goods shelving unit.
- **Required Fix:** Terminate/split the kitchen north counter, backsplash, base cabinets, and upper cabinets cleanly east/west of the Pantry doorway so there is a full unobstructed walk-through opening, and shorten/shift the coat bench upper shelf cleanly clear of the dry-goods shelving upright.

### `R01-F02` (Critical — Technical Gate Failure): `14` Floating Islands `> 18 mm` (up to `135 mm`)
- **Location:**
  1. **1F Laundry East Wall (`U = -8.915..-8.940, V = 1.76..4.72, Z = 1.872..2.372 m`):** The honey-oak overhead shelf and all 3 wrought-iron brackets float **`30.0 mm`** off the east wall (`renders/r01_v_int_09_1f_laundry_shelf_gap.png`), disconnecting the 4 detergent cylinders (`135.0 mm` from nearest grounded wall).
  2. **2F Communal Spa Bathroom (`U = -10.764..-10.730, V = -5.64 / -4.80 / -3.96, Z = 4.174..5.874 m`):** All **3 walnut toilet stall doors** float **`28.0 mm`** in mid-air between the aluminum pilasters with visible open slits on both vertical edges and zero hinges (`renders/r01_v_int_05_2f_bath_stalls_windows.png`), leaving all **3 stainless door latches** floating **`48.0 mm`**.
- **Required Fix:** Seat the Laundry shelf & brackets flush against the east wall (`<= 5 mm` gap), add upper & lower steel barrel hinges connecting every toilet stall door solidly to its adjacent pilaster (`<= 5 mm`), and re-verify **`0` floating islands `> 18 mm`** via full component-graph BFS from `Z <= 0.12 m`.

### `R01-F03` (Major — Interior): Monolithic Kitchen Upper Cabinet Box, Hood Window Clash & Primitive Props
- **Location:** 1F Commercial Kitchen (`renders/r01_v_int_03_1f_kitchen_wide.png`), 1F Laundry (`int_07_1f_laundry_powder.png`, `r01_v_int_09`), and 1F Dining Hall (`int_05_1f_dining_hall.png`).
- **Observed Defect:**
  - The north upper kitchen cabinet is a single ~6 m unbroken floor-plank-textured box with **zero doors, zero divisions, and zero handles**.
  - The stainless range exhaust hood overhangs into the visual edge of the SE rear window casing (`r01_v_int_03_1f_kitchen_wide.png` left side).
  - The prep island stockpot and all 4 Laundry detergent jugs are bare flat-top cylinders with no lids/caps/handles; the Laundry folding table is a solid floor-plank-wrapped rectangular block; the hydronic boiler is a featureless dark-grey box with 2 pipes; horizontal oak floor-plank UVs wrap across cabinetry and solid Dining table pedestals.
- **Required Fix:** Replace the monolithic upper kitchen cabinet box with individual shaker paneled cabinet doors + handles (stopping clear of the Pantry doorway); shift/compact the range & hood cleanly clear of the SE window trim; add lid/handles to the stockpot, spouts/caps to the detergent jugs, legs/cabinet doors to the Laundry folding table, gauges/manifold valves to the boiler, and smooth cabinetry wood UVs on furniture/cabinets.

### `R01-F04` (Major — Interior): Wall Corner Slits, Discontinuous Crown/Baseboards & 2F Stair Guardrail Clutter
- **Location:** 2F East Corridor corner (`r01_v_int_06_2f_se_stair_rm210.png`), 1F Great Hall (`int_02_1f_great_hall_fireplace.png`, `r01_v_int_02`), 1F Pantry (`r01_v_int_04`), 2F `Rm210` (`r01_v_int_08`), and 2F Main Stair Gallery (`int_09_2f_stair_gallery.png`, `r01_v_int_01`).
- **Observed Defect:** Floor-to-ceiling vertical open wall slit at the 2F East Corridor corner exposes the adjacent bedroom window (`r01_v_int_06`); thin vertical seam left of the Great Hall fireplace (`r01_v_int_02`); discontinuous crown molding & baseboard gaps mid-wall in Great Hall, Pantry, and `Rm210`; 2F Stair Gallery guardrail uses duplicate parallel corner newel posts with a ~2 cm slit plus a cramped stub railing alongside the sloped stair handrail (`r01_v_int_01`).
- **Required Fix:** Seal all interior wall corner junctions watertightly, run continuous baseboards and crown molding along every solid wall span, and consolidate each 2F Stair Gallery guardrail corner into a single clean shared newel post with a unified stair-to-gallery handrail.

### `R01-F05` (Moderate — Interior): 1F SE Egress Stairwell Window Clash, Missing Handrails & Bare Rear Alcove
- **Location:** 1F SE Egress Stairwell (`renders/r01_v_int_07_1f_se_stair.png`, `int_cut_01_floor1.png`).
- **Observed Defect:** The upper stair flight cuts diagonally across the upper edge of the NE exterior window, the lower flight lacks handrails/guardrails, and the ~2.5 × 2.0 m recess south of the mid-landing (`V = -7.0..-9.2 m`) is an empty, dim, unfurnished dead-end space.
- **Required Fix:** Adjust the SE Egress Stairwell flight/landing layout to clear the NE window cleanly, add continuous handrails on both flights, and finish/furnish the 1F SE rear alcove.

### `R01-F06` (Minor — Exterior & Interior): Smooth Clay Boxwood Blobs & Clear 2F Bath Exterior Glazing
- **Location:** 11 foundation shrubs (`r01_v_ext_01_nw_front_close.png`, `ext_01..05`) & 3 exterior windows in 2F Communal Spa Bathroom (`r01_v_int_05_2f_bath_stalls_windows.png`, SW `V = -6.8 / -2.8`, SE `U = -10.1`).
- **Observed Defect:** Foundation shrubs appear as smooth single-lobe green clay/potato blobs, and all 3 exterior 2F Communal Bathroom windows use clear transparent glass instead of frosted privacy glass (contradicting `changelog.md`). Note: verified mathematically that the 3 toilet stalls (`V = [-6.092, -3.508]`) sit strictly between the two SW windows (`[-7.425, -6.175]` and `[-3.425, -2.175]`) with zero window blocking.
- **Required Fix:** Upgrade the 11 foundation shrubs to multi-lobe textured broadleaf evergreen boxwood clusters and assign `ChiPsi_Frosted_Glass` to the 3 exterior 2F Communal Bathroom windows.
