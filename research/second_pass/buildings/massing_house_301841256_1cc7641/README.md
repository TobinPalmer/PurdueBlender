# Rank 215: Delta Upsilon Fraternity — Purdue Chapter (`massing_house_301841256_1cc7641`)

## 1. Ground-Truth Identity & Manifest Contract
- **Official Building:** Delta Upsilon Fraternity — Purdue Chapter (Founded 1914; reinstalled & renovated 2023)
- **Address:** 1300 W. Stadium Avenue, West Lafayette, IN 47906
- **Purdue GIS Record:** `FID 751`, `BLDG_ABBR = SODU`, `BUILDING_N = Delta Upsilon`, `OWNER = GREEK`, `ADDRESS = 1300 Stadium`
- **OSM Way:** `301841256`
- **Manifest Contract (`modular/manifest.json`):**
  - `id`: `massing_house_301841256_1cc7641`
  - `kind`: **`detailed`** (**LOCAL coordinates around `(0, 0, 0)`**, zero rotation — master scene translates via `placement_origin_xy_m = [-1057.421769, 496.563548]`)
  - `file`: `modular/buildings/massing_house_301841256_1cc7641.blend`
  - `scene`: `Building_massing_house_301841256_1cc7641`
  - `collection`: `Asset_massing_house_301841256_1cc7641`
  - `root`: `AssetRoot_massing_house_301841256_1cc7641` at `(0.0, 0.0, 0.0)`

## 2. Calibrated Footprint & 2018 3DEP LiDAR Heights
Exact 9-vertex CCW V-shaped / boomerang Purdue GIS `FID 751` footprint (`543.78 m²` / `~5,853 sq ft` per floor, `~17,500 sq ft` across 3 full stories) in local coordinates (`X = East`, `Y = North`, origin `[-1057.421769, 496.563548]`):
- `V0 = (-24.293, -0.825)` -> `V1 = (-20.241, -11.305)` (`11.24 m`, West Gable Chimney End)
- `V1 -> V2 = (1.954, -2.258)` (`23.97 m`, angle `+22.18°`, West Wing South Front Facade)
- `V2 -> V3 = (2.636, -5.954)` -> `V4 = (6.612, -5.485)` -> `V5 = (5.897, -1.543)` (`4.0 m × 4.0 m`, Projecting South Central Gabled Entry Pavilion)
- `V5 -> V6 = (19.501, -8.087)` (`15.10 m`, angle `-25.69°`, East Wing South Front Facade)
- `V6 -> V7 = (24.056, 2.369)` (`11.41 m`, East Gable Chimney End)
- `V7 -> V8 = (5.060, 10.620)` (`20.71 m`, angle `156.52°`, East Wing North Rear Facade)
- `V8 -> V0 = (-24.293, -0.825)` (`31.51 m`, angle `-158.70°`, West Wing North Rear Facade)

**2018 Indiana 5-ft 3DEP LiDAR NDHM (`in2018_29951885_12_ndhm.tif`):**
- `all_inside_m`: `p10 = 8.88 m`, `p50 = 11.61 m`, `p90 = 12.98 m`, `p95 = 13.12 m`, `max = 14.95 m`
- `west_wing_m`: `p90 = 13.10 m`, `max = 14.95 m` (West end chimney stack!)
- `east_wing_m`: `p90 = 12.30 m`, `max = 13.33 m` (East end chimney stack!)
- `entry_pavilion_m`: `p25 = 6.57 m` (front porch gable peak ~`6.85 m`), `p90 = 13.27 m` (tall rear apex roof behind!)
- **Calibrated Building Datums:**
  - Split-face stone plinth: `Z = 0.00..0.92 m`
  - Level 1 floor: `0.14 m`, Level 1 ceiling / Level 2 floor: `3.45 / 3.58 m`
  - Level 2 ceiling / Level 3 floor: `6.55 / 6.68 m`
  - Main roof eave: `9.65 m`; Main boomerang ridge & front/rear cross-gable peaks: `13.05 m`
  - Projecting South entry porch gable: eave `4.65 m`, ridge peak `6.85 m`
  - Twin West & East end-wall full-height brick chimneys: `14.55 m`

## 3. Verified Exterior Architecture (`gsv_01..06`, `official_du_house_2023.jpg`, `gis_footprint_overlay_z20.jpg`)
- **Postmodern Gothic/Tudor Chevron Brick Mansion:**
  - Warm variegated red-brown running-bond brick divided by **tall full-height vertical pale buff/tan brick & limestone pilasters** (`#C2AD94`) and crowned by **textured buff/tan triangular gable tympanums**.
  - **Signature Deep Burgundy-Crimson Trim (`#6C2428`):** Raking gable cornices, roof eaves, fascia boards, mini-gable eyebrows over recessed 3F windows, and vertical rainwater downspouts.
  - **Signature Delta Upsilon Royal Blue (`#184EA8`):** Tall narrow portrait `1-over-1` double-hung window sashes & frames, giant raised 3D **`Δ Υ`** letters mounted in the Center-Left front gable peak (`gsv_01_zoom`), vaulted entry portal mullions & sidelights, West end service door (`gsv_05_zoom`), entry stair handrails, and front-lawn photo bleachers.
  - **Front Three-Gable Rhythm (South):**
    1. **West Outer Front Gable** (3 window bays, pale buff gable tympanum & vertical pilasters).
    2. **Recessed West-Center Connector** (3 window bays w/ burgundy pitched eyebrow gablets at 3F).
    3. **Center-Left Signature Gable** (3 window bays + giant raised Royal-Blue **`Δ Υ`** letters in peak + tall silver flagpole flying the American Flag directly in front).
    4. **Projecting Pointed-Arch Gothic-Gable Entry Porch (`V2-V3-V4-V5`):** Buff-stone piers & pointed gable arch opening, vaulted royal-blue glass transom/sidelights framing the 6-panel warm oak door, white `1300` address plaque, 6 concrete porch steps w/ royal-blue steel rails, and straight front sidewalk descending via 7 steps w/ black handrail to W Stadium Ave.
    5. **East-Wing Signature Front Gable:** 3 window bays featuring the projecting **2F cantilevered Royal-Blue Oriel/Bay Window** supported on a burgundy-crimson corbel base directly above glazed royal-blue French double doors on 1F (`gsv_01_wide`, `gsv_03`).
  - **Twin End-Wall Full-Height Brick Chimneys (`V0-V1` West & `V6-V7` East):** Stepped red-brick chimneys rising dead-center up both gable ends to `14.55 m`, flanked by vertical limestone inlay accents, 2F blue windows, West royal-blue service door & bike rack + asphalt driveway (`gsv_05_zoom`), and East SE HVAC condenser pad (`gsv_02`, `gsv_04`).
  - **North Rear Facade & Site (`gis_footprint_overlay_z20.jpg`, `esri_z19`):** 4 pitched cross-gables along the North facade matching the aerial shadow silhouette, North rear exit walk leading to the North paved parking lot, NE sand beach-volleyball court with poles & net, West curving driveway, evergreen foundation hedges, branching deciduous trees, **Red-Brick & Limestone Monument Sign (`ΔΥ / Delta Upsilon / Established 1914`)** w/ uplight, and **Iconic Royal-Blue 3-Tier Wooden Photo Bleachers (`DELTA U` + Gold/White `ΔΥ` Crest)**!

## 4. Coherent 3-Story Walkable Interior Program (Delta Upsilon Chapter House — Renovated 2023)
Because no public floorplan is published, the interior program follows real Purdue chapter-house functional zoning aligned strictly to all exterior windows, gables, entry doors, and twin end chimneys (`0` blocked glazing, `0` exterior pokes, `0/0` SAT):
- **Level 1 (Main Social, Dining & Brotherhood Floor — `Z = 0.14..3.45 m`):**
  1. **Grand Entry Vestibule & Central Chevron Foyer (`V2-V3-V4-V5` & central hub):** Vaulted glass entry portal opening into dark-walnut & marble foyer, curved/switchback oak main staircase rising to F2/F3, framed **Delta Upsilon Coat of Arms (`Dikaia Upotheke — Justice, Our Foundation`)**, **Purdue Chapter Composite (Est. 1914)**, and brass chandelier.
  2. **West Wing Formal Fireplace Parlor / Great Room (anchored to West Chimney `V0-V1`!):** Full red-brick & Indiana limestone fireplace directly aligned to the exterior West chimney stack (charred oak logs on wrought-iron grate, glowing embers, mesh spark screen, framed `ΔΥ 1914` heraldic crest), royal-blue & cognac rolled-arm Chesterfield sofas on navy/gold rug, upright mahogany piano w/ printed `HAIL PURDUE!` sheet music, walnut side tables/lamps & twin brass chandeliers.
  3. **East Wing Formal Chapter Dining Hall (anchored to East Chimney `V6-V7` & French Patio Doors!):** East brick hearth aligned to the East chimney stack, 4 solid-oak 8-seat banquet tables w/ curved royal-blue/oak chairs, porcelain plates & gold candleholders, walnut buffet servery, framed Purdue Bell Tower art & recessed ceiling troffers.
  4. **North-West Commercial Fraternity Kitchen (adjacent to West service door!):** Terracotta quarry tile floor, 4-wall white subway tile, 6-burner stainless commercial range w/ hood, double-door stainless cooler, 3-bay stainless sink w/ gooseneck pre-rinse sprayer, central stainless prep island w/ hanging wrought-iron pot rack & 3D copper/steel pans.
  5. **North-Center Brotherhood Rec & Billiards Lounge + 1F Tiled ADA Restroom:** Green-felt billiard table w/ 3D spherical balls, cues, 3-shade navy/gold pendant, Mackey Arena game-day TV & leather sofa; watertight 4-wall subway-tiled 1F ADA Restroom w/ double-sided frosted privacy window, hollow porcelain vanity sink, framed mirror, linear LED vanity light, brushed-stainless towel dispenser & open-chute waste bin, and wide-open pilastered ADA stall exposing sculpted porcelain toilet, flushometer & dual chrome ADA grab bars.
- **Level 2 (Academic Study, Bay-Window Lounge & Residential Suites — `Z = 3.58..6.55 m`):**
  - Central V-shaped chevron corridor w/ royal-blue/white chair rail, walnut plank flooring, framed Purdue prints & brass ceiling drum fixtures.
  - **2F East Bay-Window Chapter Library & Study Room** (incorporating the signature projecting 2F Royal-Blue Bay Window!): Built-in window banquette w/ navy/gold pillows, walnut collaborative study tables w/ Brightspace UI laptops, stepped-brass deep-emerald glass bankers lamps, stocked floor-to-ceiling walnut bookcases & `DELTA UPSILON ACADEMIC EXCELLENCE` whiteboard.
  - **2F Renovated Communal Bathroom:** 4-wall horizontal subway tile, geometric ceramic tile floor, double-sided frosted North privacy window, twin hollow porcelain vanity basins w/ curved chrome faucets, dark-framed mirrors + linear LED vanity bar, stainless towel dispenser & waste bin, tiled shower stall, and pilastered royal-blue toilet stalls (Stall 1 ajar exposing sculpted toilet, flushometer & chrome ADA grab bars).
  - **5 Furnished 2-Brother Residential Suites** along West & East wings (solid-oak beds w/ royal-blue & old-gold quilts, nightstands w/ lamps, 4-drawer dressers, framed art & wall-clear laptop study desks w/ spined swivel chairs).
- **Level 3 (Formal Chapter Ritual Room, Upper Study & Residential Suites — `Z = 6.68..9.55 m`):**
  - **3F West-Center Formal Chapter Room:** Rich oak paneling, deep-blue aisle runner, walnut chapter officer lectern w/ `ΔΥ` seal, ceremonial American & Delta Upsilon gold/blue flags on angled brass finial poles, symmetrical chapter seating rows & brass chandeliers.
  - **3F Communal Bathroom + 5 Furnished Upper Residential Suites** (100% populated across all 3 floors in `plan_01..03`).

## 5. Primary Source Archive (`audit/massing_house_301841256_1cc7641/second_pass/sources/`)
22 SHA-256-indexed primary files (`source_index.json`), including `purdue_gis_fid751.json`, `du_fid751_frame.json`, `official_du_house_2023.jpg`, `esri_z19_du_aerial.jpg`, `esri_z20_du_aerial.jpg`, `gis_footprint_overlay_z20.jpg`, `in2018_29951885_12_ndhm.tif`, `lidar_ndhm_heights.json`, `ndhm_du_heatmap.png`, `gsv_panos_discovered.json`, and 12 full-color 1200×800 July 2023 Google Street View captures (`gsv_01..06` wide & zoom).
