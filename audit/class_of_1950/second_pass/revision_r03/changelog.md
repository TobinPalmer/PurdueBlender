# Class of 1950 Lecture Hall (`class_of_1950`) — Second-Pass Changelog (`r03`)

- **Asset Path:** `modular/buildings/class_of_1950.blend`
- **Asset SHA-256 (`r03`):** `fb4b3b07e037d2797eb3ae1ee4d5e8e0f109f1b9bcf1a291758188c7a1d7edb0`
- **Scene / Collection / Root:** `Building_class_of_1950` / `Asset_class_of_1950` / `AssetRoot_class_of_1950` (`72` objects: `1` identity Empty root + `65` portable procedural PBR meshes + `6` 3D font objects; `0` Blender `LIGHT` objects, `0` `CAMERA` objects, `0` external images/fonts/libraries -> 100% portable).
- **Verified Local Frame & Bounds:**
  - Preserved exact `modular/manifest.json` local origin `placement_origin_xy_m = [-107.69000244140625, -116.9949951171875]`.
  - `bounds_min = [-30.5225, -18.3750, 0.0000]`, `bounds_max = [13.2025, 19.0300, 10.9600]` (`43.73 x 37.41 x 10.96 m`).
  - Matches Purdue GIS FID 230 (`43.30 x 37.33 m` + `0.21 m` cornice/pilaster relief) and 2018 Indiana 3DEP LiDAR (`p50 = 10.174 m` main white roof -> `10.18 m` modeled / `10.96 m` parapet coping; `p05 = 5.194 m` lower NW/NE 1-story corner wings -> `5.15 m` modeled / `5.60 m` parapet coping).

## Summary of Revisions (`Baseline -> r01 -> r02 -> r03`)

### Baseline Defects Replaced
- Baseline height was `18.9 m` (~1.85× too tall) with an invented rooftop penthouse box, floating exterior light fixtures, flat glazed shell, wrong column count/bay rhythm, missing lower stepped NW/NE 1-story corner wings, and zero walkable interior.

### `r01` — Full Ground-Up Second-Pass Exterior + Complete 2-Level Walkable Interior
- **Exterior:** Built exact GIS FID 230 curved Memorial Mall frontage (`R_OUTER = 48.11 m`), exact **8 full-height cylindrical red-brick columns** (pale Indiana limestone plinths, brick shafts, limestone necking, projecting square capitals) dividing **7 curved bays** (`1+4+4+4+4+4+1` dark-bronze curtain-wall glazing rhythm), **7 carved circular limestone medallions** centered above every bay on the parapet, carved pale limestone **`"1992"` time-capsule stone** inset on the SW column (Purdue e-Archives `PPBUC2501`), SW & SE recessed triple-door bronze glazed entrance vestibules with gold `"Class of 1950 Lecture Hall"` lettering, curved central Level 1 ground brick wall with limestone wainscot & 3 campus benches, punched 2-story East/West stairwell windows, recessed East/West/NW triple-door side exits, 3 punched NE clerestory windows, stepped 1-story NW & NE corner wings, North center Peirce-connector volume, and LiDAR-accurate white membrane roof with 2 N-S expansion joints, drains, hatch & exhaust unit.
- **Interior (100% Native Emissive Illumination, Zero External Studio Lights):**
  - **CL50 224 Giant Trapezoidal Lecture Auditorium:** 14 stepped carpeted seating tiers (`~415–470` burgundy seats, continuous dark walnut fixed writing tables on brushed-aluminum pedestal legs, 2 intermediate radial aisles + 2 outer aisles), raised hardwood teaching stage, **50-ft 4-panel sliding green chalkboard** w/ aluminum tray, dual giant motorized projection screens, Crestron AV lectern & demo bench, stepped trapezoidal coffered acoustic ceiling with 25 native 2×4 LED troffers + stage wash bar, and elevated **3-window Rear Projection & AV Control Booth** (dual cinema projectors, dual glowing monitors, mixing deck, equipment rack, framed technician access door).
  - **Level 2 Panoramic Curved Glass Concourse:** Checkerboard cream/tan tile floor, sweeping curved blue-green curtain-wall glazing looking over Memorial Mall, parallel radial linear pendant LED light bars perpendicular to the glass wall, 4 crimson modernist benches on round pale concrete pedestals, central **700-lb bronze statue `"THE WAY IT WAS"`** with commemorative plaque, open SW & SE switchback grand stairwells with brushed-aluminum safety guardrails, East & West upper study galleries, and North Peirce-connector hallway.
  - **Level 1 Walkable Concourse & All Support Rooms (grounded in 2024 Purdue Road School plan):** SW & SE glazed vestibules, curved central seminar classrooms **CL50 121, 125, 129** (chalkboards, lecterns, tables, chairs, framed oak doors & plaques), curved concourse corridor with smooth round cream concrete columns, crimson benches, **President Steven C. Beering portrait & gold Goethe quote wall**, **Class of 1950 Donors Wall**, **Visionary Honorees 5×3 bronze/gold plaque grid**, stainless drinking fountain & display case, East & West corridors with punched framed doors, Men's & Women's ceramic-tiled restrooms (3 stalls + 3 sinks + framed mirrors each), Coatroom/Prep `115`, open East & West side entry alcoves (`113`), Offices/Study `108` & `102`, West Commons & `1U01` suite, and North Peirce-connector corridor.

### `r02` — Self-Audit Exterior, Material & Interior Polish
- Eliminated corner/coping coplanar black overlaps via strict butt-jointing across East/West/North/Roof walls and copings.
- Pulled colonnade soffit cleanly behind the dark-bronze spandrel (`R_GLASS - 0.06`) so all 8 brick columns rise 100% uninterrupted from plinth to capital.
- Enriched Purdue red-brown brick, dark walnut, burgundy upholstery, crimson bench enamel, and dark patinated museum bronze shaders.
- Extended continuous 2-story interior painted-plaster stairwell wall linings + 4-sided plaster window reveals & limestone sills on all stairwell windows and side exits; lined curved seminar room South walls and step-in walls with smooth painted plaster (zero raw exterior brick inside rooms or stairwells).
- Flipped inward normal sign so all 16 warm-oak vertical acoustic baffles sit inside CL50 224; moved lower stage exit double doors onto the angled East & West stage-side walls with glowing green `EXIT` signs (100% clear of the 50-ft chalkboard); added vision lites, parting seams & green `EXIT` signs to rear auditorium doors; sculpted the Crestron AV lectern and dual cinema projectors.
- Upgraded `"THE WAY IT WAS"` to museum-sculpted articulated 1950s male & female bronze students with a 5-slat cast-bronze campus park bench & scroll armrests.
- Upgraded Men's & Women's restrooms with raised partition stalls (`Z = 0.28..2.02 m`), chrome pilasters/latches, recessed porcelain sink basins, chrome gooseneck faucets, soap dispensers, framed mirrors & flush valves; cleared East Entry Alcove `113` of tables.
- Switched orthographic floor plans & N-S architectural section to exact `bmesh.ops.bisect_plane` slicing.

### `r03` — Final Surgical Cleanups (Zero Remaining Visual Defects)
- Rebuilt North Peirce-connector facade around stacked Level 1 & Level 2 glazed doors with 4 strictly disjoint masonry blocks (eliminated the 2 stacked-opening black spandrel patches on `north.png` & `northeast.png`).
- Added watertight exterior brick + limestone wainscot + interior plaster return panels connecting SW & SE outer ground-level cheek walls cleanly to `X_WEST` and `X_EAST`.
- Started central auditorium nave North walls above `Z_LOW_ROOF` (`5.05 m`) so Level 1 North Peirce-connector corridor runs completely open behind the stage.
- Extended Level 1 East & West ceilings (`Y = -3.45..Y_STEP_N - 0.44`), restroom partitions, and restroom ceramic tile flush to `X_WEST + 0.46` / `X_EAST - 0.46` (eliminated the plenum brick strip in `int_l1_restroom.png`).
- Terminated Level 2 concourse acoustic ceiling cleanly at the South face of the rear auditorium wall (`Y = -5.65`, eliminating the thin black coplanar line at the top of `int_auditorium_224_from_stage.png`).
- Added smooth monolithic sloped concrete underside soffits (`clamped >= Z = 0.005 m` so `bounds_min.z = 0.0000`) and grounded vertical stanchion posts on both SW & SE switchback grand staircases.
- Refined President Beering oil portrait to a flat 6 mm painted canvas relief inside its matted gold frame (eliminated protruding cylinder).
