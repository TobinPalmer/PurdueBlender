# Rank 205: Crosswalk Commons (`massing_crosswalk_commons_7c01ecd`) — Second-Pass Research Dossier

## 1. Authoritative Identity & Manifest Contract
- **Building Name:** Crosswalk Commons (925 Hilltop Drive, West Lafayette, IN 47906 — Tower Acres neighborhood)
- **Asset ID:** `massing_crosswalk_commons_7c01ecd` (`kind = massing`, **WORLD** campus coordinates)
- **File:** `modular/buildings/massing_crosswalk_commons_7c01ecd.blend`
- **Scene:** `Building_massing_crosswalk_commons_7c01ecd`
- **Collection:** `Asset_massing_crosswalk_commons_7c01ecd`
- **Root Empty:** `AssetRoot_massing_crosswalk_commons_7c01ecd` at `(0.0, 0.0, 0.0)`
- **Occupancy & History:** Purpose-built 4-story international & domestic student apartment community completed in **2013** (32 suites: 1BR/1BA, 2BR/2BA, 4BR/2BA furnished apartments with interior secured corridors, elevator, per-floor laundry, double-height community great room, reception lobby, bistro/café lounge, seminar room, outdoor terrace, and large North parking lot — **no commercial retail storefronts**).

## 2. Authoritative Footprint & 2018 3DEP LiDAR Calibration
- **OSM Polygon:** `way 231217849` (14 vertices, closed CCW, `area = 1,023.7 m²`), matching baseline `.blend` bounds within `0.13 m`:
  - **World Center:** `CX = -831.5804`, `CY = 801.9810` (`40.434622°N, 86.923505°W`)
  - **Orientation Angle:** `theta = -12.200°` (`u_axis = [0.977416, -0.211325]`, `v_axis = [0.211325, 0.977416]`)
  - **World Bounds (building shell):** `X ∈ [-864.2625, -798.9244]` (`65.34 m`), `Y ∈ [788.0731, 815.8886]` (`27.82 m`)
  - **Rotated UV Envelope:** `u ∈ [-32.56, +31.86]` (`64.42 m` long), `v ∈ [-9.26, +8.92]` (`18.18 m` deep)
- **2018 Indiana 5-ft 3DEP LiDAR NDHM (`in2018_30001885_12_ndhm.tif`):**
  - `min = 9.74 m`, `median = 12.71 m`, `p75 = 13.23 m`, `p90 = 13.45 m`, `max = 14.50 m`
  - **Target Architectural Elevations (4 stories):**
    - `L1 = 0.00..3.25 m`, `L2 = 3.25..6.35 m`, `L3 = 6.35..9.45 m`, `L4 = 9.45..12.60 m`
    - Main flat white-TPO parapet: **`Z = 13.10 m`** (matching `p75/p90 = 13.23–13.45 m`)
    - Projecting 4-story East Stairwell & Logo Tower crown: **`Z = 14.35 m`** (matching `max = 14.50 m` & `gsv_01`/`cw_web_09`)
    - 8 paired grey rooftop HVAC condenser racks sitting on bright white TPO membrane matching `esri_z20_cw_overlay.jpg`.

## 3. Verified Exterior Architecture (16 GSV Captures + `cw_web_06, 09, 10` + Esri z20)
1. **Material Palette:**
   - **East Tower & Accent Piers:** Warm stacked Indiana ledgestone (`L1–L2`) topped by warm tan/sand-beige horizontal lap siding (`L3–L4` + `14.35 m` crown) with full-height 4-story vertical stairwell curtain wall (`gsv_01`) and red/grey `Crosswalk commons` compass-star logo (`cw_web_09`).
   - **South-East Double-Height Community Pavilion (`u = +5.0..+28.8, v = -8.0`):** Iconic 2-story bronze-mullioned glass curtain wall (`Z = 0.0..6.20 m`) framed by red-brown brick piers, bold dark-bronze horizontal fascia canopy (`Z = 5.95..6.45 m`), cantilevered dark-bronze South entrance canopy over double glass doors, and brick patio terrace with **2 crimson-red patio umbrellas** & café tables (`cw_web_10`, `gsv_03`).
   - **West Residential Wing (`u = -32.2..+4.9`):** Deep espresso-brown horizontal clapboard siding on `L1–L2` (`Z = 0.0..6.35 m`), warm tan/sand-beige lap siding on `L3–L4` (`Z = 6.35..13.10 m`), crisp white-framed 1-over-1 residential windows, and stone accent corner pier.
   - **North Parking-Lot Facade (`gsv_04`, `gsv_06`, `cw_web_09`):** Warm russet-red brick lower 2 stories (`L1–L2`), tan-beige siding upper 2 stories (`L3–L4`), and projecting stacked-stone North Main Entrance vestibule opening to the striped North asphalt parking lot.
   - **Site & Signage (`cw_web_06`, `cw_web_10`):** Curved white concrete South entry walkway w/ dark cylindrical path bollards, iconic beige-stone-and-bronze monument sign (`Crosswalk commons / 925 Hilltop Drive`), curved SE retaining wall, organic multi-frond foundation shrubs & mature deciduous trees, and striped North parking apron.

## 4. Verified Walkable Interior Program (10 Official Photos `cw_web_08..20` — 12 Showcase Views + 2 Cutaways)
1. **Double-Height Grand Great Room & Fireplace Lounge (`cw_web_08, 13, 15, 16, 18`):** 2-story South/East curtain wall, 2-story stacked tan ledgestone wall, bold teal-blue upper accent wall over corner dark-slate/cherry gas fireplace, glowing circular drum chandelier, cherry-wrapped columns, 2F mezzanine overlook w/ horizontal cable rail, modern charcoal/rust carpet, leather sofas & armchairs, and Ping-Pong table (`cw_web_17`).
2. **Main Welcome Lobby & Curved Reception Desk (`cw_web_14`):** Curved cherry/walnut reception desk w/ white transaction counter, signature teal accent wall + white `Crosswalk commons` logo wall, cherry-wrapped column, walnut doors & ACT troffer ceiling.
3. **Community Café / Bistro Lounge & Kitchenette (`cw_web_11, 19`):** Terracotta-rust accent walls, curved coffee/snack counter, open pass-through kitchenette w/ white cabinets & appliances, round high-top bistro tables w/ silver/white barstools.
4. **South Game & Conversation Lounge (`cw_web_20`):** Billiards/pool table in sunlit window bay, grouped dark-brown/cream leather sofas w/ terracotta pillows, cherry coffee tables, sightline to outdoor crimson umbrellas.
5. **Glazed International Seminar & Study Room (`cw_web_08` left):** Interior storefront glass under mezzanine, oak conference table, curved swivel chairs, stocked bookcases & seminar whiteboard.
6. **1F ADA Community Restroom:** 4-wall subway-tiled ADA restroom w/ frosted privacy window, articulated cherry/granite double-sink vanity w/ hollow porcelain bowls, reflective mirror, stainless towel/waste bin, wide-open pilastered ADA stall w/ sculpted toilet & chrome grab bars.
7. **Floor Laundry Room (`L1/L2`):** Commercial circular-porthole washers & stacked dryers, quartz folding counter w/ folded laundry baskets & detergent jugs.
8. **L2 Mezzanine Overlook & Secured Residential Corridor:** Overlook balcony looking into the 2-story Great Room, carpeted double-loaded hallway w/ cherry doors, brushed-steel elevator doors, `SUITE` plaques & glowing `EXIT` sign.
9. **Furnished Showcase 4BR/2BA Apartment Suite (`L2`):** Open living room & full stainless/oak apartment kitchen + furnished private student bedrooms (beds, grounded laptop study desks, dressers, white-framed 1-over-1 windows) + tiled suite bathroom.
10. **Upper Residential Levels (`L3–L4`):** Complete floor slabs & interior room/corridor backing partitions eliminating any see-through window voids, cleanly isolated in dedicated upper-floor mesh hidden only in `L1`/`L2` orthographic plan cutaways.

## 5. Archived Primary Sources (`audit/massing_crosswalk_commons_7c01ecd/second_pass/sources/`)
- `baseline_blend_info.json`, `osm_way_231217849_raw.json`, `cw_footprint_calibrated.json`
- `esri_z20_cw_raw.jpg`, `esri_z20_cw_overlay.jpg`, `esri_z19_cw_context.jpg`, `indiana_ortho_6in_cw.jpg`
- `ndhm_cw_heatmap.png`, `lidar_2018_ndhm_cw.json`
- `gsv_panos_discovered.json`, `gsv_contact_sheet.jpg`, `gsv_01..08_*.jpg` (16 captures across 8 panoids)
- `official_gallery/` (`cw_web_*.jpg` official `crosswalkcommons.com` exterior & interior photographs), `official_gallery_sheet.jpg`, `official_gallery_index.json`, `source_index.json`
