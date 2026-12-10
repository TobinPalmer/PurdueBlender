# Second-Pass Research Dossier: Acacia Fraternity (`massing_house_301841251_8a9a05b`, `SOA`)

## 1. Authoritative Identity & Manifest Contract
- **Rank / Asset ID:** Rank 98 — `massing_house_301841251_8a9a05b` (`Acacia`, Purdue GIS `BLDG_ABBR = SOA`, legacy `FID 791`)
- **Street Address:** 608 Waldron Street, West Lafayette, IN 47906 (Historic 1929 **Oliver Perkins Terry House**, transferred to Acacia Fraternity in 1959; Renew Acacia restoration)
- **Manifest Contract (`modular/manifest.json` — STRICT):**
  - `kind`: **`detailed`** (**LOCAL coordinates around `(0, 0, 0)`**, placed in master scene via `placement_origin_xy_m = [-325.72923278808594, 363.0310821533203]`)
  - `file`: `modular/buildings/massing_house_301841251_8a9a05b.blend`
  - `scene`: **`Building_massing_house_301841251_8a9a05b`**
  - `collection`: **`Asset_massing_house_301841251_8a9a05b`**
  - `root`: **`AssetRoot_massing_house_301841251_8a9a05b`** at `(0.0, 0.0, 0.0)`
- **Neighbor Clearance Correction:** North neighbor `massing_house_301841250_d63b09a` starts at `Y_world = 376.3` (`Y_local = +13.27 m`). The legacy Acacia `.blend` extended a site slab to `Y_local = +20.89 m`, colliding `7.6 m` into the North neighbor. Our second-pass asset strictly terminates the North brick wing at its real GIS line `Y_local = +7.61 m` and keeps all permanent site elements within `Y_local <= +9.8 m` (`>= 3.4 m` clean separation, **0 manifest neighbor collisions**).

## 2. Primary Visual & Geospatial Sources (25 SHA-256-Indexed Files)
Archived in `audit/massing_house_301841251_8a9a05b/second_pass/sources/` (`source_index.json`):
1. **Purdue GIS BuildingShapes `SOA` / `FID 791` (`purdue_gis_fid791.json`, `acacia_fid791_frame.json`):** Exact 14-vertex stepped Tudor footprint (`X_local = [-8.825 .. +10.688]`, `Y_local = [-24.042 .. +7.606]`, oriented `-0.90°` CCW along Waldron St).
2. **Esri World Imagery z19/z20 & Labeled Overlay (`esri_z19/z20_acacia_aerial.jpg`, `gis_footprint_overlay_z20.jpg`):** Confirms the North flat white-TPO brick addition (`V12..V13..V00..V11`), central N–S pitched shingle/tile roof w/ double-tiered East dormers (`6` upper + `5` lower), West illuminated entry porch (`V07..V10`) w/ curving concrete approach walk, SE crenellated castle stair tower (`V02..V05`), SW Sun Room rooftop deck, and SW corner stone monument sign.
3. **2018 Indiana 5-ft 3DEP LiDAR NDHM (`in2018_29951885_12_ndhm.tif`, `lidar_ndhm_heights.json`, `ndhm_acacia_heatmap.png`):** `208` samples over FID 791 (`p25 = 8.21 m`, `p50 = 9.84 m`, `p75 = 10.63 m`, `p90 = 11.75 m`, `p95 = 13.54 m`), calibrating exact eave (`6.65 m` West / `3.60 m` lower East eave), North crenellated wing (`10.65 m`), SE crenellated tower (`11.20 m`), main gable ridge (`12.25 m`), and twin-pot brick chimney (`13.65 m`).
4. **10 Full-Color 1200×800 Google Street View Captures (`sv_01..05` wide & zoom) + Official Purdue Acacia Porch Photo (`acacia_front_porch.jpg`) & 5 Renew Acacia Architectural Elevations/Floorplans (`acacia_plan_gallery_1..5.jpeg`):**
   - **Roof:** Variegated rust-red, weathered-rose & slate-gray clay/slate tile roof (not flat dark gray), white-coped fire-wall parapet dividing the North masonry bay, central brick chimney w/ twin terracotta chimney pots.
   - **West Front Elevation (608 Waldron St, `sv_04`, `sv_05`, `acacia_front_porch.jpg`):**
     - North 3-story dark red-brown brick projecting wing w/ **castle battlements (crenellations)** along top West parapet, 2×3 white-trimmed windows, and bold **vertical white `A C A C I A` lettering** down its South return wall.
     - Flat-topped cream limestone/brick Entry Porch Pavilion (`V07..V10`) w/ **warm-gold illuminated semicircular arch** reading **`A C A C I A`**, carved limestone Tudor doorway surround, oak front door, concrete steps w/ black wrought-iron rails, crowned by a **steep dark-timber & cream-stucco Half-Timbered Cross-Gable** w/ twin casements.
     - 1F red-brown brick w/ shallow segmental brick arches over triple casements, 2F cream stucco & dark-brown Tudor half-timbering, **2 gabled half-timbered West roof dormers**, elevated brick front terrace patios w/ limestone-capped brick piers, black iron picket railings & black/gold **`Acacia • AKAKIA`** sign!
   - **South End Elevation (`sv_02`, `sv_04`, `acacia_plan_gallery_2.jpeg`):**
     - **SE Crenellated Tudor Castle Stair Tower (`V02..V05`):** Red-brown brick w/ limestone stringcourse, **4 castle battlements**, **3 staggered narrow limestone-trimmed stair slit windows**, and 1F arched limestone-quoined surround.
     - **SW Sun Room & 2F Rooftop Balcony:** 2 South + 1 West **grand arched Indiana limestone-quoined bays**, 2F limestone parapet w/ corner ball finials & black iron balcony rail, backed by the stepped red-brick South gable end!
   - **East Alley Elevation (`sv_01`, `acacia_plan_gallery_1.jpeg`):**
     - Iconic **double-tiered row of half-timbered gabled dormers** (`6` upper roof dormers + `5` lower eave-breaking wall dormers) over a 1F red-brown brick base!
   - **Published 3-Floor Architectural Program (`acacia_plan_gallery_3/4/5.jpeg`):**
     - **1F (`Z = 0.85..3.95 m`):** 2-story Entry Lobby w/ inlaid **`ACACIA` Floor Crest** & grand Oak Staircase; Founders' Room (`FOUNDERS' WALL`); grand **Library / Living Hall** w/ brick Tudor fireplace, baby **Grand Piano**, leather sofas & French doors to front porch; **Heritage Banquet Room** w/ 12-seat chapter table & twin trophy cases; **Study Hall** (3× 6-seat chapter study tables); **SW Arched Sun Room**; North Wing Rooms `101..105`; **4-Wall Subway-Tiled ADA Bath** (3 hollow porcelain basins, stalls & grab bars) + **Ladies Lounge**!
     - **2F (`Z = 4.10..6.95 m`):** Open-to-Below Atrium Gallery overlooking Lobby, Alpha Room (`201`) & Rooms `202..211`, **Central Community Bath** (4 hollow basins + stalls), **Laundry Room**, and **SW Rooftop Balcony Deck**!
     - **3F (`Z = 7.10..9.85 m`):** Front Dormer Bedrooms (`312..315`), 6 East Dormer Study/Bedroom Suites (`306..311`), North Wing Suites (`301..305`), and 3F Bath!
