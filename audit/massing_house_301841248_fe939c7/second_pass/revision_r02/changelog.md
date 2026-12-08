# Alpha Xi Delta — Alpha Eta Chapter House (`massing_house_301841248_fe939c7`) — `revision_r02` Changelog

- **Asset Path:** `modular/buildings/massing_house_301841248_fe939c7.blend`
- **Asset SHA-256:** `4bb87c0e93797a58c247121662d30cf12d362cee9f969a14b1ff7334c3f7836c`
- **Manifest Contract:** Campus world coordinates, meters, identity placement on `AssetRoot_massing_house_301841248_fe939c7` (`Scene: Building_massing_house_301841248_fe939c7`, `Collection: Asset_massing_house_301841248_fe939c7`, exact 24-vertex Purdue GIS `FID 788` footprint).
- **Reopened Hygiene & Exact 2D-Clipped SAT Audit (`reopen_verification.json`):**
  - `77` objects (`36` portable procedural PBR meshes [`83,491` verts / `65,068` faces], `40` native invisible Cycles `AREA` lights, `1` root empty)
  - `0` leaked/stray objects, `0` cameras, **`0 / 40` bad visible lights** (`visible_camera = visible_glossy = visible_transmission = False`)
  - **`3` self-contained packed RGBA textures** (`AXD_Composite_Tex`, `AXD_Crest_Tex`, `AXD_MonumentSign_Tex`), `0` unpacked images, `0` external libraries
  - Exact world bounds: `min = [-297.8719, 241.5548, 0.0]`, `max = [-271.1194, 270.9189, 13.518]` m
  - **`visible_true_2d_sat_diff_overlaps: 0`** (down from `436` in `r01`!)
  - **`visible_true_2d_sat_same_overlaps: 0`** (down from `3` in `r01`!)

---

## Complete Resolution of All 5 `review_r01` Findings (`#168`)

### 1. `EXT-1` — Roof/Wall Poke-Throughs, Cat-Slide Entry Gable Junctions & Fabricated NE Chimney
- **Removed fabricated tall NE corner brick chimney**, retaining ONLY the photo-verified central gray-capped ridge chimney (`V1`, `V5`, `V6`, `A1`).
- **Rebuilt Central Cat-Slide Entry Gable junctions cleanly:**
  - Deleted the orphaned dark-brown South cheek mini-box (`r01` `ext_01`/`ext_03`).
  - Added `z_eave_hi = Z_EAVE_FRONT - 0.16` to `add_gable_wall` so the North gable side rises vertically to meet the North return wall & eave cleanly (eliminating the protruding white stucco slab and open roof cavity in `ext_02`).
  - Sealed the full-height 2F cream-stucco + interior-plaster closure wall along `U = U_S_E` behind the South cat-slide roof (`matched_v3_se_patio_sign.png`, `southeast.png`).
  - Split the South cat-slide roof cleanly at `v_cat_hit ≈ 11.094, Z = 6.77` so the lower apron stays strictly East of `U_S_E = 20.643` (ZERO brown roof intrusion into the 2F SE corridor in `cutaway_f2_second.png`) and extended both upper cat-slide & North gable roof slopes cleanly past the Main East roof valleys into `U_RIDGE` (ZERO white SE/NE valley wedges in `roof.png`).
- **Sealed SW Courtyard Valley & 3F Roof Interface:** Kept the SW 3F North roof strictly at `Z = 9.61..11.45` joining the Main West Courtyard roof starting strictly at `V = V_S_N = 12.052` (eliminating both the white SW courtyard triangle in `roof.png` and the brown roof stabbing into the 3F Bathroom in `cutaway_f3_third.png`); capped SW 3F wing walls at `Z_EAVE_SW3 - 0.14 = 9.59` strictly below the hip roof eave (eliminating white horizontal top-of-wall strips in `southwest.png` & `roof.png`).
- **Fixed SE Clipped-Gable, NW Wing & NE Gable Roof Junctions:**
  - Trimmed SE South half-gable apex to `9.66` and made 3F Dormitory flat ceiling continuous (`U = 10.10..16.60`) + knee wall strictly `>= 20 cm` below the outer hip roof.
  - Aligned NW West gable peak to exact `V_RIDGE_N = 24.55` (`z_peak = Z_RIDGE_NW - 0.06`), extended the North-Center South roof West to `U_NW_W1 - 0.22` over the NW South step-in, and added the East triangular brick gable cheek at `U = U_NWV_E` (eliminating the white NW roof strip, NW step-in gap, and `northeast.png` open triangle).
  - Aligned NE East gable peak to exact `V_RIDGE_N = 24.55` (`z_peak = Z_RIDGE_NE - 0.10`, eliminating the white dot in `north.png`).
  - Moved the 1F Chapter Room interior plaster corner wrap strictly inside exterior masonry (`U = U_NW_W1 + 0.22..0.38`, eliminating the tall white vertical slab behind the NW rear vestibule in `ext_05` / `matched_v7_west_rear.png`).

### 2. `EXT-2` — Punched Open-Alcove Dormers, Espresso Arched Entry Door, Organic Shrubs & Brick Contrast
- **Punched ALL 8 Roof Dormers Open Through Outer Roofs & 3F Sloped Ceilings:** Removed solid opaque white plaster backing from `add_tudor_dormer`, punched exact dormer openings in all 4 outer roof slopes (`add_planar_roof_vz` / `add_planar_roof_uz`) and all 4 interior 3F sloped ceilings, and built exact airtight convex interior plaster alcove cheeks, flat dormer ceilings, and dark-oak windowsills.
- **Un-frosted NW 2F West Window (`frosted = False`)** so it matches neighboring clear multi-pane glass (`matched_v7_west_rear.png`, `west.png`).
- **Upgraded Arched Entry Portal (`matched_v2_entry_closeup.png`):** Deep espresso Tudor oak plank arched door (`AXD_EntryDoor_Espresso`), stepped alternating rectangular Indiana limestone quoins wrapping both jambs and arch silhouette, and a lush 30-cluster irregular foliage + gold/blue spring floral wreath.
- **Upgraded Foundation Shrubs:** Replaced smooth stacked clay-ball spheres with 24-cluster ruffled faceted multi-green foliage tufts (`AXD_Foliage_Boxwood/Deep/Spring`).
- **Added Compact Concrete Service Stoops** at South & West service doors strictly inside the `0.36 m` roof overhang (preserving exact GIS bounds), and boosted `AXD_Brick_Tapestry` course relief & contrast against oblique grazing smear.

### 3. `INT-1` — Stairwell Framing, Raw Brick, Coffered Beams, Kitchen Slit, 2F Floor Z-Fighting & Panel Wainscoting
- **Grand Stairwell & Ceiling Opening (`int_f1_foyer_stair.png`, `cutaway_f2_second.png`, `cutaway_f3_third.png`):** Aligned 1F ceiling, 2F floor, 2F ceiling, 3F floor, dark-oak stairwell ceiling fascia, and 2F/3F 3-sided oak-and-iron guardrails (with iron balusters on all 3 sides!) to the exact tight opening `U = 15.95..18.05, V = 11.70..15.20`; rebuilt `add_monolithic_stair` with solid thick closed dark-oak sloped outer stringers and a continuous watertight sloped plaster soffit underneath (ZERO jagged zig-zag treads or dark ceiling gaps!).
- **Eliminated All Exposed Interior Raw Brick (`int_f1_foyer_stair.png`, `int_f1_formal_parlor.png`):** Extended Courtyard plaster corner wraps (`V = 11.67..12.45` & `V = 20.70..21.50`) and shifted the South Courtyard window to `V = 13.40..14.90` cleanly clear of the Foyer/Parlor partition.
- **Parlor Coffered Ceiling Beams (`int_f1_formal_parlor.png`):** Terminated E–W beams cleanly into full-span N–S girders (`U = 12.60, 15.22, 17.85`) strictly clear of the limestone fireplace cheek.
- **Sealed 1F Kitchen North Wall Slit (`int_f1_kitchen.png`, `cutaway_f1_first.png`):** Closed gap with continuous interior wall `U = 3.10..10.04, V = 11.70..11.84`.
- **Eliminated 2F Floor Z-Fighting Cutout & 2F Entry Gable Window Obstruction:** Lowered 1F Loggia/Entry-Gable walls to `Z_FL_2 - 0.03 = 3.92`, and framed the 2F Entry Gable Reading Nook cleanly behind partition `U = 18.42..18.56` so `matched_v2_entry_closeup.png` looks into a sunlit reading alcove clear of the grand stair stringer.
- **Upgraded Wainscoting & Hardwood Floors:** Upgraded `add_int_wall` wainscoting to true recessed paneled Tudor oak wainscoting (molded baseboard, raised dark-oak stiles & rails, recessed warm-oak panels, projecting chair-rail cap) and upgraded `AXD_Int_Hardwood` to true staggered elongated oak floorboards (`_make_hardwood_floor_mat`).
- Added native ceiling light `L_F1_NWVest` illuminating the 1F NW Rear Vestibule mudroom (`cutaway_f1_first.png`).

### 4. `INT-2` — Bathrooms, Commercial Kitchen, 2F Study Lounge, 3F Dormitory & Ergonomic Swivel Chairs
- **Hero 2F & 3F Sorority Bathrooms (`int_f2_bathroom.png`, `cutaway_f2_second.png`, `cutaway_f3_third.png`):**
  - Punched quartz countertop around 3D hollow `16 cm` recessed undermount porcelain sink basins with chrome drains and 3-segment curved gooseneck faucets + handles.
  - Upgraded `AXD_Mirror` to pure Cycles `ShaderNodeBsdfGlossy` (`Roughness=0.012`, cool silvered-glass tint) on a solid 3D box with guaranteed outward `+V` normal.
  - Added full-perimeter 4-wall glazed subway-tile wainscot with bullnose cap, **2 prominent tiled glass-enclosed showers** on West half + **2 slate toilet stalls** on East half, brushed-chrome towel bar with folded blue & white AXD towels, removed the misplaced bathroom composite portrait, and added real bathroom entry doors at `U = 8.40` on 2F & 3F!
- **1F Commercial Chapter Kitchen (`int_f1_kitchen.png`):** Added sanitary dark `AXD_Kitchen_CoveBase`, full-width glazed subway-tile backsplash, 6 distinct cast-iron spider grates on the 6-burner range, flanking stainless prep counters on both sides of the range + North prep counter, 2-tier upper stocked plate & stockpot racks, convection oven, butcher blocks, double-basin commercial sink, and overhead suspended stainless pot rack above the central prep island.
- **2F Study & TV Lounge (`int_f2_study_lounge.png`):** Cleanly framed from corridors with wide cased Tudor archways (NO floating blue runner strips), bordered Persian rug, cream sofa + navy accent armchair, turned-leg coffee table with books, twin end tables with glowing brass lamps, credenza with TV, stocked oak bookcase, and framed AXD Crest.
- **3F Attic Sleeping Dormitory (`int_f3_attic_dorm.png`, `cutaway_f3_third.png`):** Stopped SW runner cleanly at `U = 10.18`; arranged 6 oak beds cleanly flanking the central runner with oak nightstands & glowing bedside lamps on BOTH sides, plush pillows + AXD throw pillows, and airtight sunlit recessed East dormer alcoves.
- **Ergonomic Study Swivel Chairs (`int_f2_corner_suite.png`):** Upgraded `add_contoured_chair(..., swivel=True)` to a 5-segment curved wraparound reclined backrest shell, waterfall ellipsoid seat cushion, and arched tubular armrests (ZERO rigid 90° flat slabs).

### 5. `TECH-1` — Exact 2D-Clipped Sutherland-Hodgman SAT Hygiene (`436 / 3 -> 0 / 0`)
- Eliminated `float32` normal quantization at the `390 m` campus world offset by retaining exact orthogonal local `(U, V, Z)` vertex coordinates in every mesh while applying the exact campus transform `location = (ORIGIN_X, ORIGIN_Y, 0.0), rotation_euler = (0.0, 0.0, THETA_RAD)` on each child mesh (keeping `AssetRoot_massing_house_301841248_fe939c7` at identity `(0, 0, 0)` so world `matrix_world` is bit-exact!).
- Resolved every single geometric coplanar overlap across exterior plinths/patio walls and interior wall-to-trim/baseboard/dormer-sill junctions -> **`visible_true_2d_sat_diff_overlaps: 0` AND `visible_true_2d_sat_same_overlaps: 0`** under `@verifier-2`'s exact Sutherland-Hodgman 2D-clipping algorithm (`dist <= 5 mm`, `area >= 0.005 m²`).

---

## Complete Visual Review Render Set (28 Cycles PNGs Inspected)
- **Exterior (`renders/`, 15 PNGs):** `east`, `west`, `south`, `north`, `southeast`, `northeast`, `southwest`, `northwest`, `roof`, `matched_v1_east_front`, `matched_v2_entry_closeup`, `matched_v3_se_patio_sign`, `matched_v4_south_oblique`, `matched_v5_ne_oblique`, `matched_v7_west_rear`.
- **Interior (`renders_interior/`, 13 PNGs):** `cutaway_f1_first`, `cutaway_f2_second`, `cutaway_f3_third`, `int_f1_foyer_stair`, `int_f1_formal_parlor`, `int_f1_study_library`, `int_f1_dining_hall`, `int_f1_kitchen`, `int_f1_chapter_room`, `int_f2_corner_suite`, `int_f2_study_lounge`, `int_f2_bathroom`, `int_f3_attic_dorm`.
