# Second-Pass Architectural Research Dossier: Jimmy John's (311 W. State St.)

- **Rank:** 141 (`massing_jimmy_john_s_12edba1`)
- **Official Store:** Jimmy John's Gourmet Sandwiches — Store #9006, 311 W. State Street, West Lafayette, IN 47906 (Chauncey Village / Purdue Campus South Edge)
- **Coordinates (WGS84):** `40.423787° N, -86.908399° W`
- **Primary Footprint Sources:**
  - **Indiana Building Footprints 2016–2020 (LiDAR 2018, OBJECTID `443017`):** Exact `13.700 m × 18.880 m` (`258.65 m²`) orthogonal rectangle tracking the deep overhanging gable roof perimeter (`CX = 449.5501, CY = -401.1609`, rotated `THETA = -10.3147°`).
  - **OpenStreetMap Way `116427223`:** Nested `~12.15 m × 17.65 m` (`209.25 m²`) wall footprint sitting cleanly inside the deep `0.70–0.99 m` Mid-Century roof eaves.

## Critical Architectural Discoveries vs. Legacy First-Pass Model
The legacy first-pass model (`build_massing_jimmy_john_s_12edba1.py`) misread an undated side photo as a generic flat-shed box sloping East–West with a small round sign on the NW corner and zero interior. Our **May 2026 / March 2026 / 2015 encircling Google Street View photos (`gsv_01..13`) + Esri z20 aerial** prove the true building is a **striking Mid-Century Modern front-gabled glass pavilion facing NORTH onto W. State Street**:

1. **Roof Form & Exact Photogrammetric Heights (`gsv_01_north_front_state_st.jpg`, `esri_z20_aerial_clean.png`):**
   - **Symmetric low-slope front-facing gable roof** (ridge running North–South down exact center `u = 0.0`, `2.9:12` pitch / `13.8°`), clad in weathered dark charcoal-gray architectural shingles with bold **`0.42 m` matte charcoal-black angled gable/eave fascia** (`Z_EAVE_SOFFIT = 2.86 m`, `Z_EAVE_TOP = 3.28 m`, `Z_RIDGE_SOFFIT = 4.44 m`, `Z_RIDGE_TOP = 4.98 m`).
   - Deep `~0.99 m` North front gable overhang sheltering the storefront and `0.70 m` West/East side overhangs (`u ∈ [-6.85, +6.85], v ∈ [-9.44, +9.44]`).
   - Two galvanized rooftop kitchen exhaust mushroom fans on the South rear roof half (`gsv_06`, `esri_z20_aerial_clean.png`) + commercial HVAC RTU condenser.

2. **Iconic Mid-Century Modern Angled-Strut Trapezoidal North Storefront (`gsv_01_north_front_state_st.jpg`, May 2026):**
   - Two bold **inward-canted cool-gray stucco structural piers** (`/` left, `\` right) framing a sweeping 6-bay central trapezoidal aluminum-and-glass storefront (center clear-anodized double glass entry doors w/ push bars + 2 flanking sidelites + 2 outer angled trapezoid window bays), plus **two outer angled triangular/trapezoidal glass wing bays** wrapping cleanly to the NE and NW corners.
   - **Centered Circular Black-White-Red `"JIMMY JOHN'S SANDWICHES • JJ"` Medallion Sign** mounted directly at the front gable apex above the double entry doors.
   - **Glowing Red Neon `"FREE SMELLS"` Signs** suspended inside the upper-left North trapezoidal bay (`gsv_01`) AND inside the West storefront dining bay (`gsv_02`, `gsv_11`), plus crisp window decals (`"Certified TRAINING STORE"`, round JJ logo, `"FRESH BAKED BREAD"`).
   - **Front Outdoor Sidewalk Patio (`gsv_01`):** Raised concrete patio deck enclosed by a **black vertical-picket wrought-iron patio railing** with a central walk-through aligned to the front doors, furnished with black round mesh café tables & chairs.
   - **Tall NW Corner Pylon Sign (`gsv_01`, `gsv_02`, `gsv_11`):** Matte-black square steel pole at the NW sidewalk edge carrying a double-sided black lightbox (`[JJ Medallion | JIMMY JOHN'S]`).

3. **West, South & East Elevations (`gsv_02`, `gsv_06`, `gsv_07`, `gsv_11`, `gsv_13`):**
   - **West Elevation (Parking Driveway):** North dining half (`v ∈ [-0.40, +8.45]`) is a continuous **5-bay floor-to-ceiling clear-anodized aluminum glass storefront** on a low concrete curb; South kitchen/BOH half (`v ∈ [-9.10, -0.40]`) is **2026-renovated cool-gray vertical ribbed/board-and-batten siding** with an employee bulletin board & utility meter/conduit.
   - **South Rear Elevation (`gsv_07`, `gsv_13`):** Full-width shallow gable wall in matching 2026 cool-gray vertical siding with **SW glazed delivery/side entrance door**, **two flush metal service/delivery doors** along the rear wall, overhead security floodlight, and exterior rear service bollards/grease-trap enclosure.
   - **East Elevation (`gsv_01` left, `gsv_03`):** Matching cool-gray vertical siding along the narrow side lot boundary next to the adjacent State Street building, with high frosted kitchen/restroom clerestory windows and downspout.

4. **Walkable 100% Native-Lit Interior Program (`12.30 m × 17.55 m` Single-Story Commercial Shell):**
   - **North Vaulted Dining Room (`v ∈ [+1.20, +8.20]`):** Dramatic sloped vaulted ceiling (`2.95 m → 4.38 m`) with exposed dark steel beams & industrial black-dome pendant lights; classic **Jimmy John's black-and-white checkered commercial tile floor**; iconic **red-and-black vinyl dining booths** along the East wall + **window-facing stainless/walnut bar counter with red-padded swivel barstools** along the West glazed storefront + central 4-top café tables; signature **Jimmy John's red-white-black humorous vintage wall signage** (`"FREE SMELLS"`, `"SUBS SO FAST YOU'LL FREAK"`, `"SANDWICHES"`) & red soda-fountain / Coca-Cola Freestyle beverage station + trash/tray receptacle!
   - **Central-East Order Counter, Sandwich Make-Line & Menu Boards (`u ∈ [-0.80, +5.95], v ∈ [-3.20, +1.20]`):** Long stainless-steel & black-tile customer queue counter with POS registers, **chip display rack** (Jalapeño, BBQ, Regular, Salt & Vinegar JJ Chips!), sneeze-guarded refrigerated **cold-table sandwich make-line** (lettuce, tomato, meats, mayo bins, slicing station), backlit **full-width overhead Jimmy John's Menu Board** (`ORIGINAL • FAVORITES • GIANT CLUBS`), and **stainless commercial bread proofer / French bread deck ovens** glowing behind the line!
   - **West-Center Hallway & Two Tiled ADA Restrooms (`u ∈ [-5.95, -2.40], v ∈ [-4.40, +0.40]`):** Separate **Men's** and **Women's** single-user ADA restrooms with black-and-white subway tile wainscot, seamless one-piece quartz/porcelain undermount vanities, framed mirrors, sculpted 24-segment ceramic ADA toilets, brushed-steel L-grab bars, paper-towel/soap dispensers, and cased doors off a cleanly lit vestibule!
   - **South Back-of-House Prep Kitchen, Walk-In Cooler & Delivery Dispatch (`v ∈ [-8.95, -3.40]`):** Stainless commercial prep tables, 3-compartment commercial pot-washing sink + sprayer + overhead shelving, **double-door stainless Walk-In Cooler/Freezer** (`+36°F`), commercial Hobart meat slicer station, dry-goods wire storage racks stocked with bread trays & pickle buckets, manager's dispatch desk (for "Freaky Fast" delivery orders!), and rear delivery exit!

## Verified Primary Sources (`audit/massing_jimmy_john_s_12edba1/second_pass/sources/`)
- `esri_z20_aerial_clean.png` & `esri_z20_footprint_overlay.png` (Esri World Imagery z20 w/ Indiana 2018 LiDAR ring + OSM Way 116427223 overlay)
- `gsv_01_north_front_state_st.jpg` (May 2026 direct North storefront elevation)
- `gsv_02_nw_oblique_state_st.jpg` & `gsv_11_nw_close_pylon_west.jpg` (May 2026 NW oblique, pylon sign & West glass storefront)
- `gsv_03_ne_oblique_state_st.jpg`, `gsv_04_far_nw_state_st.jpg`, `gsv_05_far_ne_state_st.jpg`, `gsv_09_se_oblique_rear.jpg`, `gsv_10_east_chauncey_side.jpg` (2026 & 2015 streetscape context)
- `gsv_06_west_parking_drive.jpg` & `gsv_12_west_driveway_mid.jpg` (West elevation siding & rooftop galvanized mushroom exhaust fans)
- `gsv_07_south_rear_wood_st.jpg` & `gsv_13_south_rear_zoom.jpg` (South rear gable elevation, delivery door & metal service doors)
- `gsv_shots_meta.json` & `source_index.json`
