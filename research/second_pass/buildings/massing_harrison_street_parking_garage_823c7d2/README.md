# Rank 147: Harrison Street Parking Garage (`PGH`, `massing_harrison_street_parking_garage_823c7d2`)

## 1. Identity, History & Manifest Contract
- **Official Name:** Harrison Street Parking Garage (`BLDG_ABBR = PGH`, Purdue Building #1672)
- **Address:** 719 Clinic Drive, West Lafayette, IN 47907 (bounded by Harrison St. to the South, Clinic Dr. curving around the West & North, and attached/adjacent to Lyles-Porter Hall [`LYLE`, 715 Clinic Dr.] on the East)
- **Completed / Occupied:** July 2014 (`OCCUPIED: 2014-07-14` in Purdue GIS); **$14M**, **285,500 sq ft**, **~855 spaces**
- **Structural Engineer / Designer:** WGI (functional design & cast-in-place post-tensioned structural engineering)
- **General Contractor:** F.A. Wilhelm Construction
- **Exact Manifest & Master Placement Contract:**
  - `asset_id`: `massing_harrison_street_parking_garage_823c7d2`
  - `file`: `modular/buildings/massing_harrison_street_parking_garage_823c7d2.blend`
  - `scene`: `Building_massing_harrison_street_parking_garage_823c7d2`
  - `collection`: `Asset_massing_harrison_street_parking_garage_823c7d2`
  - `root`: `AssetRoot_massing_harrison_street_parking_garage_823c7d2` at `(0.0, 0.0, 0.0)`
  - `placement_transform`: **Identity — coordinates directly in Campus World Space!**
  - **Purdue GIS FID 892 Exact Footprint (`70` vertices, `4,523.33 m²`):**
    - Principal center: `CX = -332.3828 m`, `CY = -704.9396 m` (`40.421051°N, -86.917619°W`)
    - Principal axis rotation: `ANG_U = -0.945°` (`-0.945°` clockwise from East)
    - Exact campus world XY bounds: `X [-361.5203, -303.2453]` (`58.275 m`), `Y [-747.1449, -662.7343]` (`84.411 m`)
    - Main garage body (`U × V`): `54.5 m × 83.5 m` (`U = -28.60 .. +25.90 m`, `V = -41.75 .. +41.75 m`)
    - **East Lyles-Porter Elevator/Skybridge Core:** Projects `3.28 m` East (`U = +25.90 .. +29.18 m`, `V = -4.20 .. +11.91 m`, `16.11 m` N-S)
    - **NW 45°-Chamfered Main Stair/Elevator Tower:** Exact `44.0°` chamfered facade (`11.5 m` diagonal!) cutting the NW corner (`U = -28.6..-19.8, V = +33.8..+41.8`)
    - **SW Corner Stair Tower:** `4.67 m × 6.4 m` projecting cleanly `~0.3 m` proud at the SW corner (`U = -28.9..-24.2, V = -41.9..-35.5`)
    - **West Mid-Side Entry Portal Projection:** Twin `5.68 m` wide projecting masonry/limestone bays (`V = -8.6..+3.8`) framing the double Clinic Dr. vehicle entry/exit lanes

---

## 2. Exact Surveyed 2018 5-ft 3DEP LiDAR Heights (`ndhm_heights_pgh.json`)
Sampled directly from Indiana 2018 5-ft 3DEP LiDAR DSM (`in2018_29951880_12_dsm.tif`, EPSG:2966) relative to Harrison St. grade (`188.720 m NAVD88 = Z 0.00 m`):
- **Level 1 (`B1`, Subterranean Below-Grade Deck):** `Z = -3.30 m` (slab underside `-3.50 m`)
- **Level 2 (`L1`, Ground Entry / Clinical Patient & EV Level — `8'-2"` Clear!):** `Z = +0.00 m` (`3.63 m` floor-to-floor!)
- **Level 3 (`L2`):** `Z = +3.63 m` (`3.27 m` floor-to-floor)
- **Level 4 (`L3`):** `Z = +6.90 m` (`3.27 m` floor-to-floor)
- **Level 5 (`L4`):** `Z = +10.17 m` (`3.26 m` floor-to-floor)
- **Level 6 (`L5`, Open Roof Parking Deck):**
  - Flat West Bay, East Bay, North Cross-Aisle & South Cross-Aisle: **`Z = +13.43 m`** (`med = 13.43 m` on both West & East bays!)
  - **Continuous 5.3% Sloped Central Two-Way Parking Ramp:** Descends smoothly from South (`V = -31.5 m, Z = 13.43 m`) through mid-span (`V = 0.0 m, Z = 11.61 m`) to North (`V = +27.5 m, Z = 10.17 m`, meeting Level 4 cleanly underneath the bridging Level 5 North cross-aisle at `V = +27.5..+41.7 m`!) — **NOTE:** Legacy first-pass misread this open ramp slot in the aerial as a fake "central roof pavilion canopy"; our second-pass rebuild corrects this 100% to the real open central speed-ramp slot!
- **Architectural Parapet & Vertical Tower Crown Elevations:**
  - Main Perimeter Smooth Buff Limestone Attic Parapet Top (N/S/E/W): **`Z = 14.78 m`** (`1.35 m` tall limestone frieze above `13.43 m` roof deck)
  - West Mid-Side Entry Portal Crest: **`Z = 15.50 m`** (`+0.72 m` proud)
  - SE Corner Glazed Bay Crown: **`Z = 15.50 m`** (`+0.72 m` proud)
  - NE Corner Glazed Bay Crown: **`Z = 15.55 m`** (`+0.77 m` proud)
  - SW Corner Stair Tower Crown: **`Z = 17.30 m`** (`+2.52 m` proud)
  - NW 45°-Chamfered Main Stair/Elevator Tower Crown: **`Z = 18.05 m`** (`+3.27 m` proud, penthouse hatch to `19.10 m`)
  - East Lyles-Porter Elevator/Skybridge Core Crown: **`Z = 18.35 m`** (`+3.57 m` proud, elevator overrun to `19.20 m`)

---

## 3. Verified Facade & Material Architecture (`sv_01..sv_10`, `esri_z19_pgh.jpg`)
Harrison Street Parking Garage is designed in **Purdue Collegiate Traditional brick-and-limestone architecture** to harmonize with Lyles-Porter Hall and the Life & Health Sciences Park:
1. **Rich Variegated Purdue Ironspot Red-Brown Brick Masonry** wrapping all upper piers, spandrel bands, and tower shafts — **NOT** bare gray precast concrete!
2. **Smooth Buff Indiana Limestone Trim & Bands:**
   - Tall `1.05 m` buff limestone ground plinth & pier pedestals around the entire perimeter (`sv_01..sv_05`).
   - Full-height smooth ashlar buff limestone ground-story bases on all 4 corner/lobby towers (SW, SE, NW chamfered, NE, and West/North vehicle entry surrounds).
   - Continuous projecting buff limestone entablature cornice above Level 1 (`Z = 3.20..3.68 m`), crisp thin horizontal limestone stringcourse separating Level 3 and Level 4 (`Z = 10.04..10.22 m`), individual limestone lintels & sills on **every single punched upper opening**, and a monumental **`1.35 m`-tall smooth buff Indiana limestone attic parapet frieze** (`Z = 13.43..14.78 m`) with vertical ashlar panel joints!
3. **Collegiate Punched Window Rhythm & Bronze Guardrails:**
   - **Ground Level (`L1`):** Wide rectangular open parking portals separated by substantial brick piers on limestone bases, fitted with recessed **dark-bronze 3-rail horizontal tubular steel guardrails**.
   - **Upper 3 Tiers (`L2`, `L3`, `L4`):** Vertical collegiate window-like punched openings grouped in **triplets (3 per structural bay on South/North)** and **pairs (2 per structural bay on West/East)**, each framed with individual buff limestone lintels + sills and recessed dark-bronze 3-rail steel barriers.
4. **Full-Height Glazed Vertical Stair/Elevator Towers:**
   - **SW & SE Corners:** Tall vertical 2-pane aluminum-framed blue-green tinted glass ribbons on BOTH corner faces + buff limestone upper crowns w/ clerestory windows.
   - **NW 45°-Chamfered Main Lobby/Stair Tower (`sv_06`, `sv_09`):** Grand smooth buff limestone 1F glazed pedestrian lobby + 3 soaring vertical curtain-wall glass bays across the 45°-chamfered facade visibly revealing the concrete switchback stairs & white railings inside!
   - **East Lyles-Porter Core (`sv_03`, `sv_10`):** Projecting brick-and-limestone elevator tower w/ full-height glazed lobby ribbon + upper limestone crown clerestory windows.
5. **Dual Automated Vehicle Entry / Exit Portals (West Clinic Dr. & North Clinic Dr. — `sv_05`, `sv_07`):**
   - Limestone-framed double portals with glowing red LED **`EXIT`** + hanging **`Do Not Enter`** signs, glowing green LED **`ENTER`** + hanging **`Clearance 8'-2"`** bars, yellow steel safety bollards, automated ticket/payment kiosks, and striped red-and-white barrier gate arms!
6. **SW Corner Monument Sign & Perimeter Stormwater Planters (`sv_02`):**
   - Black-and-gold Purdue brick-plinth monument sign at the SW corner reading **`HARRISON STREET GARAGE`** + Purdue **`P`** shield + **`Pay Parking`**.
   - Lush manicured dark-green boxwood foundation shrub beds flanking the SW, SE, South, and West Clinic Dr. stormwater planters.

---

## 4. Complete 6-Level Interior & Roof Deck Program
- **Continuous 6-Level Post-Tensioned Cast-in-Place Concrete Structure (`B1, L1, L2, L3, L4, L5 Roof`):**
  - 3-bay structural grid (`West Bay` one-way Northbound angled stalls, `Center Bay` two-way **5.3% sloped helical speed-ramp** w/ 90° stalls, `East Bay` one-way Southbound angled stalls, plus North & South end cross-aisles w/ angled stalls).
  - Structural cast-in-place concrete beams, columns with yellow safety-striped bumper bands & level markers (`LEVEL B1`..`LEVEL 5`), interior ramp retaining walls w/ guardrails, crisp painted white parking stall stripes, ADA blue accessible stalls & curb ramps, directional aisle arrows, and bright overhead LED vapor-tight linear strip fixtures + calibrated native invisible Cycles `AREA` lights across ALL 5 covered levels (`B1..L4`)!
- **Level 1 (`L1`, Ground Entry & Clinical Visitor Deck):**
  - West & North automated gate lanes (ticket kiosks, yellow bollards, barrier arms, glowing LED `ENTER`/`EXIT` & `Clearance 8'-2"` signs).
  - **Clinical Patient Parking Zone** (near East Lyles-Porter Elevator Lobby) + **4 Purdue ChargePoint EV Charging Stations** (green striped EV stalls, dual-port charging pedestals w/ cables & `EV CHARGING ONLY` signs).
- **Level B1 (`B1`, 100% Enclosed Below-Grade Deck):**
  - Fully enclosed perimeter retaining walls, bright linear LED luminaires + native lighting, striped parking stalls, directional arrows, elevator lobby & stair vestibules, mechanical/electrical room w/ utility switchgear & fire riser pipes!
- **3 Complete Vertical Circulation Cores (`NW Chamfered Main Lobby/Elevator/Stair`, `East Lyles-Porter Elevator Lobby`, `SW & SE Glazed Switchback Stairwells`):**
  - **NW & East Elevator Lobbies:** Terrazzo/tile floors, glazed aluminum storefront walls & entry doors, twin brushed-stainless elevator doors w/ illuminated hall-call buttons & floor indicators, pay-on-foot parking kiosks, wall-mounted `HARRISON STREET GARAGE` level directory, and glowing green `EXIT` signs!
  - **SW, SE & NW Switchback Concrete Stairwells:** Continuous closed-riser flights from `B1` through `L5` visible through the exterior curtain-wall glass ribbons, intermediate landings, metal guardrails & wall handrails, and ceiling luminaires at every landing!
- **Level 6 (`L5`, Open Roof Parking Deck, `Z = 13.43 m`):**
  - Exact aerial-verified 3-bay angled + center-ramp stall striping & white directional arrows, open North center ramp descending to `L4` (zero fake pavilion!), tall dark-bronze twin-head LED area-light poles mounted along the center barrier walls (`Z = 19.8 m`), emergency blue-light call boxes, and white TPO membrane roofs w/ HVAC hatches on the NW, SW, and East tower crowns.

---

## 5. Primary Source Inventory (`audit/massing_harrison_street_parking_garage_823c7d2/second_pass/sources/`)
1. `purdue_gis_fid892_pgh.json` — Official Purdue GIS `FID 892` (`PGH`, 70-vertex polygon)
2. `ndhm_heights_pgh.json` — Surveyed 2018 5-ft 3DEP LiDAR DSM elevation matrix across 25 structural zones
3. `esri_z19_pgh.jpg` — Esri World Imagery aerial
4. `esri_z19_gis_overlay_pgh.jpg` — Exact FID 892 footprint registered 1:1 on Esri aerial
5. `sv_01_south_harrison_center.jpg` — South Harrison St. main elevation (triplet openings, limestone plinth/entablature/stringcourse/attic parapet)
6. `sv_02_sw_corner_harrison_clinic.jpg` — SW Corner oblique (SW glazed stair tower, `HARRISON STREET GARAGE` monument sign, West elevation & mid-side crest)
7. `sv_03_se_corner_harrison_lyles.jpg` — SE Corner oblique (SE glazed tower, East elevation, tall East Lyles-Porter elevator core)
8. `sv_04_west_clinic_south.jpg` — West Clinic Dr. close-up (paired brick openings, limestone sills/lintels, 3-bar bronze guardrails, ground portals)
9. `sv_05_west_clinic_entry_mid.jpg` — West Clinic Dr. vehicle portal close-up (`EXIT` / `Do Not Enter` / `ENTER` / `Clearance 8'-2"`, kiosks, yellow bollards)
10. `sv_06_nw_clinic_chamfer_tower.jpg` — NW 45°-chamfered stair/elevator lobby tower close-up (smooth limestone 1F base, tall curtain walls exposing concrete stairs)
11. `sv_07_north_clinic_center.jpg` — North Clinic Dr. 4-lane vehicle entry/exit portal close-up (kiosks, barrier arms, `EXIT`/`ENTER` LED signs, `Clearance 8'-2"`)
12. `sv_08_ne_clinic_east_drive.jpg` — NE corner & East facade close-up (vertical glazed NE corner ribbon, solid brick NE corner, tall limestone parapet step)
13. `sv_09_nw_chamfer_tower_wide.jpg` — Wide NW curve shot showing full height of chamfered NW lobby/stair tower
14. `sv_10_ne_far_overview.jpg` — East/NE far overview confirming East bay rhythm (5 twin pairs north of East core + glazed NE corner ribbon)
