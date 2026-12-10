# Second-Pass Research Dossier — Rank 108: Pi Kappa Alpha (`massing_house_301841252_e4f8f05`)

## 1. Identity & Manifest Contract
- **Official Name:** Pi Kappa Alpha — Beta Phi Chapter ("PIKE")
- **Purdue Code / GIS:** `SOPKA` | Purdue GIS `FID 790` (`OWNER = GREEK`) | OSM Way `301841252`
- **Address:** 629 N. University St., West Lafayette, IN 47906 (SW corner of Stadium Ave. & N. University St., directly west of Stadium Mall / Neil Armstrong Hall)
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `massing_house_301841252_e4f8f05`
  - `kind`: `massing` (**WORLD campus coordinates**, identity placement, `AssetRoot_massing_house_301841252_e4f8f05` at `(0, 0, 0)`)
  - `file`: `modular/buildings/massing_house_301841252_e4f8f05.blend`
  - `scene`: `Building_massing_house_301841252_e4f8f05`
  - `collection`: `Asset_massing_house_301841252_e4f8f05`
  - Manifest `bounds_world_m`: `X = [-286.144, -269.294]`, `Y = [382.114, 425.201]`, `Z = [-0.220, 11.548]` (expanded cleanly to LiDAR-measured `Z_max = 13.05 m` rooftop chimney; nearest manifest neighbor is `25.76 m` West across the parking lot/alley -> `0` neighbor collisions).
- **Chapter Heritage:** Originated as the Emanon Club; chartered April 12, 1922 as Beta Phi Chapter of Pi Kappa Alpha. Previous houses stood at 175 Littleton St. and 149 Andrew Place; the current 80-man Georgian Revival chapter house at 629 N. University St. was built c. 1964–1965 (documented in March 1965 *Shield & Diamond*) and renovated in 2023. Colors: Garnet (`#7B1E26`) & Old Gold (`#C8A23C`), Greek letters `Π Κ Α`, motto `Φ Φ Κ Α`, Smythe Award chapter excellence recipient.

## 2. Primary Sources Archived (`audit/massing_house_301841252_e4f8f05/second_pass/sources/`)
1. **`purdue_gis_fid790.json` & `pike_footprint_geometry.json`:** Authoritative 12-vertex stepped polygon (`V0..V11`, `area = 537.7 m²`, `X = -285.870..-271.583 m`, `Y = 382.366..424.922 m`, `42.55 m` N–S × `11.62–14.20 m` E–W).
2. **`osm_way_301841252.json`:** Independent footprint & address (`629`) corroboration (`Hausdorff = 0.446 m`).
3. **`pike_chapter_house_2023.jpg`:** High-resolution official 2023 East (University St.) facade photograph from `pikapurdue.org`, establishing the exact 11-bay Georgian Revival composition, flat continuous central/intermediate red-brick facade behind the 4 colossal white Tuscan columns, 32 white-shuttered double-hung windows (`2 | 2 | [1-D-1 / 3 / 3] | 2 | 2`), white triangular pediment w/ horizontal lap siding & crisp charcoal-black `PI KAPPA ALPHA` frieze lettering, gold `Π Κ Α` wall letters & crest shield, triangular door hood w/ twin black carriage lanterns, red-brick-bordered concrete front terrace plaza w/ inlaid brick `Π Κ Α` letters, wooden picnic benches, and trimmed boxwood & ornamental crabapple foundation landscaping.
4. **`esri_z19_aerial.jpg` & `esri_z19_gis_overlay.jpg`:** Leaf-off z19 orthophoto proving the true standing-seam light-gray metal roof geometry (continuous N–S ridge stepping down slightly at the narrower outer wings, **gabled North & South ends** evidenced by the sharp triangular North shadow, projecting central East portico gable intersecting the main slope, West-edge brick exhaust stack, 2 small plumbing vents, wide East front patio & West asphalt parking lot).
5. **`in2018_29951885_12_ndhm.tif` & `pike_lidar_heights.json`:** 2018 5-ft 3DEP Indiana LiDAR NDHM (`231` building pixels inside FID 790) providing **exact measured vertical geometry** (eliminating first-pass height guesswork):
   - **Wall eaves:** `9.55 – 9.85 m` -> modeled at **`Z_EAVE = 9.65 m`** (raised brick base `0.00..0.45 m` + 3 full stories: `1F = 0.45..3.45 m`, `2F = 3.65..6.45 m`, `3F = 6.65..9.40 m`).
   - **Central/Intermediate main N–S ridge:** `12.1 – 12.3 m` -> modeled at **`Z_RIDGE_MAIN = 12.25 m`**.
   - **Narrower outer North & South wing ridges (gabled ends):** `11.6 – 11.9 m` -> modeled at **`Z_RIDGE_WING = 11.85 m`**.
   - **Central East portico gable peak:** `11.6 – 11.7 m` -> modeled at **`Z_PORTICO_PEAK = 11.70 m`**.
   - **West-edge mechanical/kitchen exhaust brick chimney:** `12.9 – 13.1 m` -> modeled at **`Z_CHIMNEY_TOP = 13.05 m`**.

## 3. Key Architectural Corrections Over First-Pass Model
- **Flat Brick Wall Behind Portico:** `pike_chapter_house_2023.jpg` + `esri_z19_gis_overlay.jpg` show that `V4..V5` (`X = -271.60`) is the outer edge of the 4-column portico, while the brick front wall behind the columns runs continuously flush with the intermediate wings (`X = -272.95`), stepping back `-1.23 m` only at the outer North & South wings (`X = -274.18`).
- **Complete 11-Bay Window Schedule (`32` East windows vs. `22` in first-pass):** Restores BOTH the 2nd bay on both intermediate wings AND the centered 2F/3F windows between the inner portico columns (`2 | 2 | 3 | 2 | 2` on 2F & 3F; `2 | 2 | 1-Door-1 | 2 | 2` on 1F).
- **LiDAR-Measured Heights & Gabled Standing-Seam Roof:** Replaces the under-height `9.10 m / 10.75 m` hipped estimate with LiDAR-verified `9.65 m` eave, `12.25 m` central ridge, `11.85 m` outer wing gable ridges, `11.70 m` portico gable peak, and `13.05 m` West brick exhaust stack.
- **Authentic Portico Ornament & Front Plaza:** Dark charcoal-black serif `PI KAPPA ALPHA` frieze lettering (not red), horizontal white siding pediment tympanum, centered 3D gold `Π Κ Α` letters & `Φ Φ Κ Α` crest shield, classical gabled door hood w/ twin lanterns, brick-bordered concrete front terrace w/ inlaid `Π Κ Α` pavement, twin wooden benches, and organic branching foundation shrubs/trees.
- **Complete 3-Floor Furnished Fraternity Interior:** Adds 3 fully partitioned, populated, watertight floors (~1,575 m²) with single-sheet Backfacing exterior glazing (`0` blocked windows, `0/0` SAT overlaps, invisible Cycles AREA lights, packed RGBA textures).
