# Forney Hall of Chemical Engineering (FRNY): second-pass change log

Building id `massing_forney_hall_of_chemical_engineering_frny_d94ba3a`, asset
`modular/buildings/massing_forney_hall_of_chemical_engineering_frny_d94ba3a.blend`.
Mode: exterior and interior (brief 1.5). Evidence: `reference_index.json` and the dossier
`research/second_pass/buildings/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/`.

## Baseline (first pass, not a revision)

- SHA-256 `24d28f5617a7b9a9604812a49f7c9e855d75257ac4832ea44d7e8eed6d51b216`, 21 objects, no `AssetRoot`.
- Exterior: flat 13.9 m extrusion of the outline. External image `//forney_render.png`; scene engine EEVEE.
- Renders and reopen record: `baseline_next30/`.

## r01 (2026-12-07)

- **SHA-256** `d801bd3b394179c42bb2bf9d4d9089e8016094c3388b505f5c098acad33de32e`.
  - Size 1,649,113 bytes, saved compressed by Blender 5.2.3 LTS.
  - Exact copy: `cache/<id>/assets/r01_d801bd3b3941.blend`.
- **Builder:** `modular/buildings/second_pass/build_<id>_second_pass.py`, with the per-revision copy `..._second_pass_r01.py`.
  - It runs on the exact first-pass base (SHA `24d28f56...` above, recoverable from git history; cache copy `assets/base_24d28f56.blend`).
  - Pipeline: `audit/<id>/second_pass/tools/pipeline.py build|full`.
- **Reopen check** (`r01/fresh_open_check.json`):
  - scene, collection and root present; `AssetRoot` at identity
  - 115 objects (108 meshes)
  - no linked libraries, no external images, no objects without a material

### Bounds

| | X | Y | Z |
| --- | --- | --- | --- |
| r01 world bounds | -70.733..18.535 | 191.868..279.112 | 0..26.5 |
| Manifest footprint | -69.355..17.182 | 193.22..279.034 | |
| First-pass bounds | -69.503..17.328 | 193.073..279.181 | -0.11..15.43 |

- **Footprint.** The walls are set out on the GIS 485 / GIS 12 footprint lines; the building frame is taken from the GIS S and E corners.
- **Roof eaves.** The box grows by about 1.35 m at the W, E and S extremes because the hip-roof eave overhangs the wall plane: limestone cornice, soffit and copper gutter, about 0.8 m plus the gutter.
  - The building is rotated about 39 deg, so a perpendicular overhang of about 0.96 m becomes about 1.35 m in axis-aligned X/Y at the corners.
  - The overhang depth is an **estimate** (see uncertainties).
- **Height.** Z max 26.5 m is the top of the addition's exhaust stacks (LiDAR about 26.5 m).

### Removed

- The 11 first-pass exterior objects (the flat extrusion).
- The external image `//forney_render.png`.
- Orphan data.
- EEVEE: every scene now uses Cycles on the CPU, with an empty render filepath.

### Kept and rebuilt (interior, brief 1.5)

- The 10 first-pass interior objects in `FRNY_Schematic_Interior` keep their names; their meshes are rebuilt.
  - Floor plates, Henson Atrium, 200-seat auditorium, lab benches and partitions.
  - The three first-pass label objects become interior wall signs.

### Added: exterior (`FRNY_SP_Exterior`)

- **1939 L-plan wing** (brick, limestone).
  - Trim: water table, belt courses, cornice, pilasters and patterned spandrels.
  - SW facade: 17 bays, with the central arched portal and roundel in bay 9.
  - SE facade: 15 bays (7+1+7), with the central entrance.
  - Courtyard faces.
- **Roofs and drainage.**
  - Hip roofs at 24 deg (LiDAR fit: eave about 15.9 m, ridge about 18.6 m), with the truncated SE hip and its flat inner deck.
  - Copper gutters and downspouts; soffit and fascia.
- **Henson Atrium skylight:** near-flat, 14.45 to 14.70 m.
- **2002-04 addition** (an estimate where no facade photo exists).
  - Brick walls and trim, glazing and the atrium wall.
  - Stepped flat roofs at about 17.5 and 22-23 m, rooftop penthouses and units, and stacks to about 26.5 m.

### Added or rebuilt: interior (`FRNY_Schematic_Interior`)

- **Slabs:** G 0-0.15, F1 3.35-3.65, F2 7.45-7.75, F3 11.45-11.75 m.
- **Ceilings and lighting:** ceilings with emissive light panels.
- **Corridors and rooms** as set out in `interior_layout.md`. Everything outside the evidenced spaces is labelled an estimate there.
- **Henson Atrium:** balconies, bridges, stair, clock, column and the I01-type hex accent wall.
- **G lobby:** the I03 display (hex wall, motion-P, banners, title) and benches.
- **G140 auditorium:** stage, 10 raked rows and screen.
- **G014 unit-operations lab:** viewing window and steel platform with vessels.
- **Other:** lab benches as linked duplicates, interior stairs, and the old courtyard wall.

### Evidence used

Every entry of `reference_index.json`: 19 image records (F, P, A, D and I series) and 10 other sources (GIS, OSM, LiDAR, campus database, Esri, DOSSIER0 and T01-T03).

### Remaining uncertainties

- **Addition facades:** the NE, N and NW faces have little photo coverage, so their bay rhythm and glazing are estimates.
- **Eave overhang depth:** estimated from F01 and P02, not measured.
- **Interior layout:** estimated outside the atrium, the G lobby display and the auditorium.
- **Open discrepancies** (`discrepancy_checklist.md`):
  - I11: I01 hex size and location.
  - I12: I02 pinboards are not modelled.

## r02 (2026-12-07): built, not reviewed (superseded by r03)

- **SHA-256** `0e37e9837da717f0706d3d85c9e1763e9a1b8994a6a1d7852d6b5206cd09cec5`.
  - Size 1,880,356 bytes. Exact copy: `cache/<id>/assets/r02_0e37e9837da7.blend`.
  - Built 2026-12-07T23:31:54Z by `pipeline.py chain` (background task-1968, re-queued after the 22:10Z server restart).
- **Builder:** frozen copy `..._second_pass_r02.py`, sha256 `a75f9c4b2058879b7192b616c7fa22e6f9bb9b2a4f93e466e1d6c85d6839c851` (`r02/build_info.json`).
- **Reopen check** (`r02/fresh_open_check.json`, same SHA):
  - scene, collection and root present; `AssetRoot` at identity
  - 324 objects (317 meshes)
  - no linked libraries, no external images, no objects without a material
  - world bounds X -70.733..18.535, Y 191.868..279.112, Z -0.001..26.5 (unchanged from r01)
- **Renders:** a trimmed QC set only: 12 extra views at 720 px / 8 samples in `r02/extra/` (interior, plan_G, cut_y45, close_se_entrance), plus 3 photo comparisons (I01, I02, I03) and 3 interior before/after sheets against r01 in `r02/comparisons/`. The official sp_render set was not run, because the brief section 4 load limits apply and r02 is not going to review.
- **What changed from r01** (code changes; no review has checked them):
  - Materials: flashed and mottled brick with darker mortar, basket-weave spandrel brick, terrazzo, dimmed ceiling-light panels, dark VCT, light roof membrane, lighter sky glass.
  - 1939 wing: ROWS_OLD heights, new limestone courses, pilasters to 10.90 m, band gaps at the SE door and SW portal, SE entrance rebuilt, S-corner downspout removed (F02).
  - Addition: facade grammar from P03/W01/W02 and LiDAR heights.
  - Interior: I01 wall strips and sparse hexes (I11), I02 pinboards above the purple wainscot (I12), I03 display proportions, new `int_i01_wall` view.
- **Why not reviewed:** RESEARCH ANSWERS 5 and 6 arrived after the r02 freeze. They changed the NE wall, vestibule, crescent, atrium roof and rooftop massing, so the next review goes to r03.

## r03 (2026-12-08): built, under primary review

- **SHA-256** `0d0d7fcd447e02a223dcb2a8644dd774cc8abda419ed5f7e8cbb069239712b26`.
  - Size 2,423,651 bytes. Exact copy: `cache/<id>/assets/r03_0d0d7fcd447e.blend`.
  - Built 2026-12-08T02:16:55Z (run_blender task-2871, 2542 s in total) by `pipeline.py chain` (one run_blender slot: build, reopen check, official set, extra views).
- **Builder:** frozen copy `..._second_pass_r03.py`, sha256 `ddcaa2a335e99d912d15f146acf23048ce04c76ad73d746c5b4700dc4fc6c799` (`r03/build_info.json`).
- **Reopen check** (`r03/fresh_open_check.json`, same SHA): 576 objects (569 meshes); scene, collection and root present; root is identity; no linked libraries, no external images, no objects without material; world bounds X -70.733..18.535, Y 191.868..279.112, Z 0.0..27.5 (nothing below z = 0).
- **Renders:** official sp_render set (13 views, 1100 px / 24 samples) in `r03/`, 44 extra views at 720 px / 8 samples in `r03/extra/`, photo comparisons in `r03/comparisons/` (new pairs: I06 vs `int_unitops_i06`, I08 vs `int_auditorium_i08`).
- **What changed from r02** (code changes, checked only by the renders listed above until the r03 review):
  - **RESEARCH ANSWER 5 (addition NE side):** NE wall straight from (50.5, 16.74) to (50.28, 62.347) with the P03 vertical grammar; single-storey vestibule (deck 3.68) and windowless limestone crescent drum (deck 3.70); stair overrun to 21.0; atrium opaque deck 12.95-13.07 with raised skylight wells, soffit 12.06-12.10; atrium-side addition wall glazed into the atrium at G-L2, F3 above the deck.
  - **RESEARCH ANSWER 6 (roof):** L-shaped atrium roof (strip/notch line from y' 28.0); overrun east face about 0.45 m proud with a corner pier from the vestibule deck and a coping to about 21.25; Penthouse C (x' 24-30, y' 49.5-52.5, roof 22.9, parapet 23.5); white 3-fan bank (x' 24-30.5, y' 52.5-60.5, 20.2-21.0); Penthouse B shoulder (x' 31-34, y' 36-40) to 20.2, the mean of 19.6-20.8 (estimate). Old north units and stacks removed.
  - **RESEARCH ANSWER 7 (NE wall and vestibule, verified P03 fit):** curtain wall y' 17.85-25.35; wide bay centre 27.125 (3.15 m); pilaster at 29.23-30.07; bays on centres 31.99 + 3.966k with 1.94 m openings; vestibule storefront 2.41-11.01 (head 2.58), lintel 2.58-3.08, coping 3.90-4.10; crescent drum wall to 4.10 with a 0.12 m coping to 4.22, about 0.12 m above the vestibule coping. Atrium-side windows follow the 3.966 m rhythm (estimate).
  - **Interior, addition:** the addition interior ends at the NE wall (x' <= 50.1); crescent and vestibule form one G foyer (terrazzo, ceilings, lights, benches); NE stair behind the curtain wall; stair landings; party wall to x' 50.1; L3 strip removed under the deck; atrium balconies and bridges only at 3.65 and 7.75; the r02 notch light panel that floated is removed.
  - **RESEARCH ANSWER 8 + I08: G140 auditorium** (`FRNY_Schematic_200_Seat_Auditorium`): flat front row of tables on legs plus 9 curved carpeted tiers (rise 0.35 m, depth 1.05 m) concentric with the crescent arc (centre x' 23.1, y' 43.6); radial aisles at +/-10 degrees; cross-aisle at 3.65; continuous white desks with modesty panels; 200 charcoal swivel chairs at 0.75 m pitch, turned to the arc centre; platform, screen, whiteboards, lectern, projector; cream side walls with doors; light wood panels on the rear (NE) wall between the F1 windows; tile ceiling with 9 converging light strips, 32 cans and side bulkheads. Layout values are estimates fitted to I08.
  - **RESEARCH ANSWER 8 + I06/I07: G014 unit-operations lab** (`FRNY_SP_Unit_Ops_Rig`): cream CMU linings to the deck; no suspended ceiling (deck soffit at 7.43, 9 wide-flange joists, 5 suspended light strips on hangers); grey epoxy floor with yellow lanes; straight stair on the W window wall to a crossover and a two-sided catwalk spine (deck 3.48) on cream portal frames; mesh-infill guards (partly transparent); black strut cages W and E with 7 glass/stainless columns; white bench decks with variacs; black computer tables; powder-blue boards; E-wall pipe rack. Layout values are estimates fitted to I06/I07 and the req8 yearbook views.
  - New materials: rig_grey, unistrut, steel_cream, cmu (block grid 0.406 x 0.203 m), epoxy, guard_mesh (alpha 0.45), board_blue, chair_dk, carpet_taupe, wood_light.
  - New views in `render_extra.py`: `int_unitops_i06` (I06 viewpoint) and `int_auditorium_i08` (I08 viewpoint).
  - **QC polish after the r03a QC renders** (eca00ccf, 9f7dfee8; first rendered in this chain): CMU lining on the G014 W notch wall (A_notchE, face x' 20.325), clear of its 3 G and 3 F1 openings (p51 shows CMU around the F1 window); an upward emissive face on each of the 5 strip housings, so the open strips also light the cream deck (p51); the W-aisle powder-blue board moved to the W cage's E face; `int_unitops_i06` camera moved to (21.8, 50.2, 1.5) -> (21.4, 60.5, 2.6), lens 19, square frame, fitted by hand pinhole projection of the stair foot, crossover and cage (estimate); view exposure +0.7 stop for both G014 views and +0.5 stop for both G140 views and `int_room_sw` (I06-I08 are bright, auto-exposed photos; no geometry change).
- **Not changed:** the 1939 wing (r02 work stands); below-grade rooms B121, B137, B142 A-F stay unmodelled under the brief 1.5 waiver (`interior_layout.md`).
- **Corner pier note (arithmetic on the ANSWER 7 values):** the last NE-wall bay centre is 31.99 + 7 x 3.966 = 59.752; the wall ends at y' 62.347, which is 2.595 m from that centre and matches the README's "2.60 m from the bay-9 centre". The solid pier itself runs from the opening edge (59.752 + 0.97 = 60.722) to the wall end, so it is 1.63 m wide. The two numbers describe the same geometry.

## r04 (2026-12-08): built in Blender 5.3.0, fresh-open verified, rendered for `review_r04`

- **SHA-256:** `870356a3f346f34e60b303415079c3517133882a07fe042b0d2b58bb469e3961` (`3,193,494` bytes, compressed `.blend`).
- **Builder:** `modular/buildings/second_pass/build_massing_forney_hall_of_chemical_engineering_frny_d94ba3a_second_pass_r04.py` (SHA-256 `572b04a100b59fa3a2ca0ae28efa34053ca568bce1c2606a5e6f2e24e91c756c`, synced with live `..._second_pass.py`, idempotent rebuild preserving `AssetRoot` + 10 kept first-pass interior objects).
- **Fresh-open check (`r04/fresh_open_check.json`, Blender 5.3.0):** exact SHA match `870356a3f346...`; scene, collection, and identity `AssetRoot` present; `579` objects (`572` meshes); `0` linked libraries, `0` external images, `0` objects without material; world bounds `X -70.733..18.535`, `Y 191.868..279.112`, `Z 0.0..27.505` (exact GIS/LiDAR footprint match, `z_min = 0.0`).
- **Renders (`r04/`):** full official 13-view `sp_render` set (`1100 px / 24 samples` + `contact_official.jpg`), all 44 extra views (`r04/extra/`, `800 px / 16 samples` + 8 group contact sheets), and 22 comparison sheets (`r04/comparisons/`: 16 reference-vs-render sheets including new `I04_vs_int_atrium_up.jpg` and `I05_vs_int_atrium.jpg`, plus 6 `r03 -> r04` before/after sheets).
- **Exterior fixes addressing every `review_r03` finding:**
  - **SW-visible lab exhaust stacks & D07 roof clutter:** added the 5 slender vertical metallic exhaust stacks with curbs, guy-ring collars, and high-velocity conical nozzles on the `17.75 m` SE-wing inner flat deck (`x' 8.3..10.3, y' 12.6..15.0`, tops `23.1..24.2 m`) triangulated to match `F01`, `P02`/`D04`, and `D07`, plus the W head-block metallic stack (`(5.2, 61.5)` to `21.1 m`), dark louvred upper plenum/Penthouse C screens (`P02`), SE-deck horizontal galvanized ductwork runs, 3-unit white exhaust fan row, curb vents, and NW roof hatches/units (`D07`).
  - **2004 addition crescent drum & East vestibule (`P03`):** replaced the 9-chord faceted crescent with a smooth 36-segment Catmull-Rom curve (`FRNY_SP_Addition_Crescent`, `smooth_angle=35°`, continuous arc-length UVs, exact GIS envelope), shifted addition limestone (`ashlar`, `stone_add`) to warm golden-buff Indiana limestone with procedural bump-textured rusticated split-face stringcourses (`stone_split`), warmed `brick_new`/`brick_diaper_new` with lighter warm mortar, deeply recessed the East vestibule storefront (`1.15 m` dark entry alcove with brick returns, dark-bronze soffit + cans, paired double entry doors + pull bars + narrower sidelites), and slimmed the 8 single NE window frames (removing heavy vertical cross-mullions).
  - **1939 architectural detail & roof materials (`F01`, `F02`, `D03`, `D04`, `D07`):** sculpted 3D carved relief for the SW bay-9 roundel medallion (beaded ring, recessed dish, laurel wreath, heraldic shield & chemical flask); rebuilt the SE swan-neck broken pediment on smooth 24-segment ogee curves with stepped classical moldings, spiral volutes, carved baroque cartouche/urn finial, and fluted pilasters; upgraded copper eaves to 3-step molded ogee gutters + detailed leader-head collector boxes + clamp straps + discharge shoes; upgraded 1939 hipped roofs to variegated weathered clay tile (`tile`) with slimmer dark bronze-verdigris hip/ridge seams (`copper_ridge`).
- **Interior fixes addressing every `review_r03` finding:**
  - **F1–F3 room-dividing cross-partition walls & plan legibility (`plan_G`–`plan_F3`, `int_corridor_sw`):** thickened interior partitions to `0.18 m` with enclosed internal `wall_cut` section planes at `z0 + 1.25 m` (hidden inside solid walls from all eye-level views, crisp architectural wall lines & open doorways in all top-down orthographic plan cuts); closed the open SW corridor bay (`x'=9.0, y'=10.2..16.4`) into a proper corner office with door; enclosed the S and W stair shafts; added full bay-aligned cross-partition walls & doors across F1–F3 separating 1-bay faculty offices and 2-bay conference/research suites in both 1939 wings (clear of desks/bookcases) alongside the 2004 addition labs and offices.
  - **Henson Atrium overhaul (`I04`, `I05`):** added full-height golden-ochre architectural piers (`atrium_ochre`) with warm glowing wall sconces, bright white cantilevered balcony & bridge soffits (`plaster_white`) with dark bronze fascia edge beams (`atrium_bronze`), bronze-post + 4-bar horizontal stainless + glass + hardwood-top guardrails, 15 glowing cylindrical white pendant lights (`atrium_pendant`) suspended from the bright white coffered skylight wells (with soft sky-diffuser fill `atrium_skylight_fill`), 3 illuminated ground-lobby glass display cases with orange trim & shelves, smooth mottled potted indoor ficus trees (`FRNY_SP_Indoor_Ficus_Trees`), and brighter warm cream terrazzo.
  - **G014 Unit Operations Lab (`I06`, `I07`):** extended cream CMU window-reveal linings across all 6 W notch-wall openings (`x'=20.095..20.325`, zero exposed red brick), added full grey steel guardrails on **both** sides of the straight W-wall stair, and upgraded `guard_mesh` to a procedural woven diamond wire-mesh lattice shader.
  - **G140 Dow Auditorium (`I08`):** warmed walls (`aud_wall`), curved writing desks & modesty panels (`aud_desk`), acoustic ceiling (`aud_ceiling`), carpet (`carpet_taupe`), rear wood panels (`wood_light`), and 3600K converging light strips + glowing recessed ceiling cans (`aud_light`), plus subtle plum/purple riser base trim (`wainscot`).
  - **I01 accent wall, crescent foyer & interior lighting:** widened the I01 vertical gold-veined & black hexagon spacing on bright `panel_cream` with out-of-frame warm wash lighting; richly furnished `int_crescent_foyer` (`FRNY_SP_Crescent_Foyer_Furniture`: golden-ochre pilasters, oak dado rail, 3 lounge clusters on rugs, 4 cafe tables + stools, 4 illuminated ChE exhibit boards, potted ficus trees); boosted interior `ceiling_light` strength (`4.2`, `through_glass=0.22`) so rooms/labs read bright indoors while exterior glazing stays natural and dark.

## r05 (2026-12-08): built in Blender 5.3.0, fresh-open verified, rendered for `review_r05`

- **SHA-256:** `e221562952c64b18eb1dc4804feffe7b8597e3b7c40d20f408d2422fa38db739` (`3,272,698` bytes, compressed `.blend`).
- **Builder:** `modular/buildings/second_pass/build_massing_forney_hall_of_chemical_engineering_frny_d94ba3a_second_pass_r05.py` (SHA-256 `06f9156f26719f346223f192febf6f8fb2ec14d2c0c2444f8b7be05e04b0edd3`, synced with live `..._second_pass.py`).
- **Fresh-open check (`r05/fresh_open_check.json`, Blender 5.3.0):** exact SHA match `e221562952c6...`; scene, collection, and identity `AssetRoot` present; `579` objects (`572` meshes); `0` linked libraries, `0` external images, `0` objects without material; world bounds `X -70.733..18.535`, `Y 191.868..279.112`, `Z 0.0..27.505` (exact GIS/LiDAR footprint match, `z_min = 0.0`).
- **Renders (`r05/`):** complete 13 official views (`r05/`), 44 extra views + 8 group contact sheets (`r05/extra/`), and 22 comparison sheets (`r05/comparisons/`).
- **Fixes closing every `review_r04` finding:**
  - **Realistic multi-leaf branching ficus trees & bright glazed G room (`I04`, `I05`, `int_crescent_foyer`):** replaced smooth clay-sphere canopies in `FRNY_SP_Indoor_Ficus_Trees` with multi-stem forked wood trunks, 12 spreading branches, and 260 crisp angled individual pointed ficus leaves per tree in 3 natural greens (`foliage_dk`, `foliage`, `foliage_lt`); added `atrium_room_light` (`through_glass=0.80`) on interior-only ground classrooms `G124`/`G125` & lobby so the adjacent glazed room in `I05_vs_int_atrium.jpg` reads bright and inviting with zero exterior impact.
  - **G140 Dow Auditorium front stage wall/screen seam eliminated (`int_auditorium`):** trimmed G014 east wall thickness to `0.14 m` (`x' <= 32.87`) and advanced the unified `mbAu` stage wall lining to `x' = 32.875..32.905` (with screen/whiteboards shifted `+0.02 m`), completely removing the `y' = 43.8` vertical center shading seam.
  - **`I03` full-width display title & warm lab/office detail (`I03_vs_int_lobby_display.jpg`, `int_room_sw`, `int_lab_add`):** enlarged & sharpened `"CHEMICAL ENGINEERING RESEARCH / PUSHING THE BOUNDARIES OF KNOWLEDGE"` (`size 0.40`, `scale 0.74`, satin-white `title_silver` + stronger charcoal drop shadow); upgraded S-lab fume hoods into individual framed chemical fume hoods (white surrounds, glass sashes, steel handles, airflow monitors, internal task lights, base cabinets) and added benchtop ChE apparatus to `FRNY_Lab_Bench_Unit` (stainless ring stands, glass flasks/beakers, reagent bottles on shelves, analytical instrument, lab PC monitor, cabinet drawer fronts & pulls); lifted `ceiling_light` (`5.2`, `through_glass=0.18`) and warmed `plaster` (`0.79, 0.76, 0.69`).
  - **Exterior micro-polish (`P03_vs_match_P03.jpg`, `close_sw_portal`, `D07_vs_roof.jpg`):** shifted NE wide bay-1 F3 vertical louver (`louvre_v`) to warm anodized bronze, lifted 2004 addition brick (`brick_new`, `brick_diaper_new`) warmer/brighter toward `P03`, deepened East vestibule recessed glazing/mat shadow contrast (`glass_vest` + dark mat), deepened SW bay-9 medallion carved dish shadow (`stone_carve_dk`) & relief projection depth, and added fine insulated SE-deck rooftop process pipework on stanchions & branch risers (`D07`).
