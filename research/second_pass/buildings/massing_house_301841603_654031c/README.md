# Rank 209: Alpha Sigma Phi — Alpha Pi Chapter (`massing_house_301841603_654031c`)

## 1. Identity, Manifest Contract & Coordinate Lock
- **Official Building Name:** Alpha Sigma Phi Fraternity — Alpha Pi Chapter (`SOASF`)
- **Street Address:** 951 David Ross Road, West Lafayette, IN 47906
- **Chapter History:** Alpha Pi Chapter chartered at Purdue University in October 1939; current mid-century modern 80-man chapter house at 951 David Ross Road occupied **September 4, 1966** (confirmed via chapter history PDF and *The Tomahawk* 1976/1979/1992 archives).
- **Manifest Metadata (`modular/manifest.json`):**
  - `id`: `massing_house_301841603_654031c`
  - `kind`: **`detailed`** (**LOCAL coordinates** centered near `(0, 0, 0)`)
  - `file`: `modular/buildings/massing_house_301841603_654031c.blend`
  - `scene`: `Building_massing_house_301841603_654031c`
  - `collection`: `Asset_massing_house_301841603_654031c`
  - `root`: Empty `AssetRoot_massing_house_301841603_654031c` at `(0, 0, 0)`
  - `placement_origin_xy_m`: `[-1021.3538818359375, 852.5899047851562]`
  - `local_bounds_m` (baseline shell): `X = [-14.4105, 17.2584]`, `Y = [-22.3163, 21.8093]`, `Z = [-0.030, 10.440]`
- **Authoritative Purdue GIS Footprint (`BuildingShapesZip4`, `BLDG_ABBR = 'SOASF'`, FID 763):**
  - Exact 8-vertex orthogonal L-shaped ring rotated **`THETA = +48.75°`** (`0.850848 rad`) in local XY (`<= 0.004 m` orthogonal edge alignment across all 8 segments!):
    - `V0 = (+0.860, +1.620)` (inner West courtyard re-entrant corner)
    - `V1 = (+0.856, +18.904)` (NW Wing West end)
    - `V2 = (+12.301, +18.901)` (North corner)
    - `V3 = (+12.307, -11.225)` (East corner)
    - `V4 = (+0.725, -11.229)` (SE step-out corner of NW/NE Wing)
    - `V5 = (+0.722, -9.989)` (SE `1.24 m` step-in to front facade)
    - `V6 = (-20.710, -9.990)` (South corner facing David Ross Rd / SW drive)
    - `V7 = (-20.711, +1.620)` (SW Wing West end)
  - **Wing Dimensions:**
    - **NE/NW Long Wing (along `V`):** `U = [+0.86, +12.30]` (`11.44 m` wide) × `V = [-11.23, +18.90]` (`30.13 m` long).
    - **SW Front Wing (along `U`):** `U = [-20.71, +0.86]` (`21.57 m` projecting SW) × `V = [-9.99, +1.62]` (`11.61 m` wide).

## 2. Primary Sources Archived (30 SHA-256-Indexed Files)
All primary sources are archived in `audit/massing_house_301841603_654031c/second_pass/sources/` (`source_index.json`):
1. **Purdue GIS (`purdue_gis_soasf_wgs84.json`, `asp_footprint_local.json`):** Exact 8-vertex L-shaped ring and local/UV transformation locked to `placement_origin_xy_m`.
2. **High-Resolution Aerials (`esri_z19_asp.jpg`, `esri_z20_asp.jpg`, `esri_z20_asp_gis_overlay.jpg`, `indiana_ortho_6in_asp.jpg`, `indiana_ortho_6in_asp_overlay.jpg`):** Leaf-off 6-inch Indiana IGIO 2023 orthophoto and Esri z20 mosaic clearly resolving the **low-slope dark-charcoal pitched gabled L-shaped shingle roof**, continuous ridge lines meeting at a 90° corner valley, **NW-slope brick fireplace chimney**, front SE stone terrace & red `AlphaSig` sign, SW/West resident parking lot, NE driveway, and monument sign on the SE lawn.
3. **2018 Indiana 5-ft 3DEP LiDAR NDHM (`ndhm_asp_heatmap.png`, `ndhm_heights_asp_2018.json`, tile `in2018_29951885_12_ndhm.tif`):** Confirms 3-story envelope (`p10 = 9.48 m` eaves, `p50 = 10.40 m` mid-slope, `p75 = 11.14 m` ridge crest).
4. **20 Multi-Angle Google Street View Captures (`sv_01..10_wide/zoom.jpg`, `gsv_metadata.json`, August 2019 leaf-off/clear sightlines directly on David Ross Rd at `54.9 m`):**
   - Resolves EVERY legacy `8.2/10` architectural uncertainty!
   - Confirms **3 full stories** (not a 1-story flat-roof box!), **warm Purdue reddish-brown running-bond brick**, **6 bold vertical full-height dark-bronze/charcoal window-and-spandrel ribbons** along the SE front facade (`sv_02`, `sv_03`, `sv_04`) and **7 matching vertical window ribbons** along the NE flank (`sv_05`, `sv_06`), **prominent solid blind brick SE end gable (`V3..V4`)** with zero windows (`sv_04`, `sv_05`), **crisp cantilevered horizontal white/pale-concrete eyebrow canopy** wrapping across L1 on the SE facade & SW corner (`Z ≈ 3.30 m`), **coursed Indiana limestone front patio retaining wall** (`Z ≈ 1.30 m`) supporting the signature **Cardinal-Red `"AlphaSig"` patio display** & benches, **carved limestone `Α Σ Φ / ALPHA SIGMA PHI / 951` lawn monument sign** flanked by boxwoods, and tall silver flagpole beside the SW driveway (`sv_02`).

## 3. Second-Pass Exterior & Interior Architectural Plan
- **Exterior (1:1 Match to `sv_01..06` & `indiana_ortho_6in_asp_overlay.jpg`):**
  - Replace the legacy flat-parapet box with the authentic 1966 Mid-Century Modern 3-story L-shaped house: warm Purdue reddish-brown running-bond brick, recessed dark-bronze vertical 3-story window-and-spandrel ribbons (single-sheet Backfacing clear glazing + double-sided acid-etched frosted privacy glass on stacked restrooms; subtle room AC units in L2/L3 bays matching `sv_02`/`sv_04`), bold cantilevered pale-concrete eyebrow overhang across the SE front & SW corner, solid blind brick `V3..V4` SE end gable, watertight low-slope dark-charcoal gabled shingle roof (`eave = 9.35 m`, `ridge = 11.10 m`), brick fireplace chimney w/ limestone cap on the NW slope of the SW wing, coursed limestone SE terrace retaining wall w/ Cardinal-Red `"AlphaSig"` display & benches, limestone `Α Σ Φ • 951` lawn monument sign, silver flagpole, compact SW/NE asphalt driveways & rear parking court, lush multi-frond boxwoods, and branched deciduous campus trees.
- **Complete Walkable 3-Story Interiors (12 Showcase Views + 3 Orthographic Plans):**
  - **Level 1 (`Z = 0.00..3.10 m`):** Entry Foyer w/ illuminated 1979 Alpha Pi Trophy Case & Chapter Composite wall + oak switchback staircase; Cardinal-Red & Stone-Gray Fireplace Social Lounge (brick hearth under real chimney, Phoenix Coat of Arms, plush leather sofas, upright piano w/ sheet music); Billiards & Rec Lounge (Cardinal-Red pool table, Mackey Arena TV, dartboard); 36-seat Grand Chapter Dining Hall w/ buffet servery & Purdue campus prints; Commercial Fraternity Kitchen (6-burner range, hood, fridge, articulated shaker island, perimeter counter); Academic Study Library (`ALPHA PI ACADEMIC EXCELLENCE CENTER` board, curved emerald-glass bankers lamps, Brightspace laptops); and 4-wall subway-tiled 1F Guest/Ladies' ADA Restroom (frosted glazing, double-sink recessed porcelain vanity, wide-open ADA stall).
  - **Level 2 & Level 3 (`Z = 3.10..6.20 m` & `6.20..9.30 m`):** Double-loaded residential corridors (`1979` hallway homage w/ cardinal runner & bulletin board), 20+ furnished member bedroom suites end-to-end across L2 & L3, magazine-grade L2 Communal Bathroom & Walk-in Shower (frosted glazing, 3-sink recessed vanity, stainless towel/waste, open ADA stall), and L3 Executive Chapter / Ritual Room (`Α Σ Φ • TO BETTER THE MAN` banner, draped ceremonial flags on brass finial poles, articulated crest lectern, neat seating rows).
