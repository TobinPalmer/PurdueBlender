# Rank 90 — Beta Sigma Psi Fraternity (Beta Chapter) (`massing_house_301841254_29ab02d`)

## 1. Identity & Manifest Contract
- **Building Name:** Beta Sigma Psi — Beta Chapter (National Lutheran Fraternity)
- **Address:** 525 University Street, West Lafayette, IN 47906
- **Asset ID:** `massing_house_301841254_29ab02d` (`kind = massing`, **WORLD campus coordinates**)
- **Blend Path:** `modular/buildings/massing_house_301841254_29ab02d.blend`
- **Scene:** `Building_massing_house_301841254_29ab02d`
- **Collection:** `Asset_massing_house_301841254_29ab02d`
- **Root Empty:** `AssetRoot_massing_house_301841254_29ab02d` at `(0.0, 0.0, 0.0)`
- **Purdue GIS Parcel / Footprint:** FID 793 (14-vertex L-plan footprint), exact WORLD bounds `X = [-297.9857, -276.4754]` (`21.51 m`), `Y = [278.3182, 301.3035]` (`22.99 m`), center `(-287.2305, 289.8108)` (`40.4300100° N, -86.9170867° W`), orthogonal axis rotation `THETA = -1.4275°`.
- **Neighbor Clearance:** Closest `manifest.json` neighbor is `59.0 m` away (`massing_house_301934128_95df24c`); site elements (brick retaining wall, NE curved walk, North parking apron) stay strictly inside the 525 University St. parcel (`X = [-303, -269]`, `Y = [274, 307]`).

## 2. Primary Ground-Truth Sources (22 SHA-256-Indexed Files in `sources/`)
- **GIS Footprint:** `purdue_gis_fid793_wgs84.json` + `bsp_footprint_world.json` (14 vertices).
- **Aerial & Leaf-Off Orthophoto:** `esri_z19_bsp.jpg`, `esri_z20_bsp.jpg`, `esri_z20_bsp_overlay.jpg`, `indiana_ortho_6in_bsp.jpg`, `indiana_ortho_6in_bsp_overlay.jpg`.
- **Surveyed 2018 5-ft 3DEP LiDAR NDHM (`in2018_29951885_12_ndhm.tif`):** `ndhm_heights_bsp_2018.json` & `ndhm_bsp_heatmap.png`:
  - All roof pixels (`n=7243`): `p25 = 7.45 m`, `p50 = 8.91 m`, `p75 = 9.62 m`, `p90 = 9.97 m`, `max = 11.09 m` (SE brick chimney top).
  - East portico flat terrace roof (`p25 = 7.02 m`, `p50 = 7.85 m`) stepping cleanly up to the 2.5-story main N-S & SE cross-gable ridges (`~10.35–10.50 m`) and brick chimney (`11.09 m`).
- **12 Multi-Angle Horizon-Leveled Google Street View Captures (`sv_01..06` wide + zoom):**
  - `sv_01_east_front_wide/zoom.jpg` (2023-07, East front from N. University St.): Classic 2.5-story Colonial Revival red-brick L-plan fraternity house! Projecting SE red-brick front gable w/ attic half-round lunette window, white scrolled **`Β / Σ / Ψ`** shield plaque centered between white-shuttered 2F windows, 3 tall columnar arborvitae flanking wide white-trimmed 1F windows, massive brick chimney w/ twin black flue caps; recessed NE **2-story full-height portico supported by 4 pairs of square white Tuscan columns**, bright **cardinal-red Georgian front door** inside white pilastered surround + brass lantern + vertical `525`, illuminated **gold/red Beta Sigma Psi Coat-of-Arms crest** centered on the portico wall, and 3 crisp white triangular-pedimented 3rd-floor roof dormers rising behind the portico cornice!
  - `sv_02_ne_corner_wide/zoom.jpg` (2023-07, NE corner): Curved low red-brick retaining wall wrapping the entire East & NE lawn, curved concrete front walk, **twin flagpole flying US + cardinal-red Beta Sigma Psi flags**, iconic **oversized bright-red wooden `ΒΣΨ / Beta Sig` front-lawn bench**, North brick gable end w/ twin attic windows & side entrance, and North asphalt parking lot.
  - `sv_03_se_corner_wide/zoom.jpg` (2023-07, SE oblique): South side red-brick elevation w/ projecting central bay, twin small white roof dormers, SW beige-stucco upper rear wing & mature SE deciduous shade tree.
  - `sv_04_north_6th_wide/zoom.jpg` & `sv_05_nw_alley_wide/zoom.jpg` (2017-08 / 2019-08): North & West alley elevations revealing all **5 crisp white gabled 3rd-floor roof dormers** along the West charcoal-slate roof slope, white-shuttered 1F/2F brick windows, North parking lot & bike racks.

## 3. Legacy Defects Corrected by Second Pass
- Legacy `House_301841254` had a leaked `Preview_Rigs` collection (camera + softbox light), wrong flat `9.0 m` peak, missing interior architecture, and missing iconic architectural details (paired Tuscan portico columns, cardinal-red front door, illuminated crest, `ΒΣΨ` gable plaque, 3+5+2 dormers, curved brick retaining wall, flagpole & giant red `Beta Sig` bench).
- Second pass delivers a clean, leak-free, quadruple-zero (`0` SAT, `0` blocked glazing) museum-grade 2.5-story Colonial Revival exterior + 3 fully furnished walkable interior levels (L1 Foyer, Great Room w/ log fireplace, Dining Hall, Commercial Kitchen, 1F ADA Restroom; L2 Study Library, 4 furnished 2-man bedrooms, multi-sink Brothers' Bath; L3 Dormered Chapter Room & Upper Lounge).
