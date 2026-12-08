# Ernest C. Young Hall (`YONG`) — Second Pass Architectural Research Dossier

- **Asset ID:** `massing_young_hall_yong_cae1b95`
- **Official Building Name:** Ernest C. Young Hall (`YONG`, Building #1281, formerly Graduate House East)
- **Address:** 155 S. Grant Street, West Lafayette, IN 47907
- **Purdue GIS Record:** `FID = 70` (`BLDG_ABBR = YONG`, `Shape__Area = 3443.40 m²`, 34-vertex polygon, `audit/massing_young_hall_yong_cae1b95/second_pass/baseline/footprint_gis_fid70.json`)
- **Built / Style:** 1968 (Walter Scholer & Associates; renovated 2005–2010 into Purdue's primary Graduate School, Student Services & Academic Advising administrative tower), Mid-Century Modernist International Style 10-story slab high-rise.
- **Manifest Coordinate Contract:**
  - `local_coordinates: true`
  - `placement_origin_xy_m: [260.9056854248047, -503.5166015625]`
  - `Scene: Building_massing_young_hall_yong_cae1b95`
  - `Collection: Asset_massing_young_hall_yong_cae1b95`
  - `Root Empty: AssetRoot_massing_young_hall_yong_cae1b95` at `(0, 0, 0)`
  - Local XY Footprint Span: `X ∈ [-19.282, +13.442] m` (`32.72 m`), `Y ∈ [-61.086, +61.086] m` (`122.17 m`, essentially aligned N–S within `< 0.5°`!).

---

## 1. Verified Primary Sources (`audit/massing_young_hall_yong_cae1b95/second_pass/sources/`, 22 files)
1. **12 Encircling Rectilinear Google Street View Views (`sv_01..sv_12`, incl. March 2026 leaf-off):**
   - `sv_01_east_canopy_closeup.jpg` (Mar 2026): Straight-on East Grant St. facade showing the **5-barrel scalloped white thin-shell concrete porte-cochère canopy** on slender round white columns, 3 pairs of glazed main lobby entrance doors, flanking floor-to-ceiling storefront bays, brushed-aluminum `YOUNG HALL` letters on stack-bonded red-brown brick, and 9 upper curtain-wall stories (`F2–F10`).
   - `sv_02_east_south_facade.jpg` & `sv_03_east_north_facade.jpg` (Mar 2026): Full East elevation confirming **3 stepped 10-story slab blocks** separated by wide smooth buff Indiana limestone vertical shear piers, exact window column counts (**7** South wing, **19** Central block, **7** North wing), ground-floor limestone piers + stack-bonded red brick + 4-pane clerestories, and **recessed 10-story transparent glass stairwell curtain walls** at BOTH SE & NE corners.
   - `sv_04_se_oblique_grant_wood.jpg` & `sv_05_south_end_wood_st.jpg`: Sheer windowless smooth buff Indiana limestone ashlar South end tower wall + recessed cantilevered SE corner entry canopy.
   - `sv_06_sw_oblique_wood_lot.jpg`, `sv_07_sw_close_west_facade.jpg`, `sv_08_west_facade_from_sw.jpg` (Mar 2026 leaf-off): Full West elevation proving identical **seafoam/ice-blue-green enameled glass curtain wall + clear vision windows** on the West face, **elevated West elevator overrun penthouse (`34.75 m`)**, **SW 1-story brick/limestone projecting base wing (`4.4 m`)** with 3 stack-bonded brick bays, recessed central West 1F strip windows, and **SW 10-story glass corner stairwell**.
   - `sv_09_east_south_canopy_obq.jpg`, `sv_10_east_north_canopy_obq.jpg`, `sv_11_east_sign_and_base.jpg`, `sv_12_ne_oblique_grant.jpg` (Mar 2026 leaf-off): Exact close-up of the **1:2 curtain-wall grid rhythm** (`[Window | Seafoam | Seafoam]`), white horizontal spandrel/parapet bands, Grant St. semicircular driveway & limestone block planter wall, and North sheer Indiana limestone end tower.
2. **Aerial & Footprint Overlays:** `aerial_esri_z20_raw.png`, `aerial_esri_z20_roof.png`, `aerial_esri_z20_gis_overlay.png`, `esri_aerial_yong.jpg` — verifying exact 34-vertex GIS FID 70 alignment, 3 stepped dark-EPDM flat roofs, raised central mechanical penthouse, higher West elevator overrun, East 5-barrel ribbed canopy, and 3 low 1-story West base projections.
3. **Indiana 2018 3DEP LiDAR NDHM (`ndhm_heights_2018.json`, tile `in2018_30001880_12_ndhm.tif`, 5-ft grid):**
   - **10-Story Tower Parapet Rim:** `30.2 – 30.8 m` (modeled at **`30.40 m`** top of limestone coping!)
   - **Recessed Flat EPDM Roof Deck:** `28.2 – 28.6 m` (modeled at **`28.50 m`**, giving an authentic `1.90 m` parapet screen!)
   - **Central Mechanical Penthouse (`Y ∈ [-19.5, +15.0], X ∈ [-10.5, -0.8]`):** `32.0 – 32.4 m` (modeled at **`32.25 m`**)
   - **West Central Elevator Machine Overrun Penthouse (`Y ∈ [-6.5, +0.5], X ∈ [-13.1, -7.0]`):** `34.5 – 34.8 m` (modeled at **`34.70 m`**, matching `max_m = 34.75 m`!)
   - **East 5-Barrel Scalloped Porte-Cochère Canopy (`X ∈ [+0.4, +13.44], Y ∈ [-5.45, +3.95]`):** `3.8 – 4.0 m` (modeled at **`3.95 m`** crown — fixing the first-pass error that extruded it to `31.09 m`!)
   - **Three West 1-Story Base Wings:** NW (`3.9 – 4.0 m`, modeled `4.10 m`), Central West (`4.6 – 4.7 m`, modeled `4.55 m`), SW (`4.4 – 4.6 m`, modeled `4.45 m`) — fixing the first-pass error that extruded all West base wings to `31.09 m`!
   - **North & South Cantilevered Corner Entry Canopies:** `3.5 – 3.7 m` (modeled at `3.60 m`).
4. **Archival & Signage References:** `purdue_young_hall_facade_reference.jpg` (confirming stack-bonded red-brown brick + brushed-silver sans-serif `YOUNG HALL` letters + buff limestone piers) and Purdue Archives photos `1415`, `1417`, `1418`.

---

## 2. Exact Floor Elevations & Architectural Massing Plan
Reconciling Purdue GIS `FID 70` floor levels (`F01=0.0 ft`, `F02=13.1 ft`, `F03..F10` at `+8.75 ft = +2.667 m` intervals) with 2018 LiDAR (`28.50 m` roof deck, `30.40 m` parapet):
- **Floor 1 (Ground Floor Lobby, DRC, Graduate School Counters, Commons & Mechanical/Service Base):** `Z_F1 = 0.08 m` -> `Z_F2 = 4.05 m` (tall `3.97 m` story; ceiling `3.60 m` in lobby/offices).
- **Floors 2 – 10 (9 Identical Upper Administrative & Advising Tower Stories):** Each `2.70 m` floor-to-floor (`Z_k = 4.05 + (k - 2) * 2.70 m` for `k = 2..10`: `4.05, 6.75, 9.45, 12.15, 14.85, 17.55, 20.25, 22.95, 25.65 m`), F10 ceiling at `28.10 m`, recessed dark-EPDM roof slab at **`28.50 m`**, limestone parapet coping at **`30.40 m`**.
- **Curtain-Wall Elevation System (Floors 2–10, East & West):**
  - Crisp **white porcelain spandrel band** at base of F2 (`Z = 4.05..4.68 m`) and **white porcelain parapet band** above F10 (`Z = 28.55..30.15 m`), plus vertical **white border stripes** framing each wing beside the smooth buff Indiana limestone shear piers.
  - Exact **`1:2` vertical module rhythm (`[Clear Vision Window | Seafoam Panel | Seafoam Panel]`)** across **7** South-wing window columns, **19** Central-slab window columns, and **7** North-wing window columns on BOTH East and West faces — framed in satin anodized silver aluminum mullions (`PM/YONG_Alum_Silver`), with **100% transparent glass (`0` blocked panes!)** opening directly into furnished real offices & corridors behind every single window!
- **4 Recessed Full-Height 10-Story Glass Corner Stairwells (SE, SW, NE, NW):**
  - Full-height transparent aluminum-mullioned curtain walls tucked behind the sheer windowless buff Indiana limestone North (`Y = +61.08`) and South (`Y = -61.08`) end towers, housing **continuous real 10-story switchback steel/terrazzo stairs** with smooth sloped soffits & code-compliant guardrails visible straight through the glass!

---

## 3. Complete Walkable 10-Story Interior Program (100% Native Illumination)
- **Floor 1 (`Z = 0.08 .. 3.65 m`):**
  - **Grand Central Atrium & Main Entrance Lobby (`Y = -12 .. +12`):** Polished cream/charcoal terrazzo flooring, brushed-bronze & walnut reception/information desk with Purdue **`ERNEST C. YOUNG HALL`** architectural wall sign, lounge seating clusters with rounded sofas & walnut coffee tables, glowing recessed circular downlights & linear pendants, and central **4-car brushed-stainless Elevator Bank** (`X = -11.5 .. -7.5, Y = -6.0 .. +4.0`) + backlit directory!
  - **South Wing F1 (`Y = -57 .. -12`):** **Disability Resource Center (DRC, Room 105)** reception suite, accessible testing & consultation rooms, South multi-fixture ADA Men's & Women's Restrooms (true hollow recessed quartz/porcelain sinks, gooseneck chrome faucets, tiled stalls & mirrors), and **SW West-Wing Testing & Resource Commons** (`X = -17.1 .. -12.9`).
  - **North Wing F1 (`Y = +12 .. +57`):** **The Graduate School Welcome Center & Service Counters**, seminar/orientation conference room, North multi-fixture ADA Restrooms, and **NW West-Wing Student Services Commons / Study Lounge** (`X = -18.0 .. -13.5`).
  - **Central West 1-Story Service & Mail/Receiving Wing (`X = -17.7 .. -13.9, Y = -8.3 .. +5.0`):** Finished mailroom, copy center, and rear West entrance vestibule.
- **Floors 2 – 10 (`Z = 4.05 .. 28.10 m`, ALL 9 upper stories completely built & walkable!):**
  - Central **double-loaded carpeted/terrazzo spine corridor** connecting the **4-car Central Elevator Lobby** (`Y = -6..+4`) to **ALL 4 full-height glazed corner stairwells** (SE, SW, NE, NW)!
  - **Multi-fixture ADA Restrooms** flanking the central elevator core on upper floors!
  - **Furnished perimeter Administrative, Advising & Academic Office Suites & Glass-Front Conference Rooms** lining BOTH the East and West curtain walls on EVERY floor (`F2` Pre-Professional Advising, `F3` Administrative Suites, `F4` Ethics & Compliance / Title IX, `F5` Study Abroad & ISS Global Commons, `F6` Exploratory Studies & HHS Advising, `F7` Academic Advising Admin, `F8` OGSPS & Interdisciplinary Graduate Programs, `F9–F10` Executive Administrative Suites & Panoramic 10th-Floor Boardrooms) — with every partition wall landing strictly on **opaque seafoam curtain-wall piers** so **0 / N exterior vision windows are ever blocked or bisected**!!
