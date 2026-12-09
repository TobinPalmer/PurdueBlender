# Independent Second-Pass Visual & Technical Review — `review_r01`

- **Building:** R190 John T. McCutcheon Residence Hall (`mccutcheon_hall`, 400 McCutcheon Dr)
- **Revision Reviewed:** `revision_r01`
- **Asset File:** `modular/buildings/mccutcheon_hall.blend`
- **Verified Asset SHA-256:** `6f8f7fc2fe089f2c003a2170469cfd7683fb738a7bb864d2a6bb3839e9db2f47`
- **Reviewer:** `verifier-2` (Independent Visual Reviewer #2, Gemini)
- **Blender Version:** Blender 5.3.1 (`/opt/homebrew/bin/blender`)
- **Scores:**
  - **Exterior:** **8.6 / 10.0**
  - **Interior:** **6.4 / 10.0**
  - **Overall:** **7.5 / 10.0**
  - **Accepted:** **`false`** (8 concrete findings `R01-F01`–`R01-F08` must be resolved for 10.0/10.0 acceptance)

---

## 1. Executive Summary

`revision_r01` of **R190 McCutcheon Hall** (`mccutcheon_hall`) delivers a **remarkably faithful Walter Scholer 1963 exterior architectural shell**: corrected true-West 8-panel 3D pierced precast concrete solar screen (`256` nested-L breeze blocks), symmetrical cut-limestone NW/SW main entrance pavilions, 4-source verified 8-story twin towers (`21.32 m` roof / `25.95 m` asymmetric 3-part rooftop penthouses), exact `16 / 12 / 1` window-and-slate-blue-spandrel ribbons, two carved open-air inner courtyards, stepped East wings, **0 inverted closed shells across 41,877 closed shells**, **19/19 packed RGBA textures**, **0 direct sky leaks**, and clean `Building_`/`Asset_`/`AssetRoot_` contract with zero `massing_` leaks.

However, our independent Blender 5.3.1 C++ BVH audit and 8 Cycles verification probe renders (`review_r01/renders/`) uncovered **8 concrete technical, exterior-material, and interior-craftsmanship defects (`R01-F01`–`R01-F08`)** blocking 10.0/10.0 acceptance — most critically **80/80 visible AREA lights**, **10,561 diff-mat + 1,000 same-obj SAT Z-fighting overlaps** (including 2,163 oak/mirror coplanar overlaps visibly ghosting the dorm closet mirrors), **1,141 floating disconnected components (>18 mm)**, **milky opaque Principled exterior glass shaders**, an **open exterior red-brick/blue-spandrel header leak inside the Grand Lounge**, and widespread boxy placeholder detailing across the dorms, restrooms, elevators, and Central Commons rooms.

---

## 2. Independent Technical Audit Summary (Blender 5.3.1 Fresh Open)

- **Scene / Collection / Root Contract:** PASS — `Building_mccutcheon_hall` / `Asset_mccutcheon_hall` / `AssetRoot_mccutcheon_hall` at `(0,0,0)`; 0 stray/unparented/cameras/fonts/external libs/`massing_` leaks.
- **Inverted Closed Shells & Sky Leaks:** PASS — **0** inverted across **41,877** closed manifold shells (`16/16` meshes); **0** direct sky leaks.
- **Portable Packed Textures:** PASS — **19/19** packed RGBA textures, `0` unpacked.
- **Visible AREA Lights:** **FAIL** — **80 / 80** AREA lights have `visible_camera`/`visible_glossy`/`visible_transmission` left `True` (visibly casting bright white rectangular glare across dorm windows, entry doors, and lobby glass in `r01_v_int_01`, `r01_v_int_03`, `r01_v_int_04`).
- **SAT Coplanar Overlaps (4 mm & 6 mm, area ≥ 20 cm²):** **FAIL** — **10,561 `diff_mat` + 1,000 `same_obj`** (top culprits: `7,776` oak/walnut dorm furniture overlaps, `2,163` oak/mirror dorm closet overlaps, `462` tower limestone/gypsum window frames, `738` dark-bronze mullions, `53` rooftop steel frame, `88` gypsum, `28` stainless).
- **Floating Components (>18 mm):** **FAIL** — **1,141** disconnected floating components (dorm vanity mirrors, restroom mirrors/counters, kitchen hood/faucets, computer lab frames).
- **Glass & Flat Shaders:** **FAIL** — `MCUT_Exterior_Glass` (`alpha=0.30, transmission=0.0`) and `MCUT_Clear_Storefront_Glass` (`alpha=0.20, transmission=0.0`) are 2-node flat opaque-looking Principled BSDFs causing chalky pale-grey exterior tower windows (`ext_04`, `ext_10`, `r01_v_ext_02`).

---

## 3. Actionable Findings (`R01-F01`–`R01-F08`)

1. **`R01-F01` (Critical — Both — Technical Gates):** Disable `visible_camera`, `visible_glossy`, and `visible_transmission` on ALL **80 AREA lights** (`0` bad visible lights); eliminate ALL SAT coplanar overlaps to strict **0/0/0 at 4 mm & 6 mm** (specifically offsetting dorm closet mirrors & walnut drawer faces off oak fronts, separating tower limestone/gypsum window sills, mullions, rooftop steel & East limestone base); anchor all **1,141 floating components** flush (`<= 18 mm`) to walls/closets/counters.
2. **`R01-F02` (Major — Exterior — Glass Shaders, East Louvers/Garage & Foliage):** Replace both 2-node Principled glass shaders with proper non-TIR architectural glazing (`Transparent BSDF` + `Fresnel Glossy BSDF` + `Is Shadow Ray -> Transparent`) calibrated to dark reflective mid-century glass (`sv_01`, `sv_06`); add recessed slatted louver blades to the 3 East NE panels and sectional panel relief to the SE garage door (`r01_v_ext_02`); replace smooth pale-mint balloon spheres on entrance hedges, courtyard trees, and indoor ficus plants with organically displaced deep-green leafy clusters.
3. **`R01-F03` (Critical — Interior — Grand Lounge Wall Leak, Blocked Doorway & Troffer Clipping):** Seal the open header/clerestory gap above the Grand Lounge North wall where exterior tower red brick and blue spandrel show indoors (`r01_v_int_02_lounge_chair_ceiling.png`); clear the structural column obstructing the Piano Lounge -> Computer Lab doorway (`int_03`); shift Rec Room billiards pendant rods clear of glowing ceiling troffers (`int_04`).
4. **`R01-F04` (Major — Interior — Double Dorm Room Closets, Desks, Beds & Window Jambs):** Rebuild built-in honey-oak closet/vanity units per `purdue_mcut-closet-dimensions.jpg` with recessed vanity niche (zero oak/mirror Z-fighting), 3 stacked drawers + pulls, overhead cabinet door, full-height closet door + pull, and upper HVAC grille (`r01_v_int_04`); orient desk hutches open-front facing desks/chairs (`r01_v_int_03`, not blank wooden backs facing beds); sculpt beveled pillows/bedding; case interior dorm window jambs cleanly over raw exterior brick & close sill notches above the fan-coil AC box; add continuous perimeter baseboards and stainless lever locksets on dorm entry doors.
5. **`R01-F05` (Major — Interior — Front Desk Sign, Monitors & Millwork):** Fix the illegible smashed 3D subtitle `FRONT DESK • EST. 1963` (`r01_v_int_01`) with crisp spaced lettering or a packed high-res RGBA plaque texture (eliminating `10,960` non-manifold edges across the 4 sign meshes); orient staff monitors/keyboards/chairs properly and add desk toe-kick & front panel trim.
6. **`R01-F06` (Major — Interior — Community Restrooms & Elevator Lobbies):** Replace flat circular wall discs in showers (`r01_v_int_05`) with sculpted chrome shower arms/nozzles, mixing valve handles & curtains; carve recessed hollow porcelain vanity sink basins w/ chrome faucets & seal the upper-right tile gap (`int_10`); clean elevator door frames & flat-shaded stainless panels (`r01_v_int_06`, eliminating dark gradient bands), add up/down hall call buttons, and add floor digits to elevator indicators.
7. **`R01-F07` (Major — Interior — Commons Furnishings & Props):** Bevel/cushion Grand Lounge sofas/armchairs w/ throw pillows (`r01_v_int_02`); add balls, cues, pockets & rails to billiards tables and mesh nets/paddles to ping-pong tables (`int_04`); place packed Purdue campus art in Computer Lab frames & detail PaperCut printer (`int_05`); add cabinet door/drawer reveals, hollowed double sink, footrest-ring stools & wall decor in Kitchenette (`int_06`); add recessed drums, dials & baskets in Central Laundry (`int_07`); detail SE Mechanical/Loading bay (`cut_01`).
8. **`R01-F08` (Minor — Interior — Missing Verification Views):** Include Cycles renders of a Tower Fire Stairwell and Commons Public Restrooms in `revision_r02`.

---

## 4. Scoring Summary

| Category | Score | Max |
|---|---:|---:|
| **Exterior — Windows / Openings** | 2.4 | 3.0 |
| **Exterior — Signature Architecture** | 2.3 | 2.5 |
| **Exterior — Proportions / Roof / Silhouette** | 1.9 | 2.0 |
| **Exterior — Materials / Color / Depth** | 1.1 | 1.5 |
| **Exterior — Whole-Building Consistency** | 0.9 | 1.0 |
| **Exterior Subtotal** | **8.6** | **10.0** |
| **Interior — Layout / Circulation / Floorplan** | 2.0 | 2.5 |
| **Interior — Furnishings / Fixtures Realism** | 1.4 | 2.5 |
| **Interior — Materials / Lighting / Trim / Signage** | 1.2 | 2.0 |
| **Interior — Geometry Cleanliness / Zero Defects** | 1.0 | 2.0 |
| **Interior — Cutaway & Room-by-Room Polish** | 0.8 | 1.0 |
| **Interior Subtotal** | **6.4** | **10.0** |
| **OVERALL (`accepted: false`)** | **7.5** | **10.0** |
