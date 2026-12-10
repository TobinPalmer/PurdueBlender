# Rank 86: Sigma Pi Fraternity — Eta Chapter (`massing_house_301836568_0fbca0e`)

- **Address:** 130 N. Russell Street, West Lafayette, IN 47906 (SE corner of N. Russell St. & W. 4th St.)
- **Chapter:** Eta Chapter of Sigma Pi Fraternity (founded 1912; longest continuously chartered Sigma Pi chapter nationally)
- **Manifest Contract:** `kind = massing` (WORLD campus coordinates), `scene = Building_massing_house_301836568_0fbca0e`, `collection = Asset_massing_house_301836568_0fbca0e`, `root = AssetRoot_massing_house_301836568_0fbca0e` at `(0, 0, 0)`.
- **GIS Footprint:** Purdue GIS `FID 776` (36 vertices), exact WORLD bounds `X = [-439.161, -419.635]` (`19.53 m`), `Y = [-179.706, -146.539]` (`33.17 m`), dominant orthogonal orientation `THETA_DEG = +0.2708°` about `ORIGIN = (-429.3981, -163.1224)`.
- **LiDAR Heights (2018 Indiana 5-ft 3DEP NDHM `in2018_29951885_12_ndhm.tif`):**
  - Raised fieldstone terrace deck: `Z ≈ 1.15 m`
  - 1F dark brick lower facade top / 2F timber rail: `Z ≈ 4.05 m`
  - NE 1-story flat-roof brick kitchen addition (`v = +4.3..+9.4, u = +0.5..+7.2`): `Z ≈ 4.1–4.4 m`
  - Main roof eave line: `Z ≈ 9.35 m`
  - Central recessed flat dark membrane roof well: `Z ≈ 12.0–12.1 m`
  - Steep cross-gabled ridges (North gable, East wing gables, SW brick catslide gable): `Z = 12.4–12.9 m`
  - Battered fieldstone-and-brick NE fireplace chimney: `Z ≈ 12.6 m`

## Major Ground-Truth Corrections vs. Legacy `8.1/10` Asset
1. **True Main Front Facade Faces WEST onto N. Russell St. (Not East):** The legacy model placed `SigmaPi_Estimated_Main_Entry` on the East back parking lot. Fresh 2023–2026 Google Street View (`gsv_01..08`) and 2004 Eta Data photographs prove the primary entrance is on the **West Russell St. facade** under a dramatic sweeping asymmetric **all-brick catslide gable** crowned by the illuminated gold-and-red **Sigma Pi Greek Cross Badge**, paired with a secondary steep timber-gabled West entry bearing the white Sigma Pi coat-of-arms shield and an open recessed **NW brick veranda/porch**.
2. **True Architectural Articulation:**
   - Rustic **fieldstone rubble terrace wall** (`Z = 0..1.18 m`) with dual concrete front steps & sloped cheek walls, black iron SW terrace railing, and the signature purple-and-gold **`ΣΠ` wooden bench** on the NW corner deck (`gsv_02`, `gsv_05`).
   - Deep **chocolate-mahogany clinker brick** 1F across all elevations AND rising **full-height to the 12.8 m ridge on the SW brick catslide wing** (`gsv_01`, `gsv_03`, `gsv_08`).
   - Warm **cream/off-white roughcast stucco** upper stories (`2F` & `3F`) articulated with bold **dark espresso-brown half-timbering** (vertical stiles, horizontal beam rails, **X-braced `XX` spandrel panels beneath every 2F window**, and gable truss collar-ties).
   - Crisp **steep charcoal-shingle multi-gabled roof** with **4 West front gable dormers**, **twin South dormers**, **SE glass sunroom skylight** (`esri_z20_overlay.jpg`), **1-story NE brick kitchen wing**, **battered NE fieldstone-and-brick fireplace chimney**, and central recessed flat roof well (replacing the legacy lumpy interpolated LiDAR blob).
   - Ground-truth site context: **North sand volleyball court** along W. 4th St. (`gsv_02`, `gsv_05`), NW brick-and-limestone **`ΣΠ • ETA CHAPTER • FOUNDED 1912` monument sign + flagpole** (`gsv_05`), West lawn & dual concrete walkways, East/South chapter parking lot (strictly `> 8 m` clear of all manifest neighbors), and SW basketball hoop (`gsv_08`).

## Archived Primary Sources (`audit/massing_house_301836568_0fbca0e/second_pass/sources/`)
19 SHA-256-indexed primary sources in `source_index.json`:
- `purdue_gis_fid776.json` & `sigma_pi_geometry_lidar_summary.json`
- `in2018_29951885_12_ndhm.tif` (2018 5-ft Indiana 3DEP LiDAR NDHM)
- `esri_z19_context.jpg`, `esri_z19_overlay.jpg`, `esri_z20_tight.jpg`, `esri_z20_overlay.jpg`, `indiana_current_aerial_sigma_pi_3857.jpg`
- `gsv_01..09_*.jpg` (9 multi-angle 2019–2026 Google Street View captures covering West Russell St., North 4th St., NE alley/parking, and South approaches)
- `eta_data_2004_page1_house_photo.png` & `eta_data_2004_page6_house_photo.png`
