# Purdue Hillel Foundation (`massing_hillel_36d2ba1`) — Second-Pass Revision `r02` Changelog

- **Asset Path:** `modular/buildings/massing_hillel_36d2ba1.blend`
- **Asset SHA-256:** `abd5d33bbddf1c4d89046b41529ae94823e67687d75e8b876bb1564b2be4450b`
- **Scene / Collection:** `Building_massing_hillel_36d2ba1` / `Asset_massing_hillel_36d2ba1`
- **Metrics:** `84` objects (`25` meshes, `58` invisible native lights with `visible_camera=visible_glossy=visible_transmission=False`, `1` root empty), `85,644` verts, `68,439` faces, bounds `X=[-338.037, -305.160]`, `Y=[-342.591, -315.488]`, `Z=[-3.120, 5.420]`
- **Technical Audit (`verify_r02.json`):** `same_facing_zfighting_total=0`, `true_2d_diff_mat_sat_total=0` (strict `<= 6.0 mm`, `area >= 0.005 m²`), `blocked_glass_count=0 / 101`, `bad_lights=0`, `external_images=0`, `libraries=0`, `cameras=0`, `objects_outside_collection=0`

## Resolution of All `review_r01` Findings

### `EXT-1` — Exterior Materials, Rooftop RTUs, Glazing & SW Corner Foundation
- Replaced wavy `ShaderNodeTexWave` procedural wood shader with anisotropic straight-grain `ShaderNodeTexNoise` across cedar pergola rafters, walnut doors/trim, golden oak millwork, and oak flooring — zero zebra wave rippling.
- Recalibrated `Hillel_Indiana_Limestone` coursed block tones to warm buff-beige limestone (`(0.39, 0.35, 0.27)` to `(0.58, 0.52, 0.42)`), matching the real 2022/2023 Purdue Hillel photography.
- Sealed the SW recessed corner notch down below grade (`Z = -0.24 .. 0.00`) with a dressed limestone foundation skirt.
- Upgraded rooftop mechanical equipment with multi-louvered intake grilles, recessed top fan grilles & twin cylindrical fan shrouds on the East AHU, standing-seam flange ribs along the T-duct, and conical rain caps on the twin kitchen exhaust cowls.
- Refined architectural glazing shader (`IOR=1.52`, crisp subtle sky reflection sheen) while maintaining clean transparency (`0 / 101` blocked glass faces).

### `INT-1` — Architectural Enclosure, Interior Window Reveals & JLF Conference Door Clearance
- **Stairwell / Basement Enclosure Sealed:** Extended the stairwell north basement wall up to `Z_GRADE = 0.00` (abutting L1 masonry) and added inner stairwell shaft plaster liners (`zc .. Z_L1_FLR - 0.006`), completely eliminating the `z = -0.18 .. 0.00` horizon/sky slit visible in `r01`. Added the SW basement ceiling closure slab (`UB_W .. UI_SW`) to eliminate any corner sliver.
- **Finished Interior Window Reveals & Sills:** Added 4-sided interior white/plaster reveal liners and dressed interior sills around every exterior window opening so zero raw exterior limestone is visible inside rooms.
- **JLF Conference Room Doorway Cleared:** Repositioned the JLF Seminar/Board conference table (`v = 4.68 .. 6.20`) and chairs strictly clear of the inward-swinging doorway (`u = 13.20 .. 14.30`, door swing up to `v = 4.18`).

### `INT-2` — ADA Men's & Women's Restrooms Overhaul
- Rebuilt restroom vanities with real carved-out countertop openings over two hollow recessed porcelain sink basins (oak carcass stopped cleanly below the basin bowls at `z_floor + 0.64` with perimeter upper aprons), chrome drains, curved gooseneck faucets with hot/cold handles, soap dispensers, quartz backsplashes, bronze-framed chrome mirrors, warm linear vanity light bars, and recessed walnut cabinet doors with brass pulls.
- Replaced floating toilet stall partitions with full-height floor-anchored pilasters, continuous overhead stainless headrail, hinged stall door with chrome latch, ADA stainless grab bar, and a multi-part sculpted porcelain toilet (pedestal, tapered bowl, seat ring, tank, lid, chrome flush lever).

### `INT-3` — Dual Kosher Kitchen (Dairy & Meat) Overhaul
- Upgraded both Dairy (blue) and Meat (red) sides with 6-burner commercial gas ranges featuring cast-iron spider grates, front burner control knobs, stainless oven doors & handles, stainless backsplash risers, and angled exhaust hoods + vertical ducts.
- Replaced flat sink slabs with recessed double/triple stainless sink basins, curved gooseneck pre-rinse sprayers, split-door stainless reach-in refrigerators with magnetic gaskets & top ventilation louvers, smooth 28-segment stainless stockpot with domed lid & handles, stainless mixing bowl, color-coded cutting boards, oak-framed pantry doorway, and perimeter cove baseboards.

### `INT-4` — Hero Interior Prop & Seating Polish
- Added `cushion_box()` (flat-beveled mid-century upholstery cushions with zero corner shading pinches) and `sculpted_chair()` to `MeshBuilder`, upgrading every sofa, armchair, dining chair, office chair, and conference chair building-wide.
- Upgraded Sanctuary flags with rippled drapery folds and an authentic 6-pointed Magen David on the Israeli flag; elevated velvet-mantled Torah scrolls with silver crowns/breastplates inside the illuminated Ark; upgraded Shabbat tables with braided Challah loaves, silver Kiddush cups, smooth porcelain plates, and lit brass candlesticks.
- Upgraded the 1951 Indiana limestone Fireside fireplace with a wrought-iron grate, 4 stacked charred/split firewood logs over softly glowing orange ember coals, brass hearth tools, and a floating golden-oak mantel with brass Menorah.
- Upgraded the Judaica Library shelves to slim varied-height book volumes with natural breather gaps and upgraded the Coffee Bar with coffee urns, glass carafe, ceramic mugs, and bagel platter.

### `INT-5` — Lower Level (Basement) Rooms & Native Lighting
- **Mechanical & Boiler Room:** Added twin bright ceiling LED troffers (`Bsm_Mech1`, `Bsm_Mech2`), twin teal hydronic boilers on concrete pads with black burner doors, pressure gauges, red/blue/copper 20-segment piping & galvanized flues, louvered HVAC air handler with bolted access door, 32-segment stainless hot water tank, and electrical switchgear panel with yellow high-voltage warning plate.
- **Archives & Laundry Room:** Added side-by-side front-loading commercial washer & dryer with circular chrome/glass porthole doors and control consoles, utility sink with gooseneck faucet, four 4-drawer steel filing cabinets with drawer pulls & label holders, and worktable with folded table linens.
- **Student Rec Lounge ("The Hillel Den"):** Added sculpted burnt-orange L-sectional sofa with individual cushions & throw pillows, ping-pong table with white court markings, slatted mesh net, black posts, paddles & ball, and 3 oak study carrels with sculpted chairs.
- **Music / Choir Rehearsal Room:** Added detailed upright piano with alternating black & white keys, music rack, 3 brass pedals, padded 4-legged bench, acoustic oak wall slats, sculpted chairs, and sheet-music stands.
- **Kosher Bulk & Passover Vault:** Added color-coded labeled storage totes with dark snap lids and smooth 36-segment commercial stainless catering stockpots with lids & handles.

### `TECH-1` — Exact 2D SAT Coplanar Audit & Zero-Overlap Verification
- Added an exact Sutherland-Hodgman 2D polygon intersection SAT check (`audit/massing_hillel_36d2ba1/second_pass/verify_hillel.py`) across different-material face pairs.
- Eliminated all `r01` SAT overlaps (Coffee Bar doors inset with 8 mm shadow gap; Sanctuary tablecloth inset cleanly from legs; troffer diffusers 8 mm proud; ping-pong court stripes 7.5 mm clear): **`0` same-facing Z-fighting pairs** and **`0` different-material SAT overlaps** across all `68,439` faces (`<= 6.0 mm`, `area >= 0.005 m²`), and set `visible_camera=visible_glossy=visible_transmission=False` on all `58` native architectural lights.
