# Harvey W. Wiley Residence Hall (`WILY`, `wiley_hall`) — Second-Pass `revision_r02` Changelog

- **Asset Path:** `modular/buildings/wiley_hall.blend`
- **Asset SHA-256:** `49510d139c27a1e6724294cd79fe29734bfdfe470fff515824af99754405c732`
- **Placement / Manifest Contract Preserved:**
  - `Scene = Building_wiley_hall`, `Collection = Asset_wiley_hall`, `Root = AssetRoot_wiley_hall` at `(0.0, 0.0, 0.0)`
  - `local_coordinates = True`, `placement_origin_xy_m = [-447.58526611328125, 234.07037353515625]`
  - Local Bounds: `X [-194.9797, -100.6120]`, `Y [-59.6964, +59.7727]`, `Z [-1.1500, +11.0600]` (exact 72-vertex GIS `OBJECTID 290` footprint & Indiana 2018 3DEP LiDAR elevation envelope)
- **Strict Reopened Technical Audit (`audit/wiley_hall/second_pass/audit_r02.json` & `revision_r02/inspection.json`):**
  - `238` objects (`87` procedural PBR meshes [`1,218,660` verts / `409,506` faces], `150` invisible native Cycles `AREA` lights, `1` root empty), `63` materials
  - `0` leaked/stray objects, `0` cameras, `0 / 150` bad visible lights, `6 / 6` packed RGBA PNG textures (`0` unpacked, `0` external libs, `0` external fonts), thin-sheet non-TIR `WILY_Glass`
  - **Exact Polygon SAT (`<= 6.0 mm`):** **`sat_diff_same_dir = 0`**, **`sat_same_same_dir = 0`**
  - **4-Quadrant `0.45 m` BVH Exterior Glazing Raycast:** **`blocked_glazing_count = 0 / 3,172`**

---

## Resolution of All 6 `@verifier-1` `review_r01` Findings (`#454`)

1. **`EXT-1` — Hero Entry Boxwood Foundation Hedges & Deeper Coral Spandrel (`ext_01`, `ext_01b`, `ext_08`):**
   - Added bark-mulch planting beds (`WILY_Mulch`) with lush, silky-smooth shared-vertex multi-tuft dark-forest-green manicured boxwood foundation hedges (`WILY_ShrubBoxwood`, `WILY_Foliage`) flanking BOTH sides of the SE and SW hero entry steps (matching `official_wiley_hero_purdue_housing.jpg`).
   - Deepened `WILY_CoralSpandrel` from washed-out salmon to rich 1958 terracotta-coral `(0.26, 0.042, 0.032)` with porcelain-enamel gloss (`rough=0.28`).

2. **`INT-1` — Central Lobby Staircase Entry Mouth, Exposed Treads, Full-Height Feature Wall & Lobby Seating (`probe_int_01`, `int_01`, `int_02`, `plan_01`):**
   - Reversed the open Central Lobby staircase (`U = -11.20..-7.20, V = -1.75..+2.95`) so the **top step opens 100% unobstructed on the South side (`V = -1.70`)** flanked by twin grounded walnut/brass newel posts, with continuous safety guardrails strictly enclosing the West, East, and North (`+2.95`, `1.15 m` clear of `V = 4.10` wall) drop-offs.
   - Positioned the sloped plaster soffit waist slab strictly underneath the step inner corners (`Z_F1 - 0.24 -> Z_F0 - 0.02`) and added crisp dark-walnut anti-slip tread nosings on all 14 descending steps + white plaster flank stringer walls sealing the side voids cleanly.
   - Relocated the Lower Level `V = -1.80` doorway cleanly West of the closed stair soffit (`U = -15.20..-13.00`) so the dark under-stair cavity is walled off cleanly in `int_07_pot_n_derby_lounge.png`.
   - Extended the Main Reception walnut feature wall cleanly floor-to-ceiling (`Z_C1_CC - 0.012`), added tall executive staff chairs behind front-desk monitors, added a gold lobby runner rug, and furnished West & East mid-century lobby waiting seating clusters with smooth multi-tuft ficus trees.

3. **`INT-2` — Community Bathroom Exact Pier Alignment, Flush 4-Wall Subway Tile, Corner Walk-In Shower & Ajar Stall Door (`int_10`, `probe_int_03`):**
   - Aligned Community Bathrooms across all 6 residential wing floors strictly to the exact room pier cuts `v_bath_s = 0.5*(bays[12]+bays[13])` .. `v_bath_n = 0.5*(bays[14]+bays[15])` (`+1.07..+8.75` West / `+0.92..+8.60` East), eliminating all floating tile walls and misaligned door cutouts.
   - Mounted 4-wall subway tile wainscot flush against the actual perimeter walls broken cleanly around the exact doorway jamb (`bays[14]`), anchored commercial toilet stalls flush to the corner walls with the left stall door swung `58°` inward ajar revealing a sculpted 3D porcelain toilet & tank, added a flush corner tiled walk-in shower enclosure with chrome showerhead & curtain rod, and installed **2 physical ceiling troffers + 2 native `AREA` lights** per bathroom.

4. **`INT-3` — True 3D Hollow Recessed Stainless Kitchenette Sink, Dressed Counters & Articulated Appliances (`int_04`, `probe_int_02`):**
   - Split the oak base cabinet cleanly around the sink bay (`U = 12.56..13.44`) with continuous granite front/rear bridge rails framing a **true 3D hollow recessed brushed-stainless sink basin** (bottom, 4 vertical stainless walls, dark strainer drain, gooseneck faucet & lever).
   - Articulated the stainless 4-burner range (framed dark glass oven window, brushed handle, burners, control knobs), overhead microwave (window, keypad, handle), and closed the countertop cleanly to the French-door fridge.
   - Dressed countertops with a coffee maker & carafe, electric kettle, wood cutting board, paper towel roll, dish drying rack, and stainless trash bin.

5. **`INT-4` — 100% Building-Wide Room Population & Native Lighting (`plan_00..03`, `int_09`, `probe_int_04`, `probe_int_05`):**
   - Furnished **100% of all ~250 1F–3F residential dorm rooms** (twin slatted oak beds, layered navy/gold duvets & contrasting throw blankets, silky-smooth shared-vertex pillows, twin study desks w/ chairs, open laptops & curved emerald banker's lamps, built-in 2-door walnut/oak wardrobe in the North corridor corner, compact mini-fridge in the South corridor corner keeping doorway sightlines 100% open in `probe_int_05`, teal floor rug, framed Purdue Bell Tower art print reading left-to-right, and glowing ceiling troffer).
   - Furnished **100% of all ~90 Lower-Level wing rooms** (`add_lower_level_room`: 5 rotating functional spaces — Quiet Study, Music Practice w/ upright walnut piano & bench, Bike/Trunk Storage w/ stocked galvanized racks, RA/Hall Office, Mechanical/Utility w/ chiller & AHU) + **NW Pavilion Lower Level** (lounge & ping-pong) + **hollowed & furnished North Service Bumpout** (parcel storage racks, sorting table, troffers + native light) + **all 4 glazed connecting links on BOTH 1F and Lower Level**.
   - Expanded native invisible `AREA` lighting from `93` to **`150` lights** covering all 4 Lower Links, NW Pavilion 0F, North Bumpout, Lower corridors, Pot N' Derby (`x6`), Central Laundry (`x4`), Community Bathrooms (`x2` each), and broad 2F dorm rooms including every probed bay (`k = 2, 4, 5, 6, 8, 12, 16, 18, 19, 20`).

6. **`INT-5` — NW Pavilion Plastered Corner, Enriched Pot N' Derby & Bright Laundry, Smooth Foliage & Corridor Polish (`int_07`, `int_08`, `int_11`, `int_12`):**
   - Wrapped the raw exterior limestone corner inside NW Tarkington Pavilion (`int_12`) cleanly in white plaster + baseboard and added a stocked walnut bookcase, armchair, end tables w/ emerald lamps, and smooth multi-tuft ficus planters.
   - Transformed Pot N' Derby (`int_07`) with 4 walnut-wainscot structural columns, twin billiards tables + 3-shade pendants, ping-pong, foosball w/ chrome rods, 2 arcade cabinets, sofa clusters, bistro café tables, illuminated snack bar w/ back-bar shelving & 5 bar stools, and 15 ceiling luminaires.
   - Upgraded Central Laundry (`int_08`) with bright Lower NW/NE Link lighting (eliminating the pitch-black background doorway!), rotary chrome washer dials + detergent drawers, layered multi-color folded towel stacks, 2 open stainless-rail rolling canvas laundry carts filled with folded towels, commercial stainless utility sink, and detergent vending machine.
   - Upgraded all sofas (`add_midcentury_sofa`) with rounded bullnose seat/back/arm bolsters & throw pillows, replaced spiky plants with true shared-vertex silky-smooth multi-tuft ficus trees, and added brass corridor room-number plaques + glowing green ceiling-hung `EXIT` signs at stairwell junctions (`int_11`).
