# Rank 97 — Franklin Levering Cary Quadrangle South (`CQS`)

- **Asset ID:** `massing_cary_quadrangle_south_cqs_7ee2283`
- **Purdue Code / GIS:** `CQS` / Purdue Building Shapes `FID 653`
- **Address:** 1016 W. Stadium Ave, West Lafayette, IN 47906
- **Architect / Era:** Walter Scholer (1939–1940), Collegiate Gothic / Tudor Revival
- **Manifest Contract:**
  - `placement_transform`: **Identity (Campus World Coordinates, meters)**
  - Scene: `Building_massing_cary_quadrangle_south_cqs_7ee2283`
  - Collection: `Asset_massing_cary_quadrangle_south_cqs_7ee2283`
  - Root Empty: `AssetRoot_massing_cary_quadrangle_south_cqs_7ee2283` at `(0, 0, 0)`
  - Exact World Bounds: `X = [-447.6234, -277.5606]` (`170.06 m`), `Y = [477.3015, 525.4643]` (`48.16 m`), `Z = [0.00, 22.125]` m
  - Symmetric Local Coordinate Frame: `CX_SYM = -362.1071`, `CY_SYM = 501.3711`, `THETA = -1.399474°`, `u ∈ [-85.161, +84.787]`, `v ∈ [-23.133, +23.942]`

## Primary Evidence Inventory
All 19 primary sources are stored in `audit/massing_cary_quadrangle_south_cqs_7ee2283/second_pass/sources/` (`source_index.json`):
- **GIS & Baseline:** `purdue_gis_fid653_cqs.geojson` (341 vertices), `baseline_loops.json` (verified 72 Z levels).
- **2018 3DEP Statewide LiDAR NDHM:** Sampled from Indiana 5-ft tile `in2018_29951885_12_ndhm.tif` (`ndhm_heights_2018.json`).
- **Aerial Imagery:** `indiana_2023_orthophoto_cqs.jpg` & `cqs_orthophoto_footprint_overlay.png`.
- **Exterior Ground Photos:** `cary_south_wikimedia_2006.jpg` + **9 verified April 2026 leaf-off Google Street View photos** covering South forecourt, both Stadium Ave wings, SE & SW obliques, East University St gable end, West Russell St gable end, and North Courtyard face.
- **Interior Renovation Photos (SchoolDesigns.com):** `int_cqs_knight_spot_a.jpg`, `int_cqs_knight_spot_b.jpg`, `int_cqs_heritage_lounge.jpg`, `int_cqs_dining_lobby.jpg`.

## Measured Heights (2018 3DEP LiDAR NDHM + Baseline Verification)
| Architectural Element | Measured LiDAR / Baseline Height | Design Height |
|---|---:|---:|
| Forecourt Ground Datum | `0.02 m` | `0.00 m` |
| Limestone Base Plinth / Water Table | — | `0.00 – 1.05 m` |
| East/West 1-Story Tudor Limestone Entry Porches & East-North Service Annex | `3.06 – 4.40 m` | `3.80 m` |
| Main 3-Story Eave (North Bar, Connectors, East & West Wings) | `11.92 m` | `11.80 m` |
| Re-entrant Crenellated Stair Entry Towers (`|u| = 43.0..45.6`) | — | `13.80 m` |
| Flanking 4-Story Crenellated Shoulder Wings (`|u| = 7.1..11.5`) | `15.40 – 15.68 m` | `15.50 m` |
| Main Variegated Slate Roof Ridges | `16.33 – 16.81 m` | `16.50 m` |
| East & West End + Connector 4-Pot Brick/Limestone Chimneys | `19.15 – 19.69 m` | `19.40 m` |
| Central Gatehouse Stepped Battlement Gable (between towers) | `19.27 – 21.0 m` | `20.80 m` |
| All 4 Octagonal Crenellated Towers (SW, SE, NW, NE) | `22.06 – 22.16 m` (baseline `22.125 m`) | `22.10 m` |

## Exterior Architectural Massing & Facade Articulation
1. **Central Gatehouse & Quadruple Octagonal Towers (`u ∈ [-11.53, +11.53]`, `v ∈ [+6.85, +23.69]`):**
   - **4 Octagonal Crenellated Towers (`22.10 m`):** SW/SE (`u = ±4.88, v = +8.94`) & NW/NE (`u = ±4.90, v = +22.49`) with alternating Indiana limestone corner quoins, horizontal limestone belt courses, 5 tiers of dark-bronze windows, and crenellated limestone parapets.
   - **South Central Gatehouse Bay (`u ∈ [-2.68, +2.69]`):** Ground-level grand pointed-arch 3-lancet Gothic tracery window overlooking a wide balustraded Indiana limestone terrace; 2F–3F projecting 5-faceted carved Indiana limestone oriel window on stepped limestone corbels with Gothic blind-tracery spandrels & miniature battlement cresting; 4F triple recessed windows; carved limestone Purdue/Cary crest shield beneath a stepped crenellated gable (`20.80 m`).
   - **North Central Courtyard Bay:** Matching 4-story limestone-mullioned triple window stack & stepped parapet between the North twin towers (`sv_north_courtyard_center.jpg`).
   - **Flanking 4-Story Crenellated Shoulder Wings (`|u| ∈ [7.07, 11.53]`, `15.50 m`):** Deep carved pointed-arch Indiana limestone Gothic entry portals on BOTH South and North faces approached by broad stone stairs with wrought-iron handrails and open-cage post lanterns; paired windows on F2–F4.
2. **Inner North Bar Residential Spans (`|u| ∈ [11.53, 29.20]`, `v ∈ [+8.36, +23.08]`):**
   - 3-story red Collegiate Gothic brick with limestone plinth, South low limestone arcaded terrace balustrade, rhythmic quoined dark-bronze windows, and intersecting weathered brown-charcoal slate roof (`16.50 m` ridge) with hipped slate dormers.
3. **Twin N–S Connector Arms (`|u| ∈ [29.20, 43.02]`, `v ∈ [-23.13, +23.94]`):**
   - Steep South-facing brick cross-gables with **2-story projecting 3-faceted carved Indiana limestone bay windows** (`v = -23.13`) topped by crenellated limestone parapets, 3F triple mullioned windows, triple stepped attic peak windows, corner quoins, and tall 4-pot chimneys.
4. **Twin East & West Stadium Ave Wings (`|u| ∈ [43.02, 85.16]`, `v ∈ [-21.31, -7.15]`):**
   - Re-entrant **crenellated stair entry towers** (`|u| ∈ [43.01, 45.60]`) with Tudor limestone doorways, stone stairs, single quoined stair windows & crenellated parapets (`13.80 m`).
   - South Stadium Ave rhythm: 3-window brick bay + dormer → **full-height 3-story carved Indiana limestone 2-window vertical bay** (`|u| ∈ [53.65, 58.79]`) → 3-window brick bay + dormer → **projecting brick cross-gable** (`|u| ∈ [66.84, 75.76]`, quoins, 3 windows/floor, arched attic window) → 2-window end bay.
   - **East (University St) & West (Russell St) Gable Ends:** 1-story projecting carved limestone Tudor entrance vestibule (`3.80 m`) with flat balustraded parapet & double bronze/glass doors, 3 brick stories, round-arched attic peak window, and **4-pot brick/limestone chimneys (`19.40 m`)**.
   - **East-North 1-Story Dining/Service Annex (`u ∈ [+58.42, +75.85]`, `v ∈ [-7.15, -2.24]`, `3.80 m`):** Flat-roofed brick/limestone commercial kitchen & service wing matching `cqs_orthophoto_footprint_overlay.png`.

## Verified Walkable Interior Program (100% Native Invisible Cycles Lighting)
- **Level 1 (`Z = 0.60 m`):**
  - **Central Main Office & Heritage Commons Lobby (`u ∈ [-11.2, +11.2]`, `v ∈ [+9.2, +22.2]`):** Connected directly through BOTH South and North pointed-arch Gothic entry portals; warm stone tile floor, mahogany wainscoting, multi-globe brass chandeliers, Cary Main Office reception desk with emerald banker's lamp & crisp carved Roman serif `CARY QUADRANGLE SOUTH — EST. 1939` brass heritage plaque, grand Gothic tracery window overlooking South Forecourt.
  - **Formal Collegiate Gothic Heritage Lounge (West North Bar, `u ∈ [-28.8, -11.5]`):** Faithful to `int_cqs_heritage_lounge.jpg` — carved Indiana limestone Gothic fireplace with round oak-framed mirror above, mahogany wainscoting, deep navy/charcoal club armchairs, warm oak coffee tables, bookshelves, framed painterly campus art & table lamps.
  - **Cary Knight Spot Grill & Student Dining Café (East Wing & East-North Service Annex, `u ∈ [+45.8, +80.8]` + Annex):** Faithful to `int_cqs_knight_spot_a.jpg` & `b.jpg` — sweeping curved dropped bronze/wood ceiling soffit, mosaic-tiled cylindrical structural columns, curved stained terracotta & charcoal floor bands, curved high-top bar counter with crimson stools, round wood café tables with curved-back black steel chairs, tufted crimson banquette booths, illuminated order counter with packed `KNIGHT SPOT GRILL` menu board, and stainless commercial grill kitchen in the North Service Annex.
  - **East North Bar Study/Recreation Commons, West Wing Renovated Suites, Tiled Community Restrooms & 4 Code-Compliant Grounded Switchback Stairwells** (`|u| = 44.3` stair towers + `|u| = 79.0` end stairwells).
- **Level 2 (`Z = 4.20 m`) & Level 3 (`Z = 7.80 m`):**
  - **Central 2F & 3F Oriel Great Reading & Study Lounges (`u ∈ [-11.2, +11.2]`):** Open directly into the 5-faceted carved limestone South Oriel window and North triple window stack, furnished with walnut study tables, contoured chairs, stocked oak bookcases, woven medallion rugs & warm chandeliers.
  - **Double-Loaded Residential Wings across North Bar, Both Connectors, and East & West Wings:** Carpeted central corridors with oak baseboards, brass-lever cased suite doors with numbered plaques, furnished **Cary South Renovated Double Suites** (draped overhanging bedding, plump rounded pillows, twin oak desks with monitors/lamps, contoured curved-back swivel chairs, 3-drawer dressers, painterly campus art), and **Tiled Semi-Private/Community Restrooms** (full-height flush subway shower tile, crystal-clear glass enclosures, gleaming metallic chrome faucets/showerheads, punched quartz countertops with true recessed porcelain basins & oak-framed mirrors).
- **Level 4 (`Z = 11.40 m`, Central Gatehouse & Shoulder Wings):**
  - **4F Central Tower Club & Heritage Archive Room** inside the tall central tower block overlooking both South Forecourt and North Courtyard.
