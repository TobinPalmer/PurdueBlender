# Rank 129: Frances M. Shealy Residence Hall (`massing_shealy_frances_m_residence_hall_a210e50`) — Second-Pass Research Dossier

## 1. Identity & Architectural Provenance
- **Official Name:** Frances M. Shealy Residence Hall (`SHLY`, Building `1190`, originally *North Hall* / *Women's Residence Halls Unit B*)
- **Address:** 207 N. Russell St., West Lafayette, IN 47906-4238 (fronting 3rd Street circular fountain plaza on the North and the formal Windsor Courtyard on the South)
- **Completed / Dedicated:** January 10, 1937 (named for sisters Frances, Emma, and Josephine Shealy of Delphi, Indiana)
- **Architect:** Walter Scholer / Scholer Corporation (English Collegiate Tudor Revival, exact mirror-twin of 1934 Ophelia Duhme Hall across the Windsor Courtyard; 2000s historic interior renovation by A2SO4 Architecture)
- **Asset & Manifest Contract:**
  - `.blend`: `modular/buildings/massing_shealy_frances_m_residence_hall_a210e50.blend`
  - `Scene`: `Building_massing_shealy_frances_m_residence_hall_a210e50`
  - `Collection`: `Asset_massing_shealy_frances_m_residence_hall_a210e50`
  - `Root`: `AssetRoot_massing_shealy_frances_m_residence_hall_a210e50` at `(0, 0, 0)` (Campus World Space, `identity`, meters)
  - Baseline world AABB: `X = [-629.063, -561.496]`, `Y = [-169.567, -134.168]`, `Z = [0.000, 18.300]`

## 2. Footprint, Symmetry & Measured Elevations
- **Official Footprint (`purdue_gis_FID277_shealy_hall.json`, 56 vertices, `1,815.01 m²`):**
  - Symmetric **boomerang / chevron V-plan** opening southward onto the formal Windsor Courtyard!
  - Central North-facing entrance block (`v09–v10`, `12.998 m` wide at `V = 0`, E-W tilt `+0.2917°` around origin `(-595.416, -134.392)`), aligned directly with the South Courtyard entrance (`v36–v37`, `5.767 m` wide at `V = -13.322 m`) — matching the Purdue Archives record that the lobby doors of Duhme, Shealy, Warren, and Vawter align along a single N-S axis.
  - **West Wing** extends SW at `-135°` (`+45°` outer face) and **East Wing** extends SE at `-45°`, each `11.274 m` wide at the stepped outer end gables (`v28–v29` SE, `v44–v45` SW), with exact mirror-symmetric outer cross-gable steps (`8.075 m` projecting cross-gable + `3.047 m` recessed link + `4.266 m` end bay on both outer and courtyard faces).
  - **Two 1-story projecting 3-sided polygonal bay windows** encoded directly in GIS `FID 277`:
    1. **NW inner wing (`v01–v05`):** right beside the North central gable (`1.225 × 1.963 × 1.224 m`)
    2. **NE mid-wing (`v16–v20`):** on the East wing outer face (`1.224 × 2.700 × 1.225 m`)
- **Official Purdue GIS Floor Elevations (`FID 277`) Reconciled with 2018 Indiana QL2 3DEP 5-ft LiDAR (`ndhm_heights_2018.json`):**
  - **Basement (`B`):** `Z = -2.41 m` (`-7.9 ft`) floor; raised brick foundation plinth `Z = 0.00..1.18 m` with stone-framed paired basement windows + continuous chamfered **Indiana limestone water-table belt course** at `Z = 1.18 m`. Connects to the Windsor underground tunnel network.
  - **1st Floor (`F01`):** `Z = +1.22 m` (`+4.0 ft`) floor -> `Z = 4.85 m` (`3.63 m` / `11.9 ft` tall grand public floor: central Tudor lobby, former grand dining room converted into colonnaded slate-floor study hall along the NW wing with tall transomed windows, paneled parlor/reading lounge along the NE wing, limestone fireplaces, and entry staircases).
  - **2nd Floor (`F02`):** `Z = +4.85 m` (`+15.9 ft`) floor -> `Z = 7.92 m` (`3.07 m` / `10.1 ft` residential floor: single & double rooms ~`14' × 16'` / `11'4" × 16'3.5"` & `8'7" × 17'10"` per official Windsor layouts, central oak stair hall, study lounge, community bath).
  - **3rd Floor (`F03`):** `Z = +7.92 m` (`+26.0 ft`) floor -> `Z = 11.00 m` (`3.08 m` / `10.1 ft` wall-gable residential floor: main slate roof eave wraps at `Z = 10.20 m` with dramatic brick wall-gables, 4-light mullioned cross-gables, and 2-story crenellated oriel bays breaking above the eave).
  - **4th Floor (`F04`):** `Z = +11.00 m` (`+36.1 ft`) attic/dormer floor nestled beneath the steep `~50°` continuous slate roof (`Z_ridge = 17.00 m` verified across both wings & center in LiDAR; central North crow-stepped gable apex `18.37 m`; South courtyard gable `16.30 m`; West chimney `17.42 m`; East chimney `17.94 m`; NE-center chimney `17.40 m`; verdigris copper cupola on SW wing ridge).

## 3. Verified Exterior Architecture & Material Palette (`sv_01..09`, `esri_z20`)
- **Masonry:** Deep variegated Purdue russet-red / maroon-brown brick (NOT pale pink!) with warm light-gray mortar; crisp **Indiana limestone** water table, alternating corner & window quoins, flat stone lintels, projecting sills, gable coping, stone ball/acorn finials, and carved Gothic tracery.
- **North Front Entrance (`v09–v10`, 3rd St. Plaza — `sv_01`, `sv_05`):**
  - Crow-stepped limestone-coped central gable (`18.37 m` apex) with limestone finial.
  - Tudor-arched Indiana limestone portal with carved stone **lion holding a shield** relief centered directly over the arched dark oak double/arched entry door, hanging verdigris-copper Gothic wall lantern, bronze `SHEALY HALL` wall plaque, and limestone entry steps with black wrought-iron handrails.
  - Directly above the portal: **2-story cantilevered 3-sided Indiana limestone oriel bay** (`F02–F03`) supported on deeply stepped stone corbels, with 3 carved Gothic shield panels in the limestone spandrel between F02 and F03 and a crenellated stone parapet.
- **Outer Wing Elevations (`NW` & `NE`, `sv_02`, `sv_03`, `sv_04`, `sv_09`):**
  - 1F polygonal limestone-quoined bay windows capped with faceted weathered standing-seam copper roofs.
  - Tall 2-over-2 stone-mullioned transomed windows along F01 public rooms; paired dark-bronze casements on F02; rhythmic wall-gables on F03 including a broad **4-light mullioned cross-gable**, smaller paired wall-gables, a **2-story projecting crenellated brick-and-limestone rectangular oriel bay** (`F02–F03` with carved double-shield spandrel & battlemented stone parapet), flanking crenellated dormer, tall rectangular brick chimneys rising behind the crenellated bays, and full-height **8.08 m outer cross-gables** with F04 attic slit windows.
  - Dark weathered copper box gutters and vertical copper downspouts running cleanly between bays.
- **South Courtyard Elevation & Roof (`esri_z20_shealy_aerial.jpg`, `purdue_housing_windsor_exterior.jpg`):**
  - Continuous steep variegated charcoal-gray slate shingle chevron roof (`50°` pitch, ridge `17.00 m` — NO flat EPDM field!).
  - Aligned South Courtyard Tudor entrance (`v36–v37`) crowned by a limestone-coped South parapet gable (`16.30 m`), flanked by 3-story brick courtyard wings with paired casements, **4 pitched charcoal-slate F04 roof dormers** (2 per wing), **2 projecting 8.08 m courtyard cross-gables**, full-width limestone-coped SW & SE end parapet gables (`11.27 m` wide), secondary courtyard stair entries with stone walkways, and the oxidized verdigris-copper roof cupola on the SW wing ridge.

## 4. Documented Interior Architecture (A2SO4 Renovation, Purdue Archives & Windsor Housing)
- **1st Floor (`F01`, `Z = 1.22 m` — Grand Historic Tudor Public Floor):**
  - **Central Tudor Lobby (`U = -6..+6, V = -13..0`):** Direct N-S axis connecting the 3rd St. North entrance and Windsor Courtyard South entrance; geometric cream-and-charcoal **mosaic-tile floor**, quarter-sawn oak wainscoting & built-in oak bookcases, molded plaster coffered ceiling, reception desk & brass directory plaque, and grand carved **Indiana limestone fireplace** with framed Shealy portrait/crest overmantel.
  - **NW Wing Colonnaded Study Hall (Former Dining Room):** Documented A2SO4 renovation centerpiece! Cleft charcoal-gray **slate tile floor**, rhythm of **quarter-sawn oak colonnade piers & Tudor beamed ceiling**, tall transomed NW bay & wall windows flooding the study tables with natural light, built-in oak bookcases, study tables with brass banker lamps, and soft leather wingback armchairs.
  - **NE Wing Historic Parlor / Living Room & Music/Reading Alcove:** Warm herringbone oak floors, patterned Persian/collegiate rugs, carved Indiana limestone fireplace mantel with glowing hearth, upholstered Tudor sofas & armchairs, upright piano / reading tables, and built-in oak bookcases illuminated by the NE polygonal bay.
  - **Main Oak Grand Staircases** rising cleanly through F01 -> F02 -> F03 -> F04 with walnut/oak handrails, turned balusters, and landings.
- **2nd & 3rd Floors (`F02` `Z = 4.85 m`, `F03` `Z = 7.92 m` — Residential Wings):**
  - Double-loaded central corridors following the exact chevron geometry (terrazzo/carpeted corridor runners, oak wainscot trim, brass sconces, numbered oak dorm doors).
  - **Furnished Representative Windsor Student Rooms (Single `8'7" × 17'10"` & Double `11'4" × 16'3.5"` per official Purdue Housing layouts):** Warm beige-taupe carpet, cream plaster walls, oak desk + chair + lamp, Twin XL lofted/standard wooden beds with quilted duvets/pillows, oak dresser, built-in closet alcove, sunlit casement windows with sill depth and translucent curtains.
  - **2F Central Oriel Study Lounge** (inside the projecting North limestone oriel bay!) & **Community Restrooms / Shower Suites** (tiled floors & wainscot, marble vanity counters with mirrors & sinks, private toilet/shower stalls with chrome fixtures).
- **4th Floor (`F04`, `Z = 11.00 m` — Dormer Attic Suites & Quiet Study):**
  - Sloped plaster cathedral/knee-wall ceilings following the steep `50°` roof rafters, sunlit courtyard roof dormers & gable alcoves, student rooms and cozy gable reading nooks.
- **Basement (`B`, `Z = -2.41 m` — Windsor Tunnel Hub, Rec Lounge & Laundry):**
  - Documented Windsor underground tunnel corridor entrance (brick/plaster arched tunnel portal with directional signage to *Duhme / Warren / Wood / Windsor Dining Court*), cozy basement student recreation lounge (sofas, pool/foosball table, kitchenette, TV wall), and resident laundry room (front-load stainless washers/dryers, folding tables, utility sink).

## 5. Sources Stored on Disk (`audit/massing_shealy_frances_m_residence_hall_a210e50/second_pass/sources/`)
1. `sv_01_north_center_3rd_st.jpg` through `sv_04_west_wing_nw_close.jpg` (direct Street View of Shealy Hall North & NW/NE elevations)
2. `sv_05_south_courtyard_2023.jpg`, `sv_06_sw_wing_2023.jpg`, `sv_07_se_wing_2023.jpg`, `sv_09_sw_courtyard_2023.jpg` (16K 2023-07 close-ups of Walter Scholer mirror-twin Duhme Hall confirming exact brick/limestone/slate/copper/oriel detailing)
3. `purdue_housing_windsor_exterior.jpg` (official Purdue Housing Windsor courtyard photo)
4. `esri_z20_shealy_aerial.jpg`, `esri_z20_footprint_overlay.jpg`, `esri_z19_windsor_context.jpg` (high-res leaf-off Esri aerials + GIS overlay)
5. `purdue_gis_FID277_shealy_hall.json` (official 56-vertex GIS polygon & floor elevations)
6. `ndhm_heights_2018.json` (2018 Indiana QL2 3DEP 5-ft LiDAR NDHM height matrix)
7. `source_index.json` (complete structured index)
