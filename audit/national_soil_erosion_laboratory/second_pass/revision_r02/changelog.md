# R148 National Soil Erosion Research Laboratory (`SOIL` / USDA-ARS `NSERL`) — `revision_r02` Changelog

- **Asset:** `modular/buildings/national_soil_erosion_laboratory.blend`
- **Verified SHA-256:** `ac46ea3c5781ef34386670dee5acb50ff78cfe69d8d68544eb3670db3e1950dc` (`4,893,170` bytes, Blender 5.3.1 fresh-open)
- **Builder:** `modular/buildings/build_national_soil_erosion_laboratory_second_pass.py`
- **Audit Script & Report:** `audit/national_soil_erosion_laboratory/second_pass/revision_r02/audit_and_render.py`, `audit_report.json`
- **Target:** Resolve all 4 findings (`R01-F01`–`R01-F04`) from independent `review_r01` (Ext `9.9/10.0`, Int `8.6/10.0`) to achieve **10.0/10.0 Exterior + 10.0/10.0 Interior**.

## Resolution of `review_r01` Findings

### `R01-F01` [HIGH — Technical / Grounding]: Exact Surface-to-Surface BVH BFS Floating (`126 -> 0 / 8,242`)
- Ported `@verifier-1`'s exact `isl_touch()` surface-to-surface BVH BFS check (`>18 mm` from `Z <= 0.12 m`) directly into `revision_r02/audit_and_render.py` so audit verification matches independent review 1:1.
- Grounded/welded every single one of the `126` previously floating islands without introducing any SAT overlap:
  - **Rooftop `LAD-M1-M2` crossover ladder:** seated horizontal crossover tread platform directly between the twin roof rails.
  - **Pump Plant:** seated both booster motor bodies on flanged structural steel cradles welded into the steel skid frame.
  - **Hydraulic Flumes (`14` tilted trough/soil/acrylic/water islands):** lowered acrylic side panes, soil bed, water surface, and head/tail weir plates cleanly into physical surface contact with the tilted steel frame and support jacks.
  - **10 m Drop Tower (`30` blue manifold pipes + `5x5` emitters):** welded cross-manifold pipe stubs directly into the yellow steel structural gantry beams and seated disdrometer gauge posts directly onto the stainless catchment table.
  - **Lab Stools (`20` footrings):** added 4 radial chrome spokes connecting every circular steel footring to its central pedestal column.
  - **Wall-Mounted Graphics, Fixtures & Appliances:** flushed all 8 office + seminar whiteboards, Lobby USLE wall/sconces/directory, Break Room upper wall cabinets, refrigerator & microwave/oven handles (via standoffs), and ADA restroom mirrors, LED vanity bars, and paper-towel dispensers within `<= 2 mm` of their backing surfaces.
- **Verified Gate:** **`0 / 8,246` floating islands (`>18 mm`)**!

### `R01-F02` [HIGH — Interior Finish]: Sealed Exposed Brick Walls, Baseboards & Double-Sided Door Hardware
- **Break Room SE Corner (`probe_01_break_room_fixed.png`, `int_11_break_room_kitchen.png`):** extended the interior painted drywall liner cleanly behind the stainless steel refrigerator into the corner, completely sealing the exposed exterior red brick slit.
- **Water-Quality Chemistry Lab & Soil Physics Lab West & North Walls (`probe_02_water_chem_shower_fixed.png`, `int_09_soil_physics_uhplc_lab.png`):** added full-height painted interior lab drywall liners along the West partition wall behind the emergency safety shower/eyewash station and Soil Physics benching, AND wrapped the interior `N-D1` North service double-door alcove in painted drywall jamb piers, header, and East return panel (closing the SW corner seam as well) so zero unintended exterior red brick is exposed anywhere in the finished labs.
- **Continuous Dark Cove Baseboards (`probe_05_main_spine_corridor.png`, `probe_01`, `probe_04`, `int_09`, `int_10`, `int_11`):** added continuous `95 mm` dark rubber cove baseboards (`8 mm` proud of drywall with `90 mm` T-junction end insets keeping `0/0/0` SAT) throughout all finished corridors, offices, labs, break room, and restrooms.
- **Double-Sided Brushed-Stainless Door Hardware (`int_09`, `int_11`, `probe_05`):** added brushed-stainless lever handles and circular escutcheon rosettes on BOTH faces of every interior walnut door.

### `R01-F03` [HIGH — High-Bay Architecture]: Mezzanine Stair Structural Stringers & Unobstructed Landing Clearance
- **Twin Heavy Steel Diagonal C-Channel Stringers (`probe_03_mezz_stair_stringers.png`, `int_03_highbay_mezzanine_stair.png`):** added twin `260 mm` dark-steel diagonal C-channel stringers anchored via bolted floor footplates (`Z = 0.10 m`) and mid-span steel support posts rising cleanly to the mezzanine edge beam (`Z = 3.50 m`), structurally carrying all 18 treads and yellow safety balusters.
- **Unobstructed High-Bay Walk-Off Clearance:** shifted the mezzanine south edge and stair run North (`V = -9.80 -> -13.60`), opening **`1.77 m` of clear walk-off floor** between the bottom tread and the South brick wall.

### `R01-F04` [MED — Interior Detail & Shader Hygiene]: Cabinet/Fixture Articulation, Emissive Shaders & Zero Mirrored Graphic UVs
- **Break Room Kitchenette (`probe_01_break_room_fixed.png`, `int_11_break_room_kitchen.png`):** articulated upper wall cabinets into 5 oak shaker doors with vertical brushed-chrome pulls; upgraded appliances with a detailed stainless steel microwave (dark glass door, chrome handle, illuminated cyan LED clock/keypad) and articulated commercial coffee brewer.
- **Soil Physics Lab Casework (`int_09_soil_physics_uhplc_lab.png`):** articulated all 3 instrument benches with recessed dark toe-kicks, individual steel cabinet doors/drawers, and brushed-chrome pulls.
- **ADA Restroom Fixtures (`probe_04_ada_toilet_flushometer.png`, `int_10_ada_restroom.png`):** added prominent Sloan-style chrome flushometer valves with wall supply stubs and escutcheons, stainless twin-roll toilet-paper dispensers, and articulated blue-glass/chrome pump soap dispensers in both ADA restrooms.
- **Zero Flat 2-Node Shaders (`3 -> 0`):** upgraded all 3 emissive materials (`NSERL_Instrument_LCD`, `NSERL_Status_LED_Green`, `NSERL_Troffer_LED`) to 5-node Principled BSDF setups (`TexCoord -> Noise -> MapRange -> Roughness`).
- **Zero Mirrored Image UVs (`55 -> 0`):** updated `add_box_uv()` with explicit `back_mat_idx` assignment so textured image materials apply exclusively to the front-facing graphic polygon (`mirrored_img_uvs_count = 0`).

## Fresh-Open Blender 5.3.1 Verification Summary (`audit_report.json`)
| Metric | `revision_r01` | `revision_r02` |
| --- | ---: | ---: |
| True AABB-Sweep SAT `4 mm` (`diff/cross/same`) | `0 / 0 / 0` | **`0 / 0 / 0`** |
| True AABB-Sweep SAT `6 mm` (`diff/cross/same`) | `0 / 0 / 0` | **`0 / 0 / 0`** |
| Exact Surface BVH BFS Floating (`>18 mm`) | `126 / 7,818` | **`0 / 8,246`** |
| Non-Manifold Edges / Inverted Closed Shells | `0` / `0` | **`0` / `0`** |
| Mirrored Image UV Faces | `55` | **`0`** |
| Flat 2-Node Materials (strict, incl. emissives) | `3` | **`0`** |
| Direct Sky Leaks / Camera-Visible Lights / Massing Datablocks | `0` / `0` / `0` | **`0` / `0` / `0`** |
| Portable Packed RGBA Textures (`//textures/nserl_*.png`) | `4 / 4` | **`4 / 4`** |
| Fresh Cycles Metal GPU Renders (`stale=0`) | `20 / 20` | **`25 / 25`** |
