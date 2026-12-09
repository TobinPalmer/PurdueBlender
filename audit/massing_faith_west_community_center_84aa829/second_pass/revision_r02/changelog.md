# R196 Faith West Community Center (`massing_faith_west_community_center_84aa829`) — `revision_r02` Changelog

- **Asset:** `modular/buildings/massing_faith_west_community_center_84aa829.blend`
- **SHA-256:** `7579d93ad9d9981880dac6c867efb9a7c0b69f06d1379ee706723e6d3498a458`
- **Blender Version:** 5.3.1 (fresh-open verified; `stale_renders = 0` across all 28 Cycles Metal GPU views)
- **Prior Review Addressed:** `audit/massing_faith_west_community_center_84aa829/second_pass/review_r01/review.md` & `result.json` (`R01-F01`–`R01-F09`)

## Technical Audit Summary (Exact Verifier-Parity Checks)
- **BVH SAT Coplanar Overlaps (`4 mm` & `6 mm`, `sameN`):** `0 / 0 / 0` (`diff_mat=0, cross_obj_same_mat=0, same_obj_same_mat=0`) at BOTH `4 mm` and `6 mm` (`332,556+` triangles tested)
- **Outward Closed Shells (centroid-referenced):** `0` inverted across `19,636` closed shells
- **Floating Furnishings / Signs / Patio / Playground (`> 18 mm` to building structure `sbvh`):** `0`
- **Blocked Exterior Glazing:** `0 / 1,232` panes
- **Flat 2-Node Shaders:** `0 / 89` materials (all emissives upgraded with noise-modulated emission strength)
- **Packed Images / Unpacked External Files:** `12 / 12` packed, `0` missing
- **Mirrored `Tex_*` Panels:** `0`
- **Visible AREA Lights (`camera`/`glossy`/`transmission`):** `0 / 99`
- **World Bounds:** `X = [-701.7141, -634.4250]`, `Y = [2139.6301, 2225.8584]`, `Z = [0.0000, 15.8800]`

## Resolution of All `review_r01` Findings (`R01-F01`–`R01-F09`)
1. **`R01-F01` (BVH SAT `0/0/0` & Floating `0`):**
   - Upgraded `resolve_coplanar_overlaps()` to use `BVHTree.FromPolygons(..., epsilon=0.0080)` + exact 2D overlap-centroid `c3d` separation matching `review_r01/inspect_and_render.py`.
   - Inset curved Fitness & East Rotunda white TPO roof slabs cleanly inside brick parapets (`EXT_T + 0.025`), started SW brick-tower returns cleanly behind the West cladding face, fixed East rotunda vertical mullions around transoms, and inset apartment kitchen `Int_Subway_Tile` backsplashes clear of upper cabinets.
   - Grounded South mechanical court pad & added SW Playground concrete walkway apron touching West wall; ray-intersected curved sign letters (`FITNESS`, `MAIN`, `ENTRANCE`) onto exact masonry chord facets (`<= 2 mm`); connected apartment bathroom vanity mirrors with walnut risers; grounded Café pizza-oven firewood logs directly on `Z_F1`.
2. **`R01-F02` (Non-Milky Glazing, Curved Signs w/ Zero Plaques & Dark Masonry/Roof Palette):**
   - Replaced milky `Glazing_Clear` with crisp Fresnel architectural glass (`MixShader(BsdfTransparent + BsdfGlossy, LayerWeight Fresnel=0.15)`) and added `Glazing_Frosted` for L1 restroom privacy windows.
   - Removed flat grey backing plaques behind `FITNESS` and East `MAIN / ENTRANCE`, mounting individual 3D gold channel letters tangent onto the curved brick chords.
   - Recalibrated `Ext_Brick_Red` to rich dark chocolate-russet, `Ext_Roof_Shingle` to deep charcoal-slate, and `Ext_Siding_Tan` to golden-amber.
3. **`R01-F03` (Café South Facade & SW 4th-Floor Balcony):**
   - Rebuilt Café South East bay (`v=63.50`) with the real 5 narrow vertical slot windows + projecting pale-limestone eyebrow canopy + 3 dark architectural wall sconces (`faith_west_entrance.jpg`).
   - Added the missing 4th-floor stacked balcony (`balcony_levels=(2, 3, 4)`) to the SW 4-story red-brick tower.
4. **`R01-F04` (Site Props — Striped Umbrellas, `CA/FE` Plinth & White-Picket Playground):**
   - Upgraded Café patio umbrellas to alternating deep burnt-orange & white 8-wedge stripes and tightened the `CA/FE` concrete plinth.
   - Rebuilt the SW Preschool Playground perimeter fence with crisp white vertical vinyl pickets (`0.18 m` pitch) and added a 2-bay swing set + 2 spring riders alongside the green-canopy play structure.
5. **`R01-F05` (Fully Partitioned L2–L4 Apartments & Furnished SE Resident Laundry Lounge):**
   - Partitioned ALL 11 apartment suites per floor (**33 apartments total** across L2–L4) with enclosed private bedrooms (cased oak doors, beds, desks, dressers, recessed cans), enclosed private ceramic-tiled bathrooms (cased oak doors, hollowed bathtub alcoves w/ chrome risers & curtain rods, sculpted toilets, walnut/granite vanities w/ faucets & framed mirrors — **ZERO exposed toilets anywhere**), wood-floored galley kitchens, carpeted living/dining areas w/ 4-leg coffee tables & 5-blade ceiling fan lights.
   - Sealed SW balcony-recess soffits & South-court 270° interior corners cleanly in drywall; connected & furnished the SE stairwell alcove (`u=59.10..67.68, v=28.50..32.65`) on L2–L4 as a sealed Floor Resident Laundry & Study Lounge (3 commercial washer/dryer stacks, granite folding counter, study table & chairs, 2×4 ACT troffers).
6. **`R01-F06` (Rebuilt L1 ADA Men's & Women's Restrooms):**
   - Shifted L1 East restroom windows to `v=56.0` & `v=59.6` with frosted privacy glass (`Glazing_Frosted`), and shifted Lobby window to `v=52.8` clear of Women's Restroom.
   - Relocated all stalls onto solid interior walls (`v=57.72` / `v=61.22`, 1.4 m clear of East windows!) with powder-coated side/front pilasters, hinged stall doors + chrome latches, toilets, ADA grab bars, Men's wall-hung porcelain urinals w/ chrome flushometers & privacy divider, twin-sink walnut/granite vanities w/ faucets, framed mirrors, glowing vanity light bars, stainless paper-towel dispensers & waste bins, and recessed ceiling cans.
7. **`R01-F07` (Signature KJG L1 Architecture & Furnishings):**
   - **Study Lounge (`kjg_photo_06/07`):** Teal accent wall piers, coral alcove accent walls, parallel coral-orange carpet stripes, hanging metallic brass chain-curtain dividers, 4 brass Edison ring chandeliers + 8 coffer recessed cans, travertine hearth bench + recessed dark firebox + protective glass screen + glowing flames, sculpted 4-leg travertine coffee table.
   - **Main Lobby & Rotunda (`kjg_photo_02/04`):** Curved circular dropped drywall ceiling cove w/ espresso trim ring & 8 recessed downlights around white saucer pendant, dark-bronze framed glass interior storefronts & double doors for `PRESCHOOL` and `FITNESS CHILDCARE` (with bright interior lighting), equipped Welcome Reception Desk (raised ledge, twin monitors, keyboard), tapered planters w/ arching botanical fronds.
   - **Gymnasium:** Flush painted court markings (`0 mm` floating shadow, `0` SAT) including both 3-point arcs, free-throw circles & navy keys, white shooter's squares on glass backboards, tapered woven white nylon nets under both rims, and 8 LED high-bay luminaires mounted beneath open-web roof trusses.
   - **Fitness Center:** Flanged galvanized spiral HVAC trunk + stepped branch tee collar + end caps + seam collars + round supply diffusers + flush ceiling hanger flanges (`0 mm` gap) + 6 suspended linear LED bars.
   - **Café Literato & Preschool:** Detailed 2-group espresso machine w/ mugs, multi-shelf glass pastry case, vaulted brick pizza oven w/ firewood niche & exhaust flue, 6 bronze dome pendants + 4 recessed cans; open 3-tier maple Preschool cubby shelves stocked with colorful bins & storybooks.
8. **`R01-F08` (Modeled Ceiling Luminaires & Continuous Baseboards Everywhere):**
   - Added modeled 2×4 ACT LED troffers in Preschool, MPR, Childcare, SE Laundry Lounges, and along all L2–L4 corridors (plus brushed-bronze room-number plaques), recessed cans in Lobby/Rotunda/Lounge/Café/Restrooms/Bedrooms/Baths, high-bays in Gym, linear LEDs in Fitness, ceiling fan lights in every apartment living room, and wall-mounted linear LED stairwell luminaires.
   - Fixed exterior-wall interior baseboards across ALL 4 floors so they run continuously beneath every upper-floor window.
9. **`R01-F09` (Zero Flat 2-Node Shaders):**
   - Upgraded `emit_mat` to modulate emission strength through procedural noise (`0 / 89` flat 2-node shaders).
