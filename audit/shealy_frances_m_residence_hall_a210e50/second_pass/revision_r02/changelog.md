# Revision `r02` Changelog — Frances M. Shealy Residence Hall (`SHLY`, Windsor Halls Unit B)

- **Asset ID:** `massing_shealy_frances_m_residence_hall_a210e50`
- **Asset File:** `modular/buildings/massing_shealy_frances_m_residence_hall_a210e50.blend`
- **SHA-256:** `3cea7bbb3322b9a6dac177e52ffe36292dc055ece1f7128b6bbef30bfbec5a39`
- **Builder Script:** `modular/buildings/build_massing_shealy_frances_m_residence_hall_a210e50_second_pass.py`
- **Target:** **10.0 / 10.0** on BOTH exterior AND interior (addressing all 6 findings from `review_r01` / `#505`: `EXT-1`, `EXT-2`, `EXT-3`, `INT-1`, `INT-2`, `INT-3`).

---

## Strict Reopened Audit Metrics (`revision_r02/renders/inspection.json`)

| Check | Result | Target |
| :--- | :--- | :--- |
| Scene / Collection / Root Contract | `Building_massing_shealy_frances_m_residence_hall_a210e50` / `Asset_...` / `AssetRoot_...` @ `(0,0,0)` | Exact match |
| World Bounds (`X × Y × Z`) | `[-629.0541, -561.5047] × [-171.2023, -128.1758] × [-2.57, 19.55]` m | Exact GIS + LiDAR footprint |
| Objects / Meshes | `151` objects (`9` semantic procedural PBR meshes, `141` native Cycles `AREA` lights, `1` root empty) | Clean hierarchy |
| Geometry | `447,056` verts / `107,404` polys | Crisp architectural detail |
| Bad Visible Lights | **`0` / 141** (100% invisible on camera/glossy/transmission/volume) | `0` |
| Packed RGBA Textures | **`10 / 10` packed (`0` unpacked, `0` external libs)** | `0` external |
| Stray Cameras / Fonts | **`0` cameras, `0` fonts** | `0` |
| Coplanar Diff-Mat 2D SAT (`<=6.5 mm`, `>=0.005 m²`, incl. intra-object) | **`0`** | `0` |
| Coplanar Same-Mat 2D SAT (`<=6.5 mm`, `>=0.005 m²`, incl. intra-object & foliage) | **`0`** | `0` |
| Blocked Glazing | **`0 / 439` panes** | `0` |

---

## Resolution of All 6 `review_r01` Findings

### `EXT-1` — Roof-to-Wall & 3F/4F Slab Intersections (`ext_01..14`, `probe_ext_01..03`)
- **Segmented Main Wing Slate Roof (`t_split = 5.20`):** Upper continuous slate slope terminates cleanly at `Z = 11.584 m`, while lower eave aprons & copper gutters appear strictly in true eave bays between wall-gables, crenellated bays, and 8.08 m cross-gables. **Zero slate cuts across any 3F window or wall-gable** (`probe_ext_03`).
- **Watertight Roof Aprons & South Valley Miter:** Added pitched shoulder aprons behind the crenellated bays and widened the Central South roof miter tuck (`U = ±3.75`) sealing the South chevron valley completely (`probe_ext_01`).
- **Strictly Inset 3F & 4F Ceilings & Roof-Safe Stairwell Soffit:** Inset `Z_F3_CEIL = 10.56 m` (`|t| <= 5.60`, `V >= -12.30`), `F04` flat ceiling (`|t| <= 2.38`), sloped-top 4F attic partitions, and roof-safe sloped 4F stairwell plaster soffit (`>= 50 cm` strictly inside courtyard roof) — eliminating every single exterior plaster tab or ceiling corner poke-through (`ext_11`, `ext_12`, `ext_13`).
- **Lowered 3F Courtyard Windows & End-Bay Foundation Seal:** Lowered 3F courtyard casements (`z1 = 9.80 m`) cleanly under the eave; trimmed end-bay Basement foundation walls strictly below `z = -0.115` inside `HALF_W_END = 5.64` (eliminating ground-level plaster bands while keeping all 8 end-bay basement windows 100% unobstructed).

### `EXT-2` — North Tudor Portal, Oriel Medallions, Gable Silhouette & Wall-Gables (`ext_01`, `ext_02`, `ext_07`, `probe_ext_02`)
- **True Four-Centered Tudor Pointed-Arch Portal:** Carved 12-segment Indiana limestone four-centered Tudor pointed arch with projecting archivolt rib, Gothic trefoil spandrel medallions, stepped inner splay, high-resolution carved `SHLY_LionShield_Tex` overdoor relief, and single arched dark-espresso oak entry door with wrought-iron diamond vision grille & brass Tudor lever.
- **Carved Oriel Spandrels & Interior Bench Clearance:** Added 3 sculpted Gothic quatrefoil & shield medallions (`SHLY_OrielShield_Tex`) across the 2F–3F limestone oriel spandrel; moved the 2F oriel oak window bench strictly inside (`V = -0.34..0.36`), eliminating the exterior floating brown bar.
- **Straight-Sloped North Parapet Gable & Flush Brickwork Wall-Gables:** Reshaped the Central North Parapet Gable to clean straight-sloped Indiana limestone coping rising from 2 stepped corner kneelers (matching `sv_01`/`sv_02`/`sv_05`); integrated all three NW/NE 3F wall-gables flush in continuous brickwork (broken gutter) with a carved square Indiana limestone gable peak vent on the central broad wall-gable.

### `EXT-3` — Continuous Mulched Foundation Hedges & Courtyard Handrails (`ext_01`, `ext_03`, `ext_12`, `probe_ext_01`)
- Replaced isolated courtyard shrub mounds with continuous dark-bark mulched single-mesh undulating evergreen boxwood hedges (`add_hedge_row`, exact `0` foliage SAT hits) along both North 3rd St. and inner courtyard wings.
- Added grounded black wrought-iron handrails flanking both sides of the South courtyard limestone steps.

### `INT-1` — 100% Partitioned, Furnished & Natively Lit 5-Level Interior (`plan_00..03`, `int_01..15`, `probe_int_01..04`)
- **Basement (`plan_00`):** Central Windsor Tunnel Hub + upgraded Billiards Rec Lounge (raised bumper rails, 6 recessed pockets, racked 10-ball triangle, cue ball, cue stick, 3-shade emerald billiard pendant); West Laundry (6 circular-porthole washers w/ rotary dials, 3D recessed stainless utility sink, folding table w/ folded towels, detergent bottles, rolling hamper), TV/Movie Lounge, Music/Study rooms, West Stairwell, Trunk/Luggage Storage; East Fitness Gym (rubber mat, 3 articulated treadmills, weight bench, twin-upright barbell w/ weight plates, tiered chrome dumbbells, sealed corner partitions), Student Kitchenette & Dining Commons, Group Study Lab, East Stairwell, and Boiler/Mechanical Room (twin steam boilers, hot-water tank, copper piping, switchgear).
- **1st Floor (`plan_01`):** Grand Tudor Lobby, Colonnaded Study Hall, Drawing Parlor, Courtyard Hall Office/Mailroom & RA Office/Study, outer SW & SE corridors, 1F Guest Lounge/Bath, both enclosed stairwells, and 8 furnished 1F residential suites.
- **2nd & 3rd Floors (`plan_02`):** ALL 6 room bays (`s = 3.4..33.6`) on both wings 100% partitioned, furnished, and illuminated end-to-end (5 corridor luminaires per wing, zero dark corridor ends).
- **4th Floor Dormer Attic (`plan_03`):** Central Dormer Attic Study Lounge + partitioned, furnished attic suites end-to-end across both wings.

### `INT-2` — Zero 4F Roof Intrusions, Symmetric Code-Compliant Stairwells & Clean Window/Bath Detailing (`probe_int_01..03`, `int_11..13`)
- **Zero 4F Slate Tents (`probe_int_03`):** Applied exact geometric `valley_clip` to ALL cross-gable, wall-gable, South gable, and dormer roofs — eliminating every slate tent and interior roof wall inside the 4F attic. Wrapped the 4F NE chimney chase in clean cream plaster and started the exterior brick stack strictly above the roof (`14.40 m`).
- **Symmetric Dual Enclosed Code-Compliant Oak Stairwells (`int_12`, `probe_int_02`):** Built enclosed oak stairwells (`B <-> F04`) on BOTH West & East wings with solid diagonal closed stringers, tight `~0.16 m` balusters, continuous wall handrails, stacked oak posts, roof-safe sloped plaster top soffit, and shifted Bay 4 (`26.26..29.90`) strictly clear of the stairwell shaft (zero bed poke-through!).
- **Window Reveals & Community Bath Door/Ceiling (`int_11`, `probe_int_04`):** Lined all exterior window reveals (including Basement) in limestone with oak interior window sills; moved 2F/3F Community Bath entry doors to `s = 24.2` clear of the vanity and sealed the bath alcove ceiling completely.

### `INT-3` — High-Craft Fixtures, Physical Ceiling Luminaires, Custom Artworks & Plumbing (`int_01..15`)
- **Physical Ceiling Luminaires Backing All 141 Native Lights:** Added `flush_dome`, `pendant_brass`, `shop_troffer`, and `billiard_pendant` fixtures directly backing all 141 invisible native Cycles `AREA` lights (`z0 = z_ceil - 0.052`, `0` SAT).
- **3D Community Bath Vanity & Fixtures (`int_11`):** Split limestone vanity with **3 true 3D hollow recessed porcelain basins**, chrome goosenecks, soap dispensers, framed mirror, chrome vanity light bar, tiled walk-in showers, and visible 3D porcelain toilets.
- **Architectural Millwork & Packed Custom Artworks:** Continuous oak baseboards, 3-piece cased doors with brass levers and brass room-number plaques, beveled sofas with throw pillows, curved emerald banker lamps, enriched dorm rooms (rugs, folded throws, wardrobes, open laptops, textbooks), and 4 distinct high-resolution packed Purdue/Windsor artworks (`SHLY_Art_Lobby`, `SHLY_Art_Study`, `SHLY_Art_Parlor`, `SHLY_Art_Dorm` with full `EST. 1869` typography).
