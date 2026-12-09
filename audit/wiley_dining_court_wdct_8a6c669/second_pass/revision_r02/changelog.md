# Wiley Dining Court (`WDCT`) — Second-Pass `revision_r02` Changelog

- **Asset:** `modular/buildings/massing_wiley_dining_court_wdct_8a6c669.blend`
- **Asset SHA-256:** `3ab4b2be366b84f0f52e73bb1903ea7629492813414e595314c350eecee5c44f`
- **Contract:** `Scene = Building_massing_wiley_dining_court_wdct_8a6c669`, `Collection = Asset_massing_wiley_dining_court_wdct_8a6c669`, Root Empty `Wiley Dining Court (WDCT)` at `(0, 0, 0)`, bounds `[-40.67, -22.25, 0.0]` to `[41.14, 24.45, 10.81]`.
- **Reopened Strict Audit (`reopen_verification.json`):** `61` objects (`28` procedural PBR meshes [`130,722` verts / `37,343` faces], `32` invisible native Cycles `AREA` lights, `1` root empty), `0` leaked, `0` cameras, `0 / 32` bad visible lights, `10 / 10` packed RGBA textures (`0` external), **`visible_true_2d_sat_diff_overlaps: 0`**, **`visible_true_2d_sat_same_overlaps: 0`** (full cross-bin polygon SAT `<= 6.2 mm`), **`blocked_glazing_count: 0 / 42`**.

## Resolution of All `review_r01` Findings (`#413`)

1. **`SAT-1` (`5 -> 0` diff-mat, `0` same-mat overlaps at `<= 6.2 mm`):**
   - Fixed cross-bin pair bug in `audit_wdct.py` so every adjacent-bin SAT pair is checked identically to independent verification.
   - Aligned North & South dining hall russet carpets seamlessly inside gable brick return liners (`X = -20.75..+1.34`, eliminating both the 4 gable-return SAT overlaps and the transverse dining floor split seam).
   - Relocated Kitchen ceiling troffer X-columns to `(13.2, 16.4, 21.8, 29.5)`, cleanly clear of Dishroom and Chef's Office partitions.

2. **`EXT-1` (Watertight 45° Hips, Under-Eave Closure, Stepped Brick Corners & Flush Finials):**
   - Replaced narrow shiny bronze 45° hip/ridge beams with wide matte charcoal-shingle saddle caps (`w = 0.46 m`) seated snugly across every hip miter and main ridge.
   - Added solid exterior brick + interior warm-plaster vertical eave closure bulkheads (`Z = 5.03..5.56 m`) along all perimeter roof ring eaves (`Y = ±17.58`, `X = -29.38`, `Y = ±8.78`, and North/South gable cheeks), eliminating all exterior under-eave gaps (`ext_09`, `ext_13`) and interior sky slits (`int_02`, `int_07`, `int_15`, `int_16`).
   - Added solid brick convex corner piers with continuous wrapped Indiana limestone plinth, mid-belt, upper frieze, and parapet coping at all 9 stepped exterior corners (`ext_02`, `ext_04`, `ext_06`, `ext_08`, `ext_13`, `ext_14` — zero vertical white cracks).
   - Lowered West, North, and South gable peak finials to `Z_RIDGE - 0.04 m` and extended limestone rake coping beams cleanly into the finial sides (`±0.355 m`) with zero gap.

3. **`EXT-2` (Deepened Purdue Brick, Shingles, Sculpted Boxwood Hedge & Service Doors):**
   - Deepened `WDCT_Ext_Brick` to rich Purdue red-brown (`(0.105, 0.026, 0.011)` / `(0.052, 0.014, 0.006)`, darker mortar `(0.155, 0.130, 0.105)`, `Bump = 0.26` + macro variegation noise).
   - Boosted `WDCT_Ext_CharcoalShingle` dimensional coursing (`Scale = 5.6`, `Bump = 0.38`) and deepened `WDCT_Ext_Boxwood` to dark forest green.
   - Replaced the 30 marching spheres along the West bow with a continuous sculpted organic manicured boxwood hedge (`X >= -40.66 m`) topped with 44 varied foliage tufts over dark mulch (`ext_01`, `ext_11`, `ext_13`).
   - Upgraded all exterior service doors (NE, South kitchen, and East Loading Dock personnel door) to dark painted steel leaves with bronze frames, glazed/embossed vision lites, brushed stainless kickplates, chrome panic bars, and overhead bronze LED security wall-packs (`ext_04`, `ext_05`, `ext_14`).

4. **`INT-1` (100% Watertight Interior Envelope, Sealed Restrooms, Bow Soffit, Receiving Ceiling & Baseboards):**
   - Added missing NW Restroom North closure wall (`X = -29.26..-24.67, Y = 17.91..18.09`) and SW Restroom South closure wall (`X = -29.33..-24.67, Y = -16.56..-16.39`) rising cleanly to `Z = 4.90 m` under the ceiling (`int_08`, `int_12`, `cutaway_floor_plan`).
   - Sealed the West Lobby bowed entablature ceiling soffit (`Z = 5.20..5.34 m`) and exterior flashing deck (`Z = 5.40..5.54 m`), closing the curved window daylight slit (`int_01`).
   - Extended Kitchen and Receiving acoustic ceilings airtight to the East Dock wall (`X = 34.56 m`) and NE corner bay (`X = 35.26, Y = 19.28 m`, `int_11`).
   - Sealed the Kitchen divider wall cleanly to `Y = -16.00..+18.00` (eliminating the vertical corner gap behind the right Purdue TV in `int_16`) and added 4 concave interior corner seals at the gable return joints (`int_04`, `int_07`, `int_16`), extended alcove ceilings cleanly to the plaster eave bulkheads (hiding all exterior brick from indoors in `int_15`/`int_16`), and added continuous `12 cm` walnut baseboards along all interior drywall walls.

5. **`INT-2` (Thin-Sheet Non-TIR Glazing, Smooth Columns, Doors, Velvet Stanchions & Double-Sided Signage):**
   - Replaced both `WDCT_Ext_ClearGlass` and `WDCT_Int_SneezeGlass` with thin-sheet non-TIR `Transparent + LayerWeight-Facing Glossy + Shadow-Ray Transparent` shaders — zero refraction swirls on sneeze guards, pastry cases, or windows (`int_03`, `int_06`, `ext_12`).
   - Upgraded `MeshBank.add_cyl`, `add_rod`, `add_arc_ring`, and `add_sphere_cluster` to share smooth-shaded side-wall ring vertices while keeping flat caps crisp — all 14 charcoal dining columns, curved Burgundy soffits, and counters now shade silky-smooth (`int_01`–`int_07`).
   - Connected the 4 brass Lobby stanchions with draped catenary burgundy velvet ropes and brass ball finials (`int_01`); widened `wdct_menu_board.png` & `wdct_kitchen_sched.png` side margins to `48 px` (`int_01`, `int_10`).
   - Made all 6 Marketplace overhead station signs double-sided with proper left-to-right UVs on both faces AND mounted a crisp West-facing `CHURRASCARIA` fascia plaque directly on the open-flame exhaust hood front (`int_03`, `int_05`, `int_06`).
   - Added a walnut cased doorway with an ajar (`42°`) oak door and chrome lever at the Chef's Office (`int_10`), articulated commercial double swinging stainless Kitchen doors with bronze frames, black rubber crash bumpers, and clear vision lites (`int_04`, `int_07`), and a 4-sided stainless Dish-Return surround with rubber strip curtain, chrome roller conveyor, and dining trays (`int_07`).

6. **`INT-3` (Hero Interior Fixtures & Commercial Kitchen/Storage Realism):**
   - **NW/SW Restrooms (`int_08`, `int_12`):** Added chrome countertop soap dispensers, wall-mounted stainless paper-towel dispenser + recessed waste bin, commercial chrome flushometer valves + stainless TP dispensers inside stalls, and swung the middle stall door ajar `32°` showing the porcelain toilet.
   - **Churrascaria, Booths & Chairs (`int_02`, `int_05`, `int_07`):** Added 12 cast-iron grill grates, charred hardwood logs over glowing embers, and 6 seasoned roasts on the twin rotisserie spits; upgraded South diner booths with beveled walnut top caps, aisle end panels, tufted channels, and tabletop napkin dispensers/shakers; fixed ladder-back chair seat pan joinery so zero dark rear-stile corners bleed through.
   - **Production Kitchen & Hollow Walk-In Cooler (`int_09`, `int_14`):** Articulated all 5 commercial 6-burner gas ranges (stainless oven doors + chrome handles, bright red burner knob strips, `3×2` cast-iron spider grates, stainless stockpots & sauté skillets); replaced prep pucks with maple butcher-block cutting boards, stainless hotel pans, chrome mixing bowls & plate stacks; rebuilt the Walk-In Cooler & Freezer (`X = 11.20..22.00, Y = 10.60..15.20`) as a **hollow walkable dual-chamber insulated room** with `62°` ajar stainless cooler door, cold-air vinyl strip curtain, chrome cam-lift hinges/latches, dial thermometers, stocked interior stainless produce racks, ceiling evaporators, vapor-tight LED bars, and two dedicated invisible native Cycles `AREA` lights (`Light_WalkIn_Cooler` & `Light_WalkIn_Freezer`).
   - **Dishroom, Chef's Office & Receiving Bay (`int_10`, `int_11`, `int_13`):** Rebuilt the flight-type dish machine with grounded full-height stainless legs, dual-side inspection doors/handles/gauges, black vinyl splash curtains, steam vent stack, blue plate-loaded dish racks & chrome coil-spring pre-rinse sprayer; upgraded Chef's Office with drawer-front walnut desk, keyboard/mouse/mug, glowing brass desk lamp, black-leather 5-star caster swivel chair, and stocked 4-shelf walnut recipe bookcase; replaced Receiving Bay rainbow cubes with warm kraft-brown corrugated cartons, silver `#10` tin cans, bulk white flour sacks, and a yellow-and-black hydraulic pallet jack sliding under a loaded wooden shipping pallet.
