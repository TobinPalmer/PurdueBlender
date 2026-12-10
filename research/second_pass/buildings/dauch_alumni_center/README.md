# Rank 114: Dick and Sandy Dauch Alumni Center (`dauch_alumni_center`, `DAUC`)

## 1. Authoritative Identity & Manifest Contract
- **Official Name:** Dick and Sandy Dauch Alumni Center (Home of the Purdue for Life Foundation & Purdue Alumni Association)
- **Address:** 403 W. Wood Street (SW corner of S. Grant Street & W. Wood Street), West Lafayette, IN 47907
- **Completed / Occupied:** 2004 (67,000 sq ft; 3 above-grade stories + below-grade basement `B = -16 ft`)
- **Manifest Metadata (`modular/manifest.json`):**
  - `id`: `dauch_alumni_center`
  - `kind`: `detailed` (**LOCAL coordinates around `(0, 0, 0)`**, `placement_origin_xy_m = [241.19898675231826, -618.1852061961912]`)
  - `file`: `modular/buildings/dauch_alumni_center.blend`
  - `scene`: `Scene` (exact manifest scene name preserved!)
  - `collection`: `Asset_dauch_alumni_center`
  - `root_empty`: `AssetRoot_dauch_alumni_center` at `(0.0, 0.0, 0.0)`
- **Authoritative Footprint:** Purdue GIS `BuildingShapes` FID `71` (109-vertex polygon, `Shape__Area = 3,114 m²`, rotated `-1.744°` clockwise from cardinal axes; local span `X ∈ [-30.67, +29.73] m`, `Y ∈ [-19.69, +16.85] m`).
- **Nearest Manifest Neighbors:** Nearest distinct neighbor (`massing_house_970455230_bc2f9b8`) is **`27.45 m` East** across S. Grant St. (`0` collisions guaranteed).

## 2. Major Ground-Truth Corrections Over Legacy R3 (`8.45/10`)
1. **2018 5-ft Indiana 3DEP LiDAR NDHM (`in2018_30001880_12_ndhm.tif`, `831` roof pixels) Solves the Story/Height Conflict:**
   - Legacy R3 blindly extruded the entire 109-vertex GIS polygon uniformly to `14.40 m` + an invented `17.85 m` curved blob roof (`+5 m` error on the entire East Rotunda & SE Wing!).
   - Surveyed LiDAR proves a crisp **3-tier Contemporary Prairie-Collegiate massing**:
     - **East / NE Curved Rotunda & SE Wing (`u > +19.6 m` & SE bay):** **`9.35–9.70 m`** (2 stories + curved bullnose Indiana limestone cornice cap!).
     - **Main West / North 3-Story Brick Bar (`u ∈ [-29.8, +8.5 m]`):** **`13.55–13.85 m`** (3 stories + overhanging limestone cornice, plus 4 cylindrical rooftop mechanical AHU/exhaust units rising to **`15.57–15.94 m`**!).
     - **Soaring 3rd-Floor Cantilevered Glass Pavilion ("Great Hall Overlook", `u ∈ [+8.5, +19.6 m]`):** **`14.58–14.73 m`** (rectangular N–S glass clerestory pavilion hovering **`+5.0 m` ABOVE** the curved 9.7 m NE Rotunda, crowned by a deep cantilevered Prairie-style limestone-fascia roof with white coffered soffit — verified 1:1 in `sv_01`, `sv_02`, `esri_z20`, `dach_ndhm_heatmap.png`!).
     - **SW Corner Brick Stair/Elevator Tower (`u ∈ [-29.8, -20.0], v ∈ [-18.9, -11.5]`):** **`14.65 m`** (`p90 = 14.70 m`, rising `+0.8 m` above the West brick bar — verified 1:1 in `sv_08`!).
2. **True Photographic Facades (`sv_01..08`, 2026-03 Google Street View):**
   - **Ground-Floor Semi-Circular Brick Arcade (`sv_01`, `sv_04`, `sv_05`, `sv_07`):** Radiating red-brick arched windows along S. Grant St. (`6` arches), W. Wood St. & West Marsteller St. tied together by a continuous pale Indiana limestone impost/transom band.
   - **Signature Circular Oculus Transom Rings (`sv_05`, `sv_06`, `sv_08`):** Every 2F East Grant St. paired window (`6` bays), SE wrap-around corner glass bay, 3 South SE narrow slots, and the SW stair tower vertical slot is crowned by an iconic **champagne-silver circular oculus ring** inside the upper transom glazing!
   - **SE Horizontal Terracotta Louvered Frieze (`sv_06`):** Bold red-brown horizontal louvered mechanical screen frieze wrapping the SE corner parapet above the wrap-around oculus window.
   - **North & West 2-Story Recessed Glass Curtain Walls (`sv_04`, `sv_07`, `sv_08`):** Expansive 2F–3F champagne-silver anodized aluminum curtain walls recessed between variegated Purdue red-brown brick piers and smooth buff Indiana limestone jamb strips.
   - **Site & Landscape (`sv_01`, `sv_06`, `esri_z20`):** NE Grant & Wood corner curved brick/limestone monument wall (`DICK AND SANDY DAUCH ALUMNI CENTER`) + **3 dark-bronze ceremonial flagpoles (Purdue, US, Indiana)** + boxwood hedge + black campus lantern streetlamps; recessed South walled **Alumni Garden Courtyard** with gridded limestone pavers, boxwood parterres, 3 arched black iron garden arbors, SE raised brick garden terrace w/ iron railing, and South drop-off plaza.

## 3. Archived Primary Sources (`audit/dauch_alumni_center/second_pass/sources/source_index.json`)
- **16 SHA-256-indexed primary files:** `dach_gis_footprint.json`, `dach_baseline_shell.json`, `in2018_30001880_12_ndhm.tif`, `dach_lidar_stats.json`, `dach_ndhm_heatmap.png`, `esri_z19_context.jpg`, `esri_z20_dach.jpg`, `esri_z20_gis_overlay.jpg`, and 8 full ground-to-roof Google Street View captures (`sv_01_ne_grant_wood_hero.jpg`..`sv_08_sw_south_rear.jpg`).
