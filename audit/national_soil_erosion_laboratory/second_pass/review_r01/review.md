# Independent Second-Pass Visual Review (`review_r01`) — R148 National Soil Erosion Research Laboratory (`SOIL` / USDA-ARS `NSERL`, 275 S. Russell St)

- **Building ID:** `national_soil_erosion_laboratory`
- **Reviewed Asset:** `modular/buildings/national_soil_erosion_laboratory.blend` (`4,795,370` bytes)
- **Verified SHA-256:** `37151ff380fcebb77b563417ef436e6ee299b1a5c41a617af3f8aea41e9805c3`
- **Reviewer:** `verifier-1` (Independent Visual Reviewer #1, Gemini) — fresh-opened in **Blender 5.3.1** (Cycles METAL GPU)
- **Verdict:** **REVISE (`accepted: false`)** — **Exterior `9.9 / 10.0` · Interior `8.6 / 10.0` · Overall `9.25 / 10.0`** (Strict `10.0 / 10.0` Exterior + Interior + Zero-Defect Technical Gate Standard)

---

## 1. Independent Technical Audit Summary (`inspection_report.json`)

| Gate | Independent Measurement | Status |
|---|---|---|
| Scene / Collection / Root / Parenting | `Scene` / sole `Asset_national_soil_erosion_laboratory` / identity `AssetRoot` (`0` unparented, `0` `massing` datablocks) | PASS |
| Stray Datablocks & Bounds | `0` cameras/fonts/curves/libraries; `X=[-32.4602, +32.4644]`, `Y=[-25.5869, +25.5867]`, strict `Z=[0.0000, +13.1000]` | PASS |
| Portable Packed Images | `4/4` 2×-supersampled RGBA PNGs packed with portable `//textures/nserl_*.png` in BOTH `img.filepath` & `packed_files` (`0` host/abs paths) | PASS |
| Ray-Invisible Lights & Sky Leaks | `25/25` camera/glossy/transmission-invisible AREA lights; **`0 / 25`** direct sky leaks | PASS |
| Exact BVH SAT (`4 mm` & `6 mm`) | **`0 / 0 / 0`** (`4 mm`) & **`0 / 0 / 0`** (`6 mm`) across `191,028` tris | PASS |
| Watertightness & Winding | **`0`** non-manifold edges; **`0 / 7,818`** inverted closed shells | PASS |
| Visible Sign UVs | All visible front-facing signs (`USLE`, `WEPP`, `FLAMMABLE`, `Whiteboard`, `Posters`) verified crisp and right-reading | PASS |
| **True Surface-to-Surface BVH BFS Floating (`>18 mm`)** | **`126` floating islands `>18 mm`** (`113 >25 mm`, `83 >50 mm`) — missed by builder's AABB-only BFS! | **FAIL (`R01-F01`)** |
| **Flat 2-Node Shaders** | `3` 2-node emissive materials (`NSERL_Instrument_LCD`, `NSERL_Status_LED_Green`, `NSERL_Troffer_LED`) (`0` Object `TexBrick`, `0` `TEX_WAVE` wood) | **FAIL (`R01-F04`)** |

---

## 2. Score Breakdown

### Exterior: **`9.9 / 10.0`** — Nearly Flawless!
- **Windows & Openings (`3.0 / 3.0`):** Authentic windowless federal energy-conservation architecture verified against `s01`–`s10`; exact `E-D1` recessed alcove + bronze storefront/sidelights/transom + `N-D1`, `S-D1`, `W-D1..W-D3` doors (`r01_v_ext_01`, `r01_v_ext_02`).
- **Signature Architecture (`2.5 / 2.5`):** Photogrammetry-accurate 4-line 3D brushed-aluminum East signage on standoff pins (`ext_02` vs `s01`/`s02`), exact `CJ-1`/`CJ-2` vertical control joints, L-step `M1`/`M2` masonry, `+12.02 m` `M3` Rainfall Drop Tower + `+13.10 m` east mast `ROD-M3-01`, and complete 12-item rooftop mechanical schedule matching the 3-inch IGIO orthophoto (`ext_07` vs `s05`).
- **Proportions, Roof & Silhouette (`2.0 / 2.0`):** Exact 10-vertex GIS `FID 242`/`557` footprint (`+1.9867°` CW) and LiDAR elevations (`+5.71 m`, `+7.65 m`, `+12.02 m`, `+13.10 m`).
- **Materials, Color & Depth (`1.5 / 1.5`):** Calibrated `59.5 mm` variegated chocolate-russet running-bond brick with buff mortar (`s01`/`s03`), dark-bronze coping w/ standing seams, crisp white TPO roofs & walkpads.
- **Whole-Building Consistency (`0.9 / 1.0`):** Deducted `-0.1` strictly for `1` floating rooftop galvanized-steel piece (`NSERL_Slabs_Roofs_Mechanicals`, caught at `18 mm` surface-to-surface BFS).

### Interior: **`8.6 / 10.0`** — Museum-Grade Concept, 4 Targeted Polish Fixes Needed
- **Architectural Layout, Circulation & Floorplan Fidelity (`1.7 / 2.0`):** Outstanding USDA-ARS NSERL interior program (`int_13`, twin 10.2-m tilting hydraulic flumes, 12-m open Drop Tower shaft, safety-yellow bridge crane, USLE Heritage Lobby, Library, WEPP Seminar, 8 offices, Water-Chem/Soil-Physics labs, Archive, Pump Plant); deducted for the High-Bay steel mezzanine staircase lacking diagonal steel stringers and terminating straight into the South brick partition wall with zero walk-off landing (`r01_v_int_04`).
- **Furnishings, Fixtures & Equipment Realism (`1.7 / 2.0`):** Gorgeous hydraulic flumes, brass nozzle manifold, UHPLC stacks, zero-bleed `FLAMMABLE` fume hoods, smooth beveled chairs, green banker lamps, and stainless tanks; deducted for flat-beam Break Room upper wall cabinets + blank cube microwave (`r01_v_int_01`), blank monolith instrument benches in Soil Physics Lab (`int_09`), handle-less flat interior walnut doors (`int_05`, `int_06`, `r01_v_int_05`), and missing visible Sloan chrome flushometers/TP/soap dispensers in ADA Restrooms (`int_10`).
- **Materials, Lighting, Trim & Signage (`1.7 / 2.0`):** Crisp USLE Heritage Wall, WEPP screen, whiteboard, and silky anisotropic stainless; deducted for the exposed exterior red brick corner gap behind the Break Room refrigerator (`r01_v_int_01`), raw unlined exterior red brick West wall behind the Water-Quality Lab safety shower (`r01_v_int_03`), missing cove baseboards in corridors/offices/labs (`r01_v_int_05`), and 3 flat 2-node emissive materials.
- **Zero Clipping, Floating & Geometric Errors (`1.6 / 2.0`):** Literal `0/0/0` SAT `4/6 mm`, `0` non-manifold edges, `0` inverted closed shells, `0` sky leaks; deducted for `126` true surface-to-surface BFS floating islands (`>18 mm`, `83 >50 mm`).
- **Cutaway & Room-by-Room Visual Polish (`1.9 / 2.0`):** Super clean uncropped cutaway (`int_13`) and hero shots, minor deduction for the corner brick sliver and blank upper cabinets/benches.

---

## 3. Actionable Findings (`R01-F01`–`R01-F04`)

### `R01-F01` [Major · Technical & Interior] `126` True Surface-to-Surface BVH BFS Floating Islands (`>18 mm`; `83 >50 mm`)
- **Evidence:** Independent exact surface-to-surface BVH BFS (`inspection_report.json`) found `126` floating shells (`113 >25 mm`, `83 >50 mm`) missed by the builder's AABB-only BFS:
  - `NSERL_Interior_Labs_Restrooms`: `20` lab stool chrome footrings floating `>50 mm` around stool stems (add 3–4 radial chrome spoke struts connecting each ring to the central post!).
  - `NSERL_Interior_Lobby_Offices_Seminar`: `7` scientist office whiteboards + `7` frames (`14` shells) floating `>50 mm` off partition walls + `1` Break Room upper wall cabinet floating `>50 mm` off South wall (flush cleanly within `<= 5 mm` of backing drywall!).
  - `NSERL_HighBay_Flume_DropTower`: `48` flume gantry rails/blue pipes/crossbars/18 brass nozzles (`>50 mm`), `14` tilted flume troughs/soil/acrylic (`18–35 mm`), `30` Drop Tower `5×5` nozzle manifold bars/nozzles (`18–25 mm`), and `3` disdrometer frame pieces.
  - `NSERL_Archive_And_Pump_Plant`: `2` blue supply pipes (`[-7.14, -13.02, 0.316]` & `[-5.14, -13.09, 0.316]`).
  - `NSERL_Slabs_Roofs_Mechanicals`: `1` rooftop `NSERL_Brushed_Galv_Steel` piece (`>18 mm`).
- **Required Fix:** Connect/ground every single one of those islands solidly to its supporting wall/frame/post/curb so exact surface-to-surface BVH BFS floating at `18 mm` and `25 mm` is **`0`**!

### `R01-F02` [Major · Interior] Break Room Corner Exposed Brick Gap, Unlined Water-Chem West Brick Wall, Baseboards & Door Handles
- **Evidence:** `r01_v_int_01_break_room_corner.png`, `r01_v_int_03_water_chem_fume_shower.png`, `r01_v_int_05_main_spine_corridor.png`.
- **Required Fix:**
  1. Seal the vertical exposed exterior red-brick gap behind the top-left corner of the Break Room refrigerator (`r01_v_int_01`).
  2. Line the West wall of the North Water-Quality Chemistry Lab (behind the green deluge safety shower, `r01_v_int_03`) with clean painted lab drywall matching the other 3 lab walls (keep raw brick strictly in the industrial High-Bay, Drop Tower, Pump Plant, and East Lobby accent wall).
  3. Add continuous cove/oak baseboards along finished corridors, offices, break room, and labs, and add brushed-metal lever door handles to all interior walnut doors.

### `R01-F03` [Major · Interior] High-Bay Mezzanine Staircase Stringers & Clear Bottom Landing
- **Evidence:** `r01_v_int_04_mezz_stair_side.png`, `int_03_highbay_mezzanine_stair.png`.
- **Required Fix:** Add twin heavy dark-steel diagonal C-channel stringers running continuously from the concrete floor (`Z=0.18 m`) to the mezzanine beam (`Z=3.50 m`) supporting all 18 treads, and shift the stair flight slightly North (or add a clean lower turn landing) so the bottom tread opens onto clear High-Bay floor space instead of running directly into the South brick partition wall.

### `R01-F04` [Moderate · Interior & Shaders] Break Room Upper Cabinets/Microwave, Instrument Benches, ADA Restroom Flushometers & 3 Emissive Shaders
- **Evidence:** `r01_v_int_01_break_room_corner.png`, `int_09_soil_physics_uhplc_lab.png`, `int_10_ada_restroom.png`, `inspection_report.json`.
- **Required Fix:**
  1. Articulate the Break Room upper cabinet beam into 4 individual oak shaker cabinet doors with chrome pulls matching the base cabinets, and upgrade the blank grey cube microwave with a dark glass window, handle, and keypad (`r01_v_int_01`).
  2. Articulate the 3 left-side Soil Physics Lab instrument benches (`int_09`) with steel cabinet doors, drawers, toe-kicks, and chrome pulls matching the wet-lab islands.
  3. Add visible chrome Sloan flushometer valves + supply pipes above the rear of every commercial toilet, stainless TP dispensers on stall walls, and vanity soap dispensers in both ADA Restrooms (`int_10`).
  4. Upgrade the 3 flat 2-node emissive shaders (`NSERL_Instrument_LCD`, `NSERL_Status_LED_Green`, `NSERL_Troffer_LED`) to `>= 3`-node Principled BSDF setups so `flat_2node_materials == 0`.
