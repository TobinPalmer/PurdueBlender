# Primary Sources — R214 Alpha Omicron Pi (`massing_house_970455277_a3fb72a`)

- **Real Building:** Alpha Omicron Pi (`ΑΟΠ`), Phi Upsilon Chapter House, **242 S. Grant Street, West Lafayette, IN 47906**
- **Architect:** Krittenbrink Architecture (APC Rezone Case `Z-2618`, Alpha Omicron Pi PDRS)
- **Geospatial Location Conflict Resolved (`#219` / `#221`):**
  - Old master placement `(308.70, -719.97)` / OSM Way `970455277` (`40.420924, -86.910047`, `15.9 m × 19.5 m`) is **`238 S. Grant St`** (Sorola Properties private student apartments, visible immediately north of AOII in `krittenbrink_aoii_00` & `krittenbrink_aoii_02`).
  - True **242 S. Grant St** Alpha Omicron Pi chapter house sits **`33.6 m` south** at **Purdue GIS `FID 929`** (`BLDG_ABBR=PR88`, `ADDRESS='242 GRANT ST'`, `996.58 m²`, `18.7 m × 34.5 m`) / **OSM Way `970455222`** (`amenity=fraternity`, centroid `40.420614, -86.910074`, campus `XY=(307.5, -753.6)`).
  - Per coordinator direction (`#221`), the true 242 S. Grant St house is built in local coordinates (`local_coordinates: true`, centered at `(0, 0, 0)`, `Z=0` grade) inside `modular/buildings/massing_house_970455277_a3fb72a.blend` for master marker relocation to `(307.5, -753.6)`.

## Source Manifest (26 Primary Files)
1. **GIS / OSM / Elevation Data (5 files):**
   - `purdue_gis_FID929_242_grant.geojson` — Authoritative 17-vertex Purdue GIS footprint (`FID 929`, `ADDRESS='242 GRANT ST'`, `Shape__Area=996.58 m²`).
   - `purdue_gis_nearby.geojson` — Surrounding Purdue GIS buildings verifying context (`DAUC`, `SOSA`, `PR87`, `PR88`).
   - `osm_way_970455222_aoii_full.json` — OSM Way `970455222` (`amenity=fraternity`, true 242 S. Grant St building).
   - `osm_way_970455277_full.json` — OSM Way `970455277` (documents the mis-attributed 238 S. Grant St apartment footprint).
   - `usgs_epqs_ground_elev.json` — USGS EPQS 1 m DEM elevation (`183.78 m` NAVD88).
2. **High-Resolution Aerial Orthophotography (9 files):**
   - `esri_z20_242_grant.png` & `esri_z20_242_grant_fid929_overlay.png` — Esri World Imagery z20 centered on 242 S. Grant St with 17-vertex `FID 929` overlay.
   - `google_z20_242_grant.png` & `google_z20_242_grant_fid929_overlay.png` — Google Satellite z20 centered on 242 S. Grant St showing roof geometry, SE HVAC well, and East parking deck.
   - `esri_z19_aerial.png`, `esri_z19_aerial_osm_overlay.png`, `esri_z20_aerial.png`, `esri_z20_aerial_osm_overlay.png`, `google_z20_aerial.png`, `google_z20_aerial_osm_overlay.png`, `bing_z19_aerial.png` — Context & location-conflict verification aerials showing both 238 and 242 S. Grant St.
3. **Krittenbrink Architecture Official Project Photography (12 native `1381×790` photos from `krittenbrinkarchitecture.com/greek-living`):**
   - `krittenbrink_aoii_00_1-GRN7972-HDR-Dark-Pavement.jpg` — SW oblique exterior hero (S. Grant St & Harrison St corner: 6-column portico, brick triple-arch grand stair, rusticated limestone parking podium, white railings, SE brick mechanical wing).
   - `krittenbrink_aoii_01_3-GRN8025-HDR-Dark-Pavement.jpg` — Direct West S. Grant St frontal elevation (5-bay symmetrical facade, 6 columns `[1]-[2]-[2]-[1]`, red entry doors, triple-arch grade vestibule, 3D `ΑΟΠ`, twin brick cheek stairs, central white pediment).
   - `krittenbrink_aoii_02_4-GRN7999-HDR.jpg` — SE/East rear oblique showing submerged lower parking garage bays, upper surface parking deck, 4 East L1 French patio doors, 6-bay L2/L3 windows, SE & NE exterior deck stairs, and 238 S. Grant St immediately north.
   - `krittenbrink_aoii_03_5-DSC-5988.jpg` — North/NW outdoor terrace deck with brown woven wicker lounge seating, sun loungers, scored pavers, and white picket railing.
   - `krittenbrink_aoii_04_8-DSC-5789.jpg` — Level 1 Grand Foyer (diagonal Carrara marble w/ charcoal border inlay, white millwork antique-mirror screen, black console w/ `ΑΟΠ` letters, teal planter).
   - `krittenbrink_aoii_05_11-DSC-5740.jpg` — Level 1 Formal Dining Hall (white coffered ceiling w/ sky-blue recesses, gold drum chandeliers, round dark-espresso tables, teal leather chairs, 4 East French doors w/ patterned draperies).
   - `krittenbrink_aoii_06_13-DSC-5971.jpg` — White 15-lite sliding French pocket doors looking into the Deep-Teal Chapter Study & Lounge.
   - `krittenbrink_aoii_07_14-SC-5819.jpg` — Deep-Teal Chapter Study & Lounge (peacock-teal walls, white chair rail, coffered ceiling w/ brass cage lanterns, long espresso tables w/ teal chairs, 4 plaid club armchairs + ottoman on magenta Persian rug, framed Chapter Composite).
   - `krittenbrink_aoii_08_16-DSC-6060.jpg` — Residential Lounge & 4-Level Grand Staircase (grey L-sectional, round wood/iron coffee table, built-in white bookcase wall, walnut-and-iron scrolled grand staircase, red Jacqueminot rose art).
   - `krittenbrink_aoii_09_17-GRN7953-HDR.jpg` — Built-in 4-person Sorority Bunk Suite (white paneled built-in bunk beds w/ under-bed drawers & ladders, ochre diamond floor tile strip, wall-to-wall 4-seat study desk counter & navy chairs, tall white wardrobes).
   - `krittenbrink_aoii_10_19-GRN7944-HDR.jpg` — Signature Teal Hex-Tile Communal Bathroom (glossy seafoam-teal hex wall tile, wrap-around speckled quartz vanity w/ recessed rectangular porcelain sinks, brushed-nickel faucets, frameless mirrors, tiled walk-in showers w/ white curtains, frosted privacy stalls).
   - `krittenbrink_aoii_11_20-DSC-5917.jpg` — Chapter Mailroom & Coat Mudroom (built-in white sorority mail slots above shaker cabinets, Jacqueminot Red Rose artwork, Persian runner, triple-tier chrome coat-hook wall).
4. **Purdue AOII Official Chapter Photography (`purdue.alphaomicronpi.org`, 7 files):**
   - `aoii_official_01.jpg`–`aoii_official_07.jpg` — Close-up verification of russet-red brick, soldier-course bands, pale cream-limestone smooth columns & water-table plinth, black carriage lantern sconces, white porch railings, exposed-aggregate deck w/ trench drain, red painted `ALPHA OMICRON PI` porch bench, and interior wainscoting.
