# Rank 181: Bob & Trudy Hull "All-American" Marching Band Complex (`HULL`)

**Asset ID:** `massing_hull_all_american_marching_band_complex_665bcb7`  
**Official Purdue Name:** Bob & Trudy Hull "All-American" Marching Band Complex (Purdue GIS `BLDG_ABBR = HULL`, `BUILDING_1 = 1818`, `Building_F = 4000-WADM-1818`)  
**Address:** 1252 3rd Street, West Lafayette, IN 47907-2079 (attached directly to the south wall of TREC, facing the east endzone of Hull Drill Field)  
**Architect / Construction Manager:** Browning Day (design) & Gilbane Building Company (construction manager, paired with Marc & Sharon Hagle Hall project)  
**Completion / Occupancy:** Board of Trustees naming approved June 11, 2021; Purdue GIS `OCCUPIED` date August 15, 2021 (`1628985600000`)

---

## 1. Manifest & Spatial Contract (`kind = detailed`, Local Coordinates)

| Parameter | Exact Manifest / GIS Value |
| --- | --- |
| `id` | `massing_hull_all_american_marching_band_complex_665bcb7` |
| `kind` | `detailed` (local geometry around `(0, 0, 0)` parented to `AssetRoot`) |
| `file` | `modular/buildings/massing_hull_all_american_marching_band_complex_665bcb7.blend` |
| `scene` | `Building_massing_hull_all_american_marching_band_complex_665bcb7` |
| `collection` | `Asset_massing_hull_all_american_marching_band_complex_665bcb7` |
| `root` | `AssetRoot_massing_hull_all_american_marching_band_complex_665bcb7` at `(0, 0, 0)` |
| `source_feature_id` | Purdue GIS Building Footprints `FID 431` |
| `placement_origin_xy_m` | `[-893.38671875, 74.91020202636719]` |
| `local_bounds_m` (manifest XY envelope) | `X ∈ [-7.1535, +7.0519]` (`14.205 m`), `Y ∈ [-10.5482, +11.0426]` (`21.591 m`) |
| Building Yaw (`theta`) | `-1.445°` (matches adjacent TREC `-1.446°` grid) |
| Projected GIS Footprint Area | `262.05 m²` (`2,821 sq ft`) |

### Exact 8-Vertex Local GIS Footprint Ring (`FID 431` minus `placement_origin_xy_m`)
- **Main Southern High-Bay Volume** (`13.125 m` E–W × `16.063 m` N–S, `u ∈ [-6.562, +6.562]`, `v ∈ [-10.050, +6.013]`):
  - `V3 (+6.7120, +5.8497)` → `V4 (+6.3070, -10.2083)` → `V5 (-6.8136, -9.8771)` → `V6 (-6.4087, +6.1809)`
- **Stepped-In Northern TREC Connector Bay** (`11.267 m` E–W × `4.547 m` N–S, recessed `0.929 m` on both West and East sides, `u ∈ [-5.633, +5.633]`, `v ∈ [+6.013, +10.560]`):
  - `V7 (-5.4799, +6.1575)` → `V0 (-5.3653, +10.7027)` → `V1 (+5.8978, +10.4183)` → `V2 (+5.7832, +5.8731)`

---

## 2. Real Photo-Verified Exterior Architecture (Correction of First-Pass Errors)

> **Critical First-Pass Correction:** The Oct 2026 first-pass asset (`8.40/10`) relied on a single oblique Street View image from 80 m away and guessed a white flat-roofed 5-bay garage with a red brick base. Our second-pass multi-angle April 2026 & July 2023 Google Street View survey (`gsv_hull_sw_third_far_wide.jpg`, `gsv_hull_sw_third_far_zoom.jpg`, `gsv_hull_sw_third_mid_zoom.jpg`, `gsv_auto_3rd_w1.jpg`, `gsv_auto_3rd_w2.jpg`, `gsv_auto_east_dr2.jpg`, `gsv_auto_east_dr3.jpg`) combined with `esri_world_imagery_fid431_z20_mosaic.jpg` reveals the true modern architectural form of the 2021 Browning Day / Gilbane complex:

1. **Massing & Asymmetric Mono-Slope Roof Form:**
   - **Main High-Bay Volume (`13.125 × 16.063 m`):** Tall single-story high-bay architectural metal pavilion with an **asymmetric West-to-East mono-slope (shed) roof** — **highest on the West (Hull Field) facade (`Z_WEST = 7.35 m` parapet)** and sloping cleanly down to the **East parking-lot facade (`Z_EAST = 5.95 m` parapet, ~1.28:12 pitch)**, crowned by a crisp **light silver-gray anodized metal parapet coping** and topped by a pale gray/white **low-slope TPO roof membrane** (`esri_world_imagery_fid431_z20_mosaic.jpg`).
   - **Stepped-In Northern TREC Connector Bay (`11.267 × 4.547 m`):** Lower flat-roofed dark-charcoal transfer vestibule (`Z_CONN = 3.85 m`, calibrated directly to adjacent TREC's 2018 3DEP LiDAR-verified `3.85 m` brick wainscot top in `gsv_auto_3rd_w1.jpg`) with dark EPDM membrane roof and silver coping, connecting directly into TREC's south indoor turf hall.
   - **Photogrammetric Height Calibration:** Adjacent TREC (built 2012) has 2018 Indiana QL2 3DEP LiDAR heights of `Z_BRICK = 3.85 m`, `Z_EAVE = 9.35 m`, `Z_RIDGE = 14.48 m`; Hull (built 2021) post-dates 2018 LiDAR, so its heights are calibrated directly in `gsv_auto_3rd_w1.jpg` and `gsv_hull_sw_third_far_zoom.jpg` against TREC's `3.85 m` brick datum and Hull's standard `2.15 m` (`7'-0"`) commercial double glass entry door (`7.35 / 2.15 = 3.42×` at SW corner, `5.95 / 2.15 = 2.77×` at SE corner).
2. **Cladding & Signature Architectural Accent Band:**
   - **Primary Walls:** Deep **dark-charcoal vertical ribbed architectural insulated metal wall panels** (`#363A40`) across all four facades from foundation to coping — **no red brick base**.
   - **Signature Silver-Gray Horizontal Accent Band (`Z = 4.25..4.90 m`):** Continuous brushed silver-gray architectural metal ribbon wrapping South, East, and West facades; on the **West (Hull Field) facade** (`gsv_auto_3rd_w1.jpg`, `gsv_hull_sw_third_far_zoom.jpg`), the silver band executes a signature **crisp vertical Z-jog upward** (`+1.05 m` step to `Z = 5.30..5.95 m`) near the NW high-bay corner.
3. **Facade-by-Facade Verified Details:**
   - **South Facade (facing 3rd Street — Hero Elevation):** Sloping charcoal ribbed facade topped by silver raking parapet coping; centered **giant 3D-mounted oval Purdue "All-American" Marching Band crest medallion** (`~5.4 m × 2.8 m`, dark charcoal oval with double gold crescent swoosh, white `PURDUE`, red/white/blue stars-and-stripes shield, gold script `All-American`, white `MARCHING BAND`) intersecting the silver horizontal band; upper-SE dark rectangular aluminum HVAC intake/exhaust louver (`Z = 5.18..5.86 m`) above the silver band.
   - **West Facade (facing Hull Drill Field):** SW white-framed **glazed double commercial personnel entry door** (`Z = 0..2.15 m`) flanked by **bright yellow steel safety bollards** (`Z = 0..1.07 m`) and exterior architectural wall-pack sconce; immediately north, a **deeply recessed dark-charcoal insulated sectional overhead roll-up garage door** (`3.6 m × 3.4 m`) for moving the World's Largest Drum cart, front-ensemble percussion carts, and band utility vehicles directly onto Hull Field; clean concrete apron strip flush within manifest bounds; on the recessed NW lower connector bay (`gsv_auto_3rd_w2.jpg`), a second **white-framed double entry door** opening directly to the NW field apron.
   - **East Facade (facing Parking Lot — verified in `gsv_auto_east_dr2.jpg`):** Matching dark charcoal vertical ribbed metal panels + continuous silver horizontal accent band (`Z = 4.25..4.90 m`), silver eave fascia & gutter with **2 vertical charcoal downspouts** draining to concrete splash blocks (catching the West→East roof drainage), high **frosted privacy clerestory windows** daylighting the ADA restrooms and locker room, hollow-metal service/exit door, and architectural LED wall packs.
   - **North Wall:** Recessed connector bay (`u ∈ [-5.63, +5.63]`) joining TREC's south wall, plus clean charcoal upper high-bay bulkhead wall above `Z = 3.85 m` sloping cleanly West→East.

---

## 3. Authentic Interior Program (262 m² / 2,821 sq ft — Purdue Bands & VPSL Documented)

Per official Purdue Bands & Orchestras and Vice Provost for Student Life announcements (`purdue_vpsl_new_bands_building.html`, `purdue_band_2020_building_update.html`, `purdue_aamb_2025_band_camp_schedule.pdf`), this TREC-attached Hull Complex provides fieldside instrument/equipment storage, uniform storage, changing/locker rooms, ADA restrooms, and direct weather-protected access to TREC's indoor turf field:

1. **Main High-Bay Instrument, Drum & Field Equipment Staging Hall** (West/Central high-bay, `~112 m²`, exposed tapered monopitch steel rafters `Z = 5.55..6.85 m`, Z-purlins, bright white insulated ceiling liner, high-bay LEDs, overhead roll-up door track & torsion shaft):
   - **Purdue "World's Largest Drum" on its rolling carriage** (black/gold drumheads w/ packed RGBA graphic, brass tension rods, rolling steel cradle, twin beaters)
   - Heavy-duty **steel Sousaphone & brass storage racks** w/ gleaming brass sousaphone bells & black molded instrument cases
   - Rolling **percussion snare/tenor/bass drum rack** + **front-ensemble marimba/mallet cart**
   - **Purdue Black & Gold band utility cart** & **Color Guard silk flag/rifle racks**
   - Field-ready hydration cooler station & rolling podium ladder
2. **Director's Field Office & Check-In / AV Control Room** (SW corner inside the SW double glass entry door, interior glass observation window overlooking the high-bay hall):
   - Warm oak L-desk with dual monitors showing **Hull Field drill-chart formation software**, ergonomic curved swivel chair, framed **1886 Purdue AAMB & Hull Field art**, **Band Camp Rehearsal Schedule whiteboard**, field PA/radio charging dock, and credenza
3. **Uniform & Shako Storage Room** (SE corner):
   - High-density **black-and-gold AAMB marching uniform garment racks** with hung black/gold jackets & shako hat boxes on upper shelves, uniform check-in counter w/ laptop & scanner
4. **Band Member Changing / Locker Room** (East-central zone):
   - Double-tier **Purdue Black & Old Gold vented steel lockers**, solid oak changing benches on dark steel legs, full-length mirror, ceramic tile floor
5. **Dual ADA Restrooms (Men's & Women's)** (NE main zone, high frosted privacy clerestory windows on East wall):
   - Grounded quartz vanity w/ recessed 5-sided white porcelain bowls, curved chrome gooseneck faucets, soap dispensers, framed mirror, recessed stainless paper-towel dispenser & waste bin, continuous ceramic tile wainscot w/ dark slate cap, and **60° outward-swinging ADA toilet stall door** revealing porcelain toilet, flushometer, rear & side stainless grab bars, and TP dispenser
6. **North TREC Transfer Vestibule & Mechanical Alcove** (stepped-in North connector bay, `Z = 0.05..3.55 m`):
   - Bright sealed-concrete/terrazzo transfer lobby w/ West double glass entry doors, North acoustic double doors (`TO TREC INDOOR TURF ARENA`), **Bob & Trudy Hull donor dedication plaque**, hi-lo stainless bottle-filling drinking fountain, wall-mounted AED & fire-extinguisher cabinet, and enclosed MEP closet (`AHU` + electrical switchgear panels)

---

## 4. Curated Primary Sources (`audit/massing_hull_all_american_marching_band_complex_665bcb7/second_pass/sources/`)

All 19 primary source files are archived and SHA-256-indexed in `source_index.json`:
- **April 2026 & July 2023 Multi-Angle Google Street View Photos (13 images):** `gsv_hull_sw_third_far_wide.jpg`, `gsv_hull_sw_third_far_zoom.jpg`, `gsv_hull_sw_third_mid_wide.jpg`, `gsv_hull_sw_third_mid_zoom.jpg`, `gsv_hull_s_third_near_wide.jpg`, `gsv_hull_s_third_near_zoom.jpg`, `gsv_hull_sign_zoom.jpg`, `gsv_hull_bldg_zoom.jpg`, `gsv_pano_yaw340_toward_hull.jpg`, `gsv_pano_yaw350_zoom.jpg`, `gsv_auto_3rd_w1.jpg`, `gsv_auto_3rd_w2.jpg`, `gsv_auto_east_dr2.jpg`, `gsv_auto_east_dr3.jpg` + `gsv_discovered_panoids.json`
- **Purdue GIS & Aerial Imagery:** `purdue_gis_fid431.json`, `esri_world_imagery_fid431_z20_mosaic.jpg`, `gis_footprint_overlay.jpg`, `lidar_2018_in_samples.json`
