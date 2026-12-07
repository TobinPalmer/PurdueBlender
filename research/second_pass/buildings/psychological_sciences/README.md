# Psychological Sciences Building — exterior research

**Queue rank:** 24 · **stable ID:** `psychological_sciences` · **model owner:** Unassigned
**Asset:** `modular/buildings/psychological_sciences.blend`
**Pass status:** Focused exterior research saved with substantial face, opening, connection, roof, and height gaps; no modeling or model-readiness claim. **Second pass (2026-12-07, Rossen, exterior-only):** new registered sources, LiDAR heights and an opening schedule are at the end of this file; they supersede the V2-based facade notes.

## Identity, levels, and Peirce Hall connection

Purdue identifies this as Psychological Sciences (PSYC), 703 3rd Street. The Purdue Archives subject record says the building was constructed from 1978 to 1983 and connected to the north end of Peirce Hall. A Purdue timeline places completion in 1980. The records overlap on the construction period but differ on the completion milestone; the specific opening/occupancy date remains unconfirmed.

The current Purdue Office of Emergency Preparedness plan (revision 2026-04-06) calls PSYC **four stories plus a basement**. It says the first floor has two wings, floors two and three are one wing, and the fourth floor is a locked animal-research facility. There are two stairwells, one east and one central; the eastern one has a fire chimney at its top. Fire doors connect to Peirce Hall on floors two and three. This is the strongest current level/connection description found in this pass.

Cached and newly queried Purdue GIS FID 239 both list `NUM_LEVELS=5` and `CountOfFLO=5`. Those counts are consistent with the OEP description if the basement is counted as a level. The existing detailed asset instead contains five modeled above-grade levels; that extra above-grade floor is not supported by the current OEP plan and should be resolved before a later modeling revision. The GIS floorplan attribute points to an inaccessible campus `G:\GIS\web_pages\html_pages\PSYC.html` file. No publicly viewable as-built floor/elevation plan was found.

## Current footprint and dimensional conflicts

The live Purdue GIS query retrieved 2026-10-30 returns FID 239, `BLDG_ABBR=PSYC`, occupied primary layer, and the address above. Its closed WGS84 polygon has 37 entries including the closing coordinate. Under the project’s documented local campus transform it spans approximately **77.72 m east–west by 48.69 m north–south**, with a ring area of **2,161.16 m²** and perimeter **265.13 m**. These are computations from the cached/live coordinate ring, not surveyed wall dimensions.

The same record reports `Shape__Area=3,735.78` and `Shape__Length=348.44`, labelled esri metres in the service metadata. Those stored summary fields differ materially from measurements of the coordinate ring under the project transform (about 73% larger area and 31% longer perimeter); the summary measurement basis is unresolved. Retain both raw and calculated values. The complete live feature is retained at `sources/live_feature_239_2026-10-30.geojson`; the earlier asset-audit copy is `audit/new_psyc/raw_feature_239.geojson`.

The source-massing bounds in `modular/manifest.json` match the transformed GIS polygon bounds. The active detailed asset’s manifest bounds extend about **2.6 m south** and about **0.3 m beyond the ring at the other three outer bounds**. Those differences may include modeled projections, but the audit did not register the detailed walls to the footprint or establish which projections exist on the real building. Preserve this as a discrepancy; the source model is not exterior evidence.

The GIS row has `Extrution=26` and level-elevation fields including `F02=9.3`, `F03=26.2`, and `R=36.7`, while `F01`, `F04`, and `F05` are zero. The snapshot does not establish units, vertical datum, or the meaning of incomplete fields. The previous asset used an inherited 15 m shell estimate and reaches 16.09 m with roof equipment. Neither height is independently surveyed. Do not infer floor-to-floor or roof elevations from these values without resolving the field semantics.

## Inspected exterior evidence

The following source IDs are stable in [`sources/second_pass_source_register.json`](sources/second_pass_source_register.json). Original photos are retained at full supplied resolution with EXIF and SHA-256 records.

| View ID / source | Observations supported | Limits |
| --- | --- | --- |
| **PSYC-V1** — Mickrine, Wikimedia Commons, “Psychological Sciences Building Door,” captured 2014-04-01 16:25:52 (iPhone 4S) | Close exterior glazing with large white applied building lettering; dark/reddish brick appears beside it. | Tight reflection-heavy image; it does not clearly resolve the leaf/frame, recess depth, threshold, canopy, or wall-to-door joint. Camera position/bearing and GPS are absent. The “Door” filename alone is not evidence of the complete entrance assembly. |
| **PSYC-V2** — Mickrine, Wikimedia Commons, “Purdue Psychological Sciences Sign,” captured 2014-04-01 16:31:42 (iPhone 4S) | Building name is confirmed. An oblique corner view shows red/brown brick, pale projecting vertical frame/piers and horizontal bands, and repeated rectangular multi-light window groups across visible upper and lower wall zones. The building has multiple adjoining wall runs rather than one uninterrupted flat front. | Freestanding sign blocks part of the facade; trees and perspective hide lower/window runs. Photo bearing is unregistered and no GPS is present; do not label these as north/east/south/west. Counts, frame depth, material identity and dimensions cannot be read reliably. EXIF orientation rotates the original portrait file for display. |
| **PSYC-ORT-1** — Esri World Imagery, north-up extract, `sources/current_world_imagery.jpg` | Confirms the stepped/winged plan, several low-slope-looking roof areas, a raised central roof zone and visible rooftop equipment. It helps distinguish the PSYC ring from adjoining campus roofs and contextualizes the Peirce Hall interface. | Service imagery capture date is not exposed. Aerial resolution, trees and shadows prevent current facade counts, exact roof equipment identification, roof-edge profile, heights or connector ownership. It is not a vertical survey. Extent and attribution are retained in the source register. |
| **PSYC-GIS-1** — live Purdue campus GIS FID 239, retrieved 2026-10-30 | Current official name/code, address, occupied-primary classification, polygon and five-level count. | Stored area/perimeter disagree with direct ring calculations; level units/vertical datum and the undocumented `PSYC.html` plan remain unresolved. |
| **PSYC-ARCH-1** — Purdue Archives and Special Collections records | The corporate history record supports 1978–1983 construction and north-end connection to Peirce. UA 62 photo finding aid lists a Psychology Building contact sheet (Box 90, folder 10, Aug 1980), another “view from new Psych building” set (folder 15, Mar 1981), and a Psychology Building set (folder 27, Sep 1982). A Purdue News Service photo index separately lists “New psychology Building” (MSP 19.004.084, June 1981, one photo). | These 1980–1982 contact sheets/negative records were not available as image files in this pass; they remain high-value archive retrieval leads, not inspected photos. The series PDF was search-indexed but returned 403 on direct open. |

### Partial facade schedule and construction brief

- **(Superseded 2026-12-07: the wall behind the sign is Peirce Hall, not PSYC. See "Second pass, 2026-12-07" below and D1.)** **Facade family visible in PSYC-V2, compass side unknown:** red/brown brick wall fields separated by pale projecting vertical piers/frames, with pale horizontal bands/sills and repeated rectangular multi-light window groups. The photograph establishes the vocabulary and layered relief, but the visible crop cannot support a full bay sequence or count. Do not apply a single count to all faces.
- **Window treatment:** visible openings are rectangular, vertically proportioned and divided into multiple lights; their exact sash/mullion pattern, reveal depth, floor-specific alignment and infilled/service exceptions are unresolved. The upper and lower runs are partly visible, but the image does not identify the story level because the full building is not shown in a registered elevation.
- **Entrance:** PSYC-V1 records lettering on exterior glazing, not a measured entrance. The prior audit’s recessed entrance/canopy wording is model-side interpretation until a view shows the whole opening and its relationship to steps, landings and facade bays.
- **Massing/connection:** GIS and PSYC-ORT-1 show a stepped, multi-wing footprint. The OEP page independently distinguishes two first-floor wings from one upper wing on floors two and three, and identifies two connection doors into Peirce on those levels. Determine the real connecting wall/bridge form, floor 4 interface, and ownership of shared walls before extending facade runs between assets.
- **Roof and stair heads:** overhead imagery shows several roof zones and equipment, but no measured roof plan or equipment schedule. OEP’s east stairwell/fire-chimney note is a source-backed feature to locate; the chimney’s shape, height, materials and visibility are not documented by the inspected images. East and central exterior stair doors/terminations are also unverified.
- **Materials:** brick and pale projecting trim are visible in PSYC-V2; “concrete” or stone identity and exact color remain unverified. The spring photo has hard daylight and bare-branch shadows; the doorway image is highly reflective. No calibrated color target or current finish specification was found.

## Gaps and conflicts to preserve

1. **All face/floor runs:** north, east, south and west are not registered to the 2014 photos; complete opening schedules, corner returns, louvers, basement openings and upper-floor exceptions remain unknown. Obtain a current orientation-registered walkaround with close, medium and distant views, including long-facade starts/ends.
2. **Peirce interface:** official records establish connection but not the bridge/door exterior geometry, floor-by-floor width, roof/facade ownership, or whether other connector segments exist. Obtain current corner/connector views and dimensioned records for both assets.
3. **Current vs historic condition:** all direct facade photos inspected date from 2014. Retrieve UA 62 box 90 folders 10, 15 and 27 and MSP 19.004.084, then compare to current views for construction completion and later changes.
4. **Roof/stairs:** no current roof plan or elevated oblique was inspected. Identify roof zones, eaves/parapets, raised mechanical screening, equipment, drainage, east stair fire chimney and central stair head. Determine heights from a surveyed elevation/point cloud with CRS, vertical datum and point-selection method.
5. **Level/height:** use the OEP’s four stories plus basement as current floor-count evidence. Reconcile it with GIS `NUM_LEVELS=5`, partial level fields and the asset’s five above-grade floors; obtain an as-built section/elevation before changing elevations.
6. **Footprint/detail bounds:** resolve stored GIS shape summaries versus its ring and overlay the detailed asset against the ring. Separate verified attached projections from modeled assumptions; preserve the approximately 2.6 m southward active-asset bound difference until sourced.
7. **Materials/detail:** verify brick bond/color, precast/stone trim identity, window/frame construction, entry glazing/lettering, sill/band profiles, roof membrane and service screens from current close-ups or project specifications.

## Sources consulted

- [Purdue Office of Emergency Preparedness — PSYC](https://www.purdue.edu/operations/emergency-preparedness/psyc/), revision 2026-04-06, retrieved 2026-10-30: four stories plus basement, wing-by-floor use, east and central stairwells, fire chimney, and Peirce connections on floors 2 and 3. Saved raw HTML: `sources/purdue_oep_psyc_2026.html`.
- [Purdue Archives — Psychological Sciences Building corporate record](https://archives.lib.purdue.edu/agents/corporate_entities/707), retrieved 2026-10-30: construction 1978–1983 and connection to the north end of Peirce Hall.
- [Purdue Historical Timeline](https://collections.lib.purdue.edu/timelines/puhistorical), Psychological Sciences Building listed as completed in 1980; milestone wording differs from the Archives construction span.
- [Purdue Archives — UA 62, Series 3 photo finding aid](https://archives.lib.purdue.edu/fa/UA62_Series3.pdf), search-indexed entries for Box 90 folders 10 (Aug 1980), 15 (Mar 1981), and 27 (Sep 1982); direct PDF open returned 403.
- [Purdue Archives — MSP19 News Service finding aid](https://archives.lib.purdue.edu/fa/MSP19_News_Service.pdf), search-indexed record `19.004.084`, “New psychology Building,” June 1981, one photo; image not inspected.
- [Mickrine — Psychological Sciences Building Door](https://commons.wikimedia.org/wiki/File:Psychological_Sciences_Building_Door.JPG), captured 2014-04-01 16:25:52; CC BY-SA 3.0. Original retained as `sources/psych_sciences_door_2014_original.jpg`.
- [Mickrine — Purdue Psychological Sciences Sign](https://commons.wikimedia.org/wiki/File:Purdue_Psychological_Sciences_Sign.JPG), captured 2014-04-01 16:31:42; CC BY-SA 3.0. Original retained as `sources/psych_sciences_sign_2014_original.jpg`.
- [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer), retrieved 2026-10-30; imagery capture date unknown. Attribution and exact extent are retained in `sources/current_world_imagery_provenance.json`.
- [Purdue BuildingShapes feature service](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0), live FID 239 query and earlier project snapshot; raw feature and measurement metadata retained as described above.
- Existing project context only: `audit/new_psyc/RESEARCH.md`, `QA_REPORT.md`, `evidence.json`, and `modular/manifest.json`. They identify past interpretations and asset bounds, not independent proof of real facade geometry.

## Research-only disposition

Focused exterior pass complete with major face, connector, opening, roof, and height gaps retained. No building geometry, master Blender file, placement, owner assignment, or grade was changed. The existing five-above-grade-level asset interpretation is specifically unverified against Purdue’s current four-stories-plus-basement record.


## Second pass, 2026-12-07 (Rossen next30, exterior-only): findings that supersede parts above

Exterior-only mode (batch brief section 1.6). Source ids are the ones in `audit/psychological_sciences/second_pass/reference_index.json`; reasoning on every conflict is in `audit/psychological_sciences/second_pass/discrepancy_checklist.md` (D1-D13) and source coverage per face in `coverage_matrix.md`.

### Superseded statements

- **PSYC-V2 "facade family" (Partial facade schedule, first bullet, and the V2 table row):** superseded. The red-brick wall with white multi-light punched windows behind the 2014 sign belongs to **Peirce Hall**, not PSYC. The same window family appears in the Purdue Events place photo of Peirce (PEIRCE-P1) and in the department's own `building1.jpg` (k7_001 / w006 / w027; the department offices were in Peirce). The sign stands by the PSYC/Peirce junction. V2 is kept only as identity evidence. See D1.
- **"No registered facade photos" / "all direct facade photos date from 2014":** superseded. The department web site (Wayback Machine captures 1997-2003) and the School of Liberal Arts site (1997 capture of a 1995 photo) carry five photo or drawing sources labelled as the Psychological Sciences Building (below).
- **Heights "not independently surveyed":** superseded by Indiana 3DEP LiDAR 2018 (below).

### New exterior evidence (all public; Wayback captures fetched 2026-12-07)

| Id | Source | What it shows | Face assignment |
| --- | --- | --- | --- |
| w004 (= w025, k7_002) | `psych.purdue.edu/gfx/Building2.jpg`, capture 2001-02-02, 400 px | Eye-level oblique: brick F1 with tall narrow slots, buff precast spandrel above with two bronze wall lanterns, full-height brick corner mass with recessed bands and a projecting pier, lower window row at the upper right. | North face, east part, from the NE (interpretation, D2) |
| w001 (= w022) | `psych.purdue.edu/Images/psychmap.gif`, capture 1999-01-25 | Two continuous window rows of alternating wide and narrow panes with light mullions in buff precast; plain brick 4th floor set back above, its west edge flush with the face's west corner. | North face, west part, from the north (interpretation, D3) |
| s7_001 (= w031, k7_003, k7_008) | `sla.purdue.edu/images/psych.gif`, capture 1997-05-04 (1995 QuickTake) | Long low 1-storey west wing with a light fascia band; tall plain red-brick walls of the main block and stem behind it. | From the WSW (interpretation, D6) |
| k7_005 | `psych.purdue.edu/images/psycbldg.jpg`, capture 1997-07-08 (cartoon drawing) | North elevation: brick NE mass with two small windows, two window rows, two lanterns, brick base with doors, 1-storey wing continuing west. | North elevation (drawing, schematic) |
| k7_006 | `psych.purdue.edu/Clinical/buildfr.jpg`, capture 2003-01-27, 200 x 152 px | Two-row buff precast elevation behind parked cars. | Probably the north face from Third Street (interpretation) |
| LIDAR-2018 | Indiana 3DEP LiDAR 2018, tile in2018_29951885_12 | Roof heights per wing (below). | All roofs |
| OSM | OpenStreetMap entrance nodes | North main door at x = -8.0; NE door on the NE corner east face; east faces of both stem vestibules. | Entrances (D8) |

Rejected as PSYC evidence: PSYC-V2's background, PEIRCE-P1, k7_001 / w006 / w027 and w036 (Peirce Hall, D1).

### Heights (LiDAR 2018, ground z0 = 189.80 m; measured, about +-0.2 m)

| Part | Deck | Parapet / coping |
| --- | ---: | ---: |
| West wing (1 storey) | 4.4 m | about 4.95 m |
| SW bump | about 4.8 m | 5.3-5.4 m |
| Main block + stem (3 storeys) | 12.6 m | 13.0-13.3 m |
| NE strip (brick stair / mechanical mass) | about 16.0 m | about 16.4 m |
| 4th floor (animal facility, set back) | 17.0 m | 17.4-17.9 m |
| Penthouse | about 20.0-20.3 m | n/a |
| Stem vestibules | 3.3-3.5 m | n/a |

The storey count (D7) follows the OEP page: 4 storeys + basement (GIS NUM_LEVELS = 5 counts the basement). The first-pass asset's five above-grade levels are not used for the exterior.

### Opening schedule per face and floor (r01 model; M = measured or counted from evidence, E = estimate)

Module sizes (E, from w004 / w001 perspective scaling, about +-15 %): F1 slots 0.6 x 2.3 m, sill 1.25 m, 3.15 m nominal spacing. Window rows 1.55 m tall with sills at 6.1 m and 9.6 m. Each row is one wide pane (1.88 m), then repeated [mullion 0.17, narrow 0.58, mullion 0.17, wide 1.88] (2.8 m module). F2 floor line / top of brick 4.06 m (E, from w004 and the LiDAR deck).

| Face | F1 (brick) | F2 / F3 (precast) | Above | Status |
| --- | --- | --- | --- | --- |
| Main block north (43 m) | 12 slots (14 module positions, 2 skipped at the main door); main door 3.6 x 3.0 m with stone surround at x = -8.0 | 2 rows, each 15 wide + 14 narrow panes; solid spandrel 4.06-6.1 m; 2 bronze lanterns | Brick 4th floor set back | Vocabulary M (w004, w001, k7_005); counts and sizes E |
| NE corner pier + NE corner east face | Brick, recessed bands every 1.354 m; NE door 1.5 x 2.55 m | Brick, banded | to coping | M (w004 vocabulary); door size E |
| NE strip (16 m) | 5 slots (2 N, 2 E, 1 S) | 2 small windows on the north face (k7_005) | Brick parapet | Small windows M (cartoon); slots E |
| Main block east (19.9 m) | 7 slots | 2 rows, each 7 wide + 6 narrow | Brick 4th floor (set back) | E (north-face vocabulary, D5) |
| Main block south (39.3 m, courtyard side) | 13 slots | 2 rows, each 14 wide + 13 narrow | Brick 4th floor | E (D5) |
| Main block west, above the west wing | n/a (west wing in front) | Brick, windowless | Brick 4th floor | Interpretation (s7_001, D6) |
| Stem east (3 runs) | 4 slots | 2 rows: 5 + 1 + 3 panes per row | n/a | E (D5) |
| Stem west | 3 slots | Brick, windowless | n/a | Low confidence (D6) |
| West wing (1 storey) | 21 slots (7 W, 7 N, 6 S, 1 S2); light precast fascia 0.7 m | n/a | n/a | Fascia M (s7_001); slots E |
| SW bump | 4 slots; fascia 0.7 m | n/a | n/a | E |
| Stem vestibules (E and W) | Dark bronze storefront 3.0 x 2.75 m each (PSYC-V1 colour) | n/a | n/a | Positions M (OSM); sizes E |

Rooftop equipment (E, from LiDAR high points): stem exhaust unit to 16.2 m, stem air handler to 14.0 m, a 4th-floor unit to 18.4 m, a north duct to 13.3 m and two small exhaust fans to 13.6 m.

### Materials and colours (photo medians, sRGB -> linear; approximate, D10)

- Precast: w004 (184,166,119)-(190,165,136), w001 spandrel (180,156,135); model linear (0.50, 0.37, 0.26), stack-bond panels with fine joints.
- Brick: w001 4th floor (122,87,85), PSYC-V1 dark red-brown; model linear (0.22, 0.075, 0.05), modular brick with buff-grey mortar.
- Mullions: w001 (224,220,212); model linear (0.62, 0.60, 0.55). Storefronts and lanterns: dark bronze.

### Remaining gaps (exterior)

1. East, south and stem-east faces have no registered photograph; they use the north-face vocabulary (D5).
2. Every count and size is scaled from low-resolution 1995-2003 photos (400 px at best); no current close-up walkaround is available under the evidence rules.
3. The east-stair fire chimney (OEP) and the Peirce connector geometry are not identified in any photo or in the LiDAR (D12).
4. The 1980-1982 archive contact sheets (UA 62 box 90; MSP 19.004.084) are still not available as images.
