# FarmHouse Fraternity, Purdue Chapter — Second-Pass Revision `r02` Changelog

- **Building ID:** `massing_farmhouse_fraternity_purdue_chapter_0b8908b` (Rank 109 — 1028 Mitch Daniels Blvd., West Lafayette, IN)
- **Target Asset:** `modular/buildings/massing_farmhouse_fraternity_purdue_chapter_0b8908b.blend`
- **Final SHA-256:** `77bb15b42274978de7e6763b14fdaca24aa8dfd63fd4fe74a02c0455a47ea1b6`
- **Contract Verification:** `Scene = Building_massing_farmhouse_fraternity_purdue_chapter_0b8908b`, `Collection = Asset_massing_farmhouse_fraternity_purdue_chapter_0b8908b`, `Root = AssetRoot_massing_farmhouse_fraternity_purdue_chapter_0b8908b` at `(0, 0, 0)` (Identity campus world space, `31.548 m × 39.304 m × 19.610 m`, `83` objects, `4` meshes, `78` native AREA lights, `100,050` verts, `78,427` faces, `10` packed RGBA TrueType textures, `0` external libs/fonts, `0` cameras, `0` leaked objects, `0` bad visible lights).
- **Strict Geometry & Glazing Gate (`<= 6.2 mm` exact 2D-clipped same-facing polygon SAT):**
  - `diff_mat_coplanar_overlaps`: **`0`** (down from `18` at `5.96–5.99 mm` in `r01`)
  - `same_mat_coplanar_overlaps`: **`0`**
  - `blocked_glass_count`: **`0 / 594`** glazing faces checked

---

## Resolution of All `review_r01` Findings (`#381`)

### `TECH-1`: 18 Remaining Coplanar Overlaps at `5.96–5.99 mm`
- Upgraded `audit_and_render.py` self-audit SAT check to exact 2D-clipped same-facing polygon overlap at **`<= 6.2 mm`** (`0.0062 m`, stricter than verifier's `6.0 mm` gate).
- Cleared all `12` stair soffit-vs-slab overlaps (`±0.008 m` vertical offsets) and all `6` Mid-East colonnade cap/beam/column overlaps.
- Verified **`0` diff-mat** and **`0` same-mat** coplanar overlaps across all `78,411` audited faces.

### `EXT-1`: SE Hero Chamfer Portico, Crest Alpha, Banner & Porch Swings
- **Transparent Crest Shield:** Re-rendered `FH_Crest_Shield.png` with 100% transparent alpha background (`use_alpha=True` in `FH_Tex_Crest`) and mounted cleanly `56 cm` below the upper chamfer eave fascia (`z = 10.06..12.00 m`) with zero white rectangle halo.
- **Full `F A R M H O U S E` Belt Course Lettering:** Adjusted `FH_Belt_FarmHouse.png` font sizing (`104 pt`) so all 9 letters (`F A R M H O U S E`) sit centered with generous margins on both South and East limestone frieze bands.
- **Portico Gable & Georgian Entry Door:** Lowered SE chamfer portico gable peak to `4.58 m` (cleanly below the `4.70 m` 2F window sill) with solid enclosed rear ceiling/gable backing; rebuilt entry door with raised walnut/mahogany stiles & rails, recessed chamfered panels, brass kickplate, chrome pull handle, narrower arched leaded sidelights, 3-pane mullioned fanlight transom, and pendant lantern tucked under soffit.
- **Entry Step Handrails & Monument Sign:** Added bilateral black wrought-iron entry step handrails along the SE chamfer stair flight; shifted limestone monument sign slightly SE (`(14.35, -16.45)`) for clear walk-up approach.
- **Waving `FH` Banner & Hanging Porch Swings:** Replaced flat stiff banner with 6-segment draped sinusoidal waving `FH` banner on angled flagpole; suspended both green and red timber porch swings from porch soffit beams using **4 taut steel chains** each plus sculpted armrests.

### `EXT-2`: Roof Ridges, NE Gable & Louver, 4F East Arched Window, Brick Tone & Landscaping
- **NE Cross-Gable & Louver:** Passed `ov_hi=-0.02` on NE cross-gable to eliminate the stray protruding black gable bar on the North elevation; replaced the blank NE metallic exhaust box with an 8-slat brushed-metal angled louver grille and weather hood.
- **4F East Mid-Bay Arched Window:** Added authentic centered 4th-story arched window with smooth curved single-piece limestone arch crown matching `sv_2019-08_east_mid.jpg`.
- **Roof Seam Closure & Brick Material:** Capped all roof ridges and hips with continuous charcoal shingle ridge caps (zero white seam gaps); deepened `FH_Brick_Red` ~20% to rich Purdue warm red-brown running-bond brick.
- **Organic Foundation Landscaping:** Replaced repeating geometric green spheres with varied 5-lobe organic boxwood clusters seated in continuous dark bark mulch beds.

### `INT-1`: Window Reveals, Seam Slits, Restroom Sinks/Walls & Stair Craftsmanship
- **SE Chamfer Window Reveals:** Wrapped all 4 sides of 2F/3F SE chamfer window inner reveals (`-T_EXT..-0.224`) in `FH_Trim_White` jamb liners (zero exposed raw brick indoors).
- **Seam Tightening:** Closed exterior horizontal band seams (`0.2 mm`), floor-slab joint seams (`0.2 mm`), and the `14 mm` inner courtyard L-corner vertical dotted daylight slit (`0.001 m`).
- **Community Restrooms (`B1`, `F1`, `F2`, `F3`, `F4`):** Sealed restroom back walls; added 4-wall white subway-tile wainscot (`<= 1.02 m`, cleanly clear of window sills); lowered oak vanity cabinets beneath the counters (`z + 0.665 m`) and sculpted **true 3D hollow pure-white recessed porcelain oval sinks** with curved gooseneck faucets, lever handles, soap dispensers, wall-mounted paper-towel dispensers, waste bins, stall hinges/latches/TP rolls, and shower arms/mixing valves.
- **Stairwells (`SW`, `Central`, `NE`):** Grounded stair stringers cleanly atop treads (eliminating dangling newel post); smoothed sloped soffits; connected the 4F top guardrail continuously from West wall to center newel post; added continuous oak wall handrails, brass floor level plaques, and glowing `EXIT` signage.

### `INT-2`: Elimination of Unfurnished/Dark Voids Across All 5 Levels (`B1–F4`)
- **B1 Commercial Laundry & Mechanical/Boiler Room:** Partitioned and brightly illuminated B1 North wing into a Commercial Laundry (9 front-load washers/dryers with circular glass porthole doors, utility sink, 2 butcher-block folding islands with folded linens) and Mechanical/Boiler Room (twin blue-steel boilers with copper manifolds, galvanized AHU/ductwork, electrical panels).
- **B1 Chapter Fitness & Weight Room:** Converted empty B1 NW room into a brightly lit weight/fitness room (rubber flooring mat, steel power rack, adjustable bench, dumbbell rack, full wall mirror, 2 treadmills); positioned entry door cleanly `1.0 m` clear of the Billiards OLED TV.
- **F4 Sleeping Dorms & Elevator Lobby / SE Lounge:** Pulled all F4 Cold Dorm bunks `0.68 m` clear of exterior windows with solid oak nightstands and runner rugs; raised `Z_EAVE = 12.56 m` / lowered `Z_C4 = 12.06 m` eliminating the protruding roof beam on F4; brightly illuminated all of the F4 Elevator Lobby, North transition, and SE Reading Lounge (4 overhead troffers + 4 native AREA lights, sofas, coffee table, study desk, stocked open-fronted 4-shelf walnut bookcase, wall-mounted framed art).
- **All-Level Elevator Portals & Architectural Trim:** Added 3-sided brushed-steel elevator portal frames, hall call button stations, and glowing amber floor indicators on all 5 levels (`B1–F4`), plus continuous baseboards and enriched furnishings in F1 Study Library, F1 House Director Office (`int_14`), B1 Chapter Hall (`int_05`), and F2/F3 Brotherhood Lounges (`int_15`).

### `INT-3`: TV Screens, Trophy Cases, Dining Beverage Alcove, Kitchen Sink, Pool Table & Upholstery
- **Sleek OLED Displays:** Switched `FH_Screen_Dark` from glowing blue to non-emissive jet-black OLED (`em_str=0.0`) set inside matte black bezels.
- **Tailored Sofa Upholstery:** Replaced rounded ellipsoid sofa cushions with crisp 2-step beveled rectangular upholstered cushions, beveled arm caps, and square accent throw pillows across all lounges/parlor/offices (`int_01`, `int_06`, `int_14`, `int_15`, `int_16`).
- **Parlor & Courtyard Doors:** Added varied brass/silver chalices, bowls, and plaques inside Parlor trophy cases, multi-lite courtyard French doors, and centered walnut coffee table.
- **Dining Beverage Alcove & Commercial Kitchen:** Built articulated Dining beverage alcove (dual clear cereal dispensers filled with golden cereal, 5-nozzle soda/ice tower with lit header & drip grate, twin coffee carafes); rebuilt Kitchen double-basin NSF stainless sink on 4 open tubular legs with undershelf & high-arc pre-rinse sprayer + commercial range back-riser/overshelf.
- **Billiards Table & Beds:** Added raised walnut cushion rails, 6 dark pockets, and racked 15-ball triangle to the B1 pool table; added slatted headboards, folded duvets, and plump pillows to residential beds.

---

## Verification Renders Included (`revision_r02/`)
- **10 Exterior Views (`renders_exterior/`):** `ext_01_se_corner_hero.png` through `ext_10_aerial_roof_top.png` covering all elevations, SE portico close-up, matched Street View perspectives, courtyard court, and roof aerial.
- **20 Interior Views (`renders_interior/`):** `int_01..int_12` covering all 5 levels (`B1`, `F1`, `F2`, `F3`, `F4`), `int_13..int_16` exact probe views matching `review_r01` (`int_13_b1_laundry_boiler.png`, `int_14_f1_house_director.png`, `int_15_f2_elevator_lounge.png`, `int_16_f4_elevator_lobby.png`), plus 4 floor-plan cutaways (`cutaway_b1.png`, `cutaway_f1.png`, `cutaway_f2.png`, `cutaway_f4.png`).
