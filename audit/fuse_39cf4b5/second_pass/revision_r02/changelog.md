# Rank 121: FUSE (`massing_fuse_39cf4b5`) — Second-Pass `revision_r02` Changelog

- **Asset Path:** `modular/buildings/massing_fuse_39cf4b5.blend`
- **Asset SHA-256:** `f6e1baba231c5523486450fccb26776b88bc94a159892a1a2aeb32b0654a389e`
- **Manifest Contract Preserved:** `Scene = Building_massing_fuse_39cf4b5`, `Collection = Asset_massing_fuse_39cf4b5`, campus identity transform centered `(-65.8130, 602.6474)` rotated `+0.6145°` CCW, exact bounds `[-109.2951, 558.9332, -6.52]` to `[-22.1376, 644.2787, 24.65]` (`87.1575 × 85.3456 × 31.17 m`).
- **Strict Reopened Geometry & Hygiene Audit (`inspection.json`):**
  - `141` objects (`6` procedural PBR meshes [`282,430` verts / `236,499` faces], `135` invisible native Cycles `AREA` lights)
  - `0` stray objects, `0` cameras, `0` font objects, `0 / 135` bad visible lights, `13 / 13` packed RGBA TrueType textures (`0` external images/libraries)
  - **`sat_diff_material_overlaps: 0`** (`<= 6.2 mm`, `>= 0.004 m²`, inter- & intra-object)
  - **`sat_same_material_overlaps: 0`** (`<= 6.2 mm`, `>= 0.004 m²`, inter- & intra-object)
  - **`blocked_ext_glass_count: 0 / 2,552`** (thin-sheet non-TIR `Transparent + Glossy Fresnel` glazing on all 3 glass materials)

---

## Resolution of ALL 6 `review_r01` (`#430`) Findings

1. **`EXT-1` (CRITICAL — Watertight L1 Perimeter Recess Slots, North Lobby-to-Parking Gap & East `EXIT ONLY` Tunnel):**
   - Sealed the North `RESIDENTIAL PARKING` to Leasing Lobby gap (`U = -3.18..-0.10`, slot `N2`) with a full-height glazed aluminum vestibule storefront + recessed white header soffit (`probe_ext_04`, `ext_04`).
   - Added full-height L1 side return cheeks (`0.00..4.34 m` warm tan CMU + `4.35..Z_F2-0.015` standing-seam charcoal zinc fascia) AND continuous horizontal L1 ceiling soffit caps bridging from interior slab edge (`U_WI/U_EI/V_SI/V_NI`) across EVERY SINGLE ONE of the 13 perimeter recessed slots (`probe_ext_03`, `probe_ext_04`, `probe_int_01`, `int_05`) — eliminating 100% of upper slot sky gaps.
   - Enclosed the East `EXIT ONLY / DO NOT ENTER` garage portal (`V = 18.0..25.5`) with solid concrete tunnel walls, solid back closure wall, concrete ceiling soffit, and yellow lane stripe (`probe_ext_03`, `ext_06`) — zero exterior sunlight bleed indoors.

2. **`EXT-2` (MAJOR — Deep Purdue Brick, Warm Tan Split-Face CMU, Alucobond Panel Seams, Ribbed Sectional Roll-Up Doors & Crisp TrueType Signage):**
   - Deepened `FUSE_Brick_RedBrown` albedo (`(0.095, 0.018, 0.009)` / `(0.052, 0.010, 0.005)`, mortar `(0.15, 0.135, 0.12)`, `Roughness=0.88`, `Specular=0.14`) so sunlit brick reads rich dark Purdue terracotta-chocolate across all 4 elevations (`ext_01..08`, `probe_ext_01..04`).
   - Shifted `FUSE_CMU_TanBase` to warm sandy-buff split-face block `(0.35, 0.28, 0.19)` / `(0.26, 0.20, 0.13)` with crisp coursed bump; added standing-seam vertical ribs to `FUSE_Zinc_CharcoalFascia` and crisp rectangular aluminum composite-panel grid reveal seams to `FUSE_Metal_Silver5F` across the SW Silver Tower & L5 attic (`probe_ext_01`, `probe_ext_02`).
   - Replaced all flat gray roll-up door boxes on North Dodge St and East Allen St with articulated recessed framed horizontal-ribbed sectional commercial garage doors (`add_sectional_rollup_door`, `probe_ext_03`, `probe_ext_04`).
   - Replaced the 5×7 bitmap pixel renderer with a 2×-supersampled antialiased TrueType renderer (`Segoe UI Bold` / `Arial Bold` via Windows GDI) producing 13 crisp self-contained packed RGBA textures seamlessly color-matched to their underlying silver tower / charcoal zinc fascia (zero blocky pixel fonts, zero sticker borders): SW Tower orange cube + `FUSE`, `♥ CVS pharmacy`, `university book store`, `SUBWAY`, `JIMMY JOHN'S`, `RESIDENTIAL PARKING`, `RETAIL PARKING`, `EXIT ONLY / DO NOT ENTER`, `FUSE | 720 NORTHWESTERN AVE` lobby plaque, `PURDUE / BOILER UP` modern art, CVS `PHARMACY | PICK-UP & DROP-OFF` interior header, and backlit Subway & Jimmy John's menu boards.

3. **`EXT-3` (MINOR — East Courtyard Hipped/Pyramidal Cabana & Grouped Rooftop HVAC):**
   - Replaced the flat-slab East Courtyard cabana roof with an authentic 4-slope standing-seam hipped/pyramidal pavilion roof (`hipped_roof`) with warm cedar soffit over dark steel posts, split turf lawns around a central stone walkway, plush charcoal & teal outdoor sectionals, cedar coffee table, outdoor café seating, fire pit plaza, curved banquette & planters (`ext_10_east_courtyard_deck.png`, `ext_09_roof_ortho_matched.png`).
   - Upgraded rooftop equipment to 12 grouped 3-unit HVAC condenser/exhaust clusters on dark steel dunnage curbs with circular fan grilles + crisp light-silver perimeter parapet coping matching `esri_z20_fuse.jpg` (`ext_09`).

4. **`INT-1` (CRITICAL — 100% Partitioned & Furnished L1–L5, Corridor Unit Doors, Lined Window Reveals & Unobstructed SW Tower Penthouse):**
   - Partitioned **100% of L2–L5** (all outer perimeter rings North/South/East/West, both courtyard inner rings, AND both sides of the central N-S residential bar) into enclosed oak-floored, furnished apartments with full-height drywall demising walls landing clear of glazing (`0` blocked glass), plus cased walnut apartment entry doors with chrome levers & brass unit-number plaques on **BOTH sides of ALL 5 corridors** (`plan_03`, `plan_04`, `int_09`).
   - Partitioned **100% of L1** (`plan_02`), eliminating the ~3,200 m² empty concrete cavern with demised NW CVS Pharmacy, West-Mid University Book Store, SW Fresh Market/Cafe, separate partitioned South Subway & Jimmy John's eateries (`U = 11.8` demising wall), SE Fitness + glass-walled Yoga/Dance Studio, North FUSE Leasing Lobby/Clubhouse/Billiards, West Study Room, Resident Mail & Amazon Parcel Locker Room, Central L1 Elevator Lobby, and Indoor Bike Storage Room.
   - Added 3-sided warm-white interior drywall window-reveal return liners (`top`, `left`, `right`) + oak sills inside EVERY exterior & courtyard window opening and raised interior walls/plaster flush to the ceiling slab underside (`z_nx - 0.268`) — zero raw brick indoors and zero ceiling slits (`int_06`, `int_07`, `int_08`).
   - Reconfigured the SW Silver Tower Corner Penthouse Suite (`add_sw_tower_penthouse_suite`) with a completely open, sunlit panoramic wraparound-glass corner living lounge (`U = -39.9..-34.4, V = -40.1..-33.3`), closing East demising wall at `U = -31.05`, and plaster-lined `TW_V1` return — making both `int_07` and `@verifier-2`'s `probe_int_04` & `probe_int_02` crystal clear and unobstructed.

5. **`INT-2` (CRITICAL — 4-Sided Fire-Rated Enclosed Stairwells, Bright Double-Loaded B1/B2 Garage & Physical Ceiling Fixtures Everywhere):**
   - Enclosed BOTH full-height switchback stairwells (`B2 <-> L5`) on all 4 sides with fire-rated drywall walls, cased propped-ajar steel fire doors, fire-rated glass vision sidelites, solid closed concrete risers, continuous bilateral sloped dark-steel handrails & outer wall handrails, stairwell ceiling luminaires, and an open lit carpeted SE Stairwell Access Vestibule (`U = 24.4..28.4, V = -29.2..-19.5`) connecting cleanly to the South residential corridor (`probe_int_03`).
   - Equipped BOTH B1 & B2 heated garage decks with a full 4×4 grid of physical overhead linear LED strip luminaires paired with invisible native `AREA` lights, double-loaded white-striped parking stalls, concrete wheel stops, drive-aisle lane markings, and yellow safety bumper bands on every column (`int_10`, `plan_01`).
   - Mounted physical recessed LED ceiling troffers / hanging linear pendants / shade pendants at EVERY native `AREA` light location across L1–L5, including corridor end-caps (`int_01..09`).

6. **`INT-3` (MAJOR — 5-Star Spoked Chairs, Non-Mirrored Signage/Art, Smooth Organic Foliage/Cushions & Articulated Retail/Amenity/Apartment Craft):**
   - Upgraded `add_ergo_chair` to true 5-star radial spoked chrome spider bases connecting the central piston to all 5 floor casters + armrests (`int_02`, `int_04`, `int_06`).
   - Fixed UV orientation on `PURDUE / BOILER UP` lobby art (`int_02`) and CVS `PHARMACY | PICK-UP & DROP-OFF` interior header (`int_05`) so all text reads 100% left-to-right.
   - Replaced voxel lobby shrubs with smooth-shaded organic multi-stem potted ficus trees in tapered ceramic planters (`int_01`, `int_06`, `probe_int_04`), enabled smooth shading on contoured sofa cushions/throw pillows, and upgraded the clubhouse pool table with raised walnut cushions, 6 pockets, racked triangle of colorful billiard balls + cue ball, and a 3-shade hanging billiard pendant (`int_02`).
   - Articulated CVS (open 4-tier gondolas stocked with colorful merchandise boxes + pharmacy counter + checkout), University Book Store (open 4-tier walnut wall bookshelves with colorful book rows + gold/black apparel racks + textbook tables), Subway & Jimmy John's (separate demised counters + glass sneeze guards + backlit menu boards + hanging dining pendants), SE Fitness/Yoga (refined vertical-flywheel spin bikes + treadmills + barbell benches + glass Yoga studio), and all showcase apartment kitchens (framed cabinet doors w/ chrome pulls, carved quartz recessed stainless sink + gooseneck faucet, 4-burner glass cooktop, stainless oven/microwave, and double-door stainless fridge w/ vertical handles & dispenser).
