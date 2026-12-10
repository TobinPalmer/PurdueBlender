# Life Science Plant and Soils Laboratory (`LSPS`) — Second-Pass Research

- **Manifest ID:** `life_science_plant_and_soils_laboratory`
- **Building Abbreviation / Address:** `LSPS` — 150 S. Russell Street (915 W. State St. mailing), West Lafayette, IN 47907
- **Built:** 1950 (Purdue GIS `BUILT = -615513600000 ms`)
- **Coordinate System:** `kind = detailed` (**LOCAL coordinates** around `(0, 0, 0)`, placed in master at `placement_origin_xy_m = [-426.819, -466.398]`), exact manifest `scene = Scene`, `collection = Asset_life_science_plant_and_soils_laboratory`.
- **Calibrated Footprint Frame:** 12-vertex cruciform Purdue GIS `FID 917` polygon rotated `ANG_DEG = -0.7708°`:
  - Main East–West Laboratory Bar: `s = [-30.83 .. +30.98]` (`61.81 m`), `d = [-12.91 .. +3.72]` (`16.63 m`)
  - North 2-Story Lilly Hall Connector Link (`V2..V5`): `s = [-3.00 .. +0.42]` (`3.42 m`), `d = [+3.66 .. +17.78]` (`14.12 m`)
  - South 1-Story Life Science Ranges Greenhouse Link (`V8..V11`): `s = [-3.66 .. +0.56]` (`4.22 m`), `d = [-17.79 .. -12.91]` (`4.88 m`)

## Major Ground-Truth Corrections Over Legacy 8.0/10 Asset
1. **True 2-Story Above-Grade Height (2018 5-ft Indiana 3DEP LiDAR `in2018_29951880_12_ndhm.tif` + Street View `sv_01`/`sv_02`):**
   - The legacy asset erroneously modeled LSPS as 4 stories above grade (`10.97–11.64 m` tall), misinterpreting Purdue GIS `NUM_LEVELS = 4` (which counts `SB + B + F01 + F02` = 2 below-grade + 2 above-grade!).
   - Surveyed 2018 3DEP LiDAR across `900` roof pixels confirms: **Main Bar roof `p50 = 7.63 m` (`p25=7.56, p75=7.71 m`)**, parapet `~7.85 m`, with **14 tall galvanized fume-hood exhaust stacks reaching `max = 10.61 m`**; **North Link `p50 = 8.42 m`**; **South Greenhouse Link `p50 = 3.61 m`** (1-story, NOT 4-story!).
2. **True 1950 Mid-Century Purdue Agricultural Lab Facades (`sv_01`, `sv_02`, `sv_04`):**
   - **West Main Entry (`sv_02`):** Classic warm Purdue red-brown brick w/ 4-bay symmetrical pale Indiana limestone window/door surrounds (2F: 3 silver double-hung windows + South mechanical louver vent; 1F: 3 windows + Bay #2 double light-gray glazed entry doors under black wall sconce, silver `LIFE SCIENCE PLANT AND SOILS LABORATORY` plaque, dark `PLANT & PEST DIAGNOSTIC LABORATORY` wall sign, concrete entry walk, 2 dark-green pad-mounted transformers w/ 6 bright safety-yellow bollards, red hydrant & gooseneck lamp pole).
   - **North & South Long Elevations (`sv_01`, `sv_04`):** Continuous 2-story mid-century horizontal aluminum ribbon window bands bounded by continuous pale Indiana limestone sill & lintel bands.
   - **Flat White TPO Roof (`gis_footprint_overlay.jpg`):** 14 tall light-gray cylindrical fume-hood exhaust stacks + 4 galvanized roof hatches/air-handler curbs matching exact 2023 6-inch Indiana orthophoto shadows.
3. **Authentic Multi-Floor Research Program (Purdue Agronomy / BTNY Facilities Reports):**
   - **Level 1:** West Entry Lobby, **Room 101 Plant & Pest Diagnostic Laboratory (PPDL)**, **15 forced-air sample dryers**, **4 soil grinding units w/ cyclone dust arresters**, East Soil Chemistry & Spectroscopy Lab w/ fume hoods, 4-wall subway-tiled 1F ADA Restroom, Center Stairwell, North Lilly Hall Connector & South Greenhouse Potting Connector.
   - **Level 2:** Plant Genetics & Molecular Biology Wet Lab, **4 Illuminated Conviron Plant Growth Chambers** w/ green maize/soybean seedlings, Agronomy Seminar/Conference Room, Faculty/Grad Research Offices, 2F Restroom & Lilly Hall 2F Skybridge.
   - **Basement (`B`):** Walk-in **1,163 sq ft Climate-Controlled Germplasm & Seed Storage Vault** (`10` galvanized seed-bin racks + refrigeration monitor) & Basement Mechanical Room.

## Archived Primary Sources (`21` SHA-256-indexed files in `sources/source_index.json`)
- `purdue_gis_lsps.json`, `lsps_frame.json` (12-vertex `FID 917` polygon & `-0.7708°` local frame)
- `esri_z19_lsps.jpg`, `indiana_2023_ortho_lsps.jpg`, `gis_footprint_overlay.jpg`
- `in2018_29951880_12_ndhm.tif`, `lidar_ndhm_heights.json`, `ndhm_lsps_heatmap.png`
- `gsv_panos_discovered.json` + 12 full-color 1200×800 Google Street View captures (`sv_01..06` wide & zoom)
