# Hillenbrand Hall (`massing_hillenbrand_hall_a71e418`) — Second-Pass Research Dossier

## 1. Identity, Manifest Contract & Baseline Audit
- **Official Building Name:** Hillenbrand Residence Hall (`HILL`), including **Hillenbrand Dining Court** and **The Data Mine** learning community.
- **Address:** 1301 Third Street, West Lafayette, IN 47906 (bounded by Third St to the north, MacArthur Dr to the east, First St / South Drive to the south, and McCormick Rd to the west).
- **Year Built / Architect:** Opened **1993**; designed by **Scholer Corporation** (West Lafayette) in Purdue's 1990s postmodern collegiate brick-and-verdigris-copper idiom. Named for father-and-son Purdue Trustees **John Hillenbrand** (Board of Trustees 1913–1947) and **William Hillenbrand**.
- **Manifest Contract (`modular/manifest.json` -> `sources/manifest_entry.json`):**
  - `id`: `massing_hillenbrand_hall_a71e418`
  - `kind`: `massing` (**WORLD campus coordinates**, identity placement transform!)
  - `file`: `buildings/massing_hillenbrand_hall_a71e418.blend`
  - `collection`: `Asset_massing_hillenbrand_hall_a71e418`
  - `scene`: `Building_massing_hillenbrand_hall_a71e418`
  - `baseline_blend`: `183,120` bytes, SHA-256 `8db5660c0933d9065bb6afd9b94dd7fd3437f28a845d1d7dac572691b45b77cb`
  - `baseline_world_bounds_m`: `X ∈ [-1161.398, -1043.969]` (`117.429 m`), `Y ∈ [-137.015, -19.594]` (`117.421 m`), `Z ∈ [0.000, 25.359]` (manifest ceiling `Zmax = 30.400 m`).

## 2. Authoritative Footprint & 2018 3DEP LiDAR Height Verification
- **Purdue Campus GIS Layer 0 (`sources/purdue_gis_hill.geojson`):** Feature `OBJECTID = 210` (`ABBR = HILL`, `Name = Hillenbrand Residence Hall`), exact **62-vertex** perimeter polygon (`V00..V61`), centroid `(-1102.683, -78.304)` (`40.426695, -86.926702`). Registered directly onto `sources/esri_z19_hill_gis_overlay.jpg`.
- **2018 Indiana 5-ft 3DEP LiDAR NDHM (`sources/ndhm_heights_hillenbrand_2018.json`, `EPSG:2966`, tile `in2018_29951885_12_ndhm.tif`):**

| Architectural Zone | GIS Vertices | NDHM Median | NDHM p90 / Max | Rebuild Design Height |
|---|---|---|---|---|
| **NW 8-Story L-Tower** (North & West Wings) | `V51..V61..V00` | `25.80–25.90 m` | `25.87–26.02 m` | `25.85 m` parapet (`25.55 m` roof deck; `1F=3.85 m`, `2F–8F = 7×3.10 m`) |
| **NW Tower End Stairwells & Corner Core** | `V53..V55`, `V58..V60`, elbow | `30.09–30.21 m` | `30.29–30.39 m` | `30.25 m` penthouse / stair towers (within `30.40 m` manifest ceiling) |
| **SE 8-Story L-Tower** (South & East Wings) | `V15..V26` | `25.81–25.83 m` | `25.90–27.08 m` | `25.85 m` parapet (`25.55 m` roof deck) |
| **SE Tower End Stairwells & Corner Core** | `V16..V18`, `V22..V24`, elbow | `30.11–30.15 m` | `30.17–30.36 m` | `30.25 m` penthouse / stair towers |
| **NE Dining Court — 3 Octagonal Pavilions** | `V28..V48` (NW/NE/SE octagons) | `6.74–7.10 m` | `9.08–9.94 m` | `4.70 m` eave -> `5.65 m` fascia -> `8.35 m` pyramid -> `9.15 m` glazed cupola -> `9.85 m` cap |
| **NE Dining Court — Flat Connector Deck** | Between octagons & towers | `4.71 m` | `4.75 m` | `4.72 m` flat roof deck w/ `0.28 m` parapet |
| **SW Diagonal Central Bar (45° axis)** | `V01..V03`, `V13..V14` | `4.76 m` | `4.83 m` | `4.76 m` flat deck + central rooftop mechanical well (3 AHUs) |
| **SW Diagonal Verdigris Clerestory Ridge** | Along diagonal bar spine | `8.67 m` | `8.94 / 8.99 m` | `8.95 m` pitched verdigris standing-seam skylight/clerestory ridge |
| **SW Fourth Octagon (South Main Rotunda)** | `V07..V13` | `7.60 m` | `9.97 / 10.35 m` | `10.25 m` peak octagonal verdigris pavilion + glazed lantern cupola |
| **SW Pitched Verdigris Entrance Gable** | `V04..V06` | `8.26 m` | `9.54 / 9.65 m` | `9.55 m` peak pitched verdigris entrance gable |

## 3. Verified Exterior Architectural Language (`purdue_hill_01_hillenbrand_exterior.jpg` + `esri_z19_hill_aerial.jpg`)
1. **Polychrome Purdue Brick Masonry:** Rich variegated Purdue red-brown running-bond brick articulated on every floor of both 8-story L-towers by **horizontal terracotta-orange and dark-charcoal brick spandrel/belt bands** and rhythmic vertical shallow brick pilasters.
2. **Tower Fenestration:** Deeply recessed **paired tall rectangular dark-bronze anodized aluminum windows** (`~0.85 m` wide each with dark-bronze central mullion & transom bar) framing every suite bay, plus wider double-pane corridor/lounge end windows and ground-floor bronze storefront arcades.
3. **Iconic Verdigris Patina-Green Standing-Seam Roofs:** All four octagonal pavilions (3 NE Dining Court octagons + 1 SW South Lobby Rotunda), the SW diagonal clerestory monitor ridge, and the SW pitched gable are clad in **verdigris/patina-green standing-seam copper/metal roofing** with raised vertical standing-seam fascias, sloped octagonal roofs, and **8-sided dark-bronze glazed clerestory cupola lanterns** beneath small pyramidal caps.
4. **Dining Court & Entry Architectural Details:**
   - Broad dark-bronze picture windows on the octagonal pavilion faces flanked by **decorative diamond-lattice leaded glass sidelights** and polychrome horizontal charcoal/terracotta brick accent stripes below.
   - Main North/NE Dining & Hall entrance recessed beneath a variegated brick canopy bearing **3D brushed-silver dimensional lettering `HILLENBRAND HALL`**, flanked by pyramid-capped **Indiana limestone bollards**.
   - **Two circular raised-brick & Indiana-limestone-capped courtyard plazas** (North plaza between NW & NE octagons; East plaza between NE & SE octagons) plus south entry plaza, furnished with brick planter walls, ornamental grasses, lush multi-frond foundation shrubs, courtyard benches, and multi-trunk river birch & campus shade trees.

## 4. Verified Interior Program & Authentic Purdue Furnishings
Grounded directly in `purdue_hillenbrand_housing.html`, `page_dining.html`, and Purdue Housing official furniture measurement photos (`purdue_hill_03..07`):
1. **Hillenbrand Dining Court (1F NE Triple-Octagon Pavilions & Connector):**
   - **Peanut- and tree-nut-free** residential dining court spanning the three octagonal vaulted timber-and-steel-truss dining pavilions (lit by overhead octagonal lantern cupolas) and the central marketplace servery.
   - **Multi-Station Marketplace Servery:** **SafeBytes** (Top-9-Allergen-free staff-served station with dedicated teal/gold signage), **Comfort & Mac-n-Cheese Bar**, **Boilermaker Grill & Brunch Counter**, **Global / Noodle & Stir-Fry Wok Station**, **Fresh Salad, Soup & Bakery Island**, stainless sneeze guards, warm heat lamps, chilled wells, beverage/soft-serve dispensers, tray return & dish-drop window, plus an articulated **Commercial Kitchen** behind the serving line (stainless prep tables, combi ovens, walk-in cooler doors, commercial hood).
   - **Octagonal Dining Seating:** Warm oak & dark-bronze 4-top and 6-top dining tables, high-top counter bars, curved upholstered booths, and pendant chandelier clusters beneath each vaulted octagonal dome.
2. **SW 45° Diagonal Main Lobby, South Rotunda & Student Amenities (1F):**
   - **South Rotunda Grand Foyer & 24-Hour Main Desk:** Curved oak-and-limestone reception desk, Purdue `HILLENBRAND HALL` crest backdrop, mailroom/package lockers, digital building directory, and pharmacy/snack vending alcove.
   - **The Data Mine Collaborative Hub & Computer/Print Station:** Collaborative team pods, dual-monitor workstations, print kiosk, whiteboard walls, and Data Mine learning community graphics.
   - **Community Living Room & Recreational Lounge:** Stone-hearth fireplace lounge with plush beveled sofas & coffee tables, billiards/ping-pong rec area, and Phoenix Club bulletin display.
   - **Dedicated Music Practice Room with Piano:** Acoustic wood-slat wall panels, grounded polished ebony upright/baby grand piano & bench, music stands.
   - **Central Laundry Room & ADA Restrooms:** Bank of commercial front-load stainless washers/dryers & folding tables; subway-tiled ADA restrooms with frosted privacy glass, hollow 3D recessed sinks, mirrors, and grounded stalls with open/ajar door.
3. **8-Story Mirror-Symmetric L-Shaped Residential Towers (NW & SE Towers, Floors 1F–8F):**
   - Zero raw exterior brick indoors — full interior drywall/plaster partitions, wainscoted carpeted residential corridors, tiled elevator lobbies with dual stainless elevators & floor indicators, monolithic enclosed fire stairwells at each wing end, and floor **community kitchenettes** + corner study lounges.
   - **Suite-Style Double Rooms (two double rooms sharing a connecting suite bathroom):** Furnished to exact Purdue Housing dimensions (`purdue_hill_03..07`):
     - **Oak Hutch Desk** (`49" W × 66" H`, `1.24 × 1.68 m`) with upper shelf, corkboard back panel, oak desk chair with dark-blue upholstered seat & laptop monitor.
     - **3-Drawer Oak Dresser** (`40" W × 30.25" H × 23.25" D`, `1.02 × 0.77 × 0.59 m`) with recessed wood pulls.
     - **Oak Nightstand / Computer Cube** (`29.75" H × 27" W`, `0.76 × 0.69 m`).
     - **Loftable Oak Bed** (`purdue_hill_04/05`) with navy/Purdue-gold bedding, plus shared connecting suite bathroom (frosted privacy glazing, double-sink vanity with true 3D recessed bowls, shower/tub alcove, grounded toilet).

## 5. Indexed Primary Sources (`audit/massing_hillenbrand_hall_a71e418/second_pass/sources/source_index.json`)
All **17** primary sources are archived locally with SHA-256 checksums:
- `manifest_entry.json`, `baseline_blend_info.json`, `purdue_gis_hill.geojson` (Purdue GIS Layer 0 FID 210, 62 vertices)
- `esri_z19_hill_aerial.jpg`, `esri_z19_hill_gis_overlay.jpg` (Esri World Imagery z19 + registered GIS vertex overlay)
- `ndhm_heights_hillenbrand_2018.json` (2018 Indiana 5-ft 3DEP LiDAR NDHM across 20 zones), `lidar_2018_3dep_grid.json`
- `purdue_hillenbrand_housing.html`, `page_dining.html`, `official_dining_01.jpg`
- `purdue_hill_01_hillenbrand_exterior.jpg`, `purdue_hill_02_hillenbrand_exterior_640x360.jpg`
- `purdue_hill_03_hillenbrand_desk_dimensions.jpg`, `purdue_hill_04_new_bed.jpg`, `purdue_hill_05_new_loft.jpg`, `purdue_hill_06_hillenbrand_dresser_resized.jpg`, `purdue_hill_07_hillenbrand_nightstand_computer_.jpg`
