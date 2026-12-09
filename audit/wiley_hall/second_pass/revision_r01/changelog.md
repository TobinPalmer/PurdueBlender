# Harvey W. Wiley Residence Hall (`WILY`, `wiley_hall`) — Second-Pass `revision_r01` Changelog

- **Asset Path:** `modular/buildings/wiley_hall.blend`
- **Asset SHA-256:** `d3dd64783a7dcdc7e832cf08e69b41980420800eb7335716febad9b0c85d305e`
- **Purdue Official Name & Address:** Harvey W. Wiley Residence Hall (`WILY`), 500 N. Martin Jischke Drive, West Lafayette, IN 47906 (built 1958, Purdue GIS `OBJECTID 290`)
- **Manifest / Master Placement Contract Preserved:**
  - `Scene = Building_wiley_hall`, `Collection = Asset_wiley_hall`, `Root = AssetRoot_wiley_hall` at `(0.0, 0.0, 0.0)`
  - `local_coordinates = True`, `placement_origin_xy_m = [-447.58526611328125, 234.07037353515625]`
  - Local footprint centered at `(CX_L = -147.426, CY_L = +0.030)`, `ANG_U = -0.105°` so `world = placement_origin + local` matches 72-vertex GIS `OBJECTID 290` (`90.33 m × 119.22 m`) to `< 3 cm`
  - Local bounds: `X = [-194.9797, -100.6120]`, `Y = [-59.6964, +59.7727]`, `Z = [-1.1500, +11.0600]` (`94.37 × 119.47 × 12.21 m` incl. projecting exterior entry steps/handrails)
- **Strict Reopened Audit (`audit/wiley_hall/second_pass/audit_r01.json` & `revision_r01/inspection.json`):**
  - `168` objects (`74` portable procedural PBR meshes [`463,092` verts, `120,603` faces], `93` native invisible Cycles `AREA` lights, `1` root empty), `57` materials
  - **`0` diff-mat / `0` same-mat same-facing polygon SAT overlaps at `<= 6.0 mm`**
  - **`0 / 3,172` blocked exterior glazing panes** under strict 4-quadrant `0.45 m` BVH raycast
  - **`0` leaked objects, `0` cameras, `0 / 93` bad visible lights, `0` unpacked images, `0` external libraries (removed baseline's 12 linked Poly Haven trees & stray meshes), `0` external fonts**
  - **6 self-contained packed RGBA PNGs:** `wiley_welcome_transom.png`, `wiley_lobby_sign.png`, `wiley_directory.png`, `wiley_pot_n_derby_sign.png`, `wiley_purdue_art.png`, `wiley_bulletin_board.png`

---

## Major Corrections Over Baseline First-Pass Asset (`8.3/10`)

### 1. Exterior Massing, Footprint & Architectural Fidelity (Verified Against 13 Primary Sources)
- **Exact 72-Vertex GIS Footprint & NW Tarkington Connecting Pavilion:** Expanded baseline from `80.4 × 110.4 m` to the exact `90.33 × 119.22 m` GIS H-plan footprint, adding the previously omitted **12.0 × 14.6 m all-limestone NW Tarkington Connecting Pavilion** (`U = -45.12..-30.48, V = +47.60..+59.60, Z = 5.53 m` LiDAR, `sv_01`) with its central 3-bay aluminum glazed vestibule, double doors, 2+2 stacked awning windows, concrete steps & twin stainless handrails, plus the **North Service Bumpout** (`Z = 4.14 m` LiDAR) with articulated double doors, vision lites, limestone lintels & push bars.
- **Calibrated Indiana 2018 5-ft LiDAR NDHM Heights & Light-Gray EPDM Roofs:** Replaced baseline's pitch-black `11.26 m` roofs with authentic **light-gray flat EPDM membrane roofs** at exact LiDAR elevations: `10.12 m` (West/East 3F residential bars), `10.48 m` (6 projecting stairwell towers), `5.68 m` (Central Commons), `5.53 m` (NW Pavilion), `4.96 m` (4 connecting links), and `4.14 m` (North service bumpout), complete with twin rooftop mechanical exhaust penthouses (`10.98 m`) and Central Commons HVAC units (`7.23 m`, matched to `esri_z19_wiley.jpg`).
- **Authentic 1958 Mid-Century 4-Tier Facade Rhythm:** Built smooth buff Indiana limestone ground/half-basement tier (`0.00..1.58 m`) with 3-louver windows + 3 upper deep Purdue russet-brick residential floors (`2.78 m` floor-to-floor) with continuous narrow pale-limestone horizontal stringcourses (`1.58, 4.36, 7.14 m`), exact **24 residential bays per long facade** (`2 + [Stair] + 10 + [Stair] + 10 + [Stair] + 2`), vibrant **coral-salmon porcelain enamel spandrel panels** beneath 3-louver silver-aluminum awning windows, and symmetric 2-column South & North residential end facades (`sv_02..sv_08`).
- **Six Projecting Glazed Stairwell Entrance Towers (`3` West + `3` East, `44.34 m` pitch):** Pale buff Indiana limestone piers rising to `10.48 m`, full-height 3-bay aluminum glass curtain walls, white/silver glazed double doors, 6 wide concrete steps & stainless handrails.
- **SE & SW Hero Glazed Main Entry Links (`official_wiley_hero_purdue_housing.jpg`):** Smooth Indiana limestone portal framing 3-bay aluminum curtain wall, white glazed double doors, `WELCOME TO WILEY HALL / HOME OF EXCALIBUR CLUB • EST. 1958` transom graphic (with opaque dark-bronze interior backing), 6 wide concrete steps & stainless handrails.
- **Watertight Corners & Thin-Sheet Non-TIR Glass:** Mitered all exterior masonry corners flush (`EXT_T + 0.008 m`) eliminating cavity slits, and used thin-sheet `Mix(Transparent, Glossy, LayerWeight.Facing) + IsShadowRay` glazing (`WILY_Glass`, `4 mm` thick) for crystal-clear daylight transmission with zero TIR distortion.

### 2. Full 4-Level Walkable Interior (`Lower Level + 1F, 2F, 3F`, 100% Native Cycles Illumination)
- **Zero Raw Exterior Brick Indoors:** Two-leaf exterior walls with `20 mm` cavity, continuous interior white plaster & DarkWood baseboards, 4-sided plaster window reveals, plaster jamb liners on all 6 stairwell openings, and full white-plaster interior liners + cased DarkWood portals inside all 4 connecting links and the NW Tarkington Pavilion.
- **Main Floor Central Commons (`Z = 1.65..5.20 m`):**
  - **Main Reception Lobby:** Walnut feature wall with crisp left-to-right `HARVEY W. WILEY HALL` sign, sculpted walnut/brass/granite reception front desk with dual staff monitors & chairs, resident stainless mailbox bank, framed Building Directory, Excalibur Club Bulletin Board, and safety-railed central open staircase descending to Lower Level.
  - **Grand South Commons Lounge:** 3 mid-century seating clusters on woven teal/gold area rugs (contoured walnut-framed teal, gold, rust & navy sofas/armchairs with throw pillows + smooth 28-segment round walnut/brass coffee tables), focal Indiana limestone fireplace pier with charred split logs, glowing ember bed, walnut mantel, wall-mounted TV & framed Purdue Bell Tower art on the North face, potted ficus plants, brass globe chandeliers, and 9 panoramic South windows.
  - **Academic Success Center:** Maple hardwood floor, 6 oak study tables with curved emerald banker's lamps & teal chairs, stocked walnut bookcase, framed whiteboard & cased hallway portals.
  - **Community Kitchenette:** Celadon subway tile backsplash, articulated walnut/oak base & upper wall cabinets with stainless pulls, punched granite countertop with recessed porcelain sink & chrome gooseneck faucet, 4-burner stainless range with oven handle/knobs & overhead microwave, French-door stainless refrigerator, and oak cafe table with 4 chairs.
  - **Solid 4-Walled 1F Main ADA Restroom & NE Link Study Concourse:** 4-wall subway tile, double oak/granite vanity with true 3D hollow porcelain basins, mirror, soap/paper-towel dispensers, waste bin, and grounded floor-pilaster commercial toilet stalls; adjacent sunny NE Link Concourse lounge leading into the NE Connecting Link.
- **Daylit Lower Level (`Z = -1.00..1.48 m`):**
  - **Historic Pot N' Derby Recreation Lounge:** Walnut feature wall with `POT N' DERBY LOUNGE` crest sign, emerald-felt championship billiards table with cues, balls & 3-shade green billiard pendant, navy ping-pong table with net, retro sofa lounge on woven gold rug, and snack counter with smooth 24-segment bar stools.
  - **Central Commercial Laundry:** Twin rows of 12 stainless front-load commercial washers/dryers with circular dark-glass drums & control fascias, plus 2 solid-oak central folding islands with folded linen stacks.
- **West & East 3-Story Residential Wings (`1F, 2F, 3F`):**
  - Double-loaded corridors with cased oak dorm doors, ceiling troffers & end-to-end native illumination; 6 full-height switchback terrazzo staircases with monolithic smooth sloped white-plaster waist soffits, handrails & 2F/3F safety guardrails; furnished double student dorm rooms (twin oak beds with Purdue navy/gold linens & pillows, twin study desks with open laptops & chairs, teal area rug, corner walnut/oak wardrobe); and 6 tiled Community Bathrooms with grounded toilet stalls, double vanities & raised tiled walk-in shower bays with chrome showerheads & drains.
- **NW All-Limestone Tarkington Connecting Pavilion Interior:** Terrazzo lobby lounge with woven teal rug, mid-century teal/rust sofas, walnut coffee table, ficus plants, brass globes & 3-bay glazed vestibule.

## Review Suite (`audit/wiley_hall/second_pass/revision_r01/`)
- **12 Exterior Views (`renders/`):** `ext_01_se_entry_hero.png` .. `ext_12_roof_aerial.png`
- **12 Native-Lit Eye-Level Interior Views (`renders_interior/`):** `int_01_main_lobby_desk.png` .. `int_12_nw_tarkington_link.png`
- **4 BMesh-Sliced Orthographic Floor-Plan Cutaways (`renders_interior/`):** `plan_00_lower_cutaway.png` .. `plan_03_f3_cutaway.png`
