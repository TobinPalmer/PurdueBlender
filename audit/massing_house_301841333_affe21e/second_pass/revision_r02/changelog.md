# R194 Delta Delta Delta (`massing_house_301841333_affe21e`) — Second-Pass `revision_r02` Changelog

**Building:** Delta Delta Delta Sorority — Gamma Iota Chapter House  
**Address:** 1200 Tower Dr, West Lafayette, IN 47906 (Purdue GIS `FID 627` `SODDD`, OSM Way `301841333`)  
**Asset:** `modular/buildings/massing_house_301841333_affe21e.blend`  
**Builder Script:** `modular/buildings/build_massing_house_301841333_affe21e_second_pass.py`  
**Audit & Renderer:** `audit/massing_house_301841333_affe21e/second_pass/revision_r02/audit_and_render.py`

---

## Summary of All 8 `review_r01` Findings Resolved (`R01-F01` – `R01-F08`)

### `R01-F01` — Strict Verifier-Parity Geometry Hygiene (`0/0/0` SAT `>=0.1 cm²` & `0` Floating `>18 mm`)
- **SAT `4 mm` & `6 mm` (`>= 0.1 cm²` area threshold):** Eliminated all `11` coplanar `DDD_FireLog` cylinder end-cap overlaps (replaced with 3 staggered-length logs resting on a grounded cast-iron fireplace cradle grate) and drove every category (`diff_mat`, `cross_obj`, `same_obj`) to **`0 / 0 / 0`** at BOTH `4 mm` and `6 mm`.
- **Floating Islands (`18 mm` & `25 mm` symmetric surface-to-surface connected-component BVH):**
  - Relocated `LT_1F_EastStair` out of `STAIR_EAST_CUT` onto the solid 1F ceiling at `(25.20, 1.05, Z_1_CLG)` (fixed `483.4 mm` mid-air hanging fixture).
  - Extended `add_potted_plant` woody trunk up to `z0 + h*0.88`, added dark soil disc, and anchored all 8 branches + multi-leaf clusters directly onto the trunk (fixed `10` detached `DDD_PlantLeaf` clusters).
  - Added 3 horizontal chrome mounting brackets anchoring the kitchen range front rail (`v=4.35..4.42`) and top/bottom horizontal chrome standoffs anchoring all 4 refrigerator door handles (`v=12.70..12.755`).
  - Added a grounded black cast-iron fireplace cradle grate resting flush on the SW Parlor hearth (`z = Z_1_FLR + 0.144`) supporting all 3 split logs.
  - Grounded ALL bedroom furniture across `Rm201`–`Rm210` & Director's Suite at `z_f = Z_FLR + 0.006` (`6 mm`, zero floating `>18 mm`) with area rugs placed cleanly in open walkways clear of legs.
  - Result: **`0 / 5,210`** floating islands at BOTH **`18 mm`** and **`25 mm`** (down from `296` / `19`), **`0 / 8,876`** inverted closed manifold shells, **`0 / 326`** blocked glazing panes, **`0`** interior containment errors.

### `R01-F02` — Exterior Window Grids, Proportions, Gable Apex Louvers & Material Fidelity
- Removed white keystones from all 1F arched sunburst windows (`add_arched_window`) for clean radiating all-brick soldier-course arches matching the Panhellenic Tower Drive front closeup.
- Upgraded all 1F arched window lower sashes from `2×3` to authentic **`3×4` muntin grids** (`W1_ARCH = (0.72, 3.24)`).
- Refined all 2F windows house-wide (`W2_RECT = (5.42, 6.66)`, width `1.06 m`) into compact nearly-square multi-pane units tucked cleanly beneath the upper eaves.
- Replaced all 6 dark circular gable portholes with authentic **white-framed triangular apex louvered attic vents** (`_add_apex_louver`) tucked high into each gable peak.
- Deepened `DDD_ShingleRoof` to authentic medium-dark charcoal slate and warmed `DDD_BuffBrickLower` vs `DDD_CreamBrickUpper` for crisp two-tone brick contrast matching all 4 Bing Bird's Eye views.
- Raised main roof pitch to ~29° (`Z_RIDGE = 11.05 m`, `Z_END_RIDGE = 10.24 m`), assigned `DDD_TerracottaBrick` to the NW kitchen exhaust chimney, and added 3 subtle dark North-slope attic/plumbing vent stacks.

### `R01-F03` — East & West Side Elevations, Full-Width Sloping East Brick Egress Stair & SE Garden Wall
- Replaced the flat half-width East egress box with the authentic **full-width diagonal sloping open-top East brick egress stair parapet** descending from the raised South landing (`z=1.15`) and navy egress door northward via 8 concrete steps to grade, enclosed by sloping buff-brick parapet walls, sloping limestone coping, and dark wrought-iron handrail.
- Corrected SE/NE outer East and SW/NW outer West walls to 3 compact 2F bays each; added the SE East recessed arched blind brick niche beside 2 arched 1F sunburst windows; added the low SE South-gable corner brick patio garden wall capped with limestone; added the West End Bay 1F recessed service door + stoop + 1 compact window + 2 compact 2F windows; relocated East End downspout cleanly clear of the East egress stair.

### `R01-F04` — North Rear Facade & Rear Vestibule Polish
- Unified all North Rear 2F windows (`nw_n_ops`, `ne_n_ops`, `nw_e_ops`, `ne_w_ops`, `n_main_ops`) to compact `1.06 m` (`2*HW2`) units.
- Sealed the center meeting seam of the North Rear Vestibule navy double doors with a crisp navy astragal stile (eliminating any vertical seam slit).

### `R01-F05` — Zero Interior Furniture Blocking Exterior Windows
- Removed the window-blocking bookcase in 1F Central-West Gallery (relocated to solid East wall `u=-4.136`, with a low below-sill walnut console beneath the unobstructed North window `u=-7.10`).
- Relocated the twin commercial stainless refrigerators in 1F NW Kitchen cleanly onto the solid North wall pier between the two North windows (`u=-17.35..-15.20`, `>1.25 m` clear of both windows).
- Re-oriented ALL 10 2F Sisters' Bedrooms (`Rm201`–`Rm210`) so every bed headboard, wardrobe, and dresser sits strictly against solid windowless interior partitions (zero beds or furniture blocking any exterior window across the entire building).

### `R01-F06` — Continuous Trim, Unbroken Bedroom Crown & Clean Single Stair Landing Newels
- Lowered `add_missing_millwork` minimum face span from `0.18 m` to `0.02 m`, minimum merged run from `0.45 m` to `0.10 m`, and `CORNER_INSET_V` to `0.002 m` (using perpendicular `_wall_cuts` padding `pad_s = 0.036 m` for crown / `0.028 m` for baseboard). Eliminated BOTH segmented crown gaps above 2F windows AND 10–15 cm outside corridor corner cutbacks.
- Added `top_newels=False` on Main & East stair flights and seated 2F overlook balustrades directly on the 2F floor slab (`v=2.35/4.35` Main, `v=1.55/3.25` East) with continuous walnut handrail returns — eliminating doubled colliding corner newel posts at BOTH 2F stairwell landings.

### `R01-F07` — Wet Rooms, Commercial Kitchen & Chapter Laundry Mechanical Fidelity
- **2F Communal Spa Bathrooms (West & East):** Upgraded vanities with recessed toe-kicks, 6 framed shaker doors w/ brass pulls, **3 carved true recessed hollow porcelain sink bowls** w/ dark drains, gooseneck chrome faucets, dual handles, soap bottles, 3 individual brass-framed mirrors, and 4 warm brass vanity sconces. Shifted the 3 toilet stalls & 2 tiled walk-in showers `+0.50 m` North (`v = 7.50..13.30`) completely clear of the bathroom entry door (`v = 6.30..7.20`), added a continuous stainless stall headrail, chrome latches, TP holders, swung Stall #1 door ajar to expose the grounded porcelain toilet, and upgraded both walk-in showers with recessed floor pans, raised entry curbs, drains, chrome curtain rods, gathered pleated ivory curtains, and wall-mounted soap/shampoo shelves.
- **1F Commercial Kitchen:** Carved a **true recessed hollow 3-compartment stainless sink** with 3 open basins, dark drains, and tall chrome gooseneck pre-rinse sprayer faucet + dual levers; added 6 range control knobs, twin stainless oven doors w/ chrome bar handles, anchored front rail, SE stainless prep counter, and overhead wall-mounted pot/plate rack with stacked porcelain plates.
- **2F Chapter Laundry Room:** Upgraded all 3 front-load washers with rubber leveling feet, beveled 12-segment chrome porthole bezel rings, recessed dark glass, chrome door latches, stainless control fascias with detergent dispenser drawer, LED display & rotary cycle dials; added 3 triangular white wall support brackets beneath the detergent shelf, soft rounded-fold towel stacks, and a woven round laundry hamper.

### `R01-F08` — High-Polish Architectural Furnishing Completeness Across All 1F & 2F Rooms
- **Formal 1F Guest Powder Room:** Enclosed a dedicated tiled 1F Guest Powder Room (`u=-6.10..-4.10, v=3.80..7.31`) off Central-West Gallery with paneled walnut door + brass plaque, shaker marble vanity w/ true recessed hollow porcelain sink, gooseneck faucet, brass mirror, pair of sconces, and grounded porcelain toilet.
- **1F Grand Foyer & North Vestibule:** Added East Foyer mahogany/marble console vignette with porcelain vase, framed landscape art & brass sconces; upgraded the centerpiece brass urn bouquet to a fuller 12-stem dome of multi-petal pansy blossoms; added a West vestibule walnut coat-hook rail w/ 5 brass hooks & bracketed overhead shelf + East vestibule walnut sister mail-cubby cabinet.
- **1F Central-East TV Lounge:** Re-oriented the cream sofa, navy loveseat, walnut coffee table & woven Tri Delta rug into a cohesive TV viewing grouping facing the paneled media console & flat-screen TV, plus a sunlit South arched-window bistro reading nook.
- **1F House Director's Suite & All 10 2F Bedrooms:** Upgraded all beds with molded headboard caps, footboards, 2 sleeping pillows, bolster & folded foot throw; upgraded all dressers with recessed toe-kicks, overhanging caps, 4 framed mahogany drawer fronts & 8 brass pulls; added 2-drawer walnut nightstands w/ brass bedside lamps, tall 2-door paneled walnut wardrobes w/ vertical brass handles, and framed artwork across every sleeping room.
