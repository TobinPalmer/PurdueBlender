# Revision r02 Changelog — Rank 115: Philip E. Nelson Hall of Food Science (`NLSN`)

- **Stable Asset ID:** `massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b`
- **Asset Path:** `modular/buildings/massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b.blend`
- **Asset SHA-256:** `ec393a443d963e1e3a67396df750eec7571bee80230154fcb38ba78683751b29`
- **Reopened Audit Report:** `audit/massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b/second_pass/revision_r02/audit_report.json`
- **Review Suite:** 36 Cycles renders (10 exterior, 13 interior, 3 orthographic floor-plan cutaways, + 10 exact `review_r01` independent probe re-checks)

## Strict Reopened Audit Metrics (`revision_r02`)
- **Scene / Collection / Root:** `Building_massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b` / `Asset_massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b` / `AssetRoot_massing_philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b` at `(0, 0, 0)`
- **Geometry:** `14` procedural PBR meshes (`124,626` vertices, `110,199` polygons), `0` stray objects, `0` cameras, `0` fonts
- **Native Illumination:** `55` invisible native Cycles `AREA` lights (`bad_visible_lights: 0 / 55`) paired with physical ceiling luminaires
- **Portability:** `8 / 8` packed RGBA textures (`0` unpacked external images, `0` external linked libraries)
- **Exact Purdue GIS FID 250 World Bounds:** `X ∈ [-181.9044, -121.7224]`, `Y ∈ [-681.8780, -611.2724]`, `Z ∈ [0.0000, 20.9200] m`
- **Polygon/Quad-Level 2D-Clipped SAT (`<= 6.0 mm`, `>= 0.003 m²`):** **`sat_polygon_diff_count: 0`**, **`sat_polygon_same_count: 0`**
- **BVH Raycast Exterior Glazing Audit:** **`blocked_exterior_glazing: 0 / 270`**

## Complete Item-by-Item Resolution of `review_r01` Findings (`#383`)

1. **`EXT-1` (Brick Tone, Foundation Hedges, North Loggia Top Slit & SE Loading Dock Ramp):**
   - Deepened & warmed `NLSN_Purdue_Brick` (`Color1=(0.112, 0.019, 0.009)`, `Color2=(0.064, 0.011, 0.005)`, `Mortar=(0.175, 0.155, 0.140)`, `Mortar Size=0.018`, `Roughness=0.90`, `Specular=0.14`) so sunlit East/West facades maintain rich Purdue red-brown brick tone matching March 2026 GSV (`ext_01..09`, `probe_ext_01..04`).
   - Replaced all low-poly boulder/beanbag shrubs (which had 11 intra-object SAT overlaps in `r01`) with organic icosphere-based multi-harmonic ruffled evergreen juniper hedge masses driven by a 3D `Voronoi + Noise` leafy tuft shader (`NLSN_Evergreen_Foliage`), achieving **`0 / 0` SAT** (`ext_01..09`, `probe_ext_01..04`).
   - Sealed the bright horizontal ceiling light-leak slit at the top of the North entrance loggia 2F curtain wall (`N_PAV_VREC` wall `z=0.0..8.605` meeting full-depth limestone soffit `z=8.62..9.14`, `ext_09`, `probe_ext_01`).
   - Added the sloped concrete loading dock ramp, retaining curb, and painted steel handrails flanking the North side of the SE 3-pier loading dock matching `gsv_east_south.jpg` (`ext_05`, `ext_07`, `probe_ext_03`).

2. **`INT-1` (3F East Suite Floating Desks, Enclosed Stairwell Rebuild, Atrium Corner Holes & 2F Gallery Table):**
   - Grounded all 3 executive desks in the 3F East Research Suite (`probe_int_06`) with twin 3-drawer walnut pedestals, modesty panels, desktop monitors, keyboards, 5-star caster swivel chairs, stocked walnut bookcases, and a central research collaboration table with open aluminum laptops & binders.
   - Completely rebuilt the 3-story Enclosed Stairwell (`int_13`): removed the dangling mid-air column and 2F open doorway casing on the West stairwell wall (`u=-7.95`), placed continuous column-over-column supports flush against the North wall (100% clear of the doorway), installed deep monolithic sloped concrete waist soffits (`add_sloped_slab`) concealing every tread underside (zero sawtooth), continuous sloped stainless handrails on BOTH flights + outer walls, and a 3-sided top-landing safety guardrail.
   - Sealed both North Atrium 1F corner floor holes (`probe_int_03` bottom) by extending terrazzo slabs flush into the NW/NE pavilion alcoves; upgraded the main Atrium staircase with a deep monolithic sloped steel carriage soffit (`int_01`, `int_02`, `probe_int_03`); centered the 2F Atrium Overlook study table strictly between the 2F Restroom doors (`u=-1.60..+1.20`, `int_01`, `int_02`).

3. **`INT-2` (Daylight Slits, Interior Window Reveal Liners & Dark Corridors/Labs):**
   - Tightened all interior partition vertical joints (`z0+0.002 .. z1+0.012`), corridor corner butts (`-8.042 / 7.642`), elevator core corners (`pos ± 0.090`), Floor 3 North Pavilion ceiling alcove (`v=31.12..32.14`), and SW 1-story wing ceiling transition pocket (`v=-15.64..-14.12`), eliminating every wall-to-ceiling daylight slit and vertical corner crack (`int_05..11`, `probe_int_02`).
   - Added 4-sided interior plaster/trim window & louver reveal liners (`d=0.274..0.458` + proud interior sill stool) inside EVERY exterior opening in `build_punched_wall` so **ZERO raw exterior red brick** is visible indoors anywhere across Floors 1–3 & Pilot Plant (`0 / 270` blocked glazing; `int_03..09`, `int_11`, `probe_int_05..06`).
   - Added dedicated native illumination in the SW 1-story storage corridor (`NLSN_Light_SW_Storage`, `520 W`, `int_05`) and boosted 3F West/East research suites (`880 W × 2` each, `probe_int_05..06`).

4. **`INT-3` (Physical Ceiling Luminaires, Continuous Baseboards & Upgraded ADA Restrooms):**
   - Built `NLSN_Ceiling_Luminaires_Baseboards` with matching physical ceiling fixtures for all native Cycles lights: suspended linear LED pendants on cables in the Double-Height Atrium (`int_01`, `probe_int_03`), industrial high-bay LED luminaires in the Pilot Plant (`int_03`, `probe_int_04`), and recessed 2×4 ft silver-bezel LED troffers in every lab, classroom, office, restroom, and corridor (including the 2F East Office corridor in `int_10` and 1F South hall in `probe_int_02`).
   - Added continuous dark architectural baseboards (`NLSN_Baseboard_Dark`) flush right up to every door jamb across all partitions and exterior perimeter walls (`int_01..13`, `probe_int_01..06`).
   - Upgraded all 6 ADA Restrooms (`int_12`) with 4-wall white ceramic subway-tile wainscot (`NLSN_Subway_Tile`) + dark bronze bullnose cap, floor-anchored stall pilasters + stainless floor shoes + continuous overhead brushed-stainless headrail, foreground stall swung `44°` inward ajar directly revealing the sculpted porcelain toilet & chrome flushometer, linear LED vanity light bar above the mirror, deck-mounted chrome soap dispensers, stainless paper-towel dispenser, and grounded waste bin.

5. **`INT-4` (Articulated Culinary/Lab/Pilot Plant Equipment, Beveled Sofas, 5-Star Chairs & Enriched Halls/Suites):**
   - **Skidmore Lab (`int_05`):** Rebuilt solid gray boxes into open-frame stainless culinary islands (tubular legs, lower shelf with stainless stockpots, prep sinks/goosenecks, black cast-iron burner grates, culinary stools), 3 commercial 6-burner ranges with grates, red knobs, oven doors/handles, stainless backsplash & full exhaust canopy hood, plus glass-door double-deck convection ovens.
   - **Pilot Plant (`int_03`, `int_04`):** Articulated bottling/conveyor line with side guide rails, 24 translucent beverage bottles with gold caps, clear glass rotary filler enclosure with filling nozzles, HTST pasteurizer skid with vertical manifold stanchions, valve wheels & PLC buttons, and solid framed loading doors.
   - **Furniture & Labs:** Replaced ALL flat L-board chairs across the building with true rotated 5-star caster swivel chairs (`add_chair`); upgraded Atrium & 3F lounge sofas with smooth-shaded beveled upholstery (`add_beveled_box`) and horizontal cylindrical bolster pillows; articulated Room 1195 walnut/quartz credenza with doors, pulls, coffee carafe & illuminated `room_1195_display.png` presentation screen (`int_07`); enriched all teaching & research lab islands (`int_09`, `probe_int_05`) with walnut cabinet doors/pulls, recessed stainless end-sinks & goosenecks, articulated compound microscopes, glass-shielded analytical balances & shelf reagent bottles; replaced potted plants with lush organic ruffled ficus trees; furnished 1F/2F halls (`probe_int_01`, `probe_int_02`, `int_10`), 3F Commons (`int_11`), and 3F East Suite (`probe_int_06`) with walnut benches, credenzas, and framed `corridor_poster_foodsci.png` research showcase posters.
