# Rank 96: Honors College and Residences North (`massing_honors_college_and_residences_north_3de3b7c`, `HCRN`)

## 1. Asset Contract & Spatial Ground Truth
- **Official Name:** Honors College and Residences North (`HCRN`) / Lees-Such Tower — John Martinson Honors College
- **Address:** 1101 Third Street, West Lafayette, IN 47906 (Purdue GIS FID `544`, GlobalID `{2A6774B1-C24B-4961-ACE0-DB3C256D90EF}`)
- **Architects / Team:** **CSO Architects** + **Hanbury Evans Wright Vlattas** (now Hanbury); Landscape Architect: **Context Design**; CMc Contractors: **Messer Construction** & **Powers & Sons Construction**; opened Fall 2016 (**LEED Gold**, 320,000 GSF complex).
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `massing_honors_college_and_residences_north_3de3b7c`
  - `kind`: `massing` (**WORLD campus coordinates**)
  - `file`: `modular/buildings/massing_honors_college_and_residences_north_3de3b7c.blend`
  - `scene`: `Building_massing_honors_college_and_residences_north_3de3b7c`
  - `collection`: `Asset_massing_honors_college_and_residences_north_3de3b7c`
  - `root`: `AssetRoot_massing_honors_college_and_residences_north_3de3b7c` at `(0.0, 0.0, 0.0)`
- **Exact Footprint & Orientation (Purdue GIS FID 544):**
  - **WORLD Bounds:** `X ∈ [-546.03, -481.82]` (`64.21 m` E–W), `Y ∈ [-112.43, -26.13]` (`86.31 m` N–S), centered at `(-513.92, -69.28)` (`WGS84 40.4267761, -86.9197597`).
  - **Principal Axis:** Exact `+0.3454°` alignment along `N. Russell St.` (`77.01 m` East spine) with two symmetrical **45.0° chamfered C-shaped wings** opening West onto a circular collegiate amphitheater courtyard.
- **2018 Indiana 5-ft 3DEP LiDAR NDHM Survey (`in2018_29951885_12_ndhm.tif` — Resolves Legacy Height Conflict!):**
  - **East 6-Story Main Spine (Lees-Such Tower):** `p10 = 20.42 m`, `p25 = 21.20 m`, `p50 = 23.24 m`, `p90 = 27.68 m`, `p98 = 28.09 m`, **`max = 28.65 m`** -> **Eave = `20.60 m`**, steep symmetrical slate gable ridge = **`28.50 m`**.
  - **NW 5-Story Residential Wing:** `p10 = 16.72 m`, `p50 = 18.41 m`, `p98 = 21.49 m`, **`max = 22.03 m`** -> **Eave = `16.90 m`** (4 brick stories + 5th dormer story tucked inside pitched slate roof), ridge = **`21.75 m`**.
  - **SW 5-Story Residential Wing:** `p10 = 16.66 m`, `p50 = 18.35 m`, `p98 = 21.54 m`, **`max = 22.06 m`** -> **Eave = `16.90 m`**, ridge = **`21.75 m`**.
- **Neighbor Clearances Verified Safe (`0` Collisions):**
  - West `massing_windsor_halls_80aeb51` (`X_max = -562.04`, `16.01 m` clear) -> clamp site `X >= -553.0`.
  - North `winifred_parker_hall` (`Y_min = -5.00`, `21.98 m` clear) -> clamp site `Y <= -20.5`.
  - South `massing_honors_college_and_residences_south_c663781` (`Y_max = -134.05`, `22.21 m` clear) -> clamp site `Y >= -120.5`.
  - East `marc_and_sharon_hagle_hall_hagl_071ffd6` (`X_min = -451.07`, `30.53 m` clear) -> clamp site `X <= -473.5`.

## 2. Discrepancies Found vs. Legacy 8.0/10 Asset
1. **Wrong Wing Height:** Legacy model extruded both 5-story residential arms to the same `19.4 m` eave as the 6-story East spine; 2018 3DEP LiDAR + `purdue_news_2016.jpg` + `sv_03` prove the NW & SW wings step down cleanly to `16.90 m` eave (`21.75 m` ridge) with a 5th dormer story tucked into the pitched dark-slate roof!
2. **Missing Architectural Articulation:** Legacy model used plain flat boxes with zero punched openings, missing the monumental 2-story Indiana limestone North/South entry portals topped by 5-story projecting glass-and-limestone curtain-wall bays (`purdue_news_2016.jpg`), missing the two 5-story projecting glass lounge bays on `N. Russell St.` (`sv_01`, `sv_02`), missing the limestone gable rakes, recessed rooftop dormers, NE `HONORS COLLEGE AND RESIDENCES` limestone monument sign (`sv_02`), and Context Design's iconic **circular stone-seat-wall courtyard amphitheater & fire pit** (`indiana_ortho_6in_hcrn_overlay.jpg`).
3. **Schematic Detached Interior:** Legacy `.blend` placed abstract floating `Concept_*` cubes in an isolated hidden collection at `(0,0,0)` instead of true integrated world-coordinate multi-floor interiors inside the building shell.

## 3. Archived Primary Sources (`audit/massing_honors_college_and_residences_north_3de3b7c/second_pass/sources/source_index.json`)
- **24 SHA-256-indexed primary sources** including Purdue GIS FID 544 GeoJSON (`purdue_gis_fid544_wgs84.json`, `hcrn_footprint_world.json`), Esri World Imagery z19/z20 + overlay, 2023 Indiana IGIO 6-inch leaf-off orthophoto + overlay, 2018 Indiana 5-ft 3DEP LiDAR NDHM report + heatmap, 8 post-2016 horizon-leveled Google Street View captures (`sv_01..04` wide & zoom from `2018-08` & `2023-07`), and 6 official Purdue University exterior & interior photographs (`purdue_news_2016.jpg` North elevation hero, `purdue_tour_jmhc12.jpg` walnut-coffered Honors Hall, `purdue_tour_entrance.jpg` Innovation Forum & lobby, `purdue_tour_2025.jpg` twin-screen active learning seminar studio).
