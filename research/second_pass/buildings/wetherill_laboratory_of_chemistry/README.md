# 4. R. B. Wetherill Laboratory of Chemistry: exterior research

Prepared 2026-10-28 local time (some download timestamps are October 29 UTC). **Prepared with explicit coverage gaps; no model changed or accepted.** Stable ID `wetherill_laboratory_of_chemistry`, asset `modular/buildings/wetherill_laboratory_of_chemistry.blend`, modeling owner Rossen. Research order continues with rank 5 after this dossier; unresolved evidence remains listed below.

## Identity and defining features established so far

The building is at **560 Oval Drive**, WTHR, Purdue GIS **FID257**. Purdue's [department history](https://www.chem.purdue.edu/about_us/facts-history.html) describes a first wing completed in 1930 and subsequent expansion; its [landmark page](https://www.chem.purdue.edu/wetherill/) places construction across 1928–1955. Brown Laboratory is an adjacent separate asset, not another Wetherill wing to duplicate.

The [Purdue archival description, UA136](https://archives.lib.purdue.edu/repositories/2/resources/1483) identifies red brick with Indiana limestone and five chemistry relief subjects above the main doors: analytical balance, biological rat/leaf, inorganic periodic-table portion, organic tetrahedron, and physical phase diagram/thermodynamics equation. These are distinctive facade details that require close references; generic rectangular panels will not reproduce their appearance.

The inspected [full-resolution Purdue front photograph](sources/purdue_front.jpg), [original source](https://www.chem.purdue.edu/admissions/admissions/WTHR.JPG), shows a low ground-level upward oblique of the main entrance facade. Its capture date is unspecified. Defining observations include a tall central stone composition with Ionic-style capitals and attached columns/pilasters, multiple rectangular entrance recesses, broad steps and pale metal handrails. Larger multi-light windows sit above entrances; the uppermost window row is shorter. Stone quoin-like corner bands, belts, carved panels and engraved scientist names interrupt the brick fields. Several window-mounted air conditioners are visibly present in this photograph; their current positions must be verified rather than repeated across every bay. The projecting dark/greenish cornice differs from the pale stone trim. Complete opening counts have not yet been recorded.

## Sources and viewpoint coverage

| Reference | Perspective / source date | Current use and limits |
| --- | --- | --- |
| [Purdue front photograph](sources/purdue_front.jpg) | Near/medium ground-level low oblique; capture date unknown | Main entrance, window/mullion patterns, limestone relief and sunlit brick/stone. One camera position, not all-face coverage. Original 6016×4016 file retained for details. |
| [Esri overhead](sources/aerial_world_imagery.png), [successful export metadata](sources/aerial_export_wide.json) | Orthographic overhead; acquisition date unknown | Perimeter roof, inset roof/service zones and nearby buildings. Initial narrow export returned no image; wider export supplied the actual saved image. |
| [Purdue elevated campus reference](../bell_tower/sources/purdue_elevated_ese.webp), [published photo essay](https://purduenews.exposure.co/happy-birthday-purdue-bell-tower) | Elevated oblique facing east-southeast; published 2020, WALC plaza still under construction | Wetherill appears behind/right of tower; useful contrasting roof/context evidence, not a complete frontal elevation or current landscape reference. |
| [Purdue history snapshot](sources/purdue_history.html) and [landmark snapshot](sources/purdue_landmark.html) | Department source pages | Identity/construction sequence; historical photo candidates identified but not yet downloaded or counted as inspected viewpoints. |

[Requested sources](sources/requested_sources.json) and [download/access index](sources/reference_download_index.json) retain original URLs, providers, resolved URLs, timestamps and hashes. The [Quantum Optics exterior photograph](sources/purdue_optics_exterior.jpg) has now been downloaded and inspected: a very close upward oblique resolves the five relief panels, window mullions, Ionic capitals, portal scrollwork and building-name frieze. The [Alexander Sergeev winter photograph](sources/sergeev_1999_winter.jpg), author-captioned January 3, 1999, supplies a separate distant corner view with roof stacks and two facades; its exact compass registration is unverified. **The page's AI-generated narrative is not factual evidence.** A small [historical entrance photograph](sources/purdue_historical_front.jpg) is retained for chronology, not current window/color confirmation. [Additional download results](sources/additional_download_index.json) record a Flickr HTTP403 and ACS booklet non-PDF response; neither is claimed as inspected imagery. ACS's article was readable through the web research service, but its direct download returned a small anti-bot challenge, explicitly labeled in the index. It is not a saved article snapshot. Source pages retain provider copyrights; no texture-reuse license is inferred.

## Roof and material notes

The actual overhead image shows brown/red pitched perimeter roof sections surrounding extensive flat/inset service areas, ducts and many repeated ventilation stacks. Do not create one simple hip or fit a solid roof over all interior setbacks. Segment primary roof, lower roofs, raised enclosures and service equipment separately when modeling is later authorized. The aerial's acquisition date is unknown, so every large service feature needs date reconciliation.

The front daylight photograph supports red-brown brick, light warm limestone, dark frames and a weathered greenish cornice, but not fixed measured RGB values. Facade shade, pale sky reflections and glass transparency affect color. Obtain opposite faces in multiple daylight conditions before choosing final materials; neither night views nor a single sunlit patch establishes the building-wide color.

## GIS and LiDAR already acquired

[Saved official feature](sources/purdue_footprint.json) retains FID257 in WGS84, with [shared cached-source provenance](../../shared/location_source_provenance.json). It is not a new survey. Confirm courtyard/roof offsets and attached links against this ring before deriving a simplified mass. No manifest or placement changes were made.

The [Indiana tile query](sources/lidar_delivery_tiles.json) selected **in2018_29951885_12** and **in2018_30001885_12**, dated **April 20, 2018**. Actual full-resolution COPC spatial queries produced portable [LAZ crops](data/lidar/) totaling **43,592 points**: 2,230 west-context points and 41,362 body-envelope points. The context clip has no points inside the footprint; the body clip has 23,607 inside. [Crop/source statistics and hashes](sources/lidar_crop_summary.json), tile COPC metadata and [request index](sources/site_download_index.json) are preserved.

The source compound CRS is **NAD83(HARN) / Indiana West (ftUS) + NAVD88 height, Geoid12B (ftUS)**, with full WKT retained; horizontal source EPSG:2968 inside a bound CRS and vertical EPSG:6360. All native axes use **US survey feet**, converted by **0.30480060960121924 m/ftUS**. Scene Z is not automatically NAVD88 elevation. Indiana's public archive is [documented as CC0](https://registry.opendata.aws/in-elevation/).

No class-6 building classification exists in these clips. Classes 1, 2 and 7 are unclassified, ground and noise. In the body tile, outside-footprint class-2 ground median is **620.0 ft NAVD88**. A 1 m eroded footprint contains 21,319 class-1 returns; p50/p90/p99 heights above that reference are **17.514 / 19.205 / 22.098 m**. These are mixed return statistics, not measured eave/ridge/floor levels. Segment roofs and roof equipment, reject non-building objects and inspect registration before using heights. Airborne cloud density cannot resolve relief carvings or facade window placement.

## Added independent ground views and face coverage

The [Maps source index](sources/maps_download_index.json) records the exact reproducible URLs, photograph/panorama IDs, capture months, attributions, screenshot hashes and limits. All screenshot credits are retained. Near, medium and far are descriptive distances; camera heights and metric distances were not measured. These captures are public-source research, not photographs taken on site.

| Face / detail | Added evidence | Observed features and remaining uncertainty |
| --- | --- | --- |
| South entrance, near frontal | [Ludomir B, September 2022 capture](sources/maps_front_ludomir_2022.png), [metadata](sources/maps_front_ludomir_2022.txt) | Five central window/relief bays separated by six Ionic-style pilasters; three recessed door groups below, three decorated overdoors, barred low openings flanking doors, broad stairs/handrails. Photo label is October 2022 while footer says capture September 2022; both retained. |
| South name/window detail | [Ludomir B detail](sources/maps_south_names_ludomir_2022.png) | FARADAY, GIBBS, PASTEUR and RAMSAY inscriptions over multi-light windows; distinct stone panels and sill/reveal depth. A distinct photo ID alone does not prove another camera position rather than a crop. |
| South full frontage, far | [Georgeon Winsley, February 2017](sources/maps_far_front_georgeon_2017.png) | Full stepped silhouette, red roof, upper short windows and roof vents; tree branches obscure several bays. Independent distant position supplements close upward views. |
| North recessed service wall | [Google Street View, September 2017](sources/streetview_north_service_2017.png) | Large rectangular drive-under/loading opening, irregular mixture of ground-level glazing and blank panels, visible AC units, stacked rectangular louvers interrupting upper window rows, steps and rails. Do not extend the ornate south front or a uniform window grid onto this wall. |
| Northwest / west return | [Different September 2017 panorama](sources/streetview_northwest_2017.png) | Two exterior faces, lower infill panels, deep basement/retaining edge, tall window rows and shorter top row, dark cornice and pale belts. West opening counts need a more frontal bay sequence; this view is oblique. |
| Northeast / connection | [September 2017 camera](sources/streetview_northeast_connection_2017.png) | Corner stone bands and glazed connector toward Brown; adjoining Brown brick is separate. Sun flare and trees obscure portions. |
| Southeast / east return | [Andrew Huang, January 2019](sources/maps_southeast_andrew_2019.png) | Long east face with pale vertical stone divisions, multi-light windows and ground-level dark openings; a tall glazed connection to Brown on pale supports. Lower connector is blurred and cannot establish door geometry. Contributor panorama is titled Catalyst Cafe; actual exterior is identified from facade and neighboring context. |

The north-service, northwest and northeast sources have **different panorama IDs and camera locations**, rather than rotations of a single panorama. Requested Maps viewpoints were not always usable: a west request resolved inside Stanley Coulter and an initial south request showed mostly unrelated/obscured campus context. Their text records are retained as rejected attempts, not accepted exterior views. The useful northern Google imagery is September 2017, not 2026. Gallery access is limited and predominantly contains interiors, which were excluded from exterior counts.

## Detail and color checklist for a future modeler

Inspect the [Quantum Optics close-up](sources/purdue_optics_exterior.jpg) beside the frontal 2022 image: the pilasters have actual projection and capital/base profiles, each chemistry relief has its own subject and labeled band, and the three door recesses have sculpted scroll/crown details. Window frames divide glazed lights within a stone/brick reveal; they are not flat colored rectangles. Engraved scientist-name panels on the side fields and ironwork at the low flanking openings are visually significant. Do not create fictional arches at these rectangular portals.

Compare the sunlit original front, close-up, shadowed north wall and January 2019 east return when matching materials. Old/new exposure, pane reflections, wet/snowy ground and low sun materially affect apparent brick/stone/cornice colors. The northeast frame's sun flare is a poor color reference. Identify which roof stacks, louvers and window AC units still exist in more recent views before a current-date model pass. No calibrated color target was obtained.

## Remaining evidence gaps

There is now useful evidence of all principal face directions, close entrance details, opposing corners, different ground distances, elevated context, overhead imagery and actual LiDAR. **A complete current per-face window count, recent post 2019 service/east views, west frontal bay sequence, roof-equipment updates and measured facade/roof profiles remain unverified.** Photosphere positions and orientation can be approximate; facade identification uses visible geometry/context as well as labels. Do not infer invisible details from symmetry. Newer imagery or plans are still needed before claiming current whole-building accuracy, and this dossier is not independent model acceptance.

## Focused depth pass — October 29, 2026

This pass converts inspected frontage and rear-service photographs into an opening/detail schedule and adds an actual historical plan. It advances with the remaining gaps recorded, following the user's request to cover the list without exhaustive delays on one building. No model work or new acceptance score is implied.

### Plan and chronology additions

The [Purdue 19th BCCE program](sources/purdue_bcce_program_historical.pdf), [original PDF](https://www.chem.purdue.edu/bcce/BCCE_Program_book_white_pages.pdf), is **34 PDF pages**. Its metadata identifies Bill Robinson as author and May 31, **2006** creation/modification; this is a file date, not a survey date. **PDF page 24** was rendered and visually inspected: it labels Wetherill and Brown separately, their second-floor circulation, the entrance between them, wheelchair routes and changes to first/third-floor rooms. It is useful historical connection/layout evidence; it is neither a current as-built plan nor an exterior elevation. The two laboratories must remain separate assets even where linked.

[Purdue Chemistry's 2024 anniversary account](sources/purdue_chemistry_150_2024.html), [original](https://www.chem.purdue.edu/media/news/2024/chemistry150.html), independently distinguishes the first phase beginning in 1928/dedicated in 1930 from the 1955 Wetherill naming. These milestones do not establish every wing's current exterior. Searches also located auditorium/classroom and utility renovation references, but no current dimensioned exterior drawing set was inspected; interior work is not proof that the facade was replaced. The 2018 planning recommendation for renovation is not a completed project record.

### South frontage schedule

Index the **five stone relief bays left to right when looking at the south front**; use `purdue_front.jpg`, the Quantum Optics close view and the registered 2022 front together. The high-resolution original was inspected in a closer analytical crop; that crop is not an independent camera position. The five bay labels read **ANALYTICAL, BIOLOGICAL, INORGANIC, ORGANIC, PHYSICAL** in that order. These are not interchangeable decorative panels.

| Zone / IDs | Observed opening layout | Defining detail / limits |
| --- | --- | --- |
| S-C1 through S-C5 | Five stacked central window/relief bays, bounded by six projecting Ionic-style stone pilasters | Each relief lies between main window levels. Capitals have carved scrolls; shaft/base profiles project and cast shadows. No full depth/dimension survey. |
| S-C main window family | Clear central samples show four narrow vertical glass columns with stacked sash/grid divisions and a heavy intermediate horizontal rail | Preserve smaller panes and frame/reveal thickness; upper and lower sashes are distinct. A single undivided rectangle omits the visible rhythm. Some bays are occluded or have blinds; do not assume identical infill/transparency everywhere. |
| S-C attic row | Shorter divided windows above the long engraved building-name frieze | The original photo shows window-mounted AC units in several openings; these interrupt glazing and must be date-checked, not copied to every bay. Exact full-height light counts are not certified. |
| S-D1, S-D2, S-D3 | Three separate rectangular door recesses under the central composition | Deep stone reveals, individual carved scroll/crown overdoors, broad common stair approach with pale handrails. Do not turn the openings into rounded arches. Door-leaf details at the darkest recesses remain insufficiently clear. |
| S-LB / S-RB | Low barred openings flanking the entrance group | Dark metal grilles with scrollwork along the top; pale surrounds. Keep separate from the three doors and larger upper windows. Planting/perspective obscures parts. |
| S-R named fields | In the right-hand field of the full original, name panels **BERZELIUS, BUNSEN, CURIE, DALTON** are legible across the visible sequence | Names sit in pale spandrel fields between larger window rows; outer continuation is cropped. This is an observed run, not the complete inscription inventory. |
| S-L named fields | The separate 2022 detail resolves **FARADAY, GIBBS, PASTEUR, RAMSAY** | Confirm their exact placement against the full front rather than alphabetizing or repeating them arbitrarily. |
| South flank windows | Larger dark divided main-story openings below shorter attic lights, with pale heads/sills and irregular AC insertions | Full flank counts, all mullion exceptions and current units remain incomplete. Use each visible bay, not a mirrored central block. |

The chemistry panels combine different shallow scientific motifs with a repeated lower botanical/scroll decoration and engraved subject label. Analytical shows a balance motif; biological combines organism/plant motifs; inorganic includes a periodic-table grid; organic uses a tetrahedral motif; physical includes thermodynamic/diagram symbolism. Preserve the source's actual carving outlines; these descriptions are identification cues, not substitute sculpting references. Stone corner bands, fine masonry joints, greenish weathered cornice, repeated underside blocks and pale course projections are separate elements with visible depth.

### North service-wall schedule, dated September 2017

Use [the saved north service image](sources/streetview_north_service_2017.png), looking at the recessed rear wall. Start **immediately right of the large drive-under opening** and move right through the exposed ground-level span. This describes the photographed run, not the whole north elevation or verified 2026 state.

| ID, image order | Ground-level opening | Evidence and exception |
| --- | --- | --- |
| N-G1 | Divided glazing with a low projecting AC unit | First narrow opening immediately beyond the loading opening |
| N-G2 | Opaque/blank rectangular infill | Do not make it transparent glazing |
| N-G3 | Divided glazing with a low AC unit | Second obvious AC-bearing opening in this span |
| N-G4 | Opaque/blank rectangular infill | Same outer opening family, different contents |
| N-G5 | Opaque/blank rectangular infill | Keep the exposed masonry pier spacing |
| N-G6 | Opaque/blank rectangular infill | Do not replace the row with seven identical windows |
| N-G7 | Taller narrow door-like opening near the stairs | Exact leaf/glazing layout is not readable enough to certify |

Above this span, the source shows several distinct window/light groupings, darker infill/louver-like openings and a large square louver near the right-hand return. The source resolves broad differences but not every grille blade/pane. The loading opening has depth, an overhead edge, yellow protective elements and a drive/passage beyond; it is not another window. Blue coverings and movable objects at the bottom of the image are temporary site conditions. This utilitarian rear differs substantially from the stone south composition.

The [northwest oblique](sources/streetview_northwest_2017.png) provides an opposing return and basement/retaining relationship; [northeast](sources/streetview_northeast_connection_2017.png) and [southeast](sources/maps_southeast_andrew_2019.png) show the distinct glazed link toward Brown, pale structural divisions and supports. Full west/east bay counts and lower link-door geometry remain unresolved. Do not assign all of Brown's visible wall to Wetherill.

### Construction brief, material comparison and next pass

For later authorized modeling: register the primary footprint and wing/connection boundaries; establish separate roof zones and service roofs; lay out the five central south bays and three entry recesses first; add each named flank and dated rear opening run separately; then match actual cornice, pilasters, relief panels, sills, window frames, rainwater elements and stairs. Keep the rear service opening and bridge as distinct conditions. Reconcile the 2006 plan, 2017 rear, 2019 east and 2022 front with any newer references before claiming one current-date facade.

Material sources to compare are the high-resolution south original and close Optics view for stone/brick relief, shaded north for darker recess/frame behavior, and the winter east view for overall pale band distribution. Warm sunlit limestone, cooler shaded limestone and reflective glass must not become different arbitrary stone colors. Conversely, the greenish weathered cornice is not the same material as the pale limestone bands. No calibrated RGB/roughness or roof manufacturer finish is established.

Remaining high-impact gaps: complete current opening counts outside the central composition, newer rear/east condition, west frontal coverage, full roof plane/equipment segmentation and exact profile dimensions. The saved schedule makes the visible runs actionable without filling those gaps by symmetry. **Advance to rank 5, University Hall**, preserving these follow-up needs and the original source history.


## Second pass (Rossen batch), December 7, 2026

Working research for the second-pass model (exterior and interior). Full source list: `audit/wetherill_laboratory_of_chemistry/second_pass/reference_index.json` (downscaled snapshots in `audit/.../second_pass/sources/`); faces and spaces against sources: `coverage_matrix.md`; conflicts: `discrepancy_checklist.md`; camera positions: `viewpoint_log.json`; interior: [interior_layout.md](interior_layout.md). Local frame: asset metres, +X east, +Y north.

### New evidence

- **Frieze text** (high-resolution crop of `purdue_front.jpg`): **WETHERILL CHEMISTRY LABORATORY**. The earlier wording "Wetherill Laboratory of Chemistry" is the building name, not the inscription.
- **Pavilion end bays:** west end bay panel **BOYLE**, east end bay **BERZELIUS**; east wing panels **BUNSEN, CURIE, DALTON** follow outward from the pavilion.
- **OEP building page photo** (`WTHR.png`, 2026 upload) gives the first full **west facade**: about 12 row-A columns at ~4.5-4.8 m, a SW corner bay with quoins, a pilastered section (4 wide limestone pilasters with volute capitals, 3 windows, spandrel panels, entablature belt) in the southern third, and wing-type bays (limestone surrounds, brick piers) to the north. The facade is not symmetrical.
- **BCCE 2006 program p.24** georeferenced to the ring (accuracy ~0.6 m): WTHR 200 lecture hall x -9.5..9.5, y -16.6..5.3 with seat arcs centred on a north lecture bench and back doors on the south; west light court; WTHR 120 under the east court; corridor ring; stairs; elevator; main lobby in the pavilion.
- **LiDAR/aerial roof segmentation:** red tile hipped perimeter band (eave ~14.9 at the wall line, ~29 deg, curb ~18.0, hips at the four corners and over the pavilion), flat roof 17.5 with stack clusters and a penthouse (~22 m), W court roof 3.3, E court roof 3.5-5.2, hall roof 11.3.

### Opening schedules (measured unless marked estimate)

| Face | Columns | Rhythm | Rows | Notes |
| --- | --- | --- | --- | --- |
| South W wing (x -38.3..-14.1) | 7 | ~3.17 m (x -34.9 ... -15.8) | D, C, B, A | SW corner bay with quoins; C+B joined by limestone strips with name panels between C and B |
| South pavilion (x -14.1..14.5) | end bay + 5 portico bays + end bay | portico bays x -6.2, -3.1, 0.2, 3.5, 6.8; end bays -11.6, 12.7 | portico: 3 doors + 2 grilles (D), C, relief, B, frieze, attic A | 6 Ionic pilasters; reliefs ANALYTICAL, BIOLOGICAL, INORGANIC, ORGANIC, PHYSICAL (W->E) |
| South E wing (x 14.5..38.7) | 7 | ~3.17 m (x 17.0 ... 36.0) | D, C, B, A | SE corner bay with quoins |
| West (y -28.5..30.6) | ~12 | SW bay s~4.2; pilastered s~8.9, 13.4, 18.1; wing-type s~22.9 ... 55.9 (s from the SW corner) | D, C, B, A | pilasters at s~6.5, 11.2, 15.8, 20.5 |
| North NW block (x -38.7..-17.7) | ~6 | ~3.2 m | D (grey panels), C, B, A | all brick; stone belts |
| North recess (x -17.7..17.4) | 11 | ~3.0 m, centred x -0.15; **col 0 = east end** (x 14.85) | D (loading opening cols 0-1, AC windows, blank panels, door col 10), C (louver col 9), B (louver col 10), A | no stone surrounds; stone sills; columns counted from the image left of the north service view, which faces south (compass needle points down), so col 0 is the EAST end; the drive-under dock is at x ~10.5..16.3 (NW street view: dark opening at the far east end of the recess; 2006 plan: unlabelled space over it) |
| North NE block (x 17.4..38.4) | ~6 | ~3.2 m | as NW block | estimate (mirror; seen only obliquely) |
| East (x ~38.5) | estimate | south-wing rhythm between corner bays | D, C, B, A | SE quoins; connector abutment y 3.75..20.31 |

Correction (r01 quick check): the first draft read the north service view as facing north and put the dock at the west end of the recess; the compass overlay and the NW street view put it at the east end, and the model follows that.

Row heights (projective fit on the north service view, ground -0.6, eave 14.9): D -0.24..1.62, C 3.31..5.70, B 7.34..9.72, A 11.37..13.37, cornice 14.19..14.9. Windows are 6/6 double-hung (3x2 panes per sash) with dark charcoal frames; some central portico windows read as four lights wide.

### Levels and interior

FFLs 1st -0.6, 2nd 2.6, 3rd 6.6, 4th 10.6, 5th (attic) 14.5, flat roof 17.5, basement ~-4.2. The main entrance landing (+1.0) is a split level between the 1st and 2nd floors. Interior layout: 2nd floor from the 2006 plan (evidence); the other floors, the WTHR 200 section and the Commons fit-out are estimates. See [interior_layout.md](interior_layout.md).

### Remaining gaps (initial r01 pass, superseded below)

East facade frontal view (count and pitch), NE block north face, court walls (seen only from above), current floor plans, interior photographs of WTHR 200, the Commons and the labs, and the cause of the west-facade asymmetry.

---

## Second-pass gap-closure pass (split research lead), December 7, 2026

Canonical research tables in this dossier folder: [interior_layout.md](interior_layout.md), [coverage_matrix.md](coverage_matrix.md), [discrepancy_checklist.md](discrepancy_checklist.md), [viewpoint_log.json](viewpoint_log.json), and [research_report.md](research_report.md). All 46 indexed sources and SHA-256 hashes are in `audit/wetherill_laboratory_of_chemistry/second_pass/reference_index.json` (snapshots in `audit/wetherill_laboratory_of_chemistry/second_pass/sources/`).

### 1. Official Purdue CAD floor plans (`wthr-b.jpg` .. `wthr-5.jpg`), e-Archives photos (`pbuildings`), and construction phases

Retrieved all six official Purdue Chemistry CAD floor plans (`purdue_chem_floorplan_b` through `purdue_chem_floorplan_5`, from `https://www.chem.purdue.edu/images/building/wthr-{b,1,2,3,4,5}.jpg`, CAD base `G:\Library\BiblePlan\wthr-g.dgn`, north up), archival building history (`mellon_buildings_history`), and Purdue Libraries Karnes Archives `pbuildings` photographs (`1170, 1403, 1404, 1405, 1406, 1408, 1410, 1411, 1412, 2368`):

- **Phase I (May 1929 – Sept 1930, modeled after Cornell's Baker Laboratory):** East wing (`17` columns on East facade; `pbuildings:1411`) and eastern South stub (`~3.17 m` module).
- **Phase II (1950 – June 1955, supervised by M. G. Mellon):** Completed the central South Pavilion, **7-column South-West wing (`~3.17 m` pitch, symmetrical with the 7-column South-East wing; `pbuildings:1408`, `oep_wthr_png`, `wthr_floorplan_1..4.jpg`)**, **19-column West range** (`sergeev_1999_june_nw_west.jpg`, `wthr_floorplan_1..3.jpg`, `pbuildings:1170`), North-West block (`6` columns), and 11-column North service recess (`pbuildings:1403`), dedicated in 1955 as R. B. Wetherill Laboratory of Chemistry.
- **Cause of West-facade & East-facade southern pilaster groups (discrepancy #9 closed):** Both the southern West facade (`pbuildings:1170`) and southern East facade (`pbuildings:1411`, `maps_southeast_andrew_2019.png`) feature **1 corner bay framed by rusticated limestone piers + 4 tall bays framed by 5 giant Ionic limestone pilasters + a northern rusticated limestone pier** (`y ~ -28.3..-10.5 m`), expressing the formal southern cross-wing return before transitioning to punched brick laboratory columns to the north (terminating at **plain brick NW and NE corners with no limestone quoins**; `sergeev_1999_june_nw_west.jpg`, `sv_northwest_2017`, `pbuildings:1403`).

### 2. Reconciled South-facade wing counts (7 + Pavilion + 7) and scientist spandrel panels (Gap 6 / Requests 3, 10, 11a)

**Reconciled verification (`RR10` / `RR11a`, superseding the interim 5-col count):** Both the **South-West wing (`x -38.3..-14.1`)** and the **South-East wing (`x +14.5..+38.7`)** have **7 window columns at `~3.17 m` pitch** (`sources/south_west_wing_7_cols_proof.jpg`):
- In `purdue_front.jpg`, the low SE oblique camera is occluded by the central pavilion's `~2.7 m` southward projection (`y = -31.0` vs `-28.26`), hiding **SW-6 (`x ~ -19.1`) and SW-7 (`x ~ -16.0`)** behind `BOYLE`.
- Unobstructed views in `oep_wthr_png`, `pbuildings:1408` (`1955-01-25`), `pbuildings:1170`, `aerial_esri_z20_plain.jpg`, and `wthr_floorplan_1..4.jpg` (`5` windows in `373A..377` + `2` windows in `301D` west of the pavilion step = `7`) all confirm **7 columns** on the South-West wing.
- **Spandrel inscriptions:** The 5 western SW-wing panels (`SW-1..SW-5`), both pavilion end bays, and all 7 SE-wing panels (`SE-1..SE-7`) are directly legible (`14` verified names below). On **`SW-6` and `SW-7`** (and on the 4 pilastered bays of the West and East facades), faint incised horizontal text bands exist in `oep_wthr_png` and `pbuildings:1170`, **but at 21–28 px panel width individual letters are below Nyquist legibility** and no archival text list survives; **keep `SW-6` and `SW-7` (and West/East pilastered spandrels) as plain/blank recessed limestone panels** (zero invented text).

| Zone | Column (W -> E) | Approx. local `x` (m) | Spandrel panel | Source proof |
| --- | --- | ---: | --- | --- |
| South-West wing (**7 cols**, ~3.17 m) | SW-1 (quoined SW corner bay) | -35.0 | **WILLSTATTER** | `purdue_front.jpg` 4x crop, `oep_wthr_png`, `pbuildings:1170` |
| South-West wing | SW-2 | -31.8 | **VAN'T HOFF** | `purdue_front.jpg`, `oep_wthr_png`, `pbuildings:1170` |
| South-West wing | SW-3 | -28.6 | **LEWIS** | `purdue_front.jpg`, `oep_wthr_png`, `pbuildings:1170` |
| South-West wing | SW-4 | -25.5 | **LAVOISIER** | `purdue_front.jpg`, `oep_wthr_png`, `pbuildings:1170` |
| South-West wing | SW-5 | -22.3 | **GOMBERG** | `purdue_front.jpg`, `oep_wthr_png`, `pbuildings:1170` |
| South-West wing | SW-6 | -19.1 | **plain / blank panel** (illegible at 23–28 px; occluded in `purdue_front.jpg`) | `oep_wthr_png`, `pbuildings:1408`, `pbuildings:1170`, `wthr_floorplan_3.jpg` |
| South-West wing | SW-7 (nearest pavilion) | -16.0 | **plain / blank panel** (illegible at 21–25 px; occluded in `purdue_front.jpg`) | `oep_wthr_png`, `pbuildings:1408`, `pbuildings:1170`, `wthr_floorplan_3.jpg` |
| South pavilion W end bay | Pav-W | -11.6 | **BOYLE** | `purdue_front.jpg` |
| South pavilion E end bay | Pav-E | +12.7 | **BERZELIUS** | `purdue_front.jpg` |
| South-East wing (**7 cols**, ~3.17 m) | SE-1 (nearest pavilion) | +17.0 | **BUNSEN** | `purdue_front.jpg` |
| South-East wing | SE-2 | +20.1 | **CURIE** | `purdue_front.jpg` |
| South-East wing | SE-3 | +23.25 | **DALTON** | `purdue_front.jpg` |
| South-East wing | SE-4 | +26.6 | **FARADAY** | `maps_south_names_ludomir_2022.png` |
| South-East wing | SE-5 | +29.75 | **GIBBS** | `maps_south_names_ludomir_2022.png` |
| South-East wing | SE-6 | +32.9 | **PASTEUR** | `maps_south_names_ludomir_2022.png` |
| South-East wing | SE-7 (quoined SE corner bay) | +36.0 | **RAMSAY** | `maps_south_names_ludomir_2022.png` + `southeast_andrew_2019` |

### 3. Verified East (17 cols), NE (6 cols), NW (6 cols), West (19 cols), Vertical Belt Schedule, and Light-Court schedules (`RR10c`, `RR13a-f`)

- **East facade (`x ~ +38.5, y = -28.26..+31.13`, 17 columns total in `pbuildings:1411` & `wthr_floorplan_1..4.jpg`, `sources/east_door_1s02_and_east_facade_1411.jpg`):**
  - **South of Brown connector (`y = -28.26..+3.75`, 9 columns `E-1..E-9`):** brick corner + rusticated limestone pier + `E-1` SE corner bay (`y ~ -25.3`, Row D dark recessed panel; Rows C, B, A 6/6 windows) + rusticated pier + **4 bays (`E-2..E-5`, `y ~ -22.5, -19.3, -16.2, -13.0`) framed by 5 giant Ionic limestone pilasters** + northern rusticated pier + **4 punched brick bays (`E-6..E-9`, room `114`)**.
  - **Stair `1S02` East Grade Exit (`Col E-3`, 2nd pilastered bay from south, `y ~ -19.3 m`, `RR10c`/`RR13e`):** **At-grade double-leaf outswinging glazed door** (`~1.7 m` opening width; two outward swing arcs on `wthr_floorplan_1.jpg`; flush stone sill threshold onto concrete plaza with **zero exterior steps**), set in a classical moulded Indiana limestone surround with flat projecting horizontal limestone cornice hood (frieze inscribed **`CHEMISTRY`** in `pbuildings:1411`) right at/under the Row D belt course, flanked by **2 warm carriage wall lanterns** on the left and right limestone jambs (`maps_southeast_andrew_2019.png` + `pbuildings:1411`).
  - **At Brown connector (`y = +3.75..+20.31`, 5 columns `E-10..E-14`):** Floors 2–4 bridge spans over an open 1st-floor pedestrian breezeway; Floor 1 has **accessible double entrance doors at `E-10` (`y ~ +4.8 m`, `1H02`)** and **4 ground-floor windows (`E-11..E-14`, `y ~ +8..+19 m`, rooms `116B, 116D, 116F, 116H`)**.
  - **North of Brown connector (`y = +20.31..+31.13`, 3 columns `E-15..E-17`):** 3 punched brick bays ending at a **plain brick NE corner (no quoins)** (`pbuildings:1403`, `streetview_northeast_connection_2017.png`); Rows C, B, A are 6/6 windows, Row D has **3 solid grey infill panels** and **zero doors**.
- **NE block north face (`x = +17.34..+38.44, y ~ +31.0`, 6 columns):** Directly confirmed by `pbuildings:1403` (`1954-12-16`) + `wthr_floorplan_1..4.jpg`: **6 brick columns** (plain brick NE corner, no quoins) stepping back 6.1 m into the 11-column North recess; Rows C, B, A 6/6 windows, Row D grey panels, **0 doors**.
- **NW block north face (`x = -38.66..-17.67, y ~ +30.9`, 6 columns) & West facade (`x ~ -38.5, y = -28.26..+30.9`, 19 columns total, `RR13a-c`, `sources/rr12_rr13_west19_belts_281_proof.jpg`):**
  - **NW block north face:** 6 recessed vertical brick bays (plain brick NW corner, **no quoins**) with small dark rectangular brick vents centered under every Row A window and between Row C and Row B (`sergeev_1999_june_nw_west.jpg`).
  - **West facade (`19` columns North -> South across `sergeev_1999_june_nw_west.jpg`, `wthr_floorplan_1..3.jpg`, `oep_wthr_png`, and `pbuildings:1170` [whose left frame edge clips off the northernmost 5–6 brick columns]):**
    1. **Plain brick NW corner** (no limestone quoins; `sergeev_1999`, `sv_northwest_2017`);
    2. **14 punched brick window columns at `~2.77 m` pitch** (`y ~ +28.5 .. -8.0 m`): **Stair `1S05` grade double-leaf exit door** (`~0.77 m` leaves on `wthr_floorplan_1.jpg`) sits under the **7th brick column north of the pilasters (`8th from NW corner`, `y ~ +7.6 m`)**, with a moulded limestone surround and a **single central overdoor lantern sitting above the Row D belt course** (`z ~ +2.45..+3.05 m`). At Row D today (`sv_northwest_2017`, `oep_wthr_png`, `wthr_floorplan_1.jpg`), the northernmost 1–2 bays (`room 152`) carry opaque grey-taupe panels while the remaining brick bays south of `152` carry dark-tinted/dark-framed 6/6 windows (reading very dark charcoal in shade);
    3. **Plain rusticated limestone pier** (`y ~ -10.3 m`) + **4 Ionic-pilaster bays at `~3.1 m` pitch** (framed by **5 giant Ionic limestone pilasters**, `y ~ -12.6, -15.7, -18.85, -22.0 m`): `1st` pilaster bay from N has a Row B upper-sash louver; **`3rd` pilaster bay from N (`y ~ -18.85 m`, Stair `1S06`)** has a **recessed modern flush grey metal double door** inside the original limestone portal surround/hood (`wthr_floorplan_1.jpg` double-door arcs + `oep_wthr_png` + `pbuildings:1170`);
    4. **Rusticated limestone pier** + **1 SW corner bay (`y ~ -25.3 m`)** treated like the pilaster bays + **rusticated limestone pier + narrow brick SW corner**.
- **Measured vertical belt & window schedule (`pbuildings:1170` 30.8 px/m + `pbuildings:1408` 26.5 px/m, grade `-0.60 m` to eave `+14.90 m`, `RR13f`, `sources/rr12_rr13_west19_belts_281_proof.jpg`):**
  - Limestone base plinth / water table: `-0.60 .. -0.07 m` (`~0.53 m`); Row D opening: `-0.07 .. +1.67 m`.
  - **Row D moulded limestone belt course:** **`+1.86 .. +2.35 m`** (`~0.49 m` tall).
  - **Exposed red-brick band between Row D belt top and Row C sills:** **`+2.35 .. +3.25 m` (`~0.90 m` = 12–13 brick courses!)**, housing the rectangular brick vents (`z ~ +2.65..+2.90 m`) and the **`1S05` / `1S06` central overdoor lanterns (`z ~ +2.45..+3.05 m`)** cleanly below Row C stone sills (`+3.25..+3.38 m`).
  - Row C window: `+3.38 .. +5.70 m`; spandrel / brick vent: `+5.70 .. +7.34 m`; Row B window: `+7.34 .. +9.72 m`; main entablature limestone belt: `+10.25 .. +11.10 m`; Row A window: `+11.37 .. +13.37 m`; upper limestone frieze + patinated copper cornice: `+13.70 .. +14.90 m` (copper `+14.19 .. +14.90 m`).
- **Light courts and WTHR 200 well (`wthr_floorplan_2..5.jpg` + `aerial_esri_z20_plain.jpg` + `jwmcq_wthr104_wthr320_sheet.jpg`):**
  - **West court (`x -26.5..-14.0, y -17.0..-3.3`, roof `3.3 m` over `WTHR 160 & 172`):** Pale buff court brick; **North wall = 4 windows/floor (Floors 2–5)**; **West wall = 4 windows/floor (Floors 2–5)**; **South wall = 4 windows/floor (Floors 2–5)**; **East wall = 1 window/floor at Stair `S2` (`y ~ -14.5`, Floors 2–5)** and blank along shaft `262B`.
  - **East court (`x +14.0..+26.6, y -17.0..-3.3`, roof `3.5 m` over `WTHR 104`):** Pale buff court brick; **North wall = 6 windows/floor on Floors 2–4** (`WTHR 221/320/420`, confirmed by 6/6 court windows in `jwmcq_wthr104_wthr320_sheet.jpg`) and **0 on Floor 5**; **East wall = 4 windows/floor on Floors 2–4, 2 on Floor 5**; **South wall = 4 windows/floor on Floors 2–5**; **West wall = 0 windows (blank)**.
  - **East court raised monitor (`x ~ 18.5..22.5, y ~ -11.0..-7.5, z = 3.5..5.2 m`):** **Opaque membrane/sheet-metal curbed plenum box (NOT a glass laylight/skylight)**. `wthr_floorplan_1.jpg` shows tornado-shelter lecture room **`WTHR 104`** directly below, and J.W. McQuiston's 2015 renovation photos/section (`jwmcq_wthr104_wthr320_sheet.jpg`) show a **solid stepped acoustic-tile ceiling cloud with linear LED fixtures** inside that raised volume and zero daylight openings.
  - **WTHR 200 central well (`x -9.5..+9.5, y -16.6..+5.3`, above `11.3 m` hall roof, Floors 4 & 5 only):** **Floor 4:** 5 north, 5 south, 2 west (`y ~ -1..+4`), 2 east (`y ~ -1..+4`) windows. **Floor 5:** 3 north, 5 south (rooms `501..505`), 0 west, 0 east windows.
  - **Roof penthouses & exhaust stacks:** LiDAR + Esri z20 show the main NE mechanical penthouse (`x 13..18, y 12..16, z ~ 22.0 m`), two stair/elevator overruns flanking the south end of WTHR 200 (`x -14..-9.5` and `x 9.5..14.5, y -16.6..-11, z ~ 20–21 m`), and linear silver exhaust-stack clusters over the north (`y 18..25`) and south (`y -20..-17`) lab ranges (`sergeev_1999_june_nw_west.jpg`).

### 4. Daylight material and colour calibration (Gap 10 / Request 7)

Sampled across four daylight sources (`sources/color_calibration_samples.jpg`; uncalibrated photographic sRGB medians, not spectrophotometer measurements):

- **Red-brown brick:** In neutral frontal September 2022 daylight (`maps_south_names_ludomir_2022.png`) and OEP daylight (`oep_wthr_png`), composite pier median (including pale mortar) is `sRGB (139–144, 109–113, 95–98)` (`linear ~0.27, 0.16, 0.12`), and mortar-excluded brick faces sit around `sRGB (135–145, 95–106, 82–92)` (`purdue_front.jpg` is stop-down underexposed to protect bright clouds, giving `sRGB 91, 60, 56`). A procedural base brick around **`sRGB (125–138, 72–88, 60–74)`** (`slightly warmer/brighter than (115, 45, 35)`) with darker header bricks and pale buff mortar reproduces neutral daylight renders without turning dark maroon in shade.
- **Indiana limestone:** Neutral/sunlit `sRGB (194–231, 189–223, 183–203)` (`warm cream-buff`).
- **Perimeter clay roof tile:** Sunlit terracotta red-orange `sRGB (178–215, 115–145, 95–122)` (`sergeev_1999_june_nw_west.jpg`, `oep_wthr_png`).
- **Cornice material & colour:** Confirmed **patinated sheet copper (verdigris)** with dentil course over the limestone frieze (`purdue_front.jpg`, `optics_exterior`, `sergeev_1999_june_nw_west.jpg`): mottled blue-green copper carbonate patina `sRGB (60–99, 78–128, 74–127)` over dark oxidized bronze-brown copper recesses `sRGB (48–66, 55–70, 52–65)`, **not** uniform flat paint.
