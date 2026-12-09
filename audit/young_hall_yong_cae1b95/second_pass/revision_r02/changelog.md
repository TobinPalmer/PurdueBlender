# Revision r02 Changelog — Ernest C. Young Hall (`YONG`, `massing_young_hall_yong_cae1b95`)

## Asset Identity & Strict Reopened Verification (`verify_r02.json`)
- **Asset:** `modular/buildings/massing_young_hall_yong_cae1b95.blend`
- **SHA-256:** `0b396b0dd143f1dd9617aef08a8ecbd52508a7b10762b3fe2284d84368036034`
- **Scene / Export Collection:** `Building_massing_young_hall_yong_cae1b95` / `Asset_massing_young_hall_yong_cae1b95`
- **Objects:** `113` total (`17` semantic procedural PBR meshes, `95` invisible native Cycles `AREA` lights, `1` root empty `AssetRoot_massing_young_hall_yong_cae1b95` at `(0, 0, 0)`), `0` stray/outside collection, `0` cameras
- **Mesh Totals:** `384,278` vertices / `285,017` faces
- **Exact Local Bounds (m):** `X = [-19.280, +13.440]`, `Y = [-61.080, +61.080]`, `Z = [0.000, 34.700]`
- **Portability:** `4` packed RGBA PNG textures (`YONG_CampusArt_Tex.png`, `YONG_Directory_Tex.png`, `YONG_ExtSign_Tex.png`, `YONG_LobbySign_Tex.png`), `0` unpacked external images, `0` external libraries, `0` external fonts
- **Coplanar / Z-Fighting Hygiene (`<= 6.0 mm` SAT):** **`0` diff-material SAT**, **`0` same-material SAT**
- **Exterior Glazing Occlusion (4-quadrant `0.45 m` raycast):** **`0 / 961` blocked panes**
- **Lighting Hygiene:** **`0 / 95` bad visible lights** (100% native invisible Cycles `AREA` emitters paired with physical ceiling troffers/downlights/pendants/sconces; all 21 `revision_r02` interior renders verified bright and natural at neutral physical `exposure = 0.25`)

---

## Resolution of All `review_r01` Findings (`EXT-1..3`, `INT-1..4`)

### 1. `EXT-1` — Upper Floor Slabs Protruding Through Limestone Step-Return Shear Piers
- Recessed upper floor slabs (`F2`–`F10`) `>= 0.36 m` strictly behind all four vertical Indiana limestone step-return shear walls at `Y_CW0 = -34.48` and `Y_CW1 = +32.80` (with internal floor bridging kept strictly inside the overlapping interior width).
- Verified in `ext_08_aerial_ne.png` and `ext_p02_ne_pier_and_stairwell.png`: continuous uninterrupted vertical limestone shear piers from grade to parapet with zero horizontal concrete slab punch-throughs.

### 2. `EXT-2` + `INT-1` — 1F West Ground-Floor Cavern, Unsealed Roof/Floor Junctions & Empty 1F West Storefronts/Wings
- Extended the 1F Southwest and Northwest limestone end-wall return cheeks continuously down to `Z_GRADE = 0.00`, completely eliminating the open cavern visible in `ext_04` / `int_p03`.
- Built watertight roof/ceiling bridges, upper frieze seals (`4.046..z_roof`), interior gypsum soffit bulkheads, and flush brushed-aluminum floor transition strips across all three 1-story West base wings (`W1_SW`, `W1_CW`, `W1_NW`) — eliminating all daylight slits and floor grooves (`int_p03_1f_west_wing_junction.png`).
- Subdivided on solid limestone piers, brightly illuminated with physical `2x4` LED troffers + `165 W` native `AREA` lights, wrapped with continuous dark cove baseboards, and richly furnished ALL 1F West storefront bays (`Y = -34.48..-16.56` Student Success / Advising Suites and `Y = +14.16..+32.80` Graduate & International Study Lounge / Resource Center) plus all three West base wings (`int_p02_1f_west_storefront_suites.png`, `int_p03_1f_west_wing_junction.png`, `ext_06_west_elevation.png`, `plan_f1_cutaway.png`).

### 3. `EXT-3` — Brick Tone, Limestone Ashlar Variation, Planter Coping, Naturalized Shrubs & 3D Metallic Louvers
- Deepened `YONG_Brick_StackBond` to authentic dark Purdue red-brown brick (`(0.068, 0.014, 0.009)` / `(0.108, 0.025, 0.015)` with dark mortar `(0.115, 0.105, 0.095)`) routed through `CombineXYZ(X + Y, Z, 0)` so horizontal courses run cleanly on all four facade orientations.
- Enriched warm buff/tan ashlar tonal variation across `YONG_Limestone_Ashlar`.
- Upgraded East arrival planters (`YONG_Block_Retaining`) with horizontal split-face block coursing, overhanging 4-sided limestone coping caps, dark mulch beds, and organic varied spreading evergreen juniper masses (`2` foliage shades) replacing all uniform repeating pebble shrubs (`ext_01_east_hero.png`, `ext_p01_east_entry_closeup.png`).
- Replaced flat gray West mechanical bumpout louvers with recessed dark backing, 4-sided silver aluminum frames, and **8 crisp angled 3D metallic louver blades** (`ext_p03_west_bumpout_louvers.png`).

### 4. `INT-2` — Enclosed Fire-Rated Stairwells (`SE`, `SW`, `NE`, `NW`)
- Enclosed all four corner stairwell shafts with solid fire-rated inner wing-separation back walls (`Y_SW0` / `Y_NW1`, cleanly inset behind stairwell curtain-wall mullions with `0` SAT).
- Expanded solid floor landings (`1.22 m` deep) and positioned all stairwell doorways strictly onto solid landings (`y0+0.14..y0+1.12`) with cased dark-bronze frames, ajar fire-rated walnut doors, and brushed-stainless lever handles across `F1`–`F10`.
- Added continuous sloped steel stringers anchoring every baluster cleanly (zero hanging balusters), grounded center newel posts, continuous `0.97 m` steel guardrails on every open landing/glazing edge, and a protective `10F` open-shaft drop-off guardrail `100%` clear of the `10F` doorway.
- Removed all mid-shaft floating ceiling downlights; mounted ceiling downlights strictly on the solid `10F` shaft ceiling and added flush wall-mounted linear LED stairwell sconces on the solid inner fire walls at `F1 / F3 / F5 / F7 / F9`.
- Added airtight `10F` stairwell ceiling perimeter seal strips eliminating every `10F` ceiling gap (`int_11_stairwell_interior.png`, `int_p06_stairwell_10f_landing.png`, `int_p07_stairwell_f5_landing.png`).

### 5. `INT-3` — Perimeter Floor/Threshold Seals, Baseboards, Corridor Lighting & Neutral Exposure Calibration
- Added `0.04 m` curtain-wall floor seal lips between piers across `F2`–`F10` closing every perimeter floor daylight slit (`int_08_10f_boardroom.png`, `int_10_grad_school_lounge.png`).
- Added grounded Indiana limestone threshold curbs under the `1F` East central triple-door bay and all `1F` West storefronts — zero green exterior lawn sliver indoors (`int_01_main_lobby.png`, `int_02_lobby_south_view.png`).
- Added grooved brushed-stainless elevator door threshold sills and continuous elevator-wall baseboards across all floors `F1`–`F10` (`int_09_spine_corridor.png`).
- Wrapped continuous dark cove baseboards around all corridor, boardroom, hero office, DRC, Graduate School, and `1F` West suite walls.
- Extended ceiling troffers + glowing green double-sided `EXIT` signs to BOTH ends of every spine corridor (`int_09_spine_corridor.png`, `int_p05_corridor_north_end.png`).
- Calibrated native Cycles `AREA` luminaires (`135–165 W`) across all suites, corridors, stairwells, and restrooms so every interior view renders crisp, bright, and balanced at honest neutral physical `exposure = 0.25`.

### 6. `INT-4` — ADA Restroom Detail, Naturalized Indoor Foliage, 5-Star Swivel Chairs, Articulated Desks & Furnished Hero Offices
- Upgraded all ADA Restrooms (`int_06_ada_restroom.png`, `int_p01_restroom_entry_wall.png`) with 4-wall horizontal ceramic subway-tile wainscot (including entry wall flanking the doorway), ajar middle stall revealing sculpted 20-segment porcelain toilet & chrome flushometer, 3 brushed-stainless wall-mounted soap dispensers, and recessed stainless paper-towel dispenser with integrated waste bin.
- Replaced all icosphere lollipop plants with **multi-branched parlor palms / ficus trees** (3 diverging wooden stems + 24 arched sculpted leaf fronds) throughout lobby, lounges, offices, and suites (`int_01`, `int_02`, `int_03`, `int_05`, `int_07`, `ext_p01`).
- Upgraded every office and conference swivel chair to a **true 5-star caster base** (5 radial legs, 5 floor casters, pneumatic cylinder, contoured seat/back cushions, and armrests).
- Articulated all executive and office desks with recessed modesty panels, 6 pedestal drawer fronts with chrome pulls, keyboards, mice, and dual/single widescreen monitors.
- Fully furnished typical Hero Floor perimeter offices (`int_p04_hero_typical_office.png`) with two Purdue-gold guest chairs, stocked 4-shelf walnut bookcases with multi-colored volumes, framed Purdue artwork, continuous cove baseboards, and bright `165 W` native ceiling lighting.

---

## Verification Renders Generated & Visually Inspected (`34` Cycles PNGs)
- **Exterior (`13` PNGs):** `renders_exterior/ext_01..ext_10` + `ext_p01..ext_p03`
- **Interior (`21` PNGs, neutral `exposure = 0.25`):** `renders_interior/int_01..int_11` + `int_p01..int_p07` + orthographic floor cutaways `plan_f1_cutaway.png`, `plan_f5_cutaway.png`, `plan_f10_cutaway.png`
