# R140 Ross-Ade Stadium (`ross_ade`) — Second Pass `revision_r01` Changelog

- **Building:** R140 Ross-Ade Stadium (`850 Steven C. Beering Dr, West Lafayette, IN 47907`, Purdue CAD GIS `FID 212` / `STDM` + historic 1924 South Gate ticket booths `FID 435–441` / `STDM1–4`)
- **Asset File:** `modular/buildings/ross_ade.blend` (`4,625,230` bytes)
- **Verified SHA-256:** `bc270caa499a0652d6aae589a7be266e33215efc0c206267b39f92062877be3f`
- **Builder Script:** `modular/buildings/build_ross_ade_second_pass.py`
- **Texture Generator:** `audit/ross_ade/second_pass/revision_r01/generate_textures.py` (`14` 2×-supersampled antialiased RGBA PNGs packed into `ross_ade.blend` with zero external paths)
- **Audit & Render Harness:** `audit/ross_ade/second_pass/revision_r01/audit_and_render.py` (`20` fresh post-save `stale=0` Cycles METAL GPU renders)
- **Blender Version:** Blender 5.3.1

---

## 1. Exact Asset Contract & Verifier-Parity Technical Gate Scorecard (ALL LITERAL ZEROES)

| Gate | Requirement | Verified `revision_r01` Result | Status |
| :--- | :--- | :--- | :---: |
| Scene / Collection / Root | `Building_ross_ade`, sole `Asset_ross_ade`, `AssetRoot_ross_ade` | Exact match + preserved `placement_origin_xy_m = [-403.20001220703125, 805.2000122070312]` & `coordinate_frame` | **PASS** |
| Object & Datablock Hygiene | `0` unparented, `0` `massing` datablocks, `0` cameras/fonts/curves/libs | `51` objs (`12` batched semantic meshes + `38` invisible AREA lights + root), `0` unparented, `0` stray datablocks | **PASS** |
| Local Bounds & Strict `Z >= 0` | Exact `+15.19°` CCW stadium orientation, `Z_min >= 0.000 m`, `Z_max ≈ 46.54 m` | `X=[-127.557, +128.182]`, `Y=[-152.843, +132.826]`, `Z=[0.0000, 46.5400]` (`255.74 × 285.67 × 46.54 m`) | **PASS** |
| Geometry Complexity | Clean watertight manifold meshes | `160,488` verts / `138,532` faces / `285,424` tris across `12` semantic meshes | **PASS** |
| Exact BVH SAT Coplanar Overlaps (`4 mm` & `6 mm`, `dot >= 0.994`) | `0 / 0 / 0` | **`0`** at `4 mm`, **`0`** at `6 mm` | **PASS** |
| Closed-Shell Outward Normals | `0` inverted closed shells | **`0 / 8,888`** inverted closed shells | **PASS** |
| Non-Manifold Edges | `0` non-manifold edges | **`0`** non-manifold edges | **PASS** |
| Component-Graph BFS Floating (`> 18 mm`, from `Z <= 0.12 m`) | `0` floating islands across ALL meshes | **`0 / 8,888`** floating islands | **PASS** |
| Glazing Obstruction (`RA_West_Pavilion_Glazing`) | `0` structurally blocked glazing panes | **`0`** blocked glazing panes (all bay panes framed cleanly between mullions w/ recessed gallery depth) | **PASS** |
| Mirrored `Tex_*` Signage UVs | `0` inverted/mirrored graphic panels | **`0`** mirrored `Tex_*` panels | **PASS** |
| PBR Shader Quality | `0` flat 2-node shaders, `0` Object-coord `TexBrick` | `61` rich multi-node PBR materials, **`0`** flat, **`0`** Object-coord `TexBrick` | **PASS** |
| Packed Image Hygiene | `14/14` packed RGBA w/ `0` non-empty external paths | **`14 / 14`** packed RGBA, **`0`** external paths | **PASS** |
| Lighting Hygiene | `100%` camera-invisible native Cycles AREA lights | **`38 / 38`** invisible (`0` visible lights) | **PASS** |
| Fresh Post-Save Renders | `0` stale renders (`mtime > blend_mtime`) | **`0 / 20`** stale renders | **PASS** |

---

## 2. Exterior Discrepancies Resolved (`D01`–`D09`, Source-Verified Against `S01`–`S20`)

1. **`D01` Exact `+15.19°` CCW Orientation, `Z >= 0.000 m`, & Tight Stadium-Aligned Hillside Embankment Skirt:**
   - Replaced the legacy unrotated `225 × 305 m` pink slab (`Z = -4.0 m`) with the exact `+15.19°` CCW stadium coordinate frame (`COS_R=0.965062, SIN_R=0.262021`, anchors `U0=-4.75, V50=-22.22, VARC=+19.86, R_INNER=33.69 m`) clamped strictly to `Z >= 0.000 m`.
   - Modeled the complete `+9.50 m` concrete perimeter concourse deck seating all 9 brick pavilions cleanly on solid concrete (trimmed south of `FID 216 RAD` at `V < +100.1 m` and clear of `FID 231 RALR`), sloped green hillside embankment skirts around West/North/East, a monumental West Gate K ceremonial entry stair, the `+1.20 m` South Gate concrete plaza, and the SE brick-cheek grand concourse stair (`Z=1.20..+9.50 m`).
2. **`D02` Single-Tier 30-Section Horseshoe Bowl (No Fake 2nd Deck) & Exposed Under-Bowl Black Steel Structure:**
   - Rebuilt the entire continuous single-tier horseshoe bowl (`Sections 101–130`, `Z=+0.95..+17.25/+18.50 m`) with 22 mid-bowl vomitory portals, silver aluminum bleachers, dark-slate North/SEZ seating, gold 50-yd West sideline chairbacks (`Sections 105–107`), black North lower-bowl `PURDUE` seat lettering, and exposed open black structural steel raking bents, outer columns, and diagonal X-bracing beneath the upper bowl (`+9.50..+18.50 m`).
   - Wrapped the North exterior rim seamlessly with `"P • ROHRMAN FIELD / ROSS-ADE STADIUM • P"` (`Tex_North_Fascia`, verified reading left-to-right from outside North in `r01_ext_02`) and the North interior upper rim with the glowing `375-ft × 10-ft` Daktronics LED ribbon (`Tex_North_Ribbon`) + North apex play-clock mast (`Z=+24.80 m`).
3. **`D03` Rohrman Field Turf, Goalposts & Sideline Equipment:**
   - Modeled crowned Bermuda turf (`Z=0.00..+0.06 m`) with 2×-supersampled `1024×2048` `RA_Field_Rohrman.png` (alternating 5-yd mowing stripes, crisp NCAA hash marks, bold yard numerals, upright East-facing midfield `Motion P`, twin `B1G` logos, and black `PURDUE` / `BOILERMAKERS` endzones), padded black field retaining wall w/ limestone coping, twin yellow NCAA goalposts, and team sideline benches.
4. **`D04` 6-Level HNTB West Pavilion (`Z=+9.50..+45.14 m`, `S09`–`S13`, `S16C–D`):**
   - **West Beering Drive Facade (`r01_ext_03`, `r01_ext_04`):** Projecting Gate K glass VIP tower (`U=-109.10 m`) with red brick & charcoal-banded flank piers, entry canopy, upper silver Alucobond spandrel & gold `Motion P`, symmetric North & South 3-bay double-height colonnade wings with freestanding cylindrical silver columns & bay-framed loggia curtainwalls, solid brick end service piers with vertical dark-glazed slots & gold `Motion P` emblems, dual upper F05/F06 horizontal ribbon windows, cambered silver standing-seam roof (`Z=+41.55..+42.65 m`), and central Gate K mechanical penthouse (`Z=+45.14 m`).
   - **East Field-Facing Facade (`r01_ext_07`, `r01_int_01`):** F02 Shively Outdoor Gold Club Terrace (5 stepped rows of Purdue Gold armchairs), F03 recessed Buchanan Club glazing, F04–F05 36-suite glass curtainwalls with structural silver mullions & corner wraparound glass, F06 3-zone Shively Media Center Press Box + North/South VIP suites, and prominent East roof fascia signage (`PURDUE UNIVERSITY` South & `ROSS-ADE STADIUM` North).
5. **`D05` 2023 South End Zone (`SEZ`) Complex, 2020 Rohrman Board, Tyler Trent Gate & `STDM1–4` Booths (`r01_ext_05`, `r01_int_01`):**
   - Lower student standing terrace (`Sections 31–34`), upper safe-standing & slate chairback bowl (`Sections 132–138`), flanking SW & SE Junction Terrace party decks w/ guardrails & pub tables, 360° South wraparound concourse bridge w/ red-brick Gate A/B piers, monumental `45.82 × 17.30 m` 2020 Rohrman Video Board on 4 dark steel columns w/ stepped `PURDUE` 3D gold crown, live Daktronics front screen & dark bronze-taupe rear panel cladding (`ROHRMAN FIELD / ROSS-ADE STADIUM` + giant `Motion P`), SE wrought-iron `TYLER TRENT T² STUDENT GATE` arch, and all 4 historic 1924 brick hip-roofed South Gate ticket booths (`STDM1–4`).
6. **`D06` 2023 NE `Tiller Tunnel` & `The Rail Yard` (`r01_int_02`, `r01_ext_06`):**
   - Placed at exact `+43°` NE radial cut (`theta = 47°` polar, between Sections 112 & 113) with chamfered board-formed concrete arched portal, overhead gold `Motion P`, 6-tier stepped `The Rail Yard` concrete deck w/ black steel drink rails, upper Boilermaker Special concourse bridge (`Z=+13.65 m`), and giant `2.40 m` freestanding 3D gold `TILLER / TUNNEL` parapet letters.
7. **`D07`–`D08` All 9 HNTB Red-Brick Concourse Pavilions & 4 North PTFE Tensile Canopies (`r01_ext_01`, `r01_ext_02`, `r01_ext_06`):**
   - Placed all 9 red-brick limestone-coped pavilions (`NW1`, `NNW`, `N`, `NNE`, `NE`, `E1`, `E2`, `E3`, `SE`) solidly on the `+9.50 m` concrete concourse plus all 4 vaulted white PTFE tensile canopies flanking North Gate `PAV-N`.
8. **`D09` 2017 Musco LED Lighting System (`r01_ext_01`, `r01_ext_06`, `r01_cut_02`):**
   - Modeled the iconic 11-column `360-ft` East horizontal galvanized box-truss light bridge (`Z=+41.80 m`) with 22 LED flood banks & rim tie-backs, matching `360-ft` West Pavilion roof catwalk (`Z=+43.80 m`), and all 4 tapered corner monopoles (`NW/NE Z=+41.88 m`, `SW/SE Z=+46.54 m`, grounded cleanly to `Z=0.00 m`).

---

## 3. Complete Walkable Interior Architecture Modeled (Matched to Smoot Photos `S19A–D` & `S14`)

1. **`F01` Gate K Double-Height VIP Lobby (`r01_int_05_gate_k_vip_lobby.png` — Exact `S19C` Match):**
   - White terrazzo central walkway flanked by beige carpet, 3 brushed-stainless VIP elevator banks with glowing green call buttons & sepia `"BOILERMAKER FOOTBALL • 1924"` mural above, cream East feature wall with monumental `Motion P` emblem & cherry baseboard, granite/stainless check-in desk, smooth convex-beveled (`profile=0.5`) black leather lounge sofas & cherry coffee table, crisp 2×2 acoustic ceiling grid with recessed linear troffers & 4 suspended black cylindrical pendant lamps.
2. **`F03` Buchanan Indoor Club Lounge & Dining Hall (`r01_int_06_f03_buchanan_club.png` — Exact `S19B` & `S19D` Match):**
   - Square cherry-wood wrapped structural columns with stainless plinths & mounted HDTVs, 2 stepped rows of tan/cherry indoor theater seats behind a continuous stainless steel drink rail overlooking Rohrman Field, curved granite/cherry Boilermaker Club Bar with back-bar mirror & 10 leather barstools, round cherry club dining tables with 4 grounded upholstered chairs each, and smooth convex-beveled leather lounge sofas.
3. **`F04–F05` 36 Private Luxury Suites & Hospitality Corridors (`r01_int_07_f04_luxury_suite.png`, `r01_cut_01`):**
   - 18 private suites per floor separated by plastered cherry-trimmed partitions and West hospitality corridors with cherry wainscot & ceiling-mounted illuminated `EXIT` signs; each suite furnished with 2 stepped rows of Purdue Gold & Tan theater armchairs overlooking Rohrman Field, walnut/granite catering dry bar, wall-mounted `"SHIVELY MEDIA CENTER • LIVE TELEMETRY"` HDTV, smooth beveled leather sofa, and cherry coffee table.
4. **`F06` Shively Media Center Press Box & North/South VIP Suites (`r01_int_08_f06_shively_press_box.png`):**
   - Two continuous 49 m tiered oak press writing counters with 32 swivel press chairs and 32 live telemetry broadcast monitors overlooking the 50-yard line, rear cherry/granite media buffet credenza, plus North & South President's/AD VIP Suites with walnut boardroom dining tables & leather sofas.
5. **NE Walkable Illuminated `Tiller Tunnel` & Pre-Game Team Staging / Locker Alcove (`r01_int_03`, `r01_int_04`):**
   - Full `6.4 m` wide × `4.55 m` high black-rubber-cleat player runway from the outer NE Kozuch headwall straight onto Rohrman Field, illuminated by glowing Purdue Gold overhead linear ceiling LED strips and flush wall-mounted `"JOE TILLER TUNNEL • BOILER UP • HAMMER DOWN • CRADLE OF QUARTERBACKS • EST. 1924"` heritage murals.
   - Gold-linteled open passage leading into the furnished Pre-Game Team Staging & Locker Alcove featuring 10 open-front walnut athletic player lockers with chrome hanger rods, black gear benches, oak shelves, gleaming **Old Gold Boilermaker football helmets with black facemasks**, central oak team bench, and wall mural.
6. **Walkable Public Concourse Pavilions `PAV-N` & `PAV-E2` (`r01_int_09_boiler_grill_concession.png`, `r01_int_10_stadium_restroom.png`):**
   - **Boiler Grill Concession Stand:** Open concourse counter with granite/stainless serving deck, 3 POS terminals, rear prep counter & warmer, subway-tile divider, and ceiling-suspended illuminated digital menu board (`BOILERMAKER BURGER $10` through `BOTTLED WATER $4`).
   - **Ceramic-Tiled Stadium Restroom:** All 4 walls lined in glossy white subway tile over ceramic mosaic floor tile, 3-basin hollowed recessed porcelain/granite walnut vanity with chrome faucets & wall mirror, 2 wall-hung porcelain urinals with chrome flushometers & privacy divider, and 3 barrel-hinged toilet stalls with grounded toilets.

---

## 4. Master Campus Integration Note (Do Not Edit `manifest.json` Here)

Per `research/second_pass/buildings/ross_ade/README.md §1.3`, **12 active OSM sub-footprint `massing_house_*` assets** currently overlap Ross-Ade Stadium's concourse, West Pavilion, South End Zone, and adjacent `RALR` footprints and should be excluded during master campus assembly:
`massing_house_1095763307_9bc177c`, `massing_house_1095763308_1207499`, `massing_house_1095763309_5a378e2`, `massing_house_1095763310_0819a80`, `massing_house_1095763311_e597f1c`, `massing_house_1095763312_0b46f63`, `massing_house_1095763313_928099c`, `massing_house_1095763314_3ae3005`, `massing_house_1095763315_77ff7a6`, `massing_house_1122575972_943bd44`, `massing_house_1193765873_b32830c`, and `massing_house_301840194_9aa9f0c` (`RALR`).
