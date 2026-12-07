# A. A. Potter Engineering Center exterior research

Research rank **8**, stable ID `potter_engineering`, asset `modular/buildings/potter_engineering.blend`, second-pass owner **Rossen**. First-pass score **8.0/10**, research priority **90.00**. **Prepared with gaps**, researched October 29, 2026. This is exterior research only: no model, builder, placement or master change and no second-pass visual acceptance.

## Identity and current-versus-proposed conditions

The official [Purdue facility page](https://engineering.purdue.edu/Engr/AboutUs/Facilities/PotterEngineeringCenter) / [snapshot](sources/purdue_facility.html) identifies A. A. Potter Engineering Center, **500 Central Drive**, West Lafayette. The [Purdue GIS feature](sources/purdue_footprint.json) is **FID 864**, POTR, primary building, building number 1154, EPSG:4326. The queue uses its centroid at approximately longitude **-86.912423112**, latitude **40.427537860**, project XY **[108.294, 15.308] m**. [Cached-source provenance](../../shared/location_source_provenance.json) retains source age and hash. These coordinates are not a new survey or an entrance location. Floor/elevation/extrusion fields do not independently prove exterior dimensions.

This is the low modern brick-and-precast building immediately east of WALC, with pale flat roofs and projecting brick stair towers. WALC, MSEE, BHEE, Dudley/Lambertus and other neighboring buildings remain separate assets. Do not copy the campus Bell Tower shown on the study covers into Potter or treat a neighboring roof as its own.

Purdue's [August 7, 2026 capital-plan announcement](https://www.purdue.edu/newsroom/2026/Q3/trustees-approve-10-year-capital-plan/) / [snapshot](sources/purdue_capital_plan_2026.html) describes a potential renovation of Potter's first floor and basement, including a new main entrance. It is a planning announcement, not evidence that the new exterior has been built. Its headline rendering depicts Indianapolis, not Potter. The dated 2016/2017 studies below also contain alternative designs; keep their existing-condition material distinct from proposed glazed entrances, reskinning and plaza changes.

## Source register and inspected material

[Reference download index](sources/reference_download_index.json), [site download index](sources/site_download_index.json), [panorama capture index](sources/maps_download_index.json), [extracted-photo provenance](sources/study_photo_download_index.json) and [rejected-view records](sources/context_download_index.json) preserve URLs, dates and hashes. The [PDF keyword page index](sources/pdf_page_index.json) is a navigation aid, not a claim that every drawing or page has been interpreted.

| Source | Useful evidence and date limits |
| --- | --- |
| [Purdue exterior photograph](sources/purdue_exterior.jpg) | Actual published 500×250 image from the facility page: curved brick stair tower, blank brick return, small vertical tower openings, pale rectangular canopy on supports, stair/rails and deep precast facade. Photographer, exposure date and camera coordinates unknown. Useful identification and color cross-check, not a precision dimension source. |
| [July 2016 renovation study](sources/potter_study.pdf) | **282 PDF pages**, American Structurepoint with Applied Engineering and Blundall Associates, hosted by Purdue. Cover date verified. Inspected existing-condition pages: PDF 58 / printed 46 physical analysis; PDF 59 / printed 47 real photographs; PDF 60 / printed 48 entrance-access discussion; PDF 61 / printed 49 architectural assessment; PDF 62 / printed 50 structure; PDF 64 / printed 52 civil assessment. Conceptual renderings around PDF 38–40 are proposed, not real exterior photos. |
| [November 2017 supplemental study](sources/potter_supplemental_study.pdf) | **92 PDF pages**, titled Part 2 — Food Service Options, same lead consultant with Reitano Design Group also credited. Cover verified. A supplemental option study, not a current as-built exterior survey. The filename's 2015 project number does not date its photographs to 2015. Detailed option/drawing review remains incomplete. |
| [Terrace/panel detail](sources/study_2016_terrace_panels.jpeg) | Original embedded photo bytes extracted from PDF 59, image xref 591. Leaf-off sunlit close oblique: precast relief and tiny windows, blank brick projection, terrace walls, rails and large lower glazing. Exact camera, facade registration, height and exposure date unknown; report published July 2016. |
| [Short entrance ramp](sources/study_2016_ramp.jpeg) | Same page, xref 592: winter view of brick-sided raised ramp and recessed canopy. Its precise corner remains to be registered to the plan; it is not automatically the modern main entrance. |
| [Loading-dock detail](sources/study_2016_loading_dock.jpeg) | Same page, xref 593: low concrete canopy, open service recess, ramp, yellow bollards and lower brick. Distinct from the public corner doors. Original embedded bytes retained without image edits. |
| [Overhead imagery](sources/aerial_world_imagery.png) / [successful export parameters](sources/aerial_export_wide.json) | Esri World Imagery, exact acquisition date unknown. Shows stepped flat roofs, rooftop units/vents, two rounded stair projections and adjacent assets. [Initial small export response](sources/aerial_export.json) is not a second image. |

Study chronology and directions need care. Its physical table lists 1974 construction, while Purdue's 2026 announcement dates the opening to 1977; these may describe different milestones and are retained separately. Its printed page 48 calls the main entrance southwest, while printed page 52 calls it southeast. Do not silently use those labels as identical surveyed compass directions. Register entrances against the footprint, plans and actual camera coordinates before modeling.

## Viewpoint log and facade coverage

Five distinct resolved Street View camera positions were inspected. Heights and exact facade distances are unmeasured; near/medium/far are qualitative. The source URLs' `190a`/`192a` values are not heights above ground. Repeated rotations of one panorama count once. Full URLs, panorama IDs, dates and coordinate text snapshots accompany each image.

| Capture | Resolved camera latitude, longitude | View and limitations |
| --- | --- | --- |
| [Northeast corner entrance](sources/streetview_north_entry_2017.png), Google August 2017 | 40.4279550, -86.9120840 | Medium upward oblique of curved stair tower, dark entrance recess and canopy, stair, planting and north/east returns. Trees hide most window counts. |
| [North panels/service area](sources/streetview_north_panels_service_2017.png), Google August 2017 | 40.4279291, -86.9123946 | Closer frontal/upward view of the deep precast grid and small horizontal openings. Trees and construction lift conceal several bays; temporary machinery is not architecture. |
| [Southeast corner entrance](sources/streetview_southeast_entry_2017.png), Google August 2017 | 40.4272125, -86.9120099 | Opposing upward oblique: curved brick tower, vertical slot windows, projecting canopy, broad steps/handrails and east-side panel rhythm. Fencing and nearby site work are temporary 2017 conditions. |
| [Southern distant frontage](sources/streetview_south_distant_2017.png), Google September 2017 | 40.4268254, -86.9123418 | Far, nearly frontal silhouette across the plaza; brick masses, curved tower and pale central facade. Trees obscure much of the window field and lower entrance/terrace. |
| [Northwest loading area](sources/streetview_northwest_loading_2017.png), Google August 2017 | 40.4278857, -86.9125231 | Near oblique at opposite end of north face: small windows/AC insert, brick service projection, low canopy/columns and red sloping metal enclosure below the panel wall. Vehicles, bins and nearby lifts are not permanent building features. |

Published photo and study details add near, leaf-off and winter viewpoints; overhead imagery supplies elevated roof context. Their camera stations are unknown, so the photo count is not a claim of independently measured positions. No current elevated oblique from the west/rear has been acquired. Two nearby panorama searches resolved inside WALC and were rejected rather than counted as Potter's exterior.

**Coverage:** north and east are partially observed in registered obliques; the south has a distant view and a nearer southeast return; terrace/panel and ramp photos provide additional side detail whose exact compass registration remains unresolved. Whole west-face coverage and current post-2017 openings remain incomplete. Keep these gaps visible rather than filling unseen areas with a repeated generic grid.

## Features that determine the exterior

**Massing and stair projections.** The overhead and opposing corner views show a largely rectangular low-rise block with **two rounded projecting brick stair towers**, not one cylindrical ornament pasted on a flat box. Their tall blank walls, convex outer corners, narrow vertical slot openings and adjoining straight brick returns strongly shape the silhouette. Other brick projections/returns are rectilinear; do not make every corner round. Roof planes step around taller central volumes rather than forming one featureless slab.

**Precast grid and small windows.** The pale facade panels have substantial depth: raised vertical edges, horizontal projections and deeply recessed small dark window slots/openings. The close study photo reveals shadows and surface planes that a flat texture cannot reproduce. Many apparent large grid cells contain mostly solid panel, with a much smaller horizontal window; do not turn the whole cell into glass. The study reports a nominal **5 ft 4 in panel module** and a projecting window overhang. Treat those as dated report dimensions to check against drawings/current conditions, not a fresh survey or permission to scale the whole model from one photograph.

The north close view shows repeated narrow panes, deep sill/hood relationships and at least one differing AC/louver insert. Tree occlusion prevents a trustworthy complete bay count. The lower level alternates brick piers and taller dark glazing/entry recesses, while the broad blank brick zones and stair-tower slots have a completely different pattern. A single repeated opening grid across all faces would lose the building's identity.

**Entrances and grade.** Corner entrances sit in dark recesses under pale rectangular canopies with paneled fascia and supports. Broad concrete steps, landings, straight metal rails, brick terrace/retaining walls and short ramps are part of the visible approach. The study's main-floor/grade discussion supports documenting the raised entrances, but exact current heights and which entrance is today's main entry require confirmation. Retain the depth beneath canopies and behind supports; do not flatten the portal into a painted rectangle. The loading dock has its own lower canopy, open service bay, ramp/rails and bollards; it differs from public entrances.

The northwest 2017 reference shows a **red sloped metal enclosure** under the precast/window wall. Record it as a dated service-side feature, not a red tile roof across the building. Its function and present permanence remain unverified. Construction fences, lifts, dumpsters, cars and work materials in the 2017 views are excluded from the permanent exterior checklist.

**Roof.** The actual overhead shows pale roof membrane, multiple height/plan changes, raised central volumes and grouped vents/equipment. Keep the rounded tower tops distinct from adjacent straight parapets and canopy roofs. Separate Potter roof data from WALC's red perimeter roof to the west and the large dark/white roofs of adjacent buildings. The small overhead equipment needs higher-resolution dated views or point-cloud segmentation before exact placement/type is accepted.

## Material and color matching

Compare the Purdue photo, the 2016-study sunlit/leaf-off photo, overcast 2017 street views and overhead. Consistent material groups are reddish/brown brick with fine pale joints, **warm gray/cream precast**, dark recessed glazing, pale canopy fascia, gray concrete paving/stairs and dark metal handrails. The panels appear greener/cooler in the overcast street images and lighter in sun; neither appearance is a calibrated absolute paint color. Brick shade changes with exposure and reflection. Preserve panel joints, relief, edge thickness and canopy/brick boundaries separately so shadows arise from geometry.

No calibrated material samples, measured roughness or reliable absolute sRGB values were acquired. Avoid converting facade shade into a permanent dark base color or painting all window slots opaque blue. Roof membrane, vents, doors, rails, brick and precast require separate materials. Conceptual study renderings are excluded from real-material matching.

## Footprint, elevation data and limits

The [tile query](sources/lidar_delivery_tiles.json), [COPC metadata](sources/in2018_30001885_12.copc.metadata.json) and [crop summary](sources/lidar_crop_summary.json) accompany [local LAZ data](data/lidar/in2018_30001885_12.potter_engineering_clip.laz). State acquisition date: **April 20, 2018**, tile `in2018_30001885_12`. The spatial query was downloaded at full resolution and written as regular LAZ with COPC hierarchy removed; it is source data, not a new building model.

The crop contains **43,017 points**, with **17,210 inside the footprint**. Classes: unclassified (1) **28,259**, ground (2) **14,630**, noise (7) **128**. No building class 6 is present. Compound CRS: **NAD83(HARN) / Indiana West (ftUS) + NAVD88 height — Geoid12B (ftUS)**, horizontal EPSG:2968 / vertical EPSG:6360. Native XYZ use **US survey feet**, factor **0.30480060960121924 m/ftUS**.

Outside-footprint ground median is **622.11 ftUS**. In the one-metre-eroded footprint, **14,429 class-1 returns** have candidate heights above that local median of approximately **13.414 / 18.294 / 18.782 m** at p50/p90/p99. These are not measured eave, roof or equipment heights. Class 1 can include trees/nonroof returns; distinct roof levels, grade slope, internal structures and footprint selection affect the distribution. The 2018 cloud does not establish current window positions, panel relief, materials or later equipment changes.

## Remaining evidence and future modeling checks

- Seek current photos of all faces, especially the whole west facade, loading dock, exact entrance/ramp arrangement and upper roof/equipment from elevated obliques. Move along facades at varied distances/heights; current registered street evidence here is from 2017.
- Register the study's terrace/ramp photographs to footprint corners and resolve its conflicting main-entrance direction labels. Record exposure dates where obtainable, keeping 2016/2017 study conditions separate from a present target.
- Count every panel/window bay per floor and face, including AC/louver inserts, blank cells, ground-level glass and stair slots. Measure or estimate relief profiles transparently before constructing them.
- Inspect relevant original/existing plan and facade drawings in the full studies, and compare dated real photos with any 2026 renovation changes. Proposed options and the capital plan must not be treated as completed geometry.
- Resolve ownership of site terraces, ramps, tunnel roofs and neighboring connections; preserve existing campus placement and stable asset identity. Later modeling requires matched renders and the separate independent visual reviewer specified by AGENT.md. No model grade or acceptance is implied by this dossier.

## Focused depth pass — October 29, 2026

This pass reinspected the north panel/service, southeast entry, northwest loading and leaf-off terrace photographs, plus the actual 2016 study's architectural/structural assessment text on **PDF pages 61–62 / printed pages 49–50**. It adds useful dimensions and an opening-family schedule before advancing; it does not establish a current full facade count or approve geometry.

### Dated dimensional constraints from the original study

PDF page 61 describes **5 ft 4 in-wide precast panels**, windows of about **5.4 square feet each**, and a **1 ft 4 in precast overhang above each small window**. Conventional imperial-to-metric conversions are **1.6256 m panel width**, approximately **0.5017 m² window area**, and **0.4064 m overhang**. These are dated report constraints, not a new measurement, an exact window width/height, or the US-survey-foot coordinates of the state LiDAR. Do not derive both window dimensions from the area alone.

The same page describes **seven large windows along the first story of the south face** as an exception to the small-panel openings. Treat seven as a **2016 report count**, to be reconciled with current imagery, not evidence that every face has seven bays. It also approximates the overall building as a **160 ft square** (about **48.77 m**); that is a coarse body/planning description, not exact extents including towers and canopies.

PDF page 62 discusses **four stair shafts** and the structural system; this does not mean four identical rounded exterior towers. The real exterior evidence distinguishes the rounded projections from rectilinear brick volumes. The report's shear-wall interpretation is qualified, and structural text is not a direct facade survey. Basement/mezzanine descriptions also must not be turned into extra repeating exterior floors without checking the actual grade/openings.

### Opening and component schedule

| Zone / family | Supported arrangement and geometry | Evidence and unresolved parts |
| --- | --- | --- |
| P / repetitive precast fields | Narrow modules with deep vertical returns, horizontal projections and small recessed horizontal glazing; much of each cell is solid | North close view and terrace photo, study page 61. Use nominal module/overhang as dated constraints; full row/module counts on each face remain obscured. |
| P-X / exceptions | At least one AC/louver insert interrupts the small-opening pattern near the service end | Northwest view shows a projecting unit in a window opening; do not repeat it in every module or infer it remains today. |
| S-G1–G7 / south first-story group | Seven larger openings reported along the lower south facade, contrasting with the tiny upper-panel openings | 2016 report count, partly supported by terrace-level photographs; exact current seven-opening run and widths need registration. |
| NE-T / rounded stair projection | Convex brick outer wall, straight brick return, sparse narrow vertical slot openings and a separate canopy/entry recess | North-entry photo plus overhead. Preserve curved-to-straight transitions and roof outline; complete slot count unresolved. |
| SE-T / opposing stair projection | Rounded brick outer wall with **two plainly visible narrow slots above the canopy** in the 2017 southeast view | This is a visible span, not the total slots on all tower faces. Ground/service openings beneath/around canopy are partly concealed. |
| D-NE / D-SE public corner entries | Dark recessed door planes beneath pale rectangular projecting canopies with patterned fascia/supports; broad stair/landing and rail approaches | Opposing corner sources reveal depth and different grade conditions. Actual leaf/transom pattern and current accessible approach need sharper recent evidence. |
| NW-L / loading recess | Separate low canopy and deep service opening with yellow protective bollards/rails, lower brick and ramp/dock levels | Northwest view and embedded loading photo agree. Temporary bins, vehicles, lift and fencing do not define architecture. |
| NW-R / red sloped enclosure | Red corrugated/sloped metal element below the precast wall beside loading | Strongly visible in 2017 and the study photo. Exact function/permanence/current presence unresolved; do not call it the building's roof or confidently label equipment. |
| W / whole west face | Inventory/overhead outline and partial terrace/service context only | A complete current opening/panel schedule is still unavailable; do not substitute an east or north repeat. |

### Depth, roof and material construction brief

Build no geometry during this phase. When later authorized, establish the main body and separate rounded/rectilinear brick projections from the footprint; register public entries and loading at their own grades; then lay out precast fields as deep solid modules with small glass openings. A flat gray grid or fully glazed cell pattern would be wrong even if its bay spacing matched. Keep the seven larger south openings as a distinct family pending current verification. Fit canopies, lower brick/glazing, retaining walls, steps/ramps, rails and stair slots separately, with site ownership checked.

The roof has several flat membrane levels/raised volumes, not one featureless slab; preserve tower-top and canopy outlines separately. Current equipment placement needs newer overhead/elevated evidence and roof-specific point selection. Neighboring WALC's red roofs and older brick academic wings must not enter Potter's roof/asset boundary.

The sunlit terrace study shows warm cream precast and red/brown brick; the overcast 2017 view makes the precast greener/darker. Both show recessed glass nearly black in shade, but this is not an opaque black-glass specification. Use distinct materials for panel faces/returns, fine joints, brick/mortar, dark metal, reflective glazing, canopy and roof membrane. No calibrated color/roughness or manufacturer sample was obtained. Deep geometry should create its own shadows rather than painting them permanently onto panels.

Unresolved follow-ups remain current full west and post-2017 facades, complete module/opening counts, source registration of the report's conflicting main-entrance directions, precise profiles and roof services. The 2026 capital-plan new entrance is future/proposed scope, not permission to replace the observed entrances now. **Advance to rank 9, Stanley Coulter**, retaining those targeted gaps.


## Second pass (Rossen batch, 2026-12-07)

Second-pass owner: Rossen batch agent (exterior **and** interior, wave 1). Working files:
`audit/potter_engineering/second_pass/` ([reference_index.json](../../../../audit/potter_engineering/second_pass/reference_index.json),
[coverage_matrix.md](../../../../audit/potter_engineering/second_pass/coverage_matrix.md),
[viewpoint_log.json](../../../../audit/potter_engineering/second_pass/viewpoint_log.json),
[discrepancy_checklist.md](../../../../audit/potter_engineering/second_pass/discrepancy_checklist.md), change_log.md) and
[interior_layout.md](interior_layout.md) (every interior statement labelled [E] evidence, [M] measured, [Est] estimate).
Builder: `modular/buildings/build_potter_engineering_second_pass.py` + `modular/buildings/second_pass/build_potter_engineering_*.py`.

### Evidence added by the second pass

- **2016 existing-condition floor plans & larger-scale CAD base plans** (`potter_study.pdf` 0-based pages 51–56 existing space plans, p. 66/67 civil/landscape site plan, and pp. 120, 132, 176, 178 high-DPI architectural CAD base plans), registered to the asset frame with a similarity transform fitted to the GIS footprint (FID 864) and cross-calibrated against the exact `30 * 5'-4" = 160'-0" = 48.768 m` East precast span (`51.267 px/m` at 432 DPI). [E][M]
- **Unobstructed archive webcams & high-resolution orthophoto**:
  - **ECN `cam18` (2015-01-15 / 2015-03-15, pre-WALC)** (`audit/potter_engineering/second_pass/sources/ecn_cam18_2015_potter_west_full.jpg`): first elevated colour photo of Potter's **entire west and south-west facades**, confirming the West Brick Wing (`y = 19.15..42`) has **two triplets of 3 windows per floor (`[3]+[3] = 6` at F2/F3, aligned with 6 on F1 at `y = 23.6..25.5` and `28.6..30.4`)**, the West Plaza Deck has a **red-brown brick perimeter parapet with pale precast coping**, the tall N-S Penthouse (`401`) is **cream/buff ribbed precast concrete with continuous vertical fins (`15` bays W, `6` bays S) and upper cornice**, and the lower West Penthouse Arm (`4S04`) is **windowless red-brown brick**. [E][M]
  - **ECN `cam68` (2020-04-04 4K leaf-off)** (`ecn_cam68_2020_potter_ne_tower_4kcrop.jpg`) + **full-res `POTR-DSCF1157.jpg` (1000x484)** (`purdue_exterior_full_potr_dscf1157.jpg`): prove **both** NE (`1S02`) and SE (`1S01`) rounded D-towers have **zero slots on their curved noses** and **one single vertical stack of narrow slot windows (1 at F2, 1 at F3) on their straight east wall (`x = 52.7`, facing `+X` east)** ~1.3 m from the re-entrant corner above the F1 egress door; also verify the NE (`1H03`) and SE (`1H02`) precast canopies each have **3 recessed fascia panels on their main N/S face** (+ 2 on the short E return) on square red-brick corner piers (`study_2016_loading_dock.jpeg` shows **6** recessed panels on the NW dock canopy north face). [E][M]
  - **IndianaMap 3-inch leaf-off orthophoto (2022–2025)** (`indianamap_ortho_potter_2023.jpg`): resolves exact rooftop laboratory exhaust fan/stack clusters (`8` stacks at `x = 40..48, y = 34..42`; `2` at `x = 41..45, y = 21..26`; `3` at `x = 13..16, y = 28..35`; `3` at `x = 21..25, y = 0..8`; `2` at `x = 27..30, y = 44..47`) and West Plaza Deck layout (`2–3` small deciduous trees in raised south planter `y = 19.3..26.6` per `p. 67` civil plan, dividing curb `y ~ 26.6`, single white skylight/curb `x ~ 4.5, y ~ 32.8`, sunken lightwell curb `x = 7.1..8.7, y = 22.8..31.0`; large evergreens south of `y = 16` are at ground level). [E][M]
- **LiDAR 2018** (local LAZ above): membrane `13.41 m`, parapet coping `14.3 m`, D-tower roofs `13.5 m`, penthouse T (strip roof `18.3` / parapet `18.9`, west arm `17.2` / `18.0`), dock canopy roof `4.8–4.9` / parapet `5.3`, red lean-to `2.4 m` falling to `1.2 m`, plaza deck `+0.5–1.0 m` with brick parapet to `~1.6–1.8 m`. [M]
- **CAD resolution of East face line (Discrepancy Item 19)**: CAD width from West Brick outer face (`x = 8.70 m`) to East Precast Fin / Corner Brick outer face is **`49.68 m` (`x = 58.38 m`)**, matching Purdue GIS (`58.30 - 8.70 = 49.60 m`) to **`0.08 m`**! On West (`y = -4.62..19.15`), the `1'-4"` (`0.406 m`) precast fins/cornice project westward past `x = 8.70` to `x = 8.29 m` (matching LiDAR `8.32 m`). On East (`y = 2.67..51.19`), the F2–F3 precast cornice & fin tips sit flush with the `x = 58.30..58.38 m` NE/SE corner brick bays, while the F1 brick piers (`x ~ 58.12 m`) and F1 brick window wall (`x ~ 57.92 m`) step inward beneath the F2 spandrel (`POTR-DSCF1157.jpg`, `study2016_cad_evidence_sheet.jpg`). Apparent LiDAR returns out to `x ~ 59.1 m` (`p90`) are unclassified class-1 tree canopy branches overhanging the east parapet (`p50` median was `+0.33 m`). [E][M]
- **South ramp & compass typo resolved**: `potter_study.pdf` pp. 60, 64 (*"closest building ramp is 106 feet from the entrance"*) and civil plan p. 67 (`study2016_p067_civil_and_p271_minutes.jpg`) register `study_2016_ramp.jpeg` to `[22, -13] m`, heading `65 deg` on the south terrace west of SE entrance `1H02`, confirming p. 60's *"southwest"* is a text typo for *"southeast"*. [E][M]
- **Study text & interior photos**: wall assemblies (`p. 58`: `3-5/8"` brick cavity veneer on CMU vs `6"–8"` architectural precast concrete panels); **SMART Lab `POTR #141` interior photos** (`smartlab_potr141_interior_sheet.jpg`) and **30+ POTR lab/elevator interior photos** (`potter_study.pdf` p. 59 & Appendix A pp. 220–253, `study2016_potr_labs_interior_sheet.jpg`); **Malott Commons** proven to be open space `102` (`732 SF`, former OPP room `110` in 2011 directory) + `1H01` (`2,303 SF`) (`study2016_cad_evidence_sheet.jpg`, `p. 271` minutes). [E][M]

### Levels (asset z above grade)

F1 `+0.61`, F2 `+4.88`, F3 `+9.14`, roof membrane `+13.41` (basement `-4.06` and mezzanine `M060` `-1.72` are below grade: documented, not modelled from `r02`), parapet coping `+14.3`, penthouse roofs `18.3` / `17.2`. F1–F2–F3–roof `4.27 m` (`14'-0"`, study p. 57) [E]; F1 offset from entrance steps (`+/-0.15 m`) [M]; ceilings `2.75 m` above each floor [Est] (`2x4` acoustic grid + troffers in typical rooms, exposed concrete waffle slab in labs `254, 256, 337` [E]).

### Verified opening schedule (updated with 2015/2020 webcam, full-res Purdue photo, and CAD measurements)

| Face (local) | Modules / bays | F2 + F3 windows (per row) | F1 | Evidence |
| --- | --- | --- | --- | --- |
| North `y = 51.75`, `x = 18.3..48.2` | 18 modules (`1.65 m`), 9 F1 pier bays | `18 + 18` (F3 AC units at modules 1 & ~6 from W) | brick, 7 small windows (`0.75 x 0.75`, `1.33–2.08`); 2 bays blank behind red lean-to | `sv_north_panels`, plans |
| East `x = 58.3`, `y = 2.67..51.19` | **30 modules** (`1.6256 m`), 15 F1 pier bays | `30 + 30` (fins flush w/ `58.3` corner brick) | recessed brick (`~57.92 m`), **11 openings**: **3 wide/tall storefront bays** in Malott `102` (`bays 2–4: y ~ 6.6..8.9, 9.6..12.0, 12.8..15.3`) + **8 small `0.75 m` windows** (`bays 6–13: y = 20.45, 23.74, 26.99, 30.26, 33.5, 36.8, 40.0, 43.3`); **bays 1, 5, 14, 15 blank** | `purdue_exterior_full` (`px 665..850`), `p. 54`, CAD `p. 175` |
| South `y = 2.15`, `x = 25.4..48.3` | 14 modules, 7 storefront bays | `14 + 14` | 7 dark storefront bays (`S-G1..G7`, 3 lights + transom) | `sv_south_distant`, `study_terrace_panels`, plans |
| West precast `x = 8.7`, `y = -4.62..19.15` | **14 modules** (fins project to `x = 8.29`), 7 F1 bays | `14 + 14` | brick, **6 small windows (`y = 17.20, 13.91, 10.64, 7.37, 4.07, -2.45`)**; `y = -7.5..-4.2` blank; `y = -0.8..2.4` occupied by 1-storey `1S05` (interior stair door at `y ~ 0.42`, **0 exterior doors/windows**) | `ecn_cam18_west_2015`, `p. 54`, CAD `p. 175` |
| West brick `x = 8.7`, `y = 19.15..42` | full-height brick | **two triplets `[3]+[3] = 6` per row** (`y = 23.6, 24.6, 25.5` & `y = 28.6, 29.5, 30.4`) | **two triplets `[3]+[3] = 6` small windows** (`y = 23.66, 24.57, 25.49` & `28.6, 29.5, 30.4`) inside `1.6 m` sunken lightwell (`y = 22.8..31.0`); solid north of `31.0` | `ecn_cam18_west_2015`, `p. 54–56`, CAD `p. 175` |
| NW north wall `y = 42`, `x = 8.7..18.3` | brick + dock canopy (6 fascia panels N) | `3 + 3` small | dock recess & doors `1H04`; canopy on square brick piers | `sv_northwest_loading`, `study_loading_dock`, `ecn_cam18_west_2015` |
| South projection `y = -7.5`, `x = 8.7..25.4` | 2 precast modules (`x = 18.44..22.5`, projects `0.53 m`) + brick | `2 + 2` in precast strip; brick blank | 1 large window in strip; brick S/E/W faces blank | `sv_south_distant`, `ecn_cam18_west_2015`, plans |
| SE bay `y = 2.67` / NE bay `y = 51.19` | precast return 1 module each; canopies (`3` N/S panels + `2` E panels) on brick corner pier | - | storefront door pair (SE `1H02`), two door pairs (NE `1H03`) | `purdue_exterior_full`, `ecn_cam68_ne_2020`, `archives_166` |
| D towers NE (`1S02`) / SE (`1S01`) | semicircular brick (`0` openings on curves or west wall) | **1 narrow vertical slot per floor (F2, F3) on straight east wall (`x = 52.7`)** (`y ~ 52.5` NE, `y ~ 1.2` SE) | **1 exterior egress door on straight east wall (`x = 52.7`)** (`y ~ 52.6` NE, `y ~ 1.2` SE) | `purdue_exterior_full`, `ecn_cam68_ne_2020`, `study2016_cad_evidence_sheet` |
| Penthouse T (`z = 13.41..18.9`) | N-S strip (`x = 27.3..39.9, y = 11..43`): **ribbed cream precast fins (`15` W, `6` S)**; W arm (`x = 15..27.3, y = 31..39`): **solid brick** | recessed precast panels / louvers on N-S strip; W arm windowless | - | `ecn_cam18_west_2015`, `lidar_2018`, `indianamap_ortho_2023` |

Upper windows `0.85 W x 0.60 H` (`5.5 sf`, study `5.4 sf`), sills `5.65 / 9.90`, heads `6.25 / 10.50`; precast hoods `6.30–6.45` and `10.55–10.70` project `0.406 m` (study `1'-4"`); fins `0.2 m` wide x `0.406 m` deep; panels recessed to `0.406–0.71 m` with glass at `0.51 m`; bands `2.7–3.5` and `13.2–14.2`; coping `14.2–14.3`. [E][M]

### Interior (summary; details in interior_layout.md)

F1–F3 and the penthouse are modelled from the registered plans; the basement and mezzanine `M060` are below grade and are documented in `interior_layout.md` ("Below grade"), not modelled (brief section 1.5, from `r02`). Signature spaces:
- **Malott Commons (`102` + `1H01`)**: `732 SF` open east-windowed lounge alcove `102` (`x = 50.3..58.3, y = 6.0..17.2`, zero west corridor wall, 3 east windows; former OPP room `110` in 2011 directory) + `2,303 SF` SE lobby `1H01`, furnished as laptop/small-table teaming lounge with terrazzo + carpet tile [E][M].
- **Room 141 (`POTR #141` SMART Lab)**: photo-verified striped tan carpet tiles, beige walls, 2x4 ceiling/troffer rows, metal workbenches, 3D printers, cubicles, and indoor robot pool [E].
- **K.S. Fu Room 234**: 50-seat seminar/video-conferencing room (`p. 271` item 15) [E seats, Est layout].
- **POTR Labs & Corridors**: 30+ verified POTR interior photos (`study2016_potr_labs_interior_sheet.jpg`) establish 2x4 acoustic ceilings/troffers vs exposed concrete waffle slabs (`254, 256, 337`), speckled VCT, flush oak doors in dark frames, red-orange/blue-grey/olive lab casework, F1 terrazzo floor + base, and exposed aggregate stairwell walls [E].

### Remaining minor open items

Window sill/head heights remain `+/-0.25 m` from perspective rectification (no dimensioned architectural exterior elevation sheet in the public studies); post-2017 permanence of North F3 window AC units and NW red sloped areaway hood is unverified beyond 2017 Street View / 2023 ortho; standalone interior photos of Malott Commons (`102`/`1H01`) and K.S. Fu Room `234` are login-gated (`ECN RAT` HTTP 401).
