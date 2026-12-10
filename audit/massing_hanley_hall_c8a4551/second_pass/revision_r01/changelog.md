# Changelog — R152 Bill and Sally Hanley Hall (`HNLY`, `massing_hanley_hall_c8a4551`) — `revision_r01`

- **Registry ID:** `R152` (`HNLY` — Purdue Facility `#163`, GIS `OBJECTID 310`, 1202 Mitch Daniels Blvd, West Lafayette, IN)
- **Architect / Year / Program:** VOA Associates / Pepper Construction, dedicated October 2011, `32,770 GSF`, **3 stories above grade, ZERO basement** (College of Health and Human Sciences — Department of Human Development & Family Science, Military Family Research Institute `Room 210`, Ben & Maxine Miller Child Development Laboratory School, Center for Families, Center on Aging).
- **Verified Asset:** `modular/buildings/massing_hanley_hall_c8a4551.blend`
  - **File Size:** `2,596,734` bytes
  - **SHA-256:** `8ed15ef87c6ad145c34812e4fcb11632a844a869b059b915f45fe15a688eac72`
  - **Blender Version:** `5.3.1` (fresh-open verified)
  - **Scene / Hierarchy Contract Preserved:** `Scene = Building_massing_hanley_hall_c8a4551`, sole `Collection = Asset_massing_hanley_hall_c8a4551`, identity `AssetRoot_massing_hanley_hall_c8a4551` at `(0.0, 0.0, 0.0)` retaining direct campus world-space coordinates (`origin: null` in `modular/manifest.json`).
  - **World Bounds:** `X = [-805.7935, -752.8396] m`, `Y = [-318.5669, -278.5711] m`, `Z = [0.0000, 15.7578] m` (`Z_min == 0.0000 m`, `X_max <= -752.78 m`, zero footprint regression).
  - **Scene Composition:** `67` objects = `9` semantic batched meshes (`65,244` verts, `46,016` polys) + `57/57` camera/glossy/transmission-invisible `AREA` lights + `1` identity `AssetRoot`; `40` multi-node PBR materials; `8/8` 2×-supersampled antialiased RGBA PNG textures packed with portable `//textures/<name>` paths in BOTH `img.filepath` and `img.packed_files[*].filepath`.

---

## 1. Resolution of All Exterior Research Discrepancies (`DISC-01` – `DISC-08`)

1. **`DISC-01` (1F North Playground Classroom Wing `V3` True 1-Story Massing):** Replaced the erroneous 3-story North brick cliff with the true **1-story `V3` MCDLS Classroom Wing** (`Z = 0.00..5.00 m`, recessed flat black EPDM roof deck `Z = 4.79 m`, smooth champagne-silver composite-metal parapet fascia `Z = 4.10..5.00 m` with dark panel reveal joints) stepping back cleanly to the angled 3-story Main Spine (`V1a`) at `v_sp = 18.085 m` (`ext_04`, `ext_08`, `ext_09`).
2. **`DISC-02` (`5:12` Standing-Seam Hipped Roofs & `15.20 m` Recessed Mechanical Roof Well `V1c`):** Replaced the flat gravel roof and fabricated box penthouse with watertight `5:12` dark-bronze standing-seam metal hipped roofs (`outer drip Z = 12.80 m`, overhanging white paneled soffit `Z = 13.35..13.44 m`, ridge ring `Z = 15.55–15.58 m`) with strictly **parallel perpendicular-to-eave 3D raised standing-seam ribs on every roof slope** (both rectangular and triangular hip faces!) framing the recessed central gray EPDM mechanical roof well (`V1c`, `Z = 15.20 m`) containing twin low white RTU curbs and circular exhaust stack (`ext_07`, `ext_08`, `ext_09` matching `SP-SRC-08` & `SP-SRC-12`).
3. **`DISC-03` (Clean `AssetRoot` Multi-Mesh Hierarchy):** Built `AssetRoot_massing_hanley_hall_c8a4551` at `(0,0,0)` parenting 9 semantic meshes (`HNLY_Exterior_BrickWalls`, `HNLY_Exterior_LimestoneAndStairs`, `HNLY_Exterior_CanopiesClerestorySkybridge`, `HNLY_Exterior_GlazingAndDoors`, `HNLY_Exterior_StandingSeamRoofAndWells`, `HNLY_Interior_SlabsCeilingsPartitions`, `HNLY_Interior_FurnishingsAndSignage`, `HNLY_Interior_SwitchbackStairs`, `HNLY_Interior_LightingAndLifeSafety`) + 57 invisible AREA lights (`unparented_objects = 0`).
4. **`DISC-04` (Exact Dual-Grid `15.00°` Hinge & VOA CAD Bay Hierarchy):** Built exact Grid A (`+13.86°` CCW Main Spine & SW Nose) and Grid B (`-1.14°` CW East Wing & `V3` Classroom Wing) meeting at a seamlessly closed masonry/belt/clerestory `15.00°` hinge (`ext_01`, `ext_03`). Implemented the exact `S42` SE 3-bay flush cream metal-spandrel curtainwall (`Z = 3.55..5.25 m`) distinct from the Main Spine's `4 × 3-bay` (`7.920 m` group / `1.219 m` wide brick piers / `0.610 m` slender piers) running-bond brick spandrels with individual buff limestone sills and lintels.
5. **`DISC-05` (Recessed `-0.55 m` 3rd-Floor Clerestory Ribbon & Cylindrical Columns):** Above the continuous `Z = 9.40..9.65 m` Indiana limestone belt course, recessed the entire 3rd floor `-0.55 m` behind free-standing `Ø 0.26 m` cylindrical painted steel columns under the deep white soffit — continuously glazed on South, North, West, and SE/NE wings, and articulated with flush cream insulated metal **blind panels** over the East elevator/stair core (`S21–S33`, `ext_01`, `ext_02`, `ext_04`).
6. **`DISC-06` (East Canopy `V4`, Blind Brick Core `S20–S33`, and Walkable 2F Fowler Skybridge Collar `V6`):** Separated `V4` as a cantilevered `Z = 4.05..5.00 m` champagne-silver metal canopy with dark reveal joints over the `"PURDUE UNIVERSITY — HANLEY HALL"` double entrance doors (`S37`), black wall sconce, and stainless ADA push-button bollard; articulated `S20–S33` as `-0.076 m` recessed **blind brick panels** with limestone bands and tucked dark service door; and modeled `V6` (`u_b = 9.491..12.320`, `X_max = -752.84 m <= -752.78 m`) as a cool medium-gray composite-metal 2F skybridge collar with panoramic South/East/North windows opening **walkably level (`Z = 4.85 m`)** into the 2F interior (`ext_02`, `int_07`, `int_cut_02`).
7. **`DISC-07` (North Playground Alcove & West Turnaround Canopy, Louvers & Stairs):**
   - North `V3` (`ext_04`): 7-bay full-height classroom storefront (`S06`) looking straight into furnished MCDLS classrooms, recessed champagne-metal Playground Entry Alcove (`S03–S05`) with `+1.15 m` overhanging metal canopy and glazed playground door, and North-projecting 3F East Wing (`V2`).
   - West `V5` & `S01` (`ext_05`): Cantilevered champagne-silver West canopy over recessed `"HANLEY HALL"` double doors + sidelight, grounded concrete entry landing (`Z = 0.00..0.55 m`) & 4-riser monolithic concrete stair flight with limestone-coped brick cheek walls & black steel picket handrails (`Z_min == 0.0000 m`), and paired terracotta-red horizontal-blade mechanical intake louvers + punched window on `S01`.
8. **`DISC-08` (Calibrated Packed PBR Materials & Slender-Pier Limestone Blocks):** Generated 8 crisp 2×-supersampled antialiased RGBA textures (`hnly_brick_running_bond.png` calibrated to Purdue warm flashed terracotta red-brown brick + buff mortar; `hnly_oak_plank.png` coupled warm white oak; `hnly_act_ceiling.png`; `hnly_restroom_tile.png`; plus crisp TrueType plaques, displays, elevator fixtures, and dedication wall). Placed proud buff Indiana limestone accent blocks (`Z = 1.35..1.82 m` & `6.75..7.22 m`) strictly inside `0.610 m` slender piers only, NEVER wide piers.

---

## 2. Full Walkable 3-Story Furnished Interior (`research/second_pass/buildings/massing_hanley_hall_c8a4551/interior_layout.md`)

- **Zero Exposed Exterior Brick Indoors:** Every interior exterior-wall pier, 1F/2F window reveal (4-sided), 2F sill spandrel, 2F header, and ceiling step bulkhead is lined in warm ivory painted drywall (`Mat_Int_Drywall`) with walnut baseboards.
- **Vertical Circulation (`int_05`, `int_cut_01`–`03`):** Dual 3-story monolithic smooth-soffit concrete switchback stairwells (East Core + SW Fire Stair) with flush-capped 3-rail steel guardrails and wall-bracketed red fire standpipes w/ turned brass valves & handwheels; compact `2.20 × 2.20 m` 4-wall East Core passenger elevator shaft across all 3 floors with brushed-stainless split doors, glowing green/red `HNLY` hall lantern, `IN CASE OF FIRE` call station, and `HANLEY HALL DIRECTORY`.
- **Floor 1 (`Z = 0.15..3.55 m` / `V3` `3.85 m`, `int_01`–`05`, `int_cut_01`):**
  - **East Courtyard Main Lobby (`SP-SRC-07`, `int_01`):** Vertical white-oak slat feature wall mounting the brass-framed `BILL AND SALLY HANLEY HALL` dedication plaque, oak & stone reception desk w/ monitor and ergonomic chair, suspended white industrial dome pendants, glowing green ceiling-mounted `EXIT` sign, framed Purdue HHS display, architectural ceramic ficus planter, and articulated dark-leather lounge armchairs + oak coffee table w/ books.
  - **Miller Child Development Laboratory School (`int_02`, `int_03`):** 4 furnished child classrooms (NE East Wing + 3 `V3` North Playground classrooms) with circle-time rugs, child-scale birch round tables & red/gold chairs, open double-sided birch cubby shelves stocked with colorful wooden toy bins, and handwashing counters w/ 3D hollowed stainless sinks & gooseneck faucets; Playground Alcove vestibule; West Mechanical Room AHU & switchgear behind `S01` louvers; reinforced **Observation Corridor (`int_03`)** with two one-way mirrored observation glass walls, coding workstations (monitors, keyboards, clipboards, 5-star chairs), and framed HDFS poster.
  - **1F Spine Support:** Commercial Child-Care Prep Kitchen (stainless island, oak/stainless counters, 3D hollowed prep sink, commercial fridge), SW Family Assessment Office, Room 157 MCDLS Program Office, 1F Conference Room, West Turnaround check-in desk, and Men's & Women's tiled ADA Restrooms (`int_04`: double-basin granite vanity w/ 3D hollowed porcelain sinks, gooseneck faucets, soap/paper-towel dispensers, waste bin, flush wall mirror, hinged ADA stall w/ contoured porcelain bowl, Sloan chrome flushometer, TP dispensers, and wall-anchored stainless grab bars).
- **Floor 2 (`Z = 4.85..8.25 m`, `int_06`–`08`, `int_cut_02`):**
  - **Military Family Research Institute Suite (`Room 210`, `int_06`):** Executive walnut conference table w/ laptops, notebooks & speakerphone, 10 ergonomic 5-star chairs, 85" Purdue HHS / MFRI data presentation display over an articulated 4-door walnut credenza w/ stone top & brass pulls, and unobstructed `ROOM 210` MFRI wall plaque.
  - **Walkable `V6` Fowler Memorial House Skybridge Gallery (`int_07`):** Wide `1.89 m` East Gallery Promenade behind the elevator opening through a dark-bronze cased portal level (`Z = 4.85 m`) into the sunlit panoramic-window `V6` skybridge collar with oak bench and Purdue HHS heritage display.
  - **Department Head Suite (`Room 256`), 5 South & 2 North Faculty Offices (`int_08`), Research Coding Lab, Copy/Print Room, Breakroom & Dual ADA Restrooms:** Every room connected via cased walnut doorways w/ ajar doors & double-sided brushed-stainless lever handles, furnished with articulated walnut desks (drawer fronts, brass pulls, monitors, keyboards, mice, brass desk lamps), ergonomic & guest chairs, individual-book walnut bookcases w/ crown caps, and framed HHS wall art.
- **Floor 3 (`Z = 9.55..12.95 m`, `int_09`–`10`, `int_cut_03`):**
  - **3F Panoramic Clerestory Executive Boardroom (`int_09`):** 12-seat walnut boardroom table wrapped in recessed 3F clerestory glazing with 85" presentation display and articulated 4-door credenza.
  - **Center for Families / Center on Aging Suite & Reading Lounge, 5 South Faculty Suites, Dual ADA Restrooms & `Room 336` Graduate Research Commons (`int_10`):** Unobstructed `HDFS 310 / RESEARCH SEMINAR NOTES` whiteboard, grad workstations, and panoramic North clerestory glazing.

---

## 3. Verifier-Parity Fresh-Open Forensic Audit (`metadata.json` — ALL 22 GATES AT LITERAL ZEROES)

| Gate | Result | Status |
|---|---|---|
| `sat_4mm` (true AABB-sweep exact 2D-clipped SAT `diff / cross / same`) | **`0 / 0 / 0`** | PASS |
| `sat_6mm` (true AABB-sweep exact 2D-clipped SAT `diff / cross / same`) | **`0 / 0 / 0`** | PASS |
| `bfs_floating_18mm` / `bfs_floating_25mm` (dense surface-to-surface BFS) | **`0` / `0`** | PASS |
| `non_manifold_edges` / `inverted_closed_shells` | **`0` / `0`** | PASS |
| `mirrored_sign_faces` | **`0`** | PASS |
| `blocked_glazing` (`534` vertical vision panes checked) | **`0`** | PASS |
| `sky_leaks` (`12` interior rooms raycast) | **`0`** | PASS |
| `min_z_below_zero` / `footprint_x_max_exceeded` | **`0` / `0`** | PASS |
| `unparented_objects` / `stray_cameras` / `stray_curves_fonts` | **`0` / `0` / `0`** | PASS |
| `visible_area_lights` (`57` AREA lights checked) | **`0`** | PASS |
| `flat_2node_shaders` / `object_coord_texbrick` / `wave_wood_shaders` / `frosted_clear_glass` | **`0` / `0` / `0` / `0`** | PASS |
| `unpacked_images` / `tmp_image_paths` / `packed_images` | **`0` / `0` / `8`** | PASS |

---

## 4. Visual Self-Inspection Polish Incorporated Before Handoff

All 22 rendered Cycles METAL GPU views (`9` exterior + `10` interior + `3` floorplan cutaways) were visually inspected prior to final export, catching and fixing:
1. Closed the `1.20 m` 1F gap between `V3` West wall and `V1a` West Turnaround Entry (`ext_05`) and aligned `V1a` West Entry South pier flush with the SW Nose wall.
2. Sealed the `15.00°` South kink masonry/belt/3F clerestory hinge (`ext_03`, `int_06`, `int_09`) and the North 2F/3F inside corner (`ext_04`), and eliminated all 4 exterior brick corner drywall slivers (`SE`, `NE`, `SW`, `NW East Wing`).
3. Trimmed the cantilevered SW Nose NW limestone belt to a tight L-profile and sealed the 3F SW Nose NW corner (`ext_06`, `ext_08`).
4. Upgraded all standing-seam roof ribs on triangular and trapezoidal hip faces to run strictly parallel perpendicular to each eave (`ext_08`, `ext_09`).
5. Deepened `hnly_brick_running_bond.png` to warm Purdue terracotta red-brown and coupled `hnly_oak_plank.png` luminance to eliminate greenish plank variance.
6. Added full interior drywall liners behind all 2F spandrels & headers (`int_06`), sealed the 1F `V1a`/`V3` ACT ceiling step bulkhead (`int_03`), compacted the elevator shaft (`2.20 × 2.20 m`) and cut open the level `Z = 4.85 m` 2F portal into the walkable `V6` Fowler Skybridge Gallery (`int_07`, `int_cut_02`).
7. Added individual room doorways w/ double-sided stainless lever handles into every room across all 3 floors, upgraded MCDLS cubbies to open colorful toy-bin shelves (`int_02`), replaced bookcase blocks with individual varied colorful books (`int_08`), articulated MFRI/Boardroom credenzas and cleared the `ROOM 210` plaque from the 85" TV (`int_06`), furnished the 2F Research Coding Lab, Copy Room, and 3F Center on Aging Lounge, and reframed `int_04`, `int_05`, `int_07`, and `int_08` cleanly.
