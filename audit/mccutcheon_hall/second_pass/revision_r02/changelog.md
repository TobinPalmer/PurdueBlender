# R190 McCutcheon Hall (`mccutcheon_hall`) — Second Pass `revision_r02` Changelog

- **Asset:** `modular/buildings/mccutcheon_hall.blend` (`14,059,519` bytes)
- **Verified SHA-256:** `68fc1d252cc9a91f39cee4860e772620f93afdb94c22ea8c31a5926bb59b2eca`
- **Builder:** `modular/buildings/build_mccutcheon_hall_second_pass.py`
- **Audit Parity:** Exact C++ BVH fresh-open verification (`Blender 5.3.1`, `METAL GPU`) — **ALL technical gates PASS at LITERAL ZERO (`0`)**:
  - Same-facing SAT overlaps (`>= 20 cm²`): **`diff=0, xobj=0, sobj=0`** at BOTH `4 mm` and `6 mm` (down from `10,561 / 0 / 1,000` in `r01`).
  - Floating components (`> 18 mm` AABB-shell connectivity): **`0 / 69,231`** (down from `1,141` in `r01`).
  - Blocked exterior glazing panes: **`0 / 3,020`** (down from `122` in `r01`).
  - Visible AREA lights (`visible_camera/glossy/transmission/volume`): **`0 / 82`** bad visible lights (down from `80 / 80` in `r01`).
  - Inverted closed shells: **`0 / 69,231`**.
  - Non-manifold edges: **`0`** (down from `10,960` in `r01`).
  - Smooth 90° edges (`smooth_sharp_boxes`): **`0`** (down from `5` objects in `r01`).
  - Flat 2-node materials: **`0 / 57`** (down from `2` in `r01`).
  - Direct sky leaks: **`0`**; Packed RGBA images: **`23 / 23`** (`0` unpacked); `0` FONT objects, `0` stray cameras, `0` external libraries, `0` `massing` datablocks.

## Complete Resolution of All `review_r01` Findings (`R01-F01` – `R01-F08`)

1. **`R01-F01` (Critical — Technical Hygiene, SAT, Floating, Blocked Glazing, Visible AREA Lights & Non-Manifold Fonts):**
   - Set `visible_camera = visible_glossy = visible_transmission = visible_volume_scatter = False` on all 82 Cycles AREA lights (`0/82` bad visible lights).
   - Replaced all 4 Blender `FONT`-curve sign objects with 100% watertight manifold geometric 3D extruded signage on both West tower ends (`MCUT_Sign_NorthTower_West`, `MCUT_Sign_SouthTower_West` with staggered stroke depth tiers -> `0` non-manifold edges, `0` smooth 90° edges, `0` SAT) and a single packed-RGBA UV01 reception plaque at the NW Front Desk.
   - Split every exterior tower ribbon, storefront, courtyard, bridge, and East wing glass pane cleanly between mullions/muntins, and cut 4 genuine see-through vision-lite openings into Panel 4 of the SE garage door (`0 / 3,020` blocked glazing).
   - Eliminated every SAT overlap (`10,561 -> 0` diff, `1,000 -> 0` same) via non-overlapping door jambs stopping at `z0+2.13` below headers, T-junction `cove_base` cutouts, Floor 8 ceiling clamped below `Z_TOWER_ROOF - 0.165`, clean corridor ceiling insets, non-overlapping dorm closet niches/pulls, modular Kitchenette cabinetry, and clean bridge/entrance expansion reveals.
   - Resolved all `1,141` floating components to `0 / 69,231` (recessed dorm closet vanity niches with proud mirrors, grounded Commons Public Restroom vanities flush to north walls, modular Kitchenette cabinets eliminating `0.3264°` rotated-AABB handle skew, proud PaperCut printer console, connected potted plant crowns, and door-mounted brass room number plaques).

2. **`R01-F02` (Major — Exterior Glazing Shader, Foliage Quality, East Louvers & SE Garage Door):**
   - Replaced 2-node Principled glass (`MCUT_Exterior_Glass`, `MCUT_Clear_Storefront_Glass`) with multi-node physically accurate non-TIR architectural glazing (`Transparent BSDF` + `LayerWeight Fresnel Glossy BSDF` + `LightPath Is Shadow Ray -> Transparent`), eliminating flat 2-node shaders (`0 / 57`) and brightening glass reflections/transparency.
   - Replaced pale-mint smooth balloon foliage spheres with deep-green flat-shaded organically displaced leafy tufts (`_add_foliage_cluster`, multi-limb `_add_lush_tree`, clipped `_add_boxwood_hedge`, and multi-stem `_add_potted_plant`).
   - Added 18 recessed horizontal tan louver slats per bay over dark bronze plenum backing on the 3 NE East laundry louvers, detailed 6-section ribbed SE overhead garage door with stamped relief panels and 4 open framed vision lites, and fixed the SE limestone corner overlap.

3. **`R01-F03` (Major — Grand Lounge Return Wall Brick Leak, Blocked Lab Doorway, Billiards Troffer Clash & Raw Window Reveals):**
   - Sealed Grand Lounge North and South return walls (`v = ±19.42`, `Z = 0.00..Z_COM_FASCIA`) with continuous interior painted gypsum so zero exterior brick or spandrel leaks indoors.
   - Re-spaced structural columns (`cu = (-15.0, -6.6, 6.6)`, `cv = (-15.2, -7.8, 0.0, 7.8, 15.2)`) completely clear of the Piano Lounge -> Computer Lab doorway (`u = -5.50, v = 11.8..13.6`) and all other Commons portals.
   - Shifted western ceiling troffer row from `u = -20.0` to `u = -21.5`, completely clear of the billiards pendant suspension rods (`u = -20.0 / -19.0`).
   - Added interior gypsum casing over tower window jamb reveals.

4. **`R01-F04` (Major — Double Dorm Room Built-in Closets, Open-Front Desk Hutches, Beveled Pillows, Fan-Coil Sill & Door Hardware):**
   - Rebuilt all 512 double dorm rooms' twin built-in honey-oak closets (`purdue_mcut-closet-dimensions.jpg`): genuine recessed vanity mirror alcove (zero oak/mirror Z-fighting) with under-cabinet vanity light bar, walnut counter ledge, 3 stacked drawers with proud walnut pulls, overhead storage cabinet door + pull, side hanging-closet door + brushed stainless pull facing the entry aisle, and white overhead HVAC return grille above the room door.
   - Replaced solid desk-end walls with open-front 2-shelf oak hutches mounted along the side walls facing into the room, stocked with colorful textbooks.
   - Replaced blocky pillows/mattresses with soft chamfered `bevel_pillow` mattresses, folded top sheet bands, and beveled pillows.
   - Widened the under-window fan-coil HVAC enclosure (`1.84 m` wide) with continuous flanking exterior-wall `cove_base` to eliminate sill/floor notches, and added brushed stainless lever door handles on both faces of dorm doors.

5. **`R01-F05` (Major — NW Front Desk Reception Plaque & Monitor Orientation):**
   - Replaced faceted 3D font objects with a crisp packed-RGBA `box_uv01` plaque (`MCUT_Sign_FrontDesk_Plaque`: `"MCCUTCHEON HALL / FRONT DESK • EST. 1963"` in Purdue Old Gold & Dark Bronze) mounted flush on modular slatted oak backdrop panels.
   - Re-oriented both reception monitors so glowing screens face staff (`-V`) with keyboards/mice while sleek matte-black monitor backs face visitors (`+V`), plus recessed toe-kick, oak vertical trim stiles, desk phone, and check-in pad.

6. **`R01-F06` (Major — Community Restroom Showers/Sinks & Elevator Lobby Realism):**
   - Upgraded all 16 tower community restrooms with full-height shower/perimeter tile (sealing the upper-right corner gap), grounded walnut/quartz vanities featuring 3 genuine hollow recessed porcelain sink basins with chrome gooseneck faucets, and compartmentalized shower cubicles with sculpted chrome shower arms, showerhead nozzles, lever mixing valves, and draped pleated white waterproof shower curtains (`MCUT_Shower_Curtain`).
   - Upgraded all 16 tower elevator lobbies with flat-shaded brushed stainless doors (clean 1.6 cm center reveal, non-overlapping jambs), illuminated circular up/down hall call buttons, and packed-RGBA `"3"` digital floor indicator plaques (`MCUT_Elev_Floor_Indicator`).

7. **`R01-F07` (Minor — Furniture & Prop Realism Across Commons):**
   - Upgraded sofas (`_add_sofa`) and upholstered chairs (`_add_chair_4leg`) with discrete beveled seat/back cushions and contrasting Purdue Gold/Charcoal throw pillows.
   - Enhanced Rec Room billiards tables with walnut cushion rails, 6 dark pocket cups, cue ball + triangle of colored billiard balls, and pool cues; ping-pong tables with white court lines, bronze net posts, stretched net, red paddles & ball; foosball with 6 stainless player rods.
   - Added packed-RGBA framed Purdue architectural prints (`MCUT_WallArt_Campus_1`, `MCUT_WallArt_Campus_2`) in the Grand Lounge, Computer Lab, and Kitchenette; detailed PaperCut copier with touchscreen, paper tray & drawer pulls; Kitchenette modular cabinet door reveals, hollow recessed double stainless sink, and barstool footrest rings; Laundry rotary cycle dials and wheeled towel carts; grounded Commons Public Restroom vanities, mirrors & stalls; and SE Mechanical overhead chilled-water pipe manifolds, conduit risers & stocked custodial shelving.

8. **`R01-F08` (Minor — Missing Render Coverage & Fire Stairwell Detail):**
   - Expanded `revision_r02` suite to **28 fresh post-save Cycles Metal GPU views**, adding `ext_11_closeup_east_service_wings.png`, `int_13_fire_stairwell.png` (upgraded with continuous diagonal sloped steel pipe top handrails & mid guardrails across every U-shaped concrete stair flight), `int_14_commons_public_restroom.png`, and `int_15_piano_to_lab_doorway.png`.
