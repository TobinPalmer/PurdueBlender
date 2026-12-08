# Asian American and Asian Resource and Cultural Center (AAARCC) — Second-Pass Revision r02

- **Building ID:** `asian_american_resource_and_cultural_center` (915 Fifth Street, West Lafayette, IN 47906)
- **Builder:** `modular/buildings/build_asian_american_resource_and_cultural_center_second_pass.py`
- **Asset:** `modular/buildings/asian_american_resource_and_cultural_center.blend`
- **Asset SHA-256:** `f961fb8948b7cfbc21bad02a01004fa6193a1b0e59a98da459dacd2c55b5a50d`
- **Manifest Contract:** `local_coordinates: true`, placement origin `(-335.25090182338033, 192.38045006796483)`, Scene `Building_asian_american_resource_and_cultural_center`, Collection `Asset_asian_american_resource_and_cultural_center`, Root Empty `AssetRoot_asian_american_resource_and_cultural_center` at `(0, 0, 0)`.
- **Reopened Strict Hygiene & Exact 2D-Clipped SAT Audit (`self_audit.json`, `<= 5.0 mm`, `>= 0.0004 m²`, including glazing):**
  - `19` objects (`3` portable procedural PBR meshes [`35,726` verts / `26,461` faces], `15` native invisible Cycles `AREA` lights, `1` root empty)
  - `0` leaked/stray objects, `0` cameras, `0 / 15` bad visible lights (`visible_camera = visible_glossy = visible_transmission = False`)
  - **`10` self-contained packed RGBA textures** (added `AACC_ADA_Sign_Tex` wheelchair/restroom plaque), `0` external image/library links
  - Local bounds `[-6.3239, -6.0934, 0.0]`..`[6.3329, 6.1640, 10.06]` (`12.657 × 12.257 × 10.060 m`)
  - **`diff_mat_coplanar_overlaps: 0`** (down from `15` in `review_r01`)
  - **`blocked_glass_count: 0 / 37`**

## All 4 `review_r01` Findings Resolved (`#176`)

1. **`EXT-1` (Seamless Clapboard Siding, Architectural Roof Shingles & Ridge Caps, Open SW ADA Ramp Egress, Glass-Cage Porch Lantern):**
   - **(a)** Replaced `Brick Texture` in `AACC_Siding_White` with pure Z-axis horizontal beveled clapboard lap bands (`Z / 0.145 -> FRACT`) + subtle horizontal painted wood grain, completely eliminating the vertical mortar seam line on all 4 facades (`match_north_5th_front.png`, `match_nw_waldron_5th.png`, `match_south_rear_gable.png`, `match_east_garden_gable.png`).
   - **(b)** Refined `AACC_Roof_Shingle` to finer realistic architectural dimensional asphalt shingles (`0.28 × 0.115 m` + mineral granule noise, keeping eave-parallel courses running horizontally on both the Main E–W slopes and the SE N–S cross-gable East/West slopes as verified in `match_east_garden_gable.png` & `match_aerial_roof.png`) and added shingled ridge caps along both the Main E–W ridge (split cleanly around the brick chimney) and the SE N–S cross-gable ridge.
   - **(c)** Opened the SW Sunroom ADA ramp guardrail cleanly clear of the South ADA doorway (`u = -5.05..-4.05`) with a 2-step open concrete South approach; handrails now run strictly along both sides of the West sloped ADA ramp and the East landing corner return (`match_south_rear_gable.png`, `match_west_waldron_ramp.png`).
   - **(d)** Rebuilt the front porch lantern (`match_north_entry_close.png`) as a classic colonial black-iron glass-cage wall coach lantern with mounting backplate, bracket arm, pyramidal roof & finials, 4 slim corner cage mullions, translucent glass pane, brass socket, and glowing warm Edison bulb (plus sloped lid & silver slot trim on the black wall mailbox).

2. **`INT-1` (Airtight Kitchen Corner, Clean Sunroom Archway, Seamless Dining Bay Jambs & Clean Casing Corners):**
   - **(a)** Extended the SE West cheek smoothly to `V_MAIN_S + T_EXT`, aligned the Dining↔Kitchen partition wall flush (`U_SE_W + T_EXT - 0.12 .. U_SE_W + T_EXT`) down to `V_MAIN_S + T_EXT`, and joined `f2_rects` ceiling/floor slabs edge-to-edge — 100% sealing the Kitchen corner vertical daylight slit and Kitchen ceiling seam (`int_f1_kitchen.png`, `int_f1_dining_east_door.png`).
   - **(b)** Started the Lounge West baseboard strictly North of the Sunroom archway (`v >= 1.42`) and moved the Lounge West-wall framed poster North (`v = 1.54..2.64`), completely removing both the raised white threshold trip-bar and the floating vertical brown timber piece inside the Sunroom→Lounge archway (`int_f1_sunroom_frontdesk.png`).
   - **(c)** Matched North & South bay openings strictly to `U_BAY_W + T_EXT .. U_BAY_E - T_EXT` and wrapped all bay return faces in `AACC_Wall_Cream`, eliminating all striped clapboard jamb peeks (`int_f1_dining_south_bay.png`). Stopped all vertical window/door jamb & architrave casings strictly below their horizontal head casings, eliminating all dark-gray same-material corner overlap squares building-wide.

3. **`INT-2` (Furniture, Cabinetry, Baseboards, Door Hardware & Prop Craftsmanship):**
   - **(a) Sunroom:** Replaced plain white box with a 14-fin ribbed white cast-iron radiator (legs, top/bottom manifold tie pipes, brass steam valve & slim oak plant shelf) and replaced hydroponic tower spheres with lush 5-blade leafy green herb/lettuce rosettes (`int_f1_sunroom_frontdesk.png`).
   - **(b) Lounge:** Upgraded white leather sofa & grey armchairs to smooth multi-segment beveled rounded upholstery cushions and soft rounded arms (`add_rounded_box`, `int_f1_main_lounge.png`).
   - **(c) Dining & Doors:** Upgraded round oak dining table & wooden center fruit bowl to smooth 40-segment cylinders with organic fruit; rebuilt all 4 white dining chairs as contoured reclined-back café/folding chairs with splayed angled legs & 7-segment curved backrests (`int_f1_dining_south_bay.png`, `int_f1_dining_east_door.png`); added packed `AACC_ADA_Sign` blue/white wheelchair `RESTROOM` plaque w/ braille; added dual-side brushed-chrome rose escutcheons & horizontal lever handles to every ajar interior door.
   - **(d) Kitchen:** Added shaker raised-panel doors, recessed center panels & brushed-chrome vertical bar pulls to ALL upper white cabinets (South & East walls) plus countertop drip coffee maker, electric kettle & ceramic mugs on the South sink counter (`int_f1_kitchen.png`).
   - **(e) Baseboards & F2 Swivel Chairs:** Added continuous subtle white colonial baseboards (`8 mm` clear of floors, cleanly clear of doorways/cabinets) across F1 & F2 rooms, and upgraded F2 Conference/IT Lab ergonomic mesh swivel chairs to smooth 9-segment circular-arc curved backrests (`smooth_sides=True`, `int_f2_conference_room.png`, `int_f2_it_computer_lab.png`).

4. **`TECH-1` (Zero Exact 2D-Clipped SAT Overlaps under Ultra-Strict `<= 5.0 mm / >= 0.0004 m²` Audit):**
   - Offset West, East & South 3F attic gable window glass `12 mm` clear of muntins (`4` overlaps -> `0`).
   - Offset stair risers `8 mm` below dark-walnut treads (`sz1 - 0.042` vs `sz1 - 0.034`), stopped F2 stairwell rail shoes strictly between newel posts `8 mm` above newel bases & clear of balusters/handrails, and cleared stair treads `20 mm` from East handrail/balusters (`10` stairwell overlaps -> `0`).
   - Moved 1F ADA restroom toilet `16 cm` West (`uc = 0.36, vc = -0.78`) clear of vanity doors (`1` restroom overlap -> `0`).
   - Confirmed **`diff_mat_coplanar_overlaps: 0`** and **`blocked_glass_count: 0 / 37`** on reopened `.blend`.
