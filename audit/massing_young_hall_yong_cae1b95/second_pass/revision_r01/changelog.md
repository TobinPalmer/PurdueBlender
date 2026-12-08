# Ernest C. Young Hall (`YONG`, `massing_young_hall_yong_cae1b95`) — Second Pass `revision_r01` Changelog

## Asset Identity & Strict Reopened Audit (`verify_r01.json`)
- **Building:** Rank 113 — Ernest C. Young Hall (`YONG`, 155 S. Grant St., West Lafayette, IN 47907; Purdue GIS `FID = 70`, `BLDG_ABBR = YONG`)
- **Asset Path:** `modular/buildings/massing_young_hall_yong_cae1b95.blend`
- **Asset SHA-256:** `e27e1a73a4bba3fd2589d98a988b2c9e64024f6d6a00bdd1c9cfbd315b6e805f`
- **Manifest Contract Preserved:**
  - `local_coordinates: true`, `placement_origin_xy_m = [260.9056854248047, -503.5166015625]`
  - Scene: `Building_massing_young_hall_yong_cae1b95`
  - Export Collection: `Asset_massing_young_hall_yong_cae1b95`
  - Root Empty: `AssetRoot_massing_young_hall_yong_cae1b95` at `(0, 0, 0)`
- **Exact Local Bounds (m):** `X = [-19.280, +13.440]`, `Y = [-61.080, +61.080]`, `Z = [0.000, 34.700]` (matching the 34-vertex Purdue GIS `FID 70` footprint within `2–6 mm` and Indiana 2018 3DEP LiDAR NDHM max `34.75 m` within `5 cm`)
- **Geometry & Hygiene (`verify_r01.json`):**
  - Objects in collection: `82` (`17` semantic procedural PBR meshes [`254,902` verts / `192,673` faces], `64` invisible native Cycles `AREA` lights, `1` root empty)
  - Objects outside collection: `0` | Stray cameras: `0` | Bad visible lights: `0 / 64`
  - Unpacked external images: `0` (all `4` high-res custom RGBA graphics self-contained & packed) | External libraries/fonts: `0`
  - Polygon-level 2D-clipped SAT (`<= 6.0 mm`, `area >= 0.004 m²`): **`sat_diff_material_total = 0`**, **`sat_same_material_total = 0`**
  - Exterior glazing unobstructed check (`4-quadrant + center`, `0.45 m` opaque raycast): **`blocked_glass_count = 0 / 961`**

## Architectural & Interior Scope Built from 22 Verified Primary Sources
- **Major Massing Corrections Over First-Pass Baseline:**
  - Corrected the baseline's full-height (10-story) extrusion of both the East Grant St. entrance canopy (`v10..v13`) and all three West base wings (`SW`, `Center`, `NW`) into their real-world heights proven by March 2026 Street View (`sv_01..sv_12`) and 2018 3DEP LiDAR NDHM (`ndhm_heights_2018.json`):
    - **East 5-Barrel Scalloped Thin-Shell Concrete Porte-Cochère Canopy (`Z = 3.42–3.98 m`)** supported on 8 slender smooth round concrete columns with structural cross-beams, tucked globe pendants, arrival plaza terrace, stacked limestone retaining planters, arrival steps, and brushed-aluminum center handrail.
    - **Three 1-Story West Base Wings (`Z = 4.30–4.55 m`)** with buff Indiana limestone piers, horizontal stack-bonded red-brown brick bays, EPDM roofs with parapet copings, mechanical bumpout louvers, and central glazed West service entrance vestibule.
- **Iconic 1968 Mid-Century Modern Exterior (Floors 1–10):**
  - **Three Stepped 10-Story Curtain-Wall Slabs** (`7` South bays, `19` Central bays, `7` North bays on both East and West elevations) with exact **1:2 vertical grid rhythm (`[Seafoam | Clear Vision Window | Seafoam]`)**, cool pale seafoam porcelain-enameled glass panels contrasting crisply against pure white top parapet bands (`Z = 28.5–30.2 m`), white bottom spandrel band (`Z = 4.08–4.68 m`), white outer vertical border stripes on the North/South wings, anodized silver aluminum mullions/transoms, and wide smooth buff Indiana limestone shear piers with horizontal ashlar block coursing.
  - **Ground-Floor Base:** Buff Indiana limestone pier-and-beam frame with horizontal stack-bonded deep red-brown brick (`offset = 0.0`, `(X+Y, Z)` horizontal coursing), 4-pane dark-aluminum clerestory strip windows, full-height glazed lobby storefronts with airtight limestone threshold curbs, 3 pairs of glazed commercial entrance doors with stainless push bars, packed transparent-alpha brushed-silver `YOUNG HALL` facade signage on the North-of-lobby brick bay, and sculpted multi-lobed organic evergreen foundation shrubs in dark mulch beds.
  - **Sheer Windowless Indiana Limestone End Towers & 4 Full-Height 10-Story Glazed Corner Stairwells (`SE`, `SW`, `NE`, `NW`):** Horizontal-coursed buff Indiana limestone end slabs framing 4 recessed 10-story transparent aluminum-mullioned corner stairwells with cantilevered flat entry canopies and visible interior switchback stairs.
  - **Recessed Dark Charcoal EPDM Roof Decks (`Z = 28.50 m`) & Penthouses:** Matches `aerial_esri_z20_roof.png` 1:1 — perimeter limestone parapet coping (`Z = 30.40 m`), central louvered mechanical penthouse (`Z = 32.25 m`), taller projecting West elevator overrun machine penthouse (`Z = 34.70 m`), and 8 silver/stainless rooftop exhaust curb units arranged North and South of the central penthouse.
- **Complete Walkable 10-Story Furnished Interior (`F1`–`F10`, 100% Native Invisible Cycles Lighting):**
  - **Level 1 Hero Spaces:** Grand Main Entrance Lobby (speckled terrazzo with geometric dark-terrazzo border, 4-car brushed-stainless elevator bank on slate accent wall with Purdue Gold indicators, sculpted walnut/brass/quartz welcome desk with monitors & ergonomic chairs, solid North/South drywall walls mounting framed `ERNEST C. YOUNG HALL` welcome plaque and backlit 10-floor `BUILDING DIRECTORY`, dual mid-century sofa lounges with coffee tables & organic potted ficus trees), Disability Resource Center (`DRC`) welcome suite & 12-seat Executive Conference Room (cased ajar walnut door, whiteboard, 4-panel credenza, 75" display, framed Purdue art, cove baseboards), Graduate School Advising Suite & Orientation Conference Room, Dual Multi-Fixture Tiled ADA Restrooms (horizontal glossy ceramic subway-tile wainscot clear of West clerestory sills, 6-door Shaker walnut vanity with chrome pulls, carved quartz countertop with 3 true 3D hollow recessed porcelain basins & gooseneck faucets, wide framed glossy mirror, linear vanity light, 3 floor-pilastered slate toilet stalls), plus furnished East/West/1-story West wing offices.
  - **Levels 2–10 (All 9 Upper Floors Complete & Walkable):** Double-loaded central spine corridors connecting all 32+ furnished perimeter office suites per floor (every partition aligned strictly onto opaque seafoam curtain-wall piers -> `0 / 961` blocked windows), 4-car stainless elevator banks on every floor, executive walnut/brass/quartz upper-floor reception desks & lounges, multi-fixture ADA restrooms on showcase floors (`F2, F5, F8, F10`), Executive Boardrooms (`F2, F5, F8, F10`) with boat-edge walnut tables, ergonomic armrest chairs, whiteboards, 4-panel credenzas & 75" displays, and **all 4 continuous 10-story corner switchback stairwells (`SE`, `SW`, `NE`, `NW`)** with smooth monolithic sloped concrete waist soffits, dark terrazzo treads, steel guardrails, and safety railings at the top landing.

## Visual Review Set (24 Cycles Renders — All 24 Visually Inspected)
- `renders_exterior/` (10 neutral-daylight views): `ext_01_east_canopy_sv01.png` through `ext_10_roof_aerial_top.png`
- `renders_interior/` (11 native-lit eye-level views + 3 full-building horizontal orthographic floor-plan cutaways): `int_01_f1_lobby_welcome.png` through `int_11_se_corner_stairwell.png`, `plan_f1_cutaway.png`, `plan_f5_cutaway.png`, `plan_f10_cutaway.png`
