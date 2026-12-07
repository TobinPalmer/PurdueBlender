# Richard & Patricia Lawson Computer Science Building — exterior research

**Second-pass queue rank:** 26 · **stable asset ID:** `lawson_hall` · **assigned owner:** Rossen
**Address:** 305 N University Street, West Lafayette, Indiana
**Official footprint:** Purdue GIS BuildingShapesZip4, FID 59 (`LWSN`)
**Reference condition:** completed building, using the 2023–2024 photo record and 2023-02-11 aerial source where available.
**Research status:** Prepared with substantial face, opening, level, roof and measured-elevation gaps. This is a provisional research package, not a claim of build readiness.

## 1. Identity, date and footprint

The current Purdue GIS feature names the building “Richard & Patricia Lawson Computer Science Building,” gives address 305 N University Street, owner PURDUE, and reports `BUILT=2004-09-01` and `OCCUPIED=2006-07-04` after converting its Unix-millisecond values to UTC dates. Purdue Computer Science’s March 17, 2006 construction update says the exterior was substantially complete except for trim, forecasts final completion for June 25, 2006, move-in during summer and fall classes in Lawson; Purdue’s dedication record places the ceremony on September 15, 2006. The differing date fields describe different project milestones and are not treated as contradictory completion dates. The GIS `BUILT` date is not independently defined as groundbreaking, construction start or completion.

FID 59 was queried live on 2026-10-30 and saved in `sources/live_feature_59_2026-10-30.json`. Its 54-vertex ring reprojects from Web Mercator to NAD83 / UTM zone 16N (EPSG:26916) as a ground plan polygon of approximately **32.49 m east–west by 84.77 m north–south**, **2,388.68 m²** area and **234.07 m** perimeter. Those are calculations from the current GIS ring, rounded to centimetres; they describe the plan footprint, not gross floor area or surveyed wall face. A comparison with the cached project snapshot in `sources/purdue_footprint.json` found effectively identical boundaries (IoU 0.9999999997; maximum boundary difference about 9 nanometres after reprojection), so the old location crosswalk is geometrically consistent. Raw GIS `Shape__Area=4129.9765625` and `Shape__Length=308.0528632` are Web Mercator planar aggregates and do not equal the ground-area/perimeter calculations; use the ring with a ground CRS for layout.

The north-up footprint and all three plans establish a long north–south bar with a broad curved eastern Commons frontage, a stepped/angled southern entrance zone, and a western/northwestern service and classroom/office wing. The principal public entrance occupies the southeast/south end; plan labels identify the eastern curved interior as Commons and show the south/southeast vestibule. The 2023 oblique and 2024 entrance photograph are compatible with this orientation, but their exact camera locations and bearings were not published. The aerial’s viewing/CRS extent is saved in `sources/aerial_export_wide.json`; its export is north-up. Adjacent roads and neighboring campus buildings fall outside FID 59. A footprint-neighbour query found no other saved Purdue footprint within 20 m; this says nothing about above-grade canopy, shared campus paving, utilities or undocumented connectors.

## 2. Walk-around evidence and viewpoint register

The complete perimeter has not been photographed in a registered current walk-around. The following are distinct inspected views; no dimensions or camera position are inferred from perspective alone.

| View ID | Face / position | What it supports | Date / capture metadata | Limits |
| --- | --- | --- | --- | --- |
| `W23-COMMONS` | Elevated oblique from across the south/east corner; exact position, camera height and azimuth unknown | Entrance/Commons corner, sign band, glazing, curved frontage, brick wing, projecting glazed bay, steps/rails | 2023-02-26; Moon motif; 4032×3024 original; CC BY-SA 4.0. Retained unmodified at `sources/lawson_2023_commons_CC_BY_SA.jpg` | Trees and plaza obscure lower façade; perspective and distance prevent reliable counts or dimensions; rear/north face absent |
| `W24-ENTRY` | Near, frontal oblique toward entrance; camera position and bearing unknown | Pale curved entry fascia, raised name lettering, canopy, glazed entry doors, lower storefront, steps, metal rails and side ramp; adjacent brick/glass corner | Purdue College of Science 2024 article; exact photo capture date, author and pixel dimensions are not stated in the retained page | Entrance detail only; no measurement; current material specification cannot be identified from color |
| `W06-CONSTRUCTION` | Street-level oblique, southwest/southeast entry corner visible; exact bearing unknown | Building’s near-completion massing, brick and light entrance expression, principal entry | Purdue CS article dated 2006-03-17; image is historical construction-period record | Construction-era and perspective view; only one side/corner, trim incomplete by article text |
| `W06-DEDICATION` | Elevated distant oblique; exact position/bearing unknown | Completed overall silhouette, main entry, broad light/dark and brick masses | Purdue CS dedication page; 2006, exact capture date unknown | Trees and low resolution occlude lower openings; no metric elevation |
| `W18-WEST-LEAD` | Search-result described as a view of the building on Purdue’s western campus edge | Potential west-side context | Tim_1522, Flickr entry states photo taken 2018-04-27 and uploaded 2020-02-01 | Image fetch timed out and was not inspected or retained; **lead only**, no visual claim taken from it |
| `A23-OVERHEAD` | North-up vertical imagery export | Roof/massing, relative wing widths, roof discontinuities and relation to street/plaza | Esri World Imagery citation-layer point result dates the source image to 2023-02-11; source Indiana GIO Imagery, source resolution 0.0762 m, stated source accuracy 0.15 m. Local export is resampled at about 0.244 m/pixel over a 292.48 m Web Mercator square | Resolution/accuracy belong to imagery source metadata, not the resampled export; shadows, parapets and roof coverings confound height/material interpretation |
| `P1`, `P2`, `P3` | North-up plans, no camera viewpoint | Exterior outline and plan-level perimeter/window marks for Levels 1–3; space/terrace positions | Purdue CS plan PDFs; undated in the documents, each has a compass and 0–32 ft graphical scale | Plans are drawings, not as-built elevations; image registration is approximate and upper-plan outer strokes differ locally from GIS by as much as 0.725 m on Level 2 and 0.670 m on Level 3 |

The 2023 Commons photo is the only newly retained street-level photo because its license permits redistribution. It is unmodified, attributed to Moon motif and kept under CC BY-SA 4.0. Purdue/CS historical and 2024 photographs remain referenced by source URL and in the earlier audit’s local evidence; they are not duplicated here because no redistribution license was found. Their source copy, if used from the audit folder, should remain subject to those terms.

## 3. Face and level opening schedule

Orientation follows the compass on `P1`–`P3`; plan north is page-up. Starting corner for each long side is the northwest corner and travel is southward. “Plan marks” means repeated exterior-frame/window indications visible on the plan perimeter; it is not a verified installed-opening count. The PDFs are retained under `sources/plans/`, and previously registered raster review images remain in `audit/batch2_lawson/plan*.png`.

| Face / level | Evidence-linked sequence and opening organization | Confidence / coverage |
| --- | --- | --- |
| **North end, L1** | `P1` shows a nearly straight north end wall between the long side elevations, with several narrow exterior-frame marks along the top edge. | Drawing indication only; exact count and installed type not field-verified. No north-end photo. |
| **North end, L2** | `P2` likewise shows a straight end and repeated perimeter marks. | No current exterior view; exact opening count/type unknown. |
| **North end, L3** | `P3` shows a straight end with a short run of marks and the northeast stair/core condition inside. | No current exterior view; exact opening count/type unknown. |
| **West long face, L1** | `P1` depicts a long, mostly straight edge interrupted by plan offsets at the mid-west projection and southern stair/entry zone. Exterior marks repeat along the office/classroom run; no reliable as-built bay total can be read at this scale. `W18-WEST-LEAD` was not inspected. | Partial plan only; current wall, recesses and openings are unverified. No registered west view. |
| **West long face, L2** | `P2` has a long straight perimeter, a western mid-length projection/core and a stepped southern end. Repeated perimeter marks correspond to the long office/research run. | Approximate plan pattern; not a dimensioned elevation or exact count. No current west photo. |
| **West long face, L3** | `P3` shows a long perimeter with the west stair projection and a stepped southern section adjoining Tolonga Terrace. Repeated exterior marks appear along the straight north/middle portions. | Approximate plan pattern; lower/southern run differs from L1/L2. No current west photo. |
| **East long face, L1** | `P1` transitions from a comparatively straight northern segment into the broad convex/curved Commons wall at the south. Short repeated marks follow the curved edge. `W23-COMMONS` and `W24-ENTRY` visually confirm substantial glazing at the entrance/Commons corner, but foliage and oblique view hide much of the run. | Curved plan geometry and partial visual glazing are supported; count, mullion rhythm, head/sill heights and concealed northern bays unknown. |
| **East long face, L2** | `P2` shows the same long east edge and bowed Commons side; marks follow the straight segment and curve. | Plan pattern only; no separate east elevation. |
| **East long face, L3** | `P3` shows the bowed Commons edge and a southern angled return beside Tolonga Terrace. Perimeter marks are interrupted/changed by that terrace edge. | Plan pattern only; no verified balustrade, glazing transition or upper-level window layout. |
| **South entrance / angled end, L1** | `P1` locates a curved/rounded projecting vestibule and adjoining diagonal/stepped walls at the southeast. `W23-COMMONS` and `W24-ENTRY` show a glazed entrance below a projecting light-colored band, with broad approach steps, several metal rail runs and an accessible side ramp. | Strong location and feature presence; no verified bay count, door leaf dimensions, fascia section, stair rise/run or rail profile. |
| **South entrance / angled end, L2** | `P2` has an angled/stepped perimeter and projecting round plan corner in the southeast; plan rooms abut this perimeter. | Drawing only. No matched L2 façade view or height datum. |
| **South entrance / terrace, L3** | `P3` labels **Tolonga Terrace** at the southeast, bounded by a diagonal outer edge and curved south segment. Purdue CS building-hours page also identifies a third-floor terrace/balcony. | Terrace location corroborated; guard/rail, canopy, soffit and exact open-versus-glazed perimeter are not measured. |
| **Other/service-facing segments, L1–L3** | `P1`–`P3` indicate repeated perimeter marks around the west and north runs and notches/projections at stair/core and service zones. No inspected view establishes which openings are blank, louvered, doors or infilled on the obscured faces. | Unknown bay-by-bay condition; do not mirror the better-seen corner. |
| **L4–L5 / below-grade** | No Level 4, Level 5, basement plan or complete elevation/section was found in the sources reviewed. The GIS reports five levels but does not say how those levels relate to above-grade floors or levels in the department plans. | No opening schedule or floor height evidence. Unknown. |

An exact facade schedule is therefore incomplete on every face. Plan perimeter marks supply a reproducible layout index for later work but lack the line-weight, scale and as-built confirmation needed to assert window totals. Do not infer symmetry across the west/east sides, repeat a first-floor pattern onto Levels 4–5, or fill obscured runs from the current asset.

## 4. Facade families, entrances and material observations

**Long brick wing.** `W23-COMMONS`, `W06-CONSTRUCTION` and the completed-building view show red to brown masonry across the long wing. The wing has many repeated smaller punched openings, plus at least one high-level projecting multi-panel glazed bay visible in the 2023 corner view. Some vertical glazing at the corner is taller than the punched-window groups. The sources do not establish brick bond, exact brick/module dimensions, lintel/sill composition, opening cadence for the hidden elevations, or whether all high-level glazing is continuous between floors. Treat brick as a visual family, not a verified product/specification.

**Curved Commons and entrance corner.** A broad light tan/pale gray curved fascia or canopy carries raised “Lawson Computer Science Building” lettering in `W23-COMMONS`; the 2024 Purdue entrance photograph gives a closer view of the same projecting band and entry. Beneath is a glazed entrance/storefront zone with dark metal-looking frames. The images show paired entry doors, a large transom/storefront area, broad stairs, metal handrails and a side accessible ramp. The curved east Commons volume has extensive glazing in the 2023 view, though vegetation masks the lower facade and reflections mask interior/window divisions. Geometry needing depth includes the projecting curved fascia/canopy, rounded/angled vestibule, changes between brick and glazed corner, stepped approach and rail/ramp. Neither photo is a measured detail.

**Visible color/material map (photographic).** The long wing reads as red-brown brick; the entry band reads as pale tan/light stone or precast; frames read dark gray/black; glazing appears blue-gray with sky/tree reflections; railings appear metallic silver. These are appearance observations under differing daylight, not calibrated color values or confirmed material specifications. It is unresolved whether the entry band is limestone, precast concrete, architectural cast stone or a combination. Roof appears predominantly dark flat roofing in the aerial, with a lighter raised/service strip. Aerial color is not sufficient to identify membrane, metal, ballast or equipment material.

No source reviewed establishes installed window product, tint, frit, mullion dimensions, masonry bond/joint color, stone/precast specification, roof membrane, repair history, or current facade condition. The public sources support a family-level description only.

## 5. Roof, levels and dimensional constraints

The 2023-02-11 aerial (`A23-OVERHEAD`) shows a north–south main roof plate with a broad dark roof, a lighter central raised/covered strip and several stepped regions, including the southern entrance/terrace edge. The L3 plan places Tolonga Terrace at the southeast. The imagery does not reveal parapet height, slope, roof membrane, mechanical units concealed by the light strip, drainage, or exact roof-to-facade setbacks. The saved aerial crop is north-up and georeferenced by the export metadata; it is a resampled visualization, not a roof survey.

The Indiana Statewide 3DEP LiDAR tile `in2018_29951885_12` was acquired 2018-04-20. The source tile is COPC/LAZ, horizontal CRS NAD83(HARN) / Indiana West (US survey foot), vertical NAVD88 height using Geoid12B (US survey foot). Source metadata and acquisition-index record are retained. A 82,657-byte clip contains 12,465 returns from the live FID 59 bounding rectangle; 10,897 lie within the footprint polygon. It was made with a COPC bounding-box query followed by exact-ring point-in-polygon filtering for statistics. After eroding the ring by 1 m, 10,256 unclassified Class 1 returns remain. Relative to nearby Class 2 ground returns, Class 1 height-difference percentiles are p05 5.32 m, p25 14.77 m, p50 14.83 m, p75 18.43 m and p95 18.58 m. The broad, separated upper clusters indicate multiple roof/top-return levels, but **Class 1 includes façade, trees and other unclassified returns** and the low-density scan, occlusion, footprint erosion and ground baseline affect those values. These are screening indicators, not surveyed roof/eave/penthouse elevations. They do not validate the existing asset’s approximately 19 m maximum Z.

GIS `NUM_LEVELS=5`, `CountOfFLO=5`, `Elevation=621`, `Extrution=48`, `F01=32`, `F02=47.3`, `M="15.3"` and `R=62.6` are retained verbatim in the live source. Layer metadata provides field names and data types but no definitions, units, vertical datum, or calculation method for these fields. Do not interpret `Extrution=48` as feet/metres or `Elevation=621` as a roof/eave height. The L1/L2/L3 plans are north-up and graphically scaled 0–32 ft; their prior audit registration used matched corners and reports ~0.3 m raster-pick uncertainty. L2/L3 outer-line comparisons against GIS have local maxima ~0.725/~0.670 m, respectively. This constrains approximate plan placement only. No floor-to-floor heights, facade elevations, roof section, verified penthouse dimensions, mechanical schedule, or Level 4/5/basement sheets were located.

## 6. Construction brief for a future research/model phase

Preserve the current FID 59 plan footprint and its north–south orientation. Organize the primary mass as a long, mostly rectilinear brick office/teaching wing joined to a glazed, curved east-side Commons and a southeast entry/vestibule composition. Keep the south end’s angled/stepped plan, projected round vestibule, Tolonga Terrace zone at Level 3, and the north/south plan irregularities; do not simplify the building into a symmetric bar. Visually distinct treatment includes repeated small punched windows in brick, tall glazed corner/Commons zones, a projecting multi-panel high-level bay, and the light curved entrance name fascia over the doors. Steps, rails and accessible ramp are supported visually but their profiles and dimensions are unknown.

For a future builder, use the official plans only for approximate plan organization at Levels 1–3; use the 2023 overhead for roof plan and mass setbacks; use the licensed 2023 photo for the southeast corner and the official 2024 image for the entrance appearance. Treat both 2006 photographs as phase/context records. Do not copy the existing model’s heights, window cadence, roof equipment, or material parameters as evidence. Any geometry beyond the footprint, the three published plans, and the observed southeast corner needs additional registered current imagery or measured drawings.

### Existing asset/audit discrepancy checklist

- Prior independent review R8 reports the asset perimeter closely aligned to FID 59, but that is an XY fit only and does not validate any above-grade wall, facade opening, height or roof surface.
- Asset maximum Z is reported as 19.0 m; LiDAR’s high return cluster is compatible in rough scale but is not a roof survey and cannot confirm that value.
- GIS five-level fields coexist with only three available department plan sheets. Level count and floor naming/elevation remain unresolved.
- R8’s curved Commons, windows, south entry, fascia, doors, stairs and rails were acknowledged as schematic/visual approximations. This research confirms presence and approximate placement of those features, not model dimensions.
- The R8 roof notch aligns approximately with the plan-labeled third-floor terrace, but no guard, parapet, elevation or terrace-floor detail was measured.
- GIS ring edge fit, old shape area/length fields, plan raster envelope offsets, upper-level heights and roof equipment remain distinct evidence questions.

## 7. Source register and retained files

Stable view/source IDs above map to `sources/source_register.json`, which records provider, original URL, source/capture versus retrieval dates, CRS/resolution where applicable, license, limitations, local retained files and SHA-256 hashes. `sources/plans/` contains unmodified Purdue CS PDFs for L1–L3. The licensed Commons photograph is retained unmodified with attribution. Purdue-owned historical/2024 photos are linked and described but not redistributed in this dossier. Live GIS, imagery citation response, aerial export metadata and LiDAR tile metadata/summary accompany their data. The older audit contains additional renders, overlays and inspection logs; those are explicitly reviews of a prior asset, not independent evidence of real-building geometry.

## 8. Gap and conflict register

| Gap / conflict (face or level) | Why current evidence is insufficient / work already tried | Evidence that would resolve it | Effect on accurate exterior |
| --- | --- | --- | --- |
| Current registered north elevation and north corners | No inspected north-facing street photo; aerial only captures roof; plan gives outline | Current camera-positioned ground photos or survey from both north corners, including close/medium/far views | Leaves a full end facade, corner returns, openings and material transitions unverified |
| Current full west elevation, offsets and service openings | West-side Flickr result is inaccessible/uninspected; L1–L3 plans are plan-only | Registered west walk-through plus oblique views at each projection; labeled service door/louver detail | Long face and potentially blank/service bays cannot be scheduled |
| Current full east elevation and Commons glazing | 2023 photo is one tree-obscured oblique; plans show curved outline only | Side-on views down east frontage at several distances, with date and camera coordinates; close mullion detail | Curved glazed mass, frame rhythm and ground-to-upper transitions are materially important and incomplete |
| Complete south entrance elevations, door and canopy profile | 2024 close photo and 2023 oblique establish presence but have unknown viewpoint and no scale | Frontal and both-side closeups with a scale reference; measured entrance/facade elevation | Entry is a signature feature; fascia curvature/projection, doors, soffit and stair/rail dimensions remain estimates |
| Opening count/rhythm for every face and floor, including L4/L5 | Three plans provide coarse marks on L1–L3 only; no elevations and GIS says five levels | Current full four-face walk-around, as-built elevations/window schedule, upper-floor plans | Unsupported totals create fabricated or repeated facade patterns and potentially incorrect upper-height story composition |
| Floor heights, grade relationships, overall height, parapets and roof profile | GIS vertical-looking values are undocumented; LiDAR returns are unclassified; photos perspective | Dimensioned sections/elevations or controlled laser/photogrammetric survey tied to stated vertical datum | Cannot set levels, eaves, parapet, roof line or silhouette reliably |
| L3 terrace guard, threshold and roof notch details | Plan label and hours listing confirm terrace use/location only | Current side-on terrace photos, section and roof plan | Important exposed southeast roof/facade transition remains undefined |
| Roof structures and equipment | One 2023 overhead plus 2018 sparse height indicator; no roof detail or unit schedule | Current high-resolution roof survey and equipment/mechanical plan | Raised strip, penthouse, screening, drains and parapets cannot be distinguished or dimensioned |
| Materials and color/specification | Photographs only; entry band identity and roof/window product unresolved | Original specifications, finish schedule, product submittals or close, color-managed photos | Current texture, color, joint scale, reflectance and product identity would remain approximate |
| Construction chronology and current alterations | 2004/2006 GIS milestones, 2006 completion/dedication sources and 2023/24 exterior views; no alteration history | University project/as-built and renovation records; compare dated registered views | Could miss replaced glazing, signage, repairs or later additions |
| Shared site features, above-grade links and accessibility details | Footprint query finds no close adjacent feature but does not map walks/bridges; views partial | Campus survey, current perimeter walk and civil/site/accessibility plans | Steps, ramp, paving, retaining edges and adjacent interfaces stay visually incomplete |

### Sources inspected

1. [Purdue GIS BuildingShapesZip4, live FID 59](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=FID%3D59&outFields=*&returnGeometry=true&outSR=4326&f=json) — identity, current polygon and raw fields; queried 2026-10-30.
2. [Purdue CS Lawson L1 plan](https://www.cs.purdue.edu/resources/docs/lawson_1.PDF), [L2 plan](https://www.cs.purdue.edu/resources/docs/lawson_2.PDF), [L3 plan](https://www.cs.purdue.edu/resources/docs/lawson_3.PDF) — north-up plans, graphical scale; source date unstated.
3. [Purdue CS Building Update, 2006-03-17](https://ftp.cs.purdue.edu/news/articles/2006/building-update-march.html) — construction status/timeline and historical street-level photo.
4. [Purdue CS dedication record](https://www.purdue.edu/uns/html3month/2006/060914CelebrateCSded.html) and [Purdue CS dedication photographs](https://www.cs.purdue.edu/news/articles/2006/lawson-dedication.html) — dedication date and completed-building historic views.
5. [Purdue College of Science 2024 top-stories article](https://www.purdue.edu/science/about/news/articles/2024/celebrating-2024-top-20-stories-from-the-college-of-science.html) — entrance view; capture date not stated.
6. [Wikimedia Commons: Lawson Computer Science Building.jpg](https://commons.wikimedia.org/wiki/File:Lawson_Computer_Science_Building.jpg) — Moon motif, captured 2023-02-26, CC BY-SA 4.0; original retained and attributed.
7. [Purdue CS building-hours page](https://www.cs.purdue.edu/resources/building-hours.html) — corroborates third-floor terrace/balcony; not a measured drawing.
8. [Flickr west-side photo lead](https://www.flickr.com/photos/21820430%40N02/49472634441) — Tim_1522, metadata says captured 2018-04-27; fetch timed out and image not inspected, therefore not evidence.
9. [Indiana Statewide 3DEP LiDAR tile](https://giselevationingov.s3.amazonaws.com/copc/statewide/2018/SPW/ql2/in2018_29951885_12.copc.laz) and [delivery index](https://gisdata.in.gov/server/rest/services/Indiana_Statewide_3DEP_Lidar_Dates/MapServer/4/query?f=pjson&where=1%3D1) — acquisition 2018-04-20; source metadata and clipped points retained locally.
10. Esri [World Imagery export](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) and [imagery citation layer](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) — dated point citation 2023-02-11; export response and metadata retained.
11. [Purdue Archives: Lawson signage materials, c. 2006–2007](https://archives.lib.purdue.edu/repositories/2/archival_objects/3145) and [Computer Science Photographs finding aid](https://archives.lib.purdue.edu/fa/ua34_ComputerSci_photos.pdf) — a concrete archival follow-up lead for original building imagery; no uninspected item is treated as visual evidence.


## Second-pass research update (Rossen next30 batch, 2026-12-07, exterior-only mode)

This update supersedes the gap register above where they conflict. Details:
- `facade_schedule.md`: per-face, per-floor opening schedule, levels, materials.
- `coverage_matrix.md`, `viewpoint_log.json`, `discrepancy_checklist.md` (all in this folder).
- `audit/lawson_hall/second_pass/reference_index.json`: every source, with licence and local copy.

**New sources** (downscaled comparison copies in `audit/lawson_hall/second_pass/sources/`):
- Purdue News 2006 `lawson-ext.jpg`: the key SE frontal view.
- CS news building updates of Sept 2005 and March 2006, and the 2006 dedication photos.
- The College of Science 2024 entrance photo.
- Flickr 49472634441 (tim_1522, 2018-04-27, all rights reserved; comparison only).
- Wikimedia Commons "Lawson Computer Science Building.jpg" (Moon motif, 2023, CC BY-SA 4.0) and six crops of it.

**Corrections:**
1. The Flickr photo is **not** a west-face lead. It is taken from the University St / Third St intersection (SE) and shows the SE corner and the north part of the east face.
2. The floor-plan PDFs are at `https://www.cs.purdue.edu/resources/docs/lawson_{1,2,3}.PDF`; the `ftp.cs.purdue.edu` host fails with an SSL error.
3. The CS building-hours page confirms the 3rd-floor terrace/balcony and three entrances: Front (SE), Southwest and North.

**LiDAR-aligned heights** (Indiana 2018 tile in2018_29951885_12; shift dx -2.50, dy -0.50; IoU 0.959):

| Element | Height (m) |
|---|---|
| Roof deck | 15.1 |
| Parapets | 15.85 (16.1–16.2 at the north end and SE block) |
| Raised rooftop block, x -11.5..2.5, Y -30.5..27.5 (wider to x -15.5 at the south end) | 18.62 |
| North overrun | 18.0 |
| Stone tower | 17.1 |
| Terrace | about 10 |
| Canopy | 5.87 |
| West porch roof | 5.3 |
| SW vestibule roof | 4.25 |
| North vestibule roof | 4.66 |

**SE corner reading** (photos plus GIS):
- The buff-ashlar two-storey pavilion has a flat 45° front on the GIS box front line (n = 2.87). Its side faces continue the south and east faces from the wedge tips.
- **L2:** an 8-light window band under a recessed segmental-arch panel; a moulded cornice forms the terrace guard.
- **L1:** a flat glazed storefront (not a drum; the plans' semicircle is the canopy overhead).
- **Canopy:** convex, stone-faced, carrying the raised letters LAWSON COMPUTER SCIENCE BUILDING.
- **L3 behind:** Tolopka Terrace, the lounge 3114 corner window (4 × 2), and the 6 m stone tower with a deep cornice.

**Elsewhere:**
- **South L3:** a cantilevered 8-panel bow bay.
- **East face, north part:** 11 punched windows per upper floor (one per faculty office), with wide L1 windows.
- **Raised rooftop block:** light precast walls and cap. It is only visible from the south near the tower.

**Remaining gaps:**
- no photographs of the north face, the west face or the roof;
- the L1 east module and the west window sizes are estimates;
- interior not researched (exterior-only rule of 2026-12-07).
