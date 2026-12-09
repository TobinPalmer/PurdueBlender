# Rank 203: Alpha Gamma Delta — Beta Xi Chapter (`massing_house_301841608_d56a4c4`)

## 1. Building Identity & Manifest Contract
- **Official Name:** Alpha Gamma Delta Sorority — Beta Xi Chapter House (Purdue University)
- **Address:** 1010 David Ross Road, West Lafayette, IN 47906
- **Purdue GIS Record:** `BuildingShapesZip4` Layer 0, **FID 757** (`BUILDING_N = "Alpha Gamma Delta"`, `OWNER = "GREEK"`, `ADDRESS = "1010 David Ross Rd"`, `GlobalID = {52E75856-4257-41B4-A4A8-3977C9E2E4D1}`)
- **Alpha Gamma Delta FHC Record:** Built **1965**, **23,288 sq ft**, housing capacity **74 members**; interior common-space renovation (~5,000 sq ft) completed by Meyer Najem.
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `massing_house_301841608_d56a4c4`
  - `kind`: `massing` (**WORLD campus coordinates**, identity transform)
  - `file`: `buildings/massing_house_301841608_d56a4c4.blend`
  - `scene`: `Building_massing_house_301841608_d56a4c4`
  - `collection`: `Asset_massing_house_301841608_d56a4c4`
  - **GIS FID 757 World Bounds (`30` vertices, CCW):** `X = [-896.80, -846.58] m`, `Y = [864.46, 903.12] m`, plan area `1,033.07 m²`, centroid `(-871.69, 883.79)` (`40.435359° N, 86.923978° W`).

## 2. Primary Visual, Aerial, Street View & LiDAR Sources (`sources/source_index.json`)
All **22 SHA-256-indexed primary sources** are archived in `audit/massing_house_301841608_d56a4c4/second_pass/sources/`:
1. **GIS & Frame Calibration:** `purdue_gis_fid757_2026-10-28_4326.json`, `agd_fid757_frame.json` (exact 30-vertex CCW world XY & local UV frame).
2. **Esri World Imagery Aerials:** `esri_z20_agd_raw.jpg`, `esri_z20_agd_gis_overlay.jpg` (labeled `V0..V28` ring matching every roof tier to the centimeter), `esri_z19_agd_context.jpg`.
3. **2018 Indiana 5-ft 3DEP LiDAR NDHM (`in2018_29951885_12_ndhm.tif`):** `ndhm_agd_heatmap.png` + `lidar_2018_ndhm_agd_fid757.json`:
   - Front 2-story pitched-roof main wing (`V0..V8`): `7.0–8.5 m` across roof slopes (`eave ≈ 6.9 m`, `ridge ≈ 8.9 m`).
   - Projecting 1-story front SW sunroom pavilion (`V4..V6`): `4.5 m` flat white TPO roof (`parapet ≈ 4.65 m`).
   - Rear 2-story stepped flat-roofed residential wings (`V10..V28`): `6.3–8.2 m` white TPO flat roofs (`NE wing ≈ 6.8–7.2 m`, `Center/SE wings ≈ 7.6–8.2 m`).
   - Rooftop stair/mechanical penthouse behind NW pediment (`V24..V26`): `10.8–11.9 m` (confirmed visually in `gsv_03_far_sw_2019-08_zoom.jpg`!).
4. **Real Google Street View Exterior Photos (2019-08 & 2023-07, 4 panoids, 8 views):** `gsv_01_nw_road_2019-08_{wide,zoom}.jpg`, `gsv_02_sw_road_2019-08_{wide,zoom}.jpg`, `gsv_03_far_sw_2019-08_{wide,zoom}.jpg`, `gsv_04_south_road_2023-07_{wide,zoom}.jpg`, `gsv_panos_discovered.json`, plus architectural reference `purdue_house_illustration_reference.jpg`.
5. **Real Property-Specific Beta Xi Interior Photographs (AGD FHC Gallery, 5 rooms):**
   - `DSC_0212-485x485.jpg`: **2-Story Grand Foyer & Switchback Staircase** — diagonal white Carrara marble floor w/ dark espresso grid inlays, crimson-red patterned carpeted stair w/ white balusters & dark espresso handrails, tiered crystal chandelier, and monumental wall mural of *"The Alpha Gamma Delta Purpose"* inside a scalloped espresso cartouche!
   - `DSC_0154-485x485.jpg`: **Formal Living Room / Fireplace Parlor** — dark espresso exposed ceiling beams over white beadboard ceiling w/ track lights, dark hardwood floor, crimson geometric rug, white architectural grid-paneled wainscoting wall, white traditional mantel w/ Carrara marble surround & brass chevron fire screen, signature triple-interlocking circular bronze mirror, tufted oatmeal sofa + armchair, round dark wood coffee table, and open-lid dark mahogany Grand Piano!
   - `DSC_0160-485x485.jpg`: **Sunlit SW Red-Chair Sitting Parlor** — 3 signature crimson-red nailhead-trimmed club chairs beside tall white-cased windows w/ bottom hopper transoms, scrolled black iron `AGD` monogram wall sculpture, framed beveled mirror, crystal drum floor lamp, and dark hardwood floor!
   - `DSC_0198-485x485.jpg`: **Second Formal Sitting Lounge** — dark espresso beams & track lighting, deep crimson velvet sofa, warm mustard-buff tufted accent armchairs (AGD colors: Red, Buff & Green), round coffee table on rose/cream rug, vertical beadboard accent wall w/ console table, twin white lamps & oversized Roman-numeral wall clock!
   - `DSC_0200-485x485.jpg`: **Chapter Dining Hall** — dark espresso ceiling beams w/ brushed-nickel ceiling fans & mini crystal chandeliers, dark hardwood floor, cherry/mahogany 8-seat rectangular dining tables & wood chairs, white paneled steam-table/salad-bar buffet w/ sneeze guard, white beverage counter w/ commercial ice/water machine & coffee brewers, standing `Α Γ Δ` letters on back credenza, and Red/Buff/Green striped drapery framing tall windows!

## 3. Critical Exterior Corrections Over First-Pass Massing
The first-pass model (`8.1/10`) lacked Street View & LiDAR verification and placed a small centered gable atop a uniform blue flat roof with a corner porch. Real GSV + Esri z20 + LiDAR prove:
1. **True Facade Orientation (`theta_front ≈ -50.3°`):** Main front elevation faces **SW along the 1010 David Ross Rd entry drive** (`V0..V8`), joined at an ~18° architectural bend to the rear NE flat-roofed wings (`V13..V17`, `theta_rear ≈ -31.2°`).
2. **True Multi-Tier Roof & Material Palette:** Warm **pale-greige architectural stucco** with crisp horizontal recessed stucco stringcourse grooves and vertical corner/bay pilasters; **dark charcoal architectural shingle pitched hip/gable roof** strictly over the front 2-story SW main wing (`V0..V8`) + **bright white TPO flat parapeted roofs** over BOTH the projecting 1-story SW Sunroom Pavilion (`V4..V6`, `Z = 4.65 m`) AND the 3 stepped rear 2-story residential wings (`V10..V28`), plus the crisp white rooftop stair/mechanical penthouse (`Z = 10.8 m`).
3. **Dual Pediment Gables + Circular Medallions + 3D `Α Γ Δ` Letters:** Identical triangular stucco pediments with circular relief medallions and dark charcoal 3D `Α Γ Δ` letters crown BOTH the **NW entrance-drive facade (`V29..V0`)** AND the **SW front facade left of the portico (`V0..V1`)**.
4. **Hipped-Roof Columned Entry Portico & ADA Switchback Ramp (`V1..V3`):** Charcoal hipped portico roof on square stucco columns over paired **crimson-red double entry doors** w/ sidelights & transom, concrete front steps, white tubular ADA switchback ramp, globe lamp post, and iconic **curved-top Indiana limestone `Alpha Gamma Delta` monument sign** flanking the NW driveway entry (plus the signature red wooden AGD photo chair on the front lawn).

## 4. Planned Walkable Multi-Floor Interior Program (100% Full-Footprint, L1 + L2)
- **Level 1 (`Z = 0.00..3.60 m`, 100% furnished across all wings):**
  1. **Grand 2-Story Entry Foyer & Switchback Stairwell (`DSC_0212` match):** Diagonal white Carrara marble tile w/ espresso border inlays, crimson carpeted staircase w/ white balusters & espresso rails, crystal chandelier, monumental *"The Alpha Gamma Delta Purpose"* wall mural, and Beta Xi sisterhood composite gallery.
  2. **Sunlit SW Red-Chair Sitting Parlor (`DSC_0160` match, inside `V3..V6` 1-story flat-roof pavilion):** 3 crimson-red nailhead club chairs along the 4 tall SW front windows, scrolled `AGD` wall monogram, crystal floor lamp & framed wall mirror.
  3. **Formal Living Room / Fireplace Parlor (`DSC_0154` match):** Dark espresso ceiling beams over white beadboard, white grid-paneled wainscoting wall, Carrara-marble fireplace mantel w/ brass chevron screen & triple-circle bronze mirror, tufted oatmeal sofa + armchairs on crimson geometric rug, and open-lid dark mahogany Grand Piano.
  4. **Second Formal Sitting Lounge (`DSC_0198` match):** Deep burgundy velvet sofa, mustard-buff tufted armchairs, vertical beadboard console wall w/ twin white-shaded lamps & large Roman-numeral clock.
  5. **Chapter Dining Hall (`DSC_0200` match) & Commercial Sorority Kitchen:** Dark beams w/ brushed-nickel fans & mini crystal chandeliers, 6 long cherry 8-seat dining tables, white paneled buffet/salad bar w/ sneeze guard & stainless food wells, beverage counter w/ commercial ice dispenser & coffee makers, standing `Α Γ Δ` letters, Red/Buff/Green window drapes, plus full stainless commercial kitchen behind pass-through wall (6-burner range & exhaust hood, prep island, commercial double fridge & 3-bay sink).
  6. **Academic Study Library & Chapter Room (`NE Wing`):** Collaborative study tables w/ ergonomic chairs & open laptops, stocked floor-to-ceiling walnut bookshelves, whiteboards, and House Director's suite.
  7. **1F Tiled ADA Guest Restroom:** Watertight 4-wall subway tile, recessed porcelain 2-sink vanity w/ faucets, soap pumps & reflective mirror, towel dispenser & waste bin, frosted privacy window, and wide-open pilastered ADA stall exposing sculpted porcelain toilet + chrome grab bars.
- **Level 2 (`Z = 3.85..6.85 m`, 100% partitioned & furnished across ALL 2-story wings):**
  - Double-loaded carpeted corridors connecting all 2nd-story wings, upper landing overlooking the 2-story Grand Foyer & *"Alpha Gamma Delta Purpose"* mural, **fully furnished 2-bed sorority residential suites** (twin wood beds w/ Red/Buff/Cream bedding, dual study desks w/ chairs & laptops, wardrobes, framed Purdue/AGD decor, rugs), **2F Study Alcove / TV Lounge**, and **2F Communal Tiled Sorority Bathroom** (4-sink quartz/white vanity w/ backlit mirror, frosted privacy windows, pilastered toilet & shower stalls w/ wide-open ADA stall).
