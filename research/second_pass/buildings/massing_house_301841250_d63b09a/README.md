# Second-Pass Research & Architectural Specification: Sigma Phi Epsilon (Indiana Alpha)

- **Building ID:** `massing_house_301841250_d63b09a`
- **Rank:** 112 (PurdueMap Tobin Second-Pass Upgrade)
- **Address:** 690 Waldron Street, West Lafayette, IN 47906 (SE corner of Stadium Ave. & Waldron St.)
- **Manifest Contract:** `kind = massing` (WORLD campus coordinates), Scene `Building_massing_house_301841250_d63b09a`, Collection `Asset_massing_house_301841250_d63b09a`, Root `AssetRoot_massing_house_301841250_d63b09a` at `(0.0, 0.0, 0.0)`.
- **Authoritative Footprint:** Exact 21-vertex OSM way `301841250` (`X = [-330.626, -312.112]`, `Y = [376.470, 416.700]`, cardinal alignment).
- **Neighbor Clearances:**
  - **South (`massing_house_301841251_8a9a05b`, Acacia Fraternity):** Upgraded `.blend` ends at `Y_world = 371.795 m`; SigEp building starts at `Y = 376.470 m` (`4.68 m` separation), site lawn terminates strictly at `Y >= 375.50 m` (`3.7 m` clear).
  - **East (`massing_house_301841252_e4f8f05`, Pi Kappa Alpha):** Starts at `X = -286.14 m` (`> 25 m` clear across East alley/parking).

## Primary Ground-Truth Sources (`audit/massing_house_301841250_d63b09a/second_pass/sources/`)
1. **Aerial & Footprint Overlay:** `esri_z20_sigep_raw.jpg`, `esri_z20_sigep_overlay.jpg`, `esri_z19_sigep_context.jpg` (`V0..V20` verified <10 cm against roof edges).
2. **2018 Indiana 5-ft 3DEP LiDAR NDHM:** `lidar_2018_ndhm_sigep.json`, `ndhm_sigep_heatmap.png` (`Main_Ridge = 13.80 m`, `North_Ridge = 12.87 m`, `North_WestBay = 12.67 m`, `Center_WestGable = 10.90–12.30 m`, `East_Wing = 10.58 m`, `GreenSkylight_Ridge = 11.09 m`, `South_Tail = 11.16 m`, `North_Patio = 1.32 m`).
3. **360° Google Street View Survey (`gsv_01..06`, wide & zoom, upward pitch `-14°/-12°`):**
   - `gsv_01_nw_waldron_stadium_2023-07`: Terraced stone retaining wall, NW limestone `ΣΦΕ / SIGMA PHI EPSILON` monument sign, 3 flagpoles (US, Indiana, SigEp), North brick terrace wall w/ black iron fence & `ΣΦΕ` sign, tall North chimney, blue spruce & red clay-tile jerkinhead roof.
   - `gsv_02_west_waldron_n_2009-06` & `gsv_03_west_waldron_entry_2019-08`: Symmetrical West twin jerkinhead gables w/ cream stucco + dark-brown half-timbering & 4-window attic ribbons, central 6-pane shed dormer, recessed brick entry portico w/ diamond limestone medallions, stone ball finials, SigEp heart crest, US/SigEp angled flags & curving red-brick walkway.
   - `gsv_04_sw_waldron_s_2019-08`: South 3-story lighter-brick addition wing w/ red tile edges & standing-seam metal skylight roof, sand volleyball court w/ crimson poles on SW terraced lawn, flowering Eastern redbud tree.
   - `gsv_05_north_stadium_w_2023-07` & `gsv_06_north_stadium_e_2017-08`: North 1-story sunroom addition w/ 4 tall windows, 2F black iron rooftop balcony railing, massive central full-height brick chimney flanked by twin red-tile roof dormers, white-on-black `ΣΦΕ` sign, brick courtyard wall w/ limestone diamond plaques, and East alley elevation.

## Second-Pass Architectural Plan
- **Exterior:** Museum-grade 1:1 English Arts & Crafts / Tudor-Mission Revival brick manor matching `gsv_01..06`, `esri_z20`, and 2018 LiDAR, including corrugated terracotta-red clay-tile jerkinhead roofs, central 6-pane shed dormer, twin North dormers, massive North brick chimney, South standing-seam skylight ridge wing, West recessed brick entry portico (crest, limestone frieze, ball finials, flags), North 1F sunroom + 2F iron balcony + brick diamond-plaque terrace wall, curving red-brick walkway, NW limestone monument sign + 3 flagpoles, SW sand volleyball court w/ crimson poles & net, 3-tier stepped brown stone retaining wall, blue spruce, flowering redbud & branching oaks.
- **Interior (3 Full Drywall/Wood-Lined Floors, ZERO Raw Brick/Tile Indoors):**
  - **Level 1:** Grand Foyer & L1–L3 Oak/Iron Staircase, Great Hall Living Lounge (limestone fireplace w/ firewood/embers + Baby Grand Piano), North Sunroom Solarium, Formal Chapter Dining Hall (3 walnut tables, brass candelabras, Trophy Cabinet), Commercial Kitchen (6-burner range + full-height hood, stainless prep island, 5-wall hollow double sink), Balanced Man Study Library, and 1F 4-wall subway-tiled twin-basin ADA Restroom.
  - **Level 2:** Guarded Stairwell Gallery, Showcase Brothers' Double Suite (`690 Waldron`), South Skylight Atrium Study Mezzanine (directly beneath the peaked skylight!), 2F North & West balcony doors, and 2F Multi-Stall Community Bath.
  - **Level 3:** Plaster-lined Dormer Chapter & Recreation Loft (sculpted billiard table, overhead brass lamp, mahogany chapter lectern, `ΣΦΕ` banner & lounge) plus North & South attic dormer bedrooms.
