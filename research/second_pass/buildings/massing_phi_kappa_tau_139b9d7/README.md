# Rank 213: Phi Kappa Tau Fraternity — Lambda Chapter (`massing_phi_kappa_tau_139b9d7`)

## 1. Identity & Manifest Contract
- **Asset ID:** `massing_phi_kappa_tau_139b9d7`
- **Scene:** `Building_massing_phi_kappa_tau_139b9d7`
- **Collection:** `Asset_massing_phi_kappa_tau_139b9d7`
- **Root Empty:** `AssetRoot_massing_phi_kappa_tau_139b9d7` at `(0, 0, 0)`
- **Kind & Placement:** `massing` — **WORLD campus coordinates** (identity transform), locked directly to Purdue GIS **FID 820** (`416 N Chauncey Ave, West Lafayette, IN 47906`, historic Theta Tau Phi Chapter house opened 2002, now occupied by Phi Kappa Tau Lambda Chapter).
- **Assessor Record:** Tippecanoe County Parcel PIN `164023000702`, Year Built `2002`, `FinishLivingArea = 9,918 sq ft` (3 full walkable residential/chapter levels over elevated split-face CMU basement).

## 2. Authoritative Primary Sources (14 Indexed in `sources/source_index.json`)
- **Purdue BuildingShapes GIS FID 820 (`fid820_arcgis_snapshot.json`, `fid820_geometry_summary.json`):**
  - Exact 6-vertex closed orthogonal-stepped footprint (`593.19 m²`, perimeter `110.51 m`):
    - `V0 (NW)`: `(588.439, 107.991)`
    - `V1 (NE)`: `(600.659, 108.391)` (`V0->V1 = 12.24 m`, North gable)
    - `V2 (E-step)`: `(600.525, 84.756)` (`V1->V2 = 23.64 m`, East 3-story clapboard facade)
    - `V3 (SE-in)`: `(596.043, 84.705)` (`V2->V3 = 4.48 m`, SE step-in wall)
    - `V4 (SE-S)`: `(596.031, 78.705)` (`V3->V4 = 6.00 m`, SE return)
    - `V5 (SW)`: `(587.807, 78.722)` (`V4->V5 = 8.36 m`, South brick gable; `V5->V0 = 29.27 m`, West Chauncey Ave hero facade!)
- **Esri World Imagery z19 (`esri_z19_pkt_aerial.jpg`, `pkt_gis_fid820_overlay.jpg`):** Confirms exact N-S ridge alignment, West Chauncey Ave frontage, East asphalt parking lot & basketball court behind `V1-V2-V3-V4`.
- **2018 Indiana 5-ft 3DEP LiDAR NDHM (`lidar_ndhm_pkt.json`, tile `in2018_29901880_12_ndhm.tif`):**
  - `ALL_FOOTPRINT`: median `11.51 m`, p75 `12.49 m`, p90 `13.62 m` (measured relative to sloping East lot grade; West Chauncey datum sits ~1.2 m higher -> true building height above West sidewalk datum: elevated stone plinth `1.30 m`, West main eave `7.55 m`, East 3F eave `9.95 m`, 3-story tan-brick pavilion gable peaks `10.55 m`, main roof ridge `11.35 m`).
- **Official Chapter Exterior Photos (`pkt_house_416_chauncey.png`, `new_letters_at_416_chauncey.jpg`) & 6 Multi-Angle Google Street View Captures (`gsv_01..06`, July 2023 & March 2026):**
  - **West Hero Facade (7 Symmetrical Bays along N. Chauncey Ave):**
    - Elevated grey split-face CMU basement plinth (`Z = 0..1.30 m`) w/ tan brick soldier course & white limestone cap.
    - Two-tone masonry: rich variegated reddish-brown brick on Bays 1, 3, 4, 5, 7 + **two projecting 3-story warm tan/buff brick pavilion towers** on Bays 2 & 6 framed by **alternating white Indiana limestone quoins** rising through the eave into full white-pedimented gable wall-dormers (`gsv_02`, `pkt_house_416_chauncey.png`).
    - Grand Center **4-Column White Tuscan Portico** (Bay 4) on elevated stone deck w/ central concrete entry steps, black wrought-iron handrails/guardrails, white triangular pediment displaying crimson serif **`Φ Κ Τ`** letters, centered dark-wood entry door crowned by white **`416`** triangular pediment + 4 flanking pedimented windows + 5 upper 2F windows (`new_letters_at_416_chauncey.jpg`).
    - Two compact light-grey horizontal clapboard gabled attic dormers (Bays 3 & 5), flared white limestone keystone window lintels, white corner quoins, tan vertical downspouts, red `FDC` plaque at NW base (`gsv_05`), dark charcoal asphalt shingle gable roof.
  - **South Brick Gable (`gsv_03`) & North Brick Gable (`gsv_01`, `gsv_05`):** Reddish-brown brick with two horizontal tan/limestone belt courses, white corner quoins on West corners, 1F/2F/3F white 6/6 sash windows, galvanized kitchen exhaust fan on North basement wall (`gsv_01`), and bike rack at South base (`gsv_03`).
  - **East Rear 3-Story Light-Grey Clapboard Siding Facade (`gsv_03`, `gsv_06`):** Entire East rear volume (`V1->V2` & `V2->V3` step) is clad in light-grey horizontal siding rising 3 full stories with **two projecting 3-story vertical gabled bay projections**, white 6/6 windows, rear 1F white entrance canopy, East asphalt parking lot w/ basketball hoop & tubular steel safety railing!

## 3. Architectural Interior Program (3 Full Walkable Floors — 9,918 sq ft)
1. **Level 1 (`Z = 1.30..4.30 m`, Main Social & Chapter Floor):**
   - **Grand Entry Foyer & Composite Hall:** Hardwood oak plank floor, crimson/gold **`Φ Κ Τ — LAMBDA CHAPTER • EST. 1920`** crest & composite photo gallery wall, grand oak staircase w/ turned balusters ascending to 2F & 3F, coat closet.
   - **Formal Chapter Living / Fireplace Parlor (SW Wing):** Coursed Indiana limestone fireplace w/ charred oak logs & mantle, rolled-arm navy/crimson leather sofas w/ gold throw pillows, oak coffee table, upright/baby grand piano & bookshelves.
   - **Brotherhood Dining Hall (NW Wing):** Long oak banquet tables w/ curved upholstered chairs, framed Purdue/Phi Tau heritage prints, chandelier pendants, buffet sideboard.
   - **Commercial Chapter Kitchen (North-East):** Quarry-tile floor, subway backsplash, commercial stainless range & exhaust hood, double-door stainless fridge, center stainless prep table & pantry shelving.
   - **Billiards & Rec Lounge (SE Step-In Wing):** Regulation green-felt pool table w/ 16-seg spherical balls & cue rack, ping-pong table w/ thin mesh net, flat-screen game TV lounge & sofa.
   - **1F ADA Powder / Guest Restroom (East-Center):** 4-wall white subway tile, 12" ceramic floor tile, frosted privacy window, granite vanity w/ hollow porcelain sink, bronze mirror + light bar, sculpted toilet & chrome ADA grab bars.
2. **Level 2 (`Z = 4.30..7.30 m`, Residential Suites, Study Library & Communal Bath):**
   - Double-loaded carpeted central corridor (`N-S` spine) w/ wood suite doors, room number plaques (`201–210`), fire extinguisher cabinet & switchback North/South stairs.
   - **2F Chapter Study Library (West Center overlooking Portico):** Oak study tables w/ laptops & curved chairs, stocked floor-to-ceiling bookshelves, `CHAPTER STUDY & PHILANTHROPY` whiteboard.
   - **8 Furnished Double Residential Bedrooms (NW, NE, SW, SE bays):** Slatted oak loft/bunk beds w/ crimson/gold/navy bedding, oak study desks w/ chairs & laptops, dressers, rugs & posters.
   - **2F Communal Brother Bathroom (East-Center):** 4-wall subway tile, ceramic floor tile, frosted privacy windows, 3-sink granite vanity w/ hollow porcelain bowls & wide mirror, 2 grounded stalls (1 open showing sculpted toilet + grab bars), and 2 tiled walk-in shower alcoves w/ chrome showerheads.
3. **Level 3 (`Z = 7.30..10.10 m`, Attic Residential Wing, Chapter Room & Laundry):**
   - Vaulted/dormered attic corridor connecting **6 Furnished 3F Residential Suites** (including the sunlit **North & South 3-Story Tan-Brick Pavilion Suites**!), **3F Formal Chapter Meeting / Ritual Room** w/ tiered seating & podium, and **Central House Laundry** (4 circular-porthole front-load washers/dryers, folding counter & hampers).
