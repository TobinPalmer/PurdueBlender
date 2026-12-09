# Second-Pass Research Dossier: Kappa Delta Rho Fraternity — Theta Chapter (`SOKDR`)

- **Manifest Asset ID:** `massing_house_1089876362_14ecd2c`
- **Rank:** 187 (Tobin priority cohort)
- **Official Name:** Kappa Delta Rho Fraternity — Theta Chapter (Purdue University)
- **Building Code / GIS ID:** `SOKDR` / Building `6957` / Purdue GIS `FID = 801` / OSM Way `1089876362`
- **Street Address:** 1134 Northwestern Avenue, West Lafayette, IN 47906 (Hills and Dales Historic District — National Register of Historic Places contributing Period Revival / Tudor Revival chapter house, built c. late 1920s–1930s; Theta Chapter founded February 10, 1921; national fraternity founded May 17, 1905 at Middlebury College; colors **Middlebury Blue & Princeton Orange**; motto *Honor Super Omnia*).
- **Manifest & Coordinate Contract (`kind = massing`, WORLD Campus Coordinates):**
  - **Blend Path:** `modular/buildings/massing_house_1089876362_14ecd2c.blend`
  - **Scene Name:** `Building_massing_house_1089876362_14ecd2c`
  - **Collection Name:** `Asset_massing_house_1089876362_14ecd2c`
  - **Root Empty:** `AssetRoot_massing_house_1089876362_14ecd2c` at `(0.0, 0.0, 0.0)`
  - **World Envelope (Purdue GIS FID 801):** `X ∈ [-99.7218, -85.9548]` (`13.77 m` E–W), `Y ∈ [1006.4300, 1034.0565]` (`27.63 m` N–S), center `(-92.8383, 1020.2432)` (`40.436588° N, -86.914795° W`), principal axis rotation **`θ = +2.8602°`** (`û = (0.998754, 0.049900)` East, `v̂ = (-0.049900, 0.998754)` North).
  - **Legacy Baseline `.blend`:** `b6adaf3369e04593b2b65ea6d5b62c470076c1f913a6f7ae36e6439534488567` (`8.4/10` pass based solely on monochrome June 2001 NPS Photo 37 with estimated heights, estimated colors, simplified rectangular gable box missing the two octagonal limestone bay turrets and double North Tudor gable, and schematic interior).

---

## 1. Ground-Truth Architectural Breakthroughs vs. Legacy First-Pass Model

Direct multi-angle full-color **July 2023 Google Street View** (`gsv_01`–`gsv_10`), **2018 Indiana 5-ft 3DEP LiDAR NDHM** (`in2018_29951885_12_ndhm.tif` -> `lidar_2018_ndhm_kdr_fid801.json`), **Indiana 2023 Leaf-Off Orthophoto**, **Esri z20 Aerial + GIS Overlay**, and **Hills & Dales NRHP Photo 37** resolve every legacy uncertainty:

1. **Real Coursed Indiana Limestone Ashlar Lower Story & Twin Octagonal Turrets:** The 1st floor across ALL four elevations, BOTH projecting 2-story canted/octagonal bay turrets (NW & SW corners), the central chimney, and the front terrace wall + carved `ΚΔΡ` pedestal are genuine **random-coursed buff/warm-gray Indiana limestone ashlar** (`#A69F8E`–`#B7B09E`) — NOT stucco.
2. **Flat-Parapet Octagonal Limestone Turrets (`Z = 7.30 m`):** Both NW and SW projecting bay turrets rise cleanly to a **molded overhanging limestone parapet cornice** (`Z = 7.05..7.30 m`, verified by 2018 LiDAR `7.20–7.53 m`), rather than pointed caps.
   - **NW Turret:** Paired multi-pane dark-bronze casement windows on 1F & 2F West faces, narrow casements on canted side facets, and bold **Princeton Orange `ΚΔΡ`** Greek letters arranged in KDR's signature triangular badge layout (`Κ` `Ρ` over `Δ`) centered on the spandrel between 1F and 2F.
   - **SW Entrance Turret:** **Carved limestone Tudor-arched main entrance portal** with recessed dark-stained oak paneled front door (upper vision lite, brass hardware), wrought-iron coach lantern, **carved circular limestone KDR Coat-of-Arms medallion** centered above the door, and paired 2F window + flanking angled windows.
3. **Surveyed Truncated-Ridge Slate Roof (`Z = 9.85 m`):** 2018 3DEP LiDAR (`9.76–9.94 m` across `X = -94.5..-90.0`) and the 2023 leaf-off orthophoto prove the steep charcoal-slate Tudor roof (`eave Z = 6.95 m`, `~42°` pitch) truncates cleanly into a **flat dark EPDM crown deck at `Z = 9.85 m`** carrying the **central Indiana limestone chimney (`Z = 11.50 m`, LiDAR `11.49 m`)** flanked by two compact dark rooftop HVAC condenser units.
4. **Authentic Dormer & Gable Articulation:**
   - **West Slope:** 3 symmetrical hipped-roof charcoal-slate dormers (`gsv_01`, `gsv_02`) centered directly over the three 2F paired half-timbered casement windows.
   - **East Slope:** 3 large shed/hipped dormers (`indiana_2023_orthophoto_kdr_crop.png`, LiDAR `8.67–9.28 m`).
   - **North Facade (`gsv_07`, `gsv_08`, `gsv_10`):** Dramatic **double-gable Tudor elevation** — steep main North gable (`Z = 9.85 m`) in cream stucco with vertical dark espresso-brown half-timbering and paired attic window, fronted by the projecting **North Wing (`6.8 × 2.1 m`)** with limestone 1F (2 paired windows) and steep cross-gable half-timbered 2F (`Z = 8.85 m`) featuring a wide 4-pane ribbon window!
   - **South Facade (`gsv_03`, `gsv_05`):** Main South Tudor half-timbered gable (`Z = 9.85 m`) fronted by the projecting **South Wing (`6.8 × 4.0 m`, LiDAR peak `8.15 m`)** with limestone 1F windows, Tudor half-timbered South gable end, and compact hipped West & East roof dormers!
5. **Signature Front Stone Terrace & Middlebury Blue Benches (`gsv_01`–`gsv_03`):** Raised limestone terrace between the two turrets featuring a central **carved limestone `ΚΔΡ` plinth** flanked left & right by KDR's two iconic X-braced **Middlebury Blue wooden porch benches** (left backrest painted with **Princeton Orange `ΚΔΡ`**, right backrest painted with the **KDR Coat of Arms**), stepped concrete front entry walk, and tall brushed-silver flagpole near the SW corner.

---

## 2. Surveyed 2018 Indiana 3DEP LiDAR NDHM Elevation Schedule

Source: `in2018_29951885_12_ndhm.tif` (EPSG:2966, 5-ft grid) -> `audit/massing_house_1089876362_14ecd2c/second_pass/sources/lidar_2018_ndhm_kdr_fid801.json`.

| Architectural Zone | LiDAR Median (m) | LiDAR p90 / Max (m) | Second-Pass Design Datum (m) |
|---|---:|---:|---:|
| Main Roof Crown Deck (`u ∈ [-2.0, +2.0]`) | `9.76` | `9.91 / 9.94` | **`9.85 m`** (flat dark EPDM crown deck between `42°` slate slopes) |
| Central Limestone Chimney (`v ≈ +2.0`) | `9.73` | `11.49` max | **`11.50 m`** (corbeled Indiana limestone shaft & cap) |
| Main Wall Eave / Tudor Cornice | — | — | **`6.95 m`** (`1F = 0.00..3.60 m` limestone, `2F = 3.60..6.95 m` half-timbered stucco) |
| NW & SW Octagonal Turrets | `7.12–7.53` | `7.20–7.86` | **`7.30 m`** (flat recessed parapet roof w/ molded limestone coping `7.05..7.30 m`) |
| North Projecting Gable Wing (`v = +11.5..+13.6`) | `9.15` | `9.90` | **`8.85 m`** gable peak (`1F = 0..4.0 m` limestone, `2F` cross-gable `4.0..8.85 m`) |
| South Projecting Sunroom Wing (`v = -13.6..-9.7`) | `7.23` | `8.16` | **`8.15 m`** gable peak (`1F = 0..4.0 m` limestone, steep slate roof + dormers) |
| West Slope Dormers (3) / East Slope Dormers (3) | `8.38 / 9.10` | `9.09 / 9.89` | **`8.65 m`** West hipped dormers / **`9.10 m`** East shed-hipped dormers |

---

## 3. Exact 20-Vertex Purdue GIS FID 801 Footprint (`kdr_fid801_frame.json`)

All 20 footprint vertices align cleanly in orthonormal local coordinates `(u, v)` (`cx = -92.8383, cy = 1020.2432, θ = +2.860238°`), emitted directly in campus WORLD coordinates (`kind = massing`):
- **Main Core:** `u ∈ [-5.20, +6.41]` (`11.61 m` W–E) × `v ∈ [-9.67, +11.52]` (`21.19 m` N–S)
- **SW Entrance Turret (`v13–v16`):** projects West to `u = -6.36` over `v ∈ [-8.29, -4.74]`
- **NW `ΚΔΡ` Turret (`v17–v00`):** projects West to `u = -6.47` over `v ∈ [+6.52, +10.10]`
- **North Wing (`v02–v05`):** `u ∈ [-2.57, +4.21]` × `v ∈ [+11.52, +13.64]`
- **South Wing (`v08–v11`):** `u ∈ [-3.99, +2.78]` × `v ∈ [-13.63, -9.67]`

---

## 4. Walkable Multi-Floor Fraternity Chapter House Interior Program

Complete 3-level museum-grade walkable fraternity chapter house interior (`F1 Z = 0.00..3.50 m`, `F2 Z = 3.60..6.85 m`, `F3 Z = 6.95..9.60 m`) tailored to **Kappa Delta Rho — Theta Chapter**:

1. **Level 1 (`Z = 0.00..3.50 m` — Grand Social & Chapter Common Floor):**
   - **SW Turret Grand Entry Vestibule & Heritage Foyer (`v = -9.6..-4.8`):** Checkerboard dark-slate & cream marble floor, dark-oak wainscoting, arched front entrance door, **KDR Theta Chapter Composite Wall (`1921–2026`)**, **Honor Super Omnia Brass Crest Plaque**, oak coat bench, and **grand L-shaped oak chapter staircase** ascending cleanly to F2.
   - **South Sunroom / Chapter Library & Study (`South Wing, v = -13.5..-9.6`):** Warm oak hardwood floor, floor-to-ceiling walnut bookcases stocked with engineering textbooks & bound Purdue *Debris* yearbooks, Middlebury Blue tufted leather study armchairs, long walnut study table with brass bankers lamps, open laptops & framed Purdue Memorial Union print.
   - **Central Great Room / Fireplace Chapter Lounge (`West Center, u = -5.5..+1.0, v = -4.8..+6.5`):** Coffered dark-oak ceiling beams, grand **carved Indiana limestone Tudor fireplace** on the East inner wall with glowing hearth embers, walnut mantel, **mounted KDR Coat-of-Arms shield & wooden chapter paddle display**, Persian-style Middlebury Blue & Gold area rug, plush tufted cognac leather Chesterfield sofas & armchairs around an oak coffee table, upright mahogany piano, and unobstructed view through the broad 3-part Tudor picture window & flanking lancets!
   - **Formal Chapter Dining Hall (`East Side, u = +1.0..+6.3, v = -4.8..+5.5`):** Two long solid-oak fraternity banquet dining tables seating 16 brothers on dark-oak spindle chairs, framed KDR *Honor Super Omnia* banner & Purdue Ross-Ade heritage photo, buffet sideboard w/ silver chafing dishes, serving pass-through to Kitchen.
   - **Commercial Fraternity Kitchen & Pantry (`NE & North Wing, v = +5.5..+13.5`):** Commercial quarry-tile floor, stainless steel 6-burner gas range & exhaust hood, double-door stainless commercial refrigerator, stainless prep island w/ cutting boards & cookware, 3-bay dish sink, white subway-tile backsplash, and oak pantry shelving.
   - **NW Turret Rec & Billiards Parlor (`u = -6.3..+0.8, v = +6.5..+11.4`):** Full-size **Middlebury Blue felt billiard table** w/ oak rails, brass corner pockets, cues & billiard balls, brass-shaded pendant bar lamp, KDR wooden wall paddle gallery, dartboard cabinet, and leather pub stools tucked into the NW octagonal bay turret!

2. **Level 2 (`Z = 3.60..6.85 m` — Residential Study Suites, Executive Chapter Office & Tiled Communal Bath):**
   - **Central Oak Hallway (`u = -0.6..+1.2`)** linking the grand staircase (`v = -7.5`), **4 Furnished Two-Brother Residential Study Bedrooms** (West NW Turret Suite, West Center Suite, East NE Suite, East SE Suite — each w/ solid oak twin/lofted beds w/ Middlebury Blue & Princeton Orange bedding, study desks w/ open laptops & ergonomic curved chairs, framed Purdue/KDR wall art, oak wardrobes & rugs), **Chapter President & Executive Office** (North Wing 4-pane ribbon window suite w/ walnut executive desk, crest rug, conference table & Theta Chapter charter), **South Wing Quiet Study Lounge**, and a **Tiled Communal Fraternity Bathroom** (ceramic hex/grid tile floor, 4-wall white subway tile wainscot w/ charcoal bullnose cap, frosted privacy window, 3-sink articulated oak vanity w/ recessed porcelain bowls, framed mirror, stainless towel/waste bin, floor-pilastered toilet stalls w/ middle door swung open showing sculpted porcelain toilet/flushometer/grab bars, and tiled shower stalls).

3. **Level 3 (`Z = 6.95..9.60 m` — Iconic Attic "Cold Dorm" Sleeping Quarters & Chapter Meeting Loft):**
   - Sloped timber-raftered attic ceiling illuminated by all **3 West hipped dormers** and **3 East shed-hipped dormers**, housing **Kappa Delta Rho's traditional fraternity Cold Dorm** (symmetric rows of solid oak bunk beds with navy/orange quilts, personal oak footlockers, central timber collar-beam trusses, and South Chapter Ritual / Meeting Lounge alcove).
