# R150 Chauncey Cooperative (`massing_chauncey_cooperative_fid805`) — Second Pass `revision_r01` Changelog

- **Building:** Chauncey Cooperative (`215 S. Chauncey Ave., West Lafayette, IN 47906` · Purdue GIS `FID 805` · est. Fall 1937 · 1894–95 Folk Victorian / Queen Anne men's student cooperative, capacity ~22 across 7 multi-student rooms)
- **Asset File:** `modular/buildings/massing_chauncey_cooperative_fid805.blend`
- **Builder Script:** `modular/buildings/build_massing_chauncey_cooperative_fid805_second_pass.py`
- **Texture Generator:** `audit/massing_chauncey_cooperative_fid805/second_pass/revision_r01/generate_textures.py` (`8` 2×-supersampled antialiased RGBA PNGs packed with portable `//textures/CC_*.png` paths in both `img.filepath` and `img.packed_files[*].filepath`)
- **Audit & Render Script:** `audit/massing_chauncey_cooperative_fid805/second_pass/revision_r01/audit_and_render.py`
- **Verified Asset SHA-256:** `b59ce854228c689e8dc438d4c53145f3817a2d51c832dff79d3ed14e09e03c01`
- **Baseline Preservation:** Exact `Scene=Building_massing_chauncey_cooperative_fid805`, sole `Collection=Asset_massing_chauncey_cooperative_fid805`, identity `AssetRoot_massing_chauncey_cooperative_fid805` with preserved `origin_campus_x_m=476.038305398739`, `origin_campus_y_m=-651.3407465529881`, `source_feature_id=805`, bounds `X=[-12.15, +12.40]`, `Y=[-7.92, +4.25]`, `Z=[0.00, +12.46]`.

## Fresh-Open Verifier-Parity Forensic Gates (ALL LITERAL ZEROES)
- **Exact Plane-Bucketed AABB-Sweep 2D-Clipped SAT (`dot >= 0.994`, `>= 0.1 cm²`):**
  - `4 mm`: **`0` diff-mat / `0` cross-obj / `0` same-obj (`0` total)**
  - `6 mm`: **`0` diff-mat / `0` cross-obj / `0` same-obj (`0` total)**
- **Symmetric Surface-to-Surface Component-Graph BFS Floating (`2,621` mesh islands):**
  - `> 18 mm` from `Z <= 0.12 m`: **`0 / 2,621`**
  - `> 25 mm` from `Z <= 0.025 m`: **`0 / 2,621`**
- **Mesh & UV Hygiene:** `0` non-manifold edges · `0 / 2,621` inverted closed shells · `0 / 26,842` mirrored UV faces · `0` blocked glazing panes · `0` direct sky leaks · `0` stray/unparented objects · `0` font datablocks.
- **Materials, Textures & Lighting:** `0` flat 2-node shaders · `0` Object-coord `TexBrick` · `0` `TEX_WAVE` wood shaders · `8/8` packed RGBA images with portable `//textures/CC_*.png` (`0` host/tmp paths) · `19/19` ray-invisible (`visible_camera = visible_glossy = visible_transmission = False`) interior AREA lights · `0/20` stale renders.

## Exterior Architecture Implemented (`S01`–`S14` Primary Sources)
1. **Authentic 1894–95 Folk Victorian / Queen Anne Multi-Volume Massing & 4-Way Cross-Gable/Cross-Hip Roof (`S01`, `S06`, `S09`, `S13`):**
   - Full rock-faced concrete-block basement plinth (`Z = 0.00..0.72 m`) cleanly skirting every facade including the `N-B` `1.22 m` jog and both 1F rear additions (`West Shed Pantry` & `SW Mudroom`).
   - Horizontal white aluminum clapboard siding (`~14.5 cm` exposure), crisp white corner boards, boxed Victorian gable eave returns, level horizontal `Z = 7.38 m` perimeter eaves, white aluminum box gutters & grade-grounded downspouts, watertight planar 4-way cross-gable/cross-hip charcoal-grey architectural shingle roof (`12.46 m` ridge peak), and post-2014 dark rooftop plumbing vent stack (zero brick chimney per `S09`/`S13`).
   - Exact East Front Gable paired white 3D louvered attic vent (`E3-LOUV`) flanked by symmetric matte-black louvered shutters (`S01`, `S02A`, `S03A–B`).
2. **Signature L-Shaped Victorian Wraparound Porch, Steps, Swing & Monument Sign (`S01`, `S02`, `S03C`, `S07`, `S08`):**
   - `6` rock-faced concrete-block piers with smooth precast concrete caps supporting tapered square white wood columns, vertical `"2 1 5"` serif plaque on Column 3 (`EN`), `2`-course pierced checkerboard concrete-block balustrade with precast coping, open Victorian vertical-spindle roof frieze with real daylight gaps, and hanging black wood porch swing on twin ceiling chains.
   - Flush triangular `"CHAUNCEY"` porch gable pediment centered over the `5` concrete entry steps & white wood knee-braced handrails, with its horizontal `Z = 4.08 m` pediment ridge meeting the East hipped porch roof cleanly with zero poke-through.
   - Barn-red 2-post `"CHAUNCEY COOPERATIVE EST. 1937"` front-lawn monument sign mounted in a brick-edged mulch flowerbed (`S01`, `S02B–C`) plus organic beveled foundation boxwoods and black wall mailbox beside the front door.
3. **Fenestration, Carved North Oval Stairwell Window & 3-Story South Fire Escape (`S02D`, `S06A`, `S09`):**
   - Post-2004 white `1-over-1` double-hung Victorian windows (zero false vertical muntins, honey-oak interior jamb liners, casings, stools & aprons; cottage-proportioned front Living Room window `E1-WIN`; matte-black louvered shutters on East & North elevations; frosted glass on 2F Communal Bath `N2-2`).
   - Signature smooth `32`-segment extruded elliptical `N-OVAL` stairwell window (`X = -4.40, Z = 3.04..3.86 m`) with exterior white & interior honey-oak molded rings, full-depth oval jamb liner, and elliptical clear glass, paired with the curved galvanized kitchen exhaust hood and `N1-DOOR` side steps (`S02D`).
   - Attached 3-story black steel South fire escape on the South Cross-Gable (`S06A`) with wall-bracketed `2F` & `3F` X-braced iron balconies and diagonal steel flights linking `SG3` (3F attic egress) -> `SG2` (2F) -> `1F` drop flight.
   - 1F West Shed Pantry (`4.27:12` sloped shingle roof + white skylight curb per `S09`) and 1F SW Rear Mudroom (`2.31:12` roof + rear parking-lot egress door & steps).

## Full Walkable 3-Level Cooperative Interior Implemented (`S05A`, `S05B`, `README.md` §7)
- **Level 1 (`Z = 0.72..3.72 m`):**
  - **Red Living Room (`LivingRoom.jpg`):** Deep crimson-red plaster walls cleanly split at `Z_F2` (zero paint bleed into 2F), paneled dark-oak wainscoting with chair rails & vertical battens, twin plush beveled brown leather sofas, oak coffee table on Persian rug, media credenza with live Purdue football TV, framed house composite portrait, and flat 5-blade white ceiling fan.
  - **Entry Foyer & Blue Chapter / Dining Room (`S05A`):** Slate-blue plaster walls, golden-yellow `"Chauncey / Cooperative est. 1937"` wall mural (`CC_Chapter_Mural.png`), framed vintage house composite centered between `SG1-E`/`SG1-W` (`CC_House_Composite.png`), `"CHAUNCEY HOUSE JOBS"` weekly duty board (`CC_House_Jobs_Board.png`), twin long honey-oak cooperative dining tables seating `14`, sideboard buffet, and twin brass pendants.
  - **Commercial Cooperative Kitchen, West Shed Pantry, SW Study, Rear Mudroom & 1F Half Bath:** Separated cleanly from the Stair Hall by an interior partition (`X = -5.05`), featuring a 6-burner commercial stainless range with oven door/knobs & overhead hood, oak shaker upper & lower cabinets with crown trim & brushed stainless pulls, carved hollow 3D double stainless dishwashing sink, central butcher-block prep island, double commercial stainless refrigerator, cased honey-oak Pantry & Mudroom archways, stocked dry-goods shelving & chest freezer, SW Study table & bookcase, and tiled 1F Half Bath with carved hollow porcelain sink & 24-seg toilet.
  - **Grand Victorian Oak Switchback Staircase (`1F -> 2F`):** Smooth sloped dark-oak waist soffits, capped turned oak newel posts, vertical oak balusters, and mid-landing centered directly beneath the smooth elliptical `N-OVAL` window.
- **Level 2 (`Z = 3.98..7.05 m`):**
  - **Room 1 `"Front Room Upper"` (`FRUP`, exact `S05B` match):** Warm cream plaster walls with honey-oak perimeter baseboards, twin custom natural-pine ceiling-high loft beds with ladders, under-loft study desks/laptops & dark privacy drape valance, plush beige sofa, mini-fridge with freezer seam & handle, shaker TV console with live Purdue game, framed `"PURDUE BOILERMAKERS — CHAUNCEY COOPERATIVE 1937"` posters, and sleek flat-paddle 5-blade white ceiling fan with glowing 3-bulb light kit.
  - **Member Rooms 2–5 (`uniform taupe carpet`):** Custom wood loft beds with under-loft study desks, navy/gold bedding, oak dressers, chairs, and ceiling fans/globes; Room 2 provides direct egress onto the 2F South fire-escape balcony; enclosed oak `2F -> 3F` attic stair in central hall.
  - **2F Communal Men's Bathroom:** Subway-tile wainscot & tiled floor directly beneath the rooftop plumbing stack, `3`-basin granite vanity with `3` carved hollow 3D porcelain sinks, dark-oak shaker cabinet doors & chrome pulls, stainless gooseneck faucets, soap & paper-towel dispensers, full-width mirror, frosted `N2-2` window, hinged privacy toilet stall with 24-seg commercial toilet, and tiled walk-in shower with curb, chrome showerhead & curtain rod.
- **Level 3 Walk-Up Attic Dormitories (`Z = 7.30..12.10 m`):**
  - **Room 6 (East Attic Dorm) & Room 7 (South Cross-Gable Fire-Escape Dorm):** Vaulted plaster ceiling with continuous honey-oak interior ridge beam sealing the apex seam, full-height gable partition dividing Room 6 & Room 7, oak-capped knee walls with baseboards, `6` custom cooperative oak beds with navy/gold bedding, central study table with `4` chairs & warm brass pendant, guarded 3F stairwell overlook, and direct fire-escape egress at `SG3`.

## Render Suite (`20/20` Fresh Cycles Metal GPU PNGs, `1152×768`, `stale = 0`)
- Exterior (`01`–`10`): `01_ext_ne_hero_s01.png`, `02_ext_se_hero_s07.png`, `03_ext_east_front_elevation.png`, `04_ext_north_park_elevation.png`, `05_ext_south_fire_escape_s06.png`, `06_ext_west_rear_additions.png`, `07_ext_porch_sign_detail_s02.png`, `08_ext_north_oval_jog_s02d.png`, `09_ext_drone_se_oblique.png`, `10_ext_roof_ortho_s09.png`
- Interior (`11`–`17`): `11_int_l1_red_living_room.png`, `12_int_l1_chapter_room_s05a.png`, `13_int_l1_kitchen_pantry.png`, `14_int_l1_stair_oval_window.png`, `15_int_l2_frup_bedroom_s05b.png`, `16_int_l2_communal_bath.png`, `17_int_l3_attic_dormitory.png`
- Cutaways (`18`–`20`): `18_cutaway_level1.png`, `19_cutaway_level2.png`, `20_cutaway_level3_attic.png`
