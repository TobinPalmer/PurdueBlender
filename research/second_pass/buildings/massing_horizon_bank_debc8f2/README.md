# Second-Pass Research Dossier — Rank 231: Horizon Bank (`massing_horizon_bank_debc8f2`)

## 1. Building Identity & Manifest Contract
- **Official Name:** Horizon Bank — West Lafayette Northwestern Avenue Branch
- **Address:** 1980 Northwestern Ave, West Lafayette, IN 47906
- **Building ID:** `massing_horizon_bank_debc8f2`
- **Manifest Contract (`modular/manifest.json`):**
  - `kind`: `massing` (WORLD campus coordinates retained directly in object geometry!)
  - `scene`: `Building_massing_horizon_bank_debc8f2`
  - `collection`: `Asset_massing_horizon_bank_debc8f2`
  - `root`: `AssetRoot_massing_horizon_bank_debc8f2` at `(0, 0, 0)`
  - Campus origin transform: `X = (lon + 86.9137) * 84810.60416539927`, `Y = (lat - 40.4274) * 111040.0`

## 2. Primary Sources Archived (`19` SHA-256-indexed files in `sources/source_index.json`)
1. **Indiana Statewide Building Footprints (IN GIO, OID `430274`, `lidaryear = 2018`):** `indiana_footprint_oid430274.geojson`, `oid430274_geometry_summary.json` — exact 8-vertex orthogonal T-plan (`678.09 m²` footprint including attached East drive-thru canopy; rotated `THETA = -0.807°` around center `(-732.8585, 2257.1061)`).
2. **2018 Indiana 5-ft 3DEP LiDAR NDHM GeoTIFF:** `in2018_29451905_12_ndhm.tif`, `lidar_ndhm_horizon.json` — exact measured 1-meter roof height grid:
   - Perimeter eaves: `3.40–3.75 m`
   - Main hipped roof N-S ridge (`u = -4..-3, v = -6..+6`): **`6.55–6.72 m`** (design ridge `6.65 m`)
   - West central brick entrance tower (`u = -11.95..-10.5, v = -2.35..+2.35`): **`6.00 m`** (design cornice cap `6.10 m`)
   - East projecting drive-thru hipped canopy (`u = +3.41..+11.16, v = -5.23..+4.59`): **`5.77–5.85 m`** (design ridge `5.85 m`)
   - Twin North & South brick pediment gablets (`v = +11.06` & `v = -11.18`): **`5.10 m`** (design peak `5.15 m`)
3. **High-Resolution Esri World Imagery Aerials & Polygon Overlays:** `esri_z19_context.jpg`, `esri_z19_overlay.jpg`, `esri_z20_tight.jpg`, `esri_z20_overlay.jpg` — resolving the exact hipped cross-roof geometry, twin ridge attic vents, East drive-thru canopy, wrap-around concrete parking lot & crosswalks, NW flagpole lawn island, and perimeter shrubs/trees.
4. **360° Multi-Angle Google Street View (11 archived shots, 2019–2026):** `gsv_01..03_nw_*` + 8 telephoto panos `gsv_01_north_road_2026-04.jpg` through `gsv_08_west_nw_ave_n_2023-07.jpg` covering West front entry tower (Northwestern Ave), NW corner & monument sign, North facade & parking, NE/East open 2-lane drive-thru canopy + ATM, and South facade + Carrier HVAC unit.

## 3. Critical Ground-Truth Corrections vs. Legacy `8.9/10` Asset
1. **Corrected Front Facade Orientation (90° rotation error in legacy!):** The legacy asset placed the entry tower and backwards `"NOZIROH"` sign on the **North** wall. All 11 Street View shots + LiDAR prove the **West** wall (`22.24 m` facing Northwestern Ave) is the grand entrance elevation with the `6.10 m` projecting red-brick entrance tower, tall semicircular arched dark-bronze glazed entry portal, twin vertical wall sconces, limestone knee-wall planters, and forest-green **`HORIZON BANK`** illuminated sign.
2. **Authentic Open 2-Lane East Drive-Thru Canopy:** The legacy asset extruded the East wing (`u = +3.41..+11.16`) as a blind solid brick box. `gsv_02`, `gsv_06`, and `gsv_07` prove it is an **open hipped drive-thru portico canopy** supported by 4 fluted cream cast-stone columns on stepped split-face limestone pedestals, sheltering the glazed East drive-up teller window, pneumatic tube lanes, and 24-hour walk-up/drive-up ATM with bollards.
3. **True Classical Brick-and-Limestone Pilaster Architecture & Steep Hipped Roof:** Replaced legacy flat-gable `5.15 m` slab & stretched 2D stripes with warm variegated running-bond brick, split-face pale limestone water table, wide fluted classical cream pilasters on stepped stone plinths, molded eave cornice, charcoal architectural shingle hipped roof (`6.65 m` main / `5.85 m` drive-thru), and twin North/South triangular brick pediment gablets (`5.15 m`) with square louver medallions.
4. **Real Integrated Walkable Retail Bank Interior:** Replaced the legacy disconnected schematic scene (`Horizon_Bank_Interior_Schematic_NOT_AS_BUILT`) with a full museum-grade retail bank interior inside the real architectural shell (Arched Entry Vestibule & Waiting Lounge, 4-Station Curved Walnut/Quartz Teller Line & Drive-Thru Teller Pod, Brushed-Steel Bank Vault w/ Circular Handwheel Door & Safe Deposit Boxes, 2 Glass-Front Advisor Offices, Community Loan Conference Room, Customer ADA Restroom, and Staff Breakroom).
