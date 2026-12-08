# Revision `r02` Changelog — Marc and Sharon Hagle Hall (`HAGL`, Rank 81)

- **Building ID:** `massing_marc_and_sharon_hagle_hall_hagl_071ffd6`
- **Asset Path:** `modular/buildings/massing_marc_and_sharon_hagle_hall_hagl_071ffd6.blend`
- **Final SHA-256:** `97bedff3b4ccbf7afa0cc9bf5647c20c992efb3c822156859a3c42f2f340bf96`
- **Authoritative Manifest Contract:** Scene `Building_massing_marc_and_sharon_hagle_hall_hagl_071ffd6`, Export Collection `Asset_massing_marc_and_sharon_hagle_hall_hagl_071ffd6`, Root Empty `AssetRoot_massing_marc_and_sharon_hagle_hall_hagl_071ffd6` (identity campus world coordinates, meters, exact GIS `FID 430` footprint).
- **Reopened Automated Verification (`reopen_verification.json`):**
  - `54` objects (`9` portable procedural PBR meshes [`78,528` verts / `56,735` faces], `44` native invisible Cycles `AREA` lights, `1` root empty)
  - `0` leaked/stray objects, `0` cameras, **`0 / 44` bad visible lights** (`visible_camera = visible_glossy = visible_transmission = False`)
  - **`3` self-contained packed RGBA textures** (`HAGL_Atrium_Mural_Tex`, `HAGL_Drumhead_Tex`, `HAGL_Screen_UI_Tex`), `0` external images/fonts/libraries
  - World bounds: `X=[-451.0702, -416.2060]`, `Y=[-50.7057, -19.8207]`, `Z=[-0.3800, 19.3400]` m
  - **`true_2d_sat_diff_mat_overlaps: 0`** (`<= 6 mm`, `area >= 0.004 m²`)
  - **`blocked_glazing_count: 0 / 352`** (BVH interior-ray obstruction check across every exterior glazing triangle)

---

## Complete Resolution of All 5 `review_r01` Findings (`#199`)

### 1. `EXT-1` — Iconic NW Rotunda 4F Penthouse, Cantilevered Canopy, Deep 3F Spandrel & North Third St Facade Rhythm
- **4F Orthogonal Glazed Corner Penthouse & Cantilevered 90° NW Canopy:** Replaced the curved 4F rotunda cylinder with the authentic **orthogonal 90° glazed corner penthouse** (`u=-14.30..-6.60, v=2.60..11.40`) seated 100% cleanly atop the curved Indiana limestone drum surrounded by an outer crescent limestone terrace ring (`Z=13.78..13.86`), beneath the dramatic sharp 90° cantilevered dark-slate NW canopy extended to `u=-17.90, v=+15.80` (matching baseline GIS `FID 430` NW canopy bounds, `ext_01`, `ext_02`, `ext_03`, `ext_05`, `ext_06`).
- **Deepened 3F Curved Rotunda Spandrel Band:** Widened the curved dark-navy spandrel band on the 6-bay panoramic rotunda curtain wall to `0.85 m` (`Z=7.80..8.65`) and split the curved vision glass cleanly below (`0.12..7.78`) and above (`8.67..11.80`) the spandrel (`ext_01`, `ext_02`, `ext_04`).
- **Exact North Third St 2F–4F Window Rhythm (`2–4–wrap-corner`):** Rebuilt the North masonry openings East-to-West to exact photo proportions (`purdue_bands_hagle_1.jpg` & `purdue_bands_dedication.jpg`): `2` paired narrow vertical windows (`12.25..13.30`, `13.70..14.75`) — brick pier — `4` grouped narrow vertical windows (`3.85..9.25`) — brick pier — flush 90° wrap-around NW corner bay window (`-1.62..0.72` wrapping onto the West entrance-slot return with crisp dark-charcoal exterior corner trim, `ext_03`, `ext_04`, `ext_09`).
- **West-Arc Rotunda Punched Window Mullions:** Added champagne-anodized vertical center mullions and upper horizontal transoms inside both columns of tall punched windows on the curved limestone drum (`ext_01`, `ext_05`).

### 2. `EXT-2` — West Russell St Solid Brick Acoustic Mass, Sunlit Brick Calibration & Aerial-Exact Roof Furniture
- **West Russell St Acoustic Wing (`purduetoday_hagle_construction_2022.jpg`):** Removed the 11 unreferenced double-wide West picture windows, restoring the authentic predominantly solid Purdue red-brick acoustic wall and keeping ONLY the real high 2F Percussion Studio clerestories (`z=5.75..7.45`) and 4F high acoustic clerestories (`z=13.65..15.05`) (`ext_05`, `ext_06`).
- **Deepened Neutral-Daylight Purdue Brick (`HAGL_Brick_Purdue`):** Calibrated brick albedo (`Color1=(0.125,0.040,0.020)`, `Color2=(0.075,0.024,0.013)`, `Mortar=(0.28,0.25,0.21)`), roughness (`0.89`), specular (`0.14`), and relief (`0.26`) so sunlit South & SW elevations render rich architectural Purdue red-brown brick with zero pinkish washout (`ext_06`, `ext_07`).
- **Aerial-Exact Roof Equipment (`esri_z19_hagle_gis_overlay.png`):** Re-oriented the gray corrugated mechanical penthouse East–West in the west-center (`u=-7.80..+1.60, v=-3.80..+2.80`), placed the tall **white-TPO-roofed** elevator/stair overrun at north-center (`u=-1.60..+2.20, v=4.20..9.20`), and removed the unreferenced east-center square box (`ext_10`).

### 3. `INT-1` — 100% Unobstructed Exterior Glazing (`0 / 352`) & Clean 4F Rehearsal Hall Architecture
- **4F East Clerestories (`0` blocked panes):** Lowered all 4F East wall Purdue-gold and gray acoustic panels strictly below `z=13.52` (below the `z=13.75` clerestory sills) and split the East gray accent band cleanly below (`13.56..13.70`) and above (`15.20..15.60`) the glass (`ext_08`, `int_10`).
- **4F North Lockers & 2F/3F East/North Partitions:** Split 4F North oak lockers cleanly onto solid brick piers (`1.10..3.60` & `9.50..12.00`) with a low `0.78 m` credenza strictly beneath the North window sills (`z=12.85`); stepped the 2F/3F NE room West partition onto the solid North brick pier (`u=9.75`); and centered all 5 2F & 3F East windows cleanly inside their rooms so zero partition walls appear behind any window (`ext_08`, `int_07`, `int_10`).
- **4F Front South Wall & Pendant LED Clearance:** Shifted South wall acoustic panels strictly clear of both doorways (`-4.80`, `-2.65`, `12.40`, `14.40`) and raised all pendant LED bars (`Z4_CLG - 0.36`, south row `v=-3.35`) cleanly clear of the twin digital score displays (`int_09`).

### 4. `INT-2` — Zero Raw Brick Indoors, Airtight Perimeter Ceilings, Enclosed 3F Boardroom & Sculpted Chairs
- **Zero Exposed Raw Brick Indoors:** Updated `add_wall_with_openings` so all interior window jamb/head/sill cheeks default to `HAGL_Drywall_WarmWhite`, wrapped all interior return faces of the North entrance return, West return, SW return, and South stairwell cheeks in drywall, and eliminated corner double-volumes (`int_03`, `int_08b`, `int_10`, `int_12`).
- **Zero Perimeter Ceiling Daylight Leaks:** Extended F2–F4 floor slabs and roof deck `20 mm` into the `36 cm` exterior masonry walls (`WALL_T - 0.04 = 0.32 m`), sealing 100% of perimeter ceiling light slits across 1F Trophy Corridor, 2F Practice Rooms/Corridor, and 3F/4F (`int_04`, `int_07`, `cutaway_f1..f4`).
- **Complete 3F Boardroom Enclosure & Sculpted Seating:** Added the full South acoustic partition wall (`v=2.48, u=U_W_SLOT+0.28..-6.92`) with cased wood door cleanly enclosing the 3F Circular NW Rotunda Boardroom from the 3F SW Jazz Studio (`int_08b`, `cutaway_f3`), opened the 4F NW Rooftop Penthouse Lounge to full `3.65 m` ceiling height (`cutaway_f4`), and upgraded swivel & music chairs to curved ergonomic multi-segment backs (`int_07`, `int_08`, `int_08b`, `int_09`).

### 5. `INT-3` — ACT Ceiling Grid, Bright 3F Library/Corridor, Authentic 2F Lounge Wave Wall, 1F Museum Trophy Vitrine & Percussion Studio
- **2×2 ft Suspended ACT Ceilings & Modular Carpet Tile:** Upgraded `HAGL_Acoustic_Tile` to a crisp `0.61×0.61 m` suspended T-bar ceiling grid shader and `HAGL_Carpet_Dark` to bright warm heather-gray `0.60×0.60 m` modular carpet tile, adding recessed glowing `2×4` LED ceiling troffers across 1F, 2F, and 3F (`int_01`, `int_04`, `int_07`, `int_08c`).
- **Brightly Lit 3F Music Library & Office Corridor:** Added 4 new native invisible `AREA` lights (`L_F3_Library_N`, `L_F3_Library_S`, `L_F3_Corr_S`, `L_F3_Corr_N`) plus framed Purdue Bands heritage corridor plaques (`int_08c`, `cutaway_f3`).
- **2F Student Lounge & Kitchenette (`bd_interior_15.jpg`):** Rebuilt the West lounge wall with 24 horizontal 3D undulating white wave slats, 3 staggered floating oak shelves w/ books & framed print, warm-gray kitchenette counter/sink/faucet/built-in microwave directly beneath the shelves, tall stainless French-door fridge, circular surface-mount LED ceiling drums, bolder 3D gold `VANESSA DINGLEDINE CASTAGNA / STUDENT ATRIUM` wall lettering, and clean Hollaender guardrail termination (`int_06`, `int_06b`).
- **1F Heritage Trophy Gallery & Double-Height Percussion Studio (`bd_interior_03.jpg`):** Unified the 1F Trophy Corridor into a continuous blonde-maple museum vitrine gallery with recessed LED downlights, glass shelves, framed certificates, plaques, glass display cubes & trophies (`int_04`); upgraded the Percussion Studio with a continuous upper slate-gray accent band (`4.65..5.65`), 10 tall vertical gray fabric acoustic panels on East & North walls, suspended linear pendant LED bars, sculpted twin walnut conga drums, and unobstructed camera framing (`int_05`).

---

## Review Render Set (`29` Views)
- **Exterior (`renders_exterior/`, 10 PNGs):** `ext_01_nw_hero_matched`, `ext_02_nw_low_third_russell`, `ext_03_north_third_st`, `ext_04_north_entrance_drum_closeup`, `ext_05_west_russell_st`, `ext_06_sw_oblique`, `ext_07_south_parking_lot`, `ext_08_east_facade`, `ext_09_ne_oblique`, `ext_10_roof_aerial_ortho`.
- **Interior Eye-Level (`renders_interior/`, 15 PNGs):** `int_01_castagna_atrium_drum`, `int_02_worlds_largest_drum_closeup`, `int_03_castagna_atrium_chandelier_sign`, `int_04_heritage_trophy_corridor`, `int_05_percussion_studio`, `int_06_f2_student_lounge_stair`, `int_06b_f2_lounge_kitchenette_wave`, `int_07_f2_practice_room`, `int_08_f3_rotunda_boardroom`, `int_08b_f3_boardroom_reverse`, `int_08c_f3_library_corridor`, `int_09_f4_wright_rehearsal_front`, `int_10_f4_wright_rehearsal_rear`, `int_11_ada_restroom`, `int_12_egress_stairwell`.
- **Floor-Plan Cutaways (`renders_interior/`, 4 PNGs):** `cutaway_f1`, `cutaway_f2`, `cutaway_f3`, `cutaway_f4`.
