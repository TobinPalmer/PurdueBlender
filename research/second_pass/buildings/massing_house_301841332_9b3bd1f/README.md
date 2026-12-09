# Rank 221: Zeta Beta Tau Fraternity — Alpha Alpha Chapter (`massing_house_301841332_9b3bd1f`)

## 1. Identity & Manifest Contract
- **Asset ID:** `massing_house_301841332_9b3bd1f`
- **Chapter / Address:** Zeta Beta Tau Fraternity, Alpha Alpha Chapter (est. 1916 at Purdue), **900 David Ross Road, West Lafayette, IN 47906**
- **Purdue GIS Record:** FID `762` (historically labeled `Phi Kappa Theta` / `SOFKH` in Purdue GIS; confirmed current Zeta Beta Tau Alpha Alpha occupancy via 2017–2026 national/chapter records and 2019–2026 Google Street View signage).
- **Manifest Coordinate Mode:** `kind = massing` (**WORLD campus coordinates**, identity placement transform!).
  - `file`: `modular/buildings/massing_house_301841332_9b3bd1f.blend`
  - `scene`: `Building_massing_house_301841332_9b3bd1f`
  - `collection`: `Asset_massing_house_301841332_9b3bd1f`
  - `root`: `AssetRoot_massing_house_301841332_9b3bd1f` at `(0, 0, 0)` (all geometry in campus world space!).
- **Exact 12-Vertex Purdue GIS FID 762 World Footprint (`theta = +45.2872°`, center `(-975.066, 752.750)`):**
  - World bounds: `X = [-994.4835, -952.0588]`, `Y = [721.3238, 775.7902]` (orthogonal to within `<= 7 cm`!).
  - **Volume A — NW Square Commons Pavilion (`V00..V02..V11`):** `18.02 m × 18.04 m` (`U = -6.39..+11.62`, `V = +2.96..+21.00`), facing David Ross Rd!
  - **Volume B — Central 1-Story Link Connector (`V03..V04..V09..V10`):** `8.67 m × 8.16 m` (`U = -1.03..+7.64`, `V = -5.20..+2.96`).
  - **Volume C — SE Long Residential Dormitory Bar (`V05..V08`):** `43.88 m × 11.32 m` (`U = -27.86..+16.02`, `V = -16.52..-5.20`).

## 2. Major Ground-Truth Corrections vs Legacy `8.5/10` Extrusion
Our 27 archived primary sources (`audit/massing_house_301841332_9b3bd1f/second_pass/sources/source_index.json` — 2023 Indiana IGIO 6-inch leaf-off orthophoto, Esri z19/z20 aerials, 2018 3DEP 5-ft LiDAR NDHM heightmap, 2019–2026 multi-angle Google Street View from David Ross Rd & Tower Dr, and ZBT's official chapter house photo) prove that the legacy `8.5/10` flat `7.65 m` extrusion had the **entire building inverted and flattened**:

| Feature | Legacy `8.5/10` Guess | Verified Ground Truth (2023 6-in Ortho + 2018 LiDAR + 2026 GSV) |
|---|---|---|
| **Frontage & Deck** | Placed front deck & `ZBT` sign on SE parking lot edge (`V06..V07`) | Front entrance, **Terracotta-Red Elevated Timber Deck** (3 horizontal rails + dark lattice skirt + SW concrete steps), `ZBT` spandrel letters & `900 David Ross Rd` monument sign all face **NW onto David Ross Rd (`V00..V01`)**! |
| **NW Pavilion Roof** | Flat `7.65 m` slab | **2-story Mid-Century Concrete-Frame Pavilion (`6.75 m` eave)** topped by a **pyramidal dark-shingle hipped roof (`8.15 m`) crowned by a central square shingled skylight cupola tower (`9.65 m`) + exhaust hood (`10.2 m`)** (`indiana_ortho_6in_zbt.jpg`, `ndhm_zbt_heatmap.png`, `sv_02..04`)! |
| **Central Connector** | Full-height `7.65 m` box | **Low 1-story flat-roof enclosed link bridge (`4.85 m`, LiDAR `p50 = 4.91 m`)**! |
| **SE Dormitory Bar** | Single flat `7.65 m` tan box | **3-story (`Z = 0..9.55 m`, LiDAR `p50=8.33, p75=9.32, p90=10.60`) Dark Espresso-Brown Brick Bar** w/ continuous **pale beige/buff horizontal concrete floor-slab bands**, tall slender white-mullioned portrait windows + room AC units, **gold-and-white ZBT diamond crest on the blind dark-brick SW end wall (`sv_06_zoom`, `sv_07_zoom`)**, and bright **white flat TPO roof painted with giant `Z B T` & `A A` chapter letters (`indiana_ortho_6in_zbt.jpg`)**! |
| **Site & Recreation** | Bare floating ground | Curved NW asphalt drive, silver-framed/brick-plinth **`Z B T / ALPHA ALPHA CHAPTER • est. 1916 / 900 David Ross Road`** monument sign (`sv_02`), NE exterior black-steel fire-escape stair + **outdoor basketball court w/ twin hoops (`ZBT` backboard)** (`sv_04_zoom`), SE angled parking lot + 50-star flagpole (`sv_06_zoom`), and SW dark-roof octagonal lawn gazebo (`sv_02_wide`)! |

## 3. Architectural & Interior Second-Pass Build Plan
- **Exterior (`zbt_exterior.py`):** Exact 12-vertex FID 762 world-coordinate masonry & concrete shell across all 3 volumes (zero raw exterior cladding indoors, single-sheet Backfacing clear glazing + double-sided frosted privacy glass on stacked restrooms, 16+ packed 2x-supersampled TrueType RGBA textures including rooftop `ZBT / AA` graphic, `900 David Ross Road` monument sign, SW ZBT diamond crest, 50-star American flag & `ZBT` basketball backboard, plus 1,050-frond branching campus oaks and lush 110-frond boxwoods).
- **Walkable Multi-Story Interiors (`zbt_int_pavilion.py` & `zbt_int_dorm.py`):**
  - **NW Pavilion 1F:** Entry Foyer w/ illuminated Royal-Blue & Gold Trophy Case, Alpha Alpha Composite Wall & Oak Staircase; Mid-Century Formal Fireplace Parlor w/ stone hearth, charred logs/embers/screen, beveled sofas & upright mahogany piano (`HAIL PURDUE!`); Billiards & Game Day Rec Lounge w/ Royal-Blue felt table, 3D spherical racked balls, 3-shade pendant & `WELCOME TO ZBT` TV.
  - **NW Pavilion 2F:** Dramatic **Vaulted Pyramidal-Ceiling Grand Chapter & Dining Great Hall** directly under the real sunlit central skylight cupola (exposed dark timber hip beams, 40-seat walnut banquet tables, buffet servery, unmirrored `ZETA BETA TAU • ALPHA ALPHA CHAPTER • EST. 1916` banner, chapter lectern & pleated ceremonial flags) + Commercial Fraternity Kitchen (quarry tile, 6-burner range/hood, fridge, oak-shaker prep island, LED troffers).
  - **Central 1F Link Bridge:** Academic Study Library (emerald-glass bankers lamps, glowing Brightspace laptops, stocked bookcases & schedule board) + 4-wall subway-tiled 1F Guest/Ladies' ADA Restroom (frosted window, recessed 2-sink porcelain vanity, mirror/LED, stainless towel/bin & wide-open ADA stall).
  - **SE 3-Story Dormitory Bar (L1, L2, L3):** Continuous double-loaded Royal-Blue-runner corridors w/ baseboards, doorway casings & `ALPHA ALPHA HOUSE ANNOUNCEMENTS` bulletin board; **24+ fully furnished brother bedroom suites end-to-end** (Showcases w/ walnut Twin XL beds, articulated twin-door armoires, drawered nightstands, Brightspace desks, spined swivel chairs, visible brass/LED ceiling fixtures, full baseboards & unique wall art); and stacked 4-wall subway-tiled Communal Bathrooms & Walk-In Showers (3-sink recessed vanity, frosted window, stainless towel/bin, wide-open ADA stall & tiled walk-in shower w/ pleated curtain & chrome showerhead).

## 4. Archived Primary Sources (`27` files, SHA-256 indexed in `sources/source_index.json`)
- `purdue_gis_fid762_wgs84.json`, `zbt_footprint_world.json`
- `esri_z19_zbt.jpg`, `esri_z20_zbt.jpg`, `esri_z20_zbt_overlay.jpg`
- `indiana_ortho_6in_zbt.jpg`, `indiana_ortho_6in_zbt_overlay.jpg`
- `ndhm_heights_zbt_2018.json`, `ndhm_zbt_heatmap.png`
- `zbt_official_chapter_house_photo.jpg`
- `sv_01..sv_08` wide & zoom (16 captures across David Ross Rd & Tower Dr) + `gsv_metadata.json`
