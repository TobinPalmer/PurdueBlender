# Rank 92: Kappa Kappa Gamma — Gamma Delta Chapter (`massing_house_301840871_5d1bc06`)

- **Official Building Name:** Kappa Kappa Gamma Sorority — Gamma Delta Chapter (`SOKKG`)
- **Street Address:** 325 Waldron Street, West Lafayette, IN 47906
- **Manifest Asset ID:** `massing_house_301840871_5d1bc06` (`kind = massing`, WORLD campus coordinates)
- **Scene / Collection:** `Building_massing_house_301840871_5d1bc06` / `Asset_massing_house_301840871_5d1bc06`
- **Purdue GIS Record:** FID 782 (`BLDG_ABBR = SOKKG`, `BUILDING_1 = 6958`, `OWNER = GREEK`, `ADDRESS = 325 Waldron St`)
- **Year Built:** 1935 (with two subsequent wing additions documented in *The Key*, 1959 & 2014)

## 1. Primary Ground-Truth Sources Archived (`audit/massing_house_301840871_5d1bc06/second_pass/sources/`)

All primary evidence is archived and SHA-256 indexed in `source_index.json`:

1. **`purdue_gis_fid782.json` & `kkg_footprint_geometry.json`** — Official Purdue GIS 12-vertex building polygon (`650.07 m²`, `24.04 m E–W × 39.17 m N–S`, cardinal axis rotation `0.11°`, world XY bounds `X = [-403.79, -379.75]`, `Y = [43.72, 82.89]`).
2. **`esri_z19_kkg_aerial.png` & `esri_z19_kkg_overlay.png`** — High-resolution zoom-19 leaf-off Esri World Imagery mosaic with labeled `V0..V11` footprint overlay confirming the U-shaped French courtyard footprint opening East onto Waldron St, 4 East & 4 West central-spine arched dormers, North & South mansard flat decks, limestone chimney, courtyard walkway, and adjacent parking/street geometry.
3. **`in2018_29951885_12_ndhm.tif` & `kkg_lidar_heights.json`** — Official 2018 Indiana 5-ft 3DEP LiDAR Normalized Digital Height Model (EPSG:2966 NAD83/Indiana West ftUS) sampled at 2 m spacing across all wings:
   - **2F Eave / Dentil Cornice:** `~7.0–7.3 m` above grade.
   - **Mansard Roof Top Deck (all 3 wings):** Central spine `10.8–11.0 m` (`p80 = 10.85 m`), North wing `10.8–11.0 m`, South wing `10.8–11.2 m` -> uniform **`10.90 m`** mansard deck!
   - **Chimney Peak:** `12.4 m` at `X = -397, Y = 72`.
   - Surrounding mature deciduous courtyard/corner trees reach `16.5–20.0 m`.
4. **`purdue_student_life_2017.jpg`** — Official Purdue Student Life photograph (`2017-06-12`, Flickr `34537866433`), documenting every signature exterior material and architectural motif:
   - Warm cream **Rostone / Indiana limestone ashlar stone block facade** with crisp horizontal & vertical joints.
   - **Kappa Blue (`#4A658E`) paneled/louvered shutters** flanking paired cream-framed multi-pane casement windows across 1F & 2F.
   - Continuous **cream limestone dentil eave cornice** beneath a steep **variegated blue-green / sage / slate-gray French slate mansard roof** with **arched limestone-trimmed dormers** (4 along central courtyard slope + corner mansard turret dormer on the North wing + dormers on projecting wings).
   - **Verdigris patina copper downspouts** with ornate square hopper leader heads flanking the courtyard entry bay.
   - **Carved rounded-arch limestone entrance portal** with dark **`ΚΚΓ`** Greek letters in the spandrel above the arch, black wrought-iron hanging lantern, Kappa-blue paneled front door, raised stoop, and black wrought-iron railings.
   - **Carved Indiana Limestone Lawn Monument Sign** in the East courtyard: twin mitered-cap limestone piers supporting a horizontal stone panel with a stepped center crest bearing the bronze **Kappa Golden Key**, calligraphic **`Kappa Kappa Gamma`**, and **`GAMMA DELTA CHAPTER`**.
5. **Archival Interior Documentation (*The Key of Kappa Kappa Gamma*, Feb 1937 Vol. 54 No. 1, Spring 1959 Vol. 76 No. 2, Summer 2014 Vol. 131 No. 2):**
   - **1F:** Green-slate formal entry hall & grand stair, formal living parlor w/ fireplace, formal chapter dining room, commercial sorority kitchen & pantry, wood-paneled study/library lounge, house director suite, and guest ADA powder room.
   - **2F:** Double-loaded chapter corridor, furnished 2-bed/4-bed sorority bedrooms, corner study/recruitment lounge, and multi-stall tiled sister bathroom/shower room.
   - **3F (Mansard Dormer Level):** Sloped-wall dormer sleeping dormitories & quiet chapter archive/study alcove.

## 2. Neighboring Manifest Clearance Verification

- West neighbor `massing_house_301840870_c45a5f4`: `X_max = -413.55 m` (**9.4 m clear** of KKG `X_min = -404.15 m`).
- South neighbor `massing_house_301840872_582df9d`: `Y_max = 29.91 m` (**13.4 m clear** of KKG `Y_min = 43.35 m`).
- All permanent saved site elements stay strictly within KKG's manifest XY bounds `X = [-404.15, -379.40]`, `Y = [43.35, 83.25]` with **0 neighbor collisions**.
