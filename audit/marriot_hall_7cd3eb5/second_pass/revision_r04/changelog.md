# Marriott Hall (`massing_marriot_hall_7cd3eb5`) — Second-Pass Revision `r04` Changelog

**Asset:** `modular/buildings/massing_marriot_hall_7cd3eb5.blend`
**SHA-256:** `d70e274bb5ed016d723a54f435837a1caf3f9d5f6ea35fda33174fd7a92f0cc2`
**Geometry & Gate Audit (`verify_r04.json`):** `62` objects (`10` meshes, `52` calibrated invisible native area lights), `97,748` verts / `64,802` faces, `0` same-facing Z-fighting, `0` diff-material coplanar overlaps, `0` same-material coplanar overlaps, `0` bad lights, `3` packed procedural graphics (`0` unpacked/external images, `0` external libraries).

## Fixes Addressing Every Finding in `review_r03` (`EXT-1`, `EXT-2`, `INT-1`–`INT-4`)

1. **`EXT-1` — Physical-Daylight Calibrated Albedos (Nishita / Multiple-Scattering Sky):**
   - Deepened linear PBR albedos for `MRRT_Brick_Red` (`(0.078,0.019,0.013)` / `(0.135,0.036,0.022)`), `MRRT_Terracotta_Roof` (`(0.27,0.058,0.024)`), `MRRT_Downspout_Red` (`(0.24,0.048,0.020)`), `MRRT_Lavazza_Red` (`(0.38,0.028,0.018)`), `MRRT_Limestone`, and `MRRT_Fireplace_Stone` so brick and standing-seam copper/terracotta roof render rich Purdue red-brown & terracotta rather than pastel pink under physical sky illumination.
2. **`EXT-2` — Zero Diff-Material Coplanar Overlaps + Exterior Architectural Details:**
   - Resolved all `45` window sill/mullion coplanar touches (`diff_mat_coplanar_overlaps: 45 -> 0`, `same_facing_zfighting_total: 0`).
   - Replaced flat North Wing mechanical louver box with a framed 9-blade horizontal intake louver grille.
   - Sealed the NW corner roof gap between the West Wing parapet and North Wing brick wall with a continuous TPO flashing cap.
   - Added translucent upper architectural roller shades (`MRRT_Blind_Fabric`) and storefront cafe seating visible behind Bay 2 East Lavazza glazing.
3. **`INT-1` — East 2F Pier Alignment, Interior Column Casings & E/W Chair Orientation:**
   - Shifted East 2F brick piers (`E3..E7`) cleanly outside ribbon glazing (`u=18.18..18.92`, glazing `u=18.08`) and wrapped inner pier faces (`E3..E5`) with painted white drywall column casings + black cove base inside the F2 Conference Room & East Classrooms (zero exposed raw brick indoors).
   - Fixed the swapped `+90°`/`-90°` E/W chair yaw across Atrium, Lavazza, John Purdue Room, and F2 Conference Room tables (`-90°` west of table, `+90°` east of table) with wider clearance so zero chair backrests clip tabletops.
4. **`INT-2` — Sculpted Multi-Part Furniture & Draped JPR Fine-Dining Tables:**
   - Replaced all rigid flat-plank chairs and cube armchairs with 5 distinct sculpted furniture families: splayed-leg curved 3-panel bentwood chairs (`Atrium`/`Bistro`), sculpted terracotta/sky-blue lounge armchairs (`Atrium`/`F2 Commons`), curved wraparound Eiffel-wire bucket chairs (`Lavazza`), ergonomic 5-star caster swivel task chairs (`F2 Conference`, `Auditorium`, `Classrooms`, `Offices`), and tapered walnut & tan upholstered dining chairs (`John Purdue Room`).
   - Added angled tubular silver steel wheeled support legs under every stepped Demo Auditorium walnut tier desk.
   - Replaced solid charcoal block JPR tables with overhanging draped linen skirts + corner pleats over black pedestal bases, topped with white porcelain dinner plates, folded Purdue Gold napkins, silver flatware, stemmed crystal wine glasses, and centerpiece bud vases.
5. **`INT-3` — Packed Procedural Graphics, Tamed Wood Grain, Bistro / Auditorium / Kitchen Realism:**
   - Tamed `make_wood_mat()` noise distortion (`4.5 -> 0.55`) eliminating zebra-stripe artifacts.
   - Generated and packed 3 100%-portable procedural RGBA textures: `MRRT_Menu_Bistro_Tex` (Boiler Bistro dual digital menus), `MRRT_Menu_Lavazza_Tex` (Lavazza 3-panel espresso menu boards), and `MRRT_JPR_Painting_Tex` (framed pastoral landscape above the JPR limestone fireplace).
   - **Boiler Bistro:** Shifted obstructing west Craftsman column (`u=-3.2 -> -9.5`), added quilted stainless backsplash, flared matte-black dome pendants, angled dual-screen POS terminals, and an open-fronted glass refrigerated grab-and-go display case stocked with colorful bottled drinks & wrapped boxes on 3 wire shelves.
   - **Demo Auditorium:** Added 4-quadrant dark reveal cross-grooves on all walnut acoustic wall panels, flanking white wall speakers, detailed Hobart planetary mixer, 6-burner range w/ knobs & oven doors, glass-door combi-oven, multi-tier sheet-pan rack, and arched gooseneck sink faucet.
   - **Production Kitchen:** Sealed the NE back-left ceiling corner gap (`u=-18.88..-12.85, v=4.74..7.78`) with unified white acoustic ceiling + white FRP wall closure, added 4-sided white FRP reveals on all 3 West kitchen windows, and detailed the East commercial cooking line (3 individual 6-burner ranges w/ knobs & oven handles, quilted stainless backsplash, twin-basket fryer station, hand-wash sink w/ gooseneck faucet, and wall pot shelf w/ stockpots).
6. **`INT-4` — Complete Restrooms, Rich F2 Central Commons, Offices & East 1F Rooms:**
   - Populated Men's & Women's restrooms on BOTH F1 and F2 with white porcelain toilets in every stall, hinged stall doors w/ chrome latches, inset porcelain vanity sinks w/ chrome faucets, and stainless soap dispensers.
   - Upgraded the F2 Central Dean's Reception & Student Study Commons with a two-tier walnut/quartz reception desk w/ dual monitors, walnut feature wall w/ 3D gold `HTM` signage, patterned area rugs + 2 Atrium-overlook lounge clusters, 4 collaborative study tables w/ laptops, 4 architectural potted ficus planters, and 2 additional native area lights.
   - Added credenzas, presentation displays, colorful book rows, dual desk monitors, and visitor guest chairs to the 4 West F2 faculty offices and 3 East 1F rooms.
