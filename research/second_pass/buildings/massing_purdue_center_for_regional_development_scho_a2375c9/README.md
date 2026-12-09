# Rank 219 — Purdue Center for Regional Development (Schowe House) (`massing_purdue_center_for_regional_development_scho_a2375c9`)

## 1. Identity & Manifest Contract
- **Official Building Name:** Purdue Center for Regional Development — Schowe House (`SCHO`)
- **Street Address:** 1341 Northwestern Ave, West Lafayette, IN 47906 (northwest corner of Northwestern Ave & Cherry Lane)
- **Purdue GIS Record:** `OBJECTID = 295`, `ABBR = SCHO`, footprint area `471.365 m²` (`40` vertices)
- **Manifest Asset ID:** `massing_purdue_center_for_regional_development_scho_a2375c9`
- **Manifest Kind:** `detailed` (`local_coordinates: true`, root `AssetRoot_massing_purdue_center_for_regional_development_scho_a2375c9` at `(0, 0, 0)`)
- **Scene / Collection:** `Building_massing_purdue_center_for_regional_development_scho_a2375c9` / `Asset_massing_purdue_center_for_regional_development_scho_a2375c9`
- **Campus Placement Origin (XY):** `[-393.0964813232422, 1320.2908325195312]` m
- **Exact Local Footprint Bounds:** `X ∈ [-11.8373, +13.4170]` m, `Y ∈ [-10.5865, +10.4515]` m
- **Exact Orthogonal Architectural Axis:** `THETA = +20.04°` CCW (`u` axis ENE toward Northwestern Ave, `v` axis NNW parallel to Northwestern Ave); rotated footprint bounds `u ∈ [-9.453, +11.514]` m (`20.97 m`), `v ∈ [-11.263, +8.633]` m (`19.90 m`).

## 2. Historical & Architectural Significance
- **1929 Original Construction:** Built in 1929 in the **English Cotswold / Tudor Revival Manor** style by pioneering Purdue agricultural photographer **J. C. Allen** (whose historic photography archive documented Indiana agriculture and Purdue University).
- **1990 West Addition Wing:** Expanded westward (`u ∈ [-9.45, +0.55]`) in 1990 by former Purdue Provost **Kent & Linda Fuchs** with matching steep grey slate cross-gable roofs, dark chocolate-brown horizontal lap wood siding on the upper level, twin gabled North slate dormers, and a two-bay carriage garage on the northwest end.
- **2009–Present (Schowe House / PCRD):** Acquired and dedicated in 2009 as **Schowe House** (honoring Purdue benefactor Harvey Schowe), home to the **Purdue Center for Regional Development (PCRD)** and formerly the Global Policy Research Institute (GPRI), functioning as an adaptive-reuse two-story academic policy & regional economic research center.

## 3. Primary Sources Archived (14 SHA-256-Indexed Files)
All primary sources are stored in `audit/massing_purdue_center_for_regional_development_scho_a2375c9/second_pass/sources/` (`source_index.json`):
1. `fid295_arcgis_snapshot.json` — Official Purdue GIS `OBJECTID 295` (`SCHO`) 40-vertex building footprint polygon.
2. `fid295_geometry_summary.json` — Exact local `(lx, ly)` and rotated architectural `(u, v)` (`+20.04°` CCW) coordinates and edge lengths for all 40 footprint vertices (`V0..V39`).
3. `lidar_ndhm_scho.json` — 2018 Indiana 5-ft 3DEP LiDAR Normalized Digital Height Model (`in2018_29951890_12_ndhm.tif`) sampled across 5 footprint zones:
   - `WEST_WING_1990`: `p90 = 9.60 m`, `max = 9.72 m`
   - `SOUTH_CROSS_WING`: `p90 = 9.85 m`, `max = 10.27 m`
   - `NORTH_EAST_MAIN_HOUSE`: `p90 = 9.32 m`
   - `EAST_BAY_NORTHWESTERN`: `p90 = 9.28 m`, `max = 10.50 m` (chimney stack)
4. `pcrd_official_photo_2025.png` — High-resolution 2025 official PCRD color exterior photograph from the North driveway looking SW across the historic entry porch, steep slate gables, limestone quoins, twin West dormers, and prominent NE evergreen spruce.
5. `esri_z19_scho_aerial.jpg`, `esri_z20_scho_aerial.jpg`, `esri_z20_scho_aerial_overlay.jpg` — High-resolution Esri World Imagery aerials showing exact cross-gable slate roof geometry, curved North concrete driveway & parking lot, and `V0..V39` vertex registration.
6. **Seven 1200×800 Google Street View captures (Sept 2023):**
   - `gsv_01_east_northwestern_drive_2023-09.jpg` — North driveway entrance, black & gold Purdue `1341 Northwestern Ave` Schowe House monument sign, limestone-framed NE entry.
   - `gsv_02_south_cherry_mid_2023-09.jpg` — Direct South elevation from Cherry Lane showing the massive steep South cross-gable clad in warm cedar-brown horizontal lap wood above dark Tudor brick with rough-coursed pale Indiana limestone corner quoins, large 1F 3×4 dark-framed picture window, towering brick chimney with limestone base, and SE recessed stone-arched corner porch.
   - `gsv_03_east_northwestern_mid_2023-09.jpg` — East elevation from Northwestern Ave showing lush terraced lawn, retaining wall, and Tudor brick/slate roof massing.
   - `gsv_04_south_cherry_east_2023-09.jpg` — SE three-quarter oblique showing the intersecting South and East steep slate gables, cedar lap upper gable, dark-bronze multi-pane casement windows, and twin brick chimneys.
   - `gsv_05_ne_northwestern_north_2023-09.jpg` — NE corner approach from Northwestern Ave & driveway apron.
   - `gsv_06_sw_cherry_west_2023-09.jpg` — SW oblique confirming the dark chocolate-brown wood-sided West 1990 addition gable alongside the warm cedar-brown South cross-gable and South brick chimney.
   - `gsv_07_se_northwestern_corner_2023-09.jpg` — SE intersection view confirming chimney height (`10.50 m`) relative to the `9.85 m` ridge and surrounding canopy.

## 4. Corrections Over First-Pass Legacy Model
1. **True LiDAR Vertical Proportions:** Replaced the under-scaled `6.55 m` legacy ridge height with true 2018 3DEP LiDAR heights: `3.55 m` main eave, **`9.65 m` West wing ridge**, **`9.85 m` South cross-gable ridge**, **`9.30 m` NE & East cross-gable ridges**, and **`10.50 m` twin Tudor brick chimneys** (over 3.3 m taller and true ~48–51° English Cotswold pitch).
2. **Authentic Multi-Material Cladding:** Replaced uniform brick guesses with visually verified multi-material Tudor detailing: variegated dark reddish-brown English Tudor brick on 1F, **rough-coursed pale Indiana limestone corner quoins, buttresses, chimney bases & NE arched entry portal**, **warm cedar-brown horizontal lap siding** on the tall South gable (`gsv_02`, `gsv_04`), **dark chocolate-brown horizontal lap siding** on the 1990 West wing upper walls/gables (`pcrd_official_photo_2025.png`, `gsv_06`), matte weathered multi-tone grey slate shingle roofs, and dark bronze multi-pane Tudor casement & picture windows.
3. **Exact 40-Vertex GIS Footprint & Architectural Projections:** Built strictly in the `+20.04°` CCW rotated `(u, v)` frame matching every vertex of FID 295: South chimney breast (`V26..V29`), SW canted bay window (`V31..V34`), SE canted corner porch/loggia (`V18..V25`), East Northwestern Ave masonry buttress bay (`V11..V18`), NE L-corner stone entry porch (`V6..V10`), and West 1990 wing + South porch bay (`V0..V3`, `V36..V39`).
4. **Full 2-Story Adaptive-Reuse Academic Research Interior:** Complete museum-grade Level 1 and Level 2 PCRD interior program with continuous warm plaster & walnut wainscoting (zero raw exterior masonry indoors), historic J. C. Allen / Schowe House reception foyer & Tudor staircase, South Boardroom with limestone hearth aligned directly beneath the South chimney & Indiana economic data display, Director's Suite, Kitchenette/Break Lounge, West Research Analysts Open Office, 1F & 2F 4-wall subway-tiled ADA restrooms with frosted privacy windows, and Level 2 Gallery, 3 Senior Fellow Offices & Collaboration Room tucked cleanly beneath the steep slate roofs.
