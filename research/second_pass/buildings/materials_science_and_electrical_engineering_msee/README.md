# Materials and Electrical Engineering (MSEE) — exterior research checkpoint

2026-10-29. Rank 12; stable ID `materials_science_and_electrical_engineering_msee`; modeling owner Rossen. **Prepared with gaps; pass complete, not modeling-ready. Research only.**

## Identity, limits and current condition

The target is Purdue GIS FID646, building code MSEE, address 501 Northwestern Avenue. Use the existing asset `modular/buildings/materials_science_and_electrical_engineering_msee.blend` and preserve its origin. The cached Purdue footprint has four corner vertices and a rotated rectangular outline. A local tangent conversion of the WGS84 ring at its mean latitude gives approximate edge lengths of 34.7 m and 75.0 m (area about 2,600 m²; perimeter about 219 m); these are GIS-derived horizontal constraints, not a field survey. The same feature reports `Shape__Area=4,494.1` and `Shape__Length=288.4` with `geometryProperties.units=esriMeters` despite its EPSG:4326 ring. Those service fields do not match the coordinates and remain unresolved; prefer the ring position/orientation, not the conflicting stored metrics. Other published GIS fields include `NUM_LEVELS=4`, `Extrution=36`, `Elevation=624.8` and `R=50.1`, with no documented vertical units or datum. Do not read the four-level count or undocumented GIS extrusion as measured height.

Purdue source dates conflict: the ECN history and Purdue Archives building record say MSEE opened/built in 1988, while Purdue's 2018 College of Engineering article says it was originally completed in 1989. Retain both claims pending construction records. The official archive record describes a two-story glass atrium and two pedestrian skyways connecting toward Electrical Engineering and Physics. The saved 2007 frontal image shows three visible above-grade facade bands below a shallow red roof; an official 2013 emergency plan describes sub-basement, basement, first, second and third floors plus attic equipment. These counts refer to different conventions and should remain separate until elevations or sections reconcile them. Purdue describes a broader student-centered renovation beginning in 2017, with the atrium work reopened in 2019; sources located so far do not establish exterior alterations.

FID646 is the building-shell reference, not a proof that the connecting skyways are MSEE-owned. Identify both attachments and their facade penetrations before any future model work. Keep approach paving, bollards, plantings and the mall outside the asset boundary.

## Source and viewpoint log

| ID / saved original | Viewpoint and evidence | Limits |
| --- | --- | --- |
| M01 [Jainrajat11, Wikimedia Commons original](sources/MSEE_jainrajat11_2007.jpg) | Frontal, ground-level view from the Engineering Mall of the long entry facade; 1280×853 JPEG. Photographer Jainrajat11; upload 2008-06-13; EXIF records Nikon D50 and 2007-11-23 capture time. Attribution: [Jainrajat11 via Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Material_Science_and_Electrical_Engineering_Building,_Purdue_University_(2007).jpg), licensed [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) (Commons page also retains a GFDL notice). | Camera coordinates and direction unknown. Winter branches obscure the lower left/right bays; central perspective compresses the facade ends. No north registration, scale object or roof plan. Retain source attribution and license. |
| M02 [Purdue ECN “MSEE” image](sources/ECN_MSEE_exterior.jpg) | Official ECN page calls this MSEE; 200×150 JPEG. Same central entrance and mall viewpoint as M01; likely a low-resolution duplicate/crop of that composition, not an independent station. | Capture date/provider photographer not stated; weak detail. Used as corroboration of building identity, not as another viewpoint. |
| M03 [English106, Engineering Mall entrance](sources/engineering_mall_entrance_english106_2010.jpg) | Distant axial view through the Mall entrance; landscape 1024×515; photographed 2010-02-14; author English106; CC BY 2.0. It shows the Mall approach and a far terminal building. | No camera coordinates/direction. The far building is too small to register confidently against FID646, so it is contextual only and adds no facade count. Attribution: [English106 via Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Engineeringmallentrance.jpg), [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). |
| M04 [Purdue VIPER visit-page image](https://engineering.purdue.edu/~ips/photos/msee_rear.jpg) | Purdue VIPER page labels this 445×311 image “MSEE.” It shows a largely unobstructed, centered arched entrance, rectangular entry glazing, flanking tall window bays, the lower-level frontage, a shallow tiled-looking roof edge, front steps and paired handrails. The composition differs from M01 and provides useful lower-entry detail. The page capture is saved as [VIPER_visit_page.html](sources/VIPER_visit_page.html). | Photographer, capture date, camera position, direction and reuse license are not stated. “Rear” is the filename only; do not infer a rear-face identity or register this image to a compass direction. It does not establish a new perimeter face or exact opening counts. The photo itself is not retained in this repository. |
| M05 [Daniel Klass, Purdue University 2013 gallery image](https://images.squarespace-cdn.com/content/v1/502abb7824ac654a202b54d7/1367010580078-IZJNPLUZJ4QJD3JHJFBH/_DSC0214.JPG) | 2500×1667 Nikon D7100 image. The gallery labels the subject “Materials Science and Electrical Engineering”; EXIF `DateTime` is 2013-04-26 17:06:29 (not `DateTimeOriginal`; clock accuracy unknown). This oblique lawn-side view independently shows the long Mall-facing facade, central arch and most of the right end, with substantially less tree cover than M01. It resolves 16 small openings in the upper row. Page capture: [Daniel_Klass_Purdue_2013_gallery.html](sources/Daniel_Klass_Purdue_2013_gallery.html). | EXIF has no GPS position or camera heading. The image supports a 16-opening count for the visible upper row, but not metric spacing or the obscured lower openings. Photographer page states no reuse license; the image itself is not retained. The adjacent volume at right and any connector remain unregistered. |
| P01 [MSEE Emergency Plan, revised 2013-12-03](sources/MSEE_building_emergency_plan_2013.pdf) | Official ECE safety attachment names MSEE and lists five named floors plus attic mechanical equipment. Page 12 says MSEE floor plans are in “Attachment 2”; page 27, titled Appendix F: Floor Plans, instead directs readers to the ECE safety website and to a separate “MSEE Building Emergency Evacuation Routes” link. | The saved 27-page PDF has no Attachment 2 or interior route-plan sheets; page 8 is a campus assembly-area map only. The live ECE link currently leads to a general safety index. Treat the missing attachment and the page 7 Electrical Engineering Building boilerplate as unresolved source-document inconsistencies; this is not an architectural drawing set. |
| P02 [current Purdue-hosted BEP PDF](sources/MSEE_building_emergency_plan_web_version.pdf) | This PDF remains reachable at an older MSE URL; the live ECE safety page now redirects to a general BEP index and does not link this static file. | Its static PDF is a dated/undated safety copy, not a plan or measured elevation. Check live responsive BEP page before relying on emergency content; no architectural drawings found in this file. |
| D01 [Purdue ECN history page](sources/ECN_MSEE_history_page.html) | Official page states that MSEE opened in 1988 and provides the M01/M02 image plus an interior hallway image. | Its page was last modified in 2014; neither photo has a capture date. Interior photo does not establish the exterior. |
| D02 [Purdue ECE 2019 atrium article](sources/ECE_MSEE_atrium_renovation_2019.html) | Reports the Max W. Brown Atrium reopened after renovation beginning August 2019 and a first-floor lab was converted to the Rice Design Studio. | Interior project report; no measured envelope changes or exterior elevations. |
| D03 [Purdue College of Engineering 2018 atrium report](sources/ECE_MSEE_atrium_upgrade_2018.html) | Describes MSEE as originally completed in 1989, with a large open atrium looking toward Purdue Mall; says a student-centered update program began in 2017. | Conflicts with the 1988 opening/build dates in ECN and the Purdue Archives historic-building record. Interior/renovation report, not an exterior drawing; no measured envelope change is documented. |
| D04 [Purdue Archives 1988 Exponent catalog results](sources/PUPIndex_MSEE_1988_articles.html) | Official catalog indexes “MSEE, Civil Engineering buildings ready for use: classrooms, offices await campus occupants,” dated 1988-08-19, page 4F. | Catalog title/date/page only; full article and any accompanying illustration were not available in the capture. It supports readiness by 1988 at headline level but does not settle the 1988 build/open versus 1989 completion terminology. |
| D05 [UA 62 Series 1 negative finding aid](https://archives.lib.purdue.edu/fa/UA62_Series1.pdf) | The catalog describes two “MSEE Atrium” negatives from 1988-09 in Box 14, Folder 1, plus two “MSEE” images from 1989-09 in Box 19, Folder 2. | Finding-aid PDF request returned HTTP 403 in this pass; the catalog entries were surfaced in Purdue's search index, but the underlying negatives have not been inspected. |
| G01 [Purdue BuildingShapes Layer 0, FID646 feature snapshot](sources/Purdue_BuildingShapes_FID646_feature_snapshot.json) | Retrieved in the prior GIS audit on 2026-10-24; official record identifies MSEE at 501 Northwestern Ave., polygon in EPSG:4326. Local tangent-plane coordinate conversion provides the approximate 34.7×75.0 m horizontal sides recorded above. | Four-vertex footprint is not a surveyed elevation drawing. Its advertised area/perimeter fields conflict with the coordinate ring; vertical attributes remain undocumented. Source endpoint: [Purdue BuildingShapes FeatureServer layer 0](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0). |

## Partial face and feature schedule

Compass registration is unresolved. Use the reproducible label **Engineering Mall entrance face**, not a guessed cardinal direction. M01 and M05 are independently inspected full-size views of this facade; M05 clarifies the upper opening rhythm. M04 adds lower-entry detail but has no camera registration; M03 is distant campus context only.

| Face/anchor | Observed sequence | Evidence and unresolved detail |
| --- | --- | --- |
| Engineering Mall entrance face, M01/M05, left-to-right | Broad brick bar beneath one continuous shallow red tile-like roof. M05 resolves 16 small, dark upper-row openings, evenly spaced across the long facade. Below them, a light horizontal masonry band divides levels; the middle/lower sequence alternates smaller punched openings and larger dark bays. The central glazed arch interrupts the lower sequence. | The upper count is directly visible in M05 but should still be checked against a measured elevation; M01 perspective previously made it appear closer to 19. Trees obscure portions of the lower row in both views. Middle/lower counts and exact floor-to-floor alignment remain unknown. |
| Central entrance/atrium, M01 | Centered two-story opening reads as a broad half-round glazed arch over a rectangular glazed entrance. A radial fanlight pattern is visible within the arch; tall narrow glazed panels flank it. A horizontal pale band crosses the facade at the arch spring/adjacent bay level. | Exact arch radius, number of radial divisions, door leaves, frame depth and whether every visible band is masonry/metal are unmeasured. The archive description calls this an open two-story glass atrium; the photo supports its exterior opening, not the interior plan. |
| Lower entrance, M04 | A centered glazed doorway sits beneath the arched fanlight; tall narrow glazed bays flank the entry. A short frontal stair and two handrails meet the entrance landing. The lower frontage appears substantially clearer than in M01. | M04's camera location and direction are unknown, so its entrance cannot be assigned to the Mall facade or treated as a matched second station. Frame/door divisions and exact step geometry remain unresolved. |
| Roof/eaves, M01 | Long, low red-brown tiled-looking sloped roof with broad projecting eave, dark underside and a pale fascia/edge band. Roof silhouette appears symmetrical from this frontal view. | No overhead or end view; ridge direction, hips/valleys, pitch, tile type, roof penetration/equipment and behind-parapet shape are unknown. Do not infer complete roof geometry from the frontal silhouette. |
| Skyway interfaces | Archive description identifies two pedestrian skyways, toward Electrical Engineering and Physics. | No junction or opposite-side photograph in this pass. Attachment ownership, enclosure type, height, support, wall opening and current alignment remain unregistered. |

## Materials and dimensional constraints

M01/M05 show a red/brown brick field with contrasting pale horizontal bands, dark metal-framed glazing, and a red tile-like roof. This is a photographic color/material description, not a calibrated palette or confirmed product specification. The Mall facade receives the strongest coverage; the other faces have no usable material comparison yet. M05's oblique composition supports the repeated upper rhythm and long shallow roof but provides no defensible metric facade dimensions.

The official GIS ring is a horizontal location, rotation and approximate dimension constraint only. Its cached elevation/extrusion/roof fields have undocumented meaning and must not be converted to building heights. Its stored area/perimeter are inconsistent with a local calculation from the ring. No current orthophoto was registered, and no LiDAR point cloud, roof plane, eave or ridge height was acquired in this checkpoint.

## Evidence-led construction brief for any future authorized pass

Preserve the low broad rectangular mass, shallow long red roof, brick exterior with strong pale horizontal courses, small repeated upper openings, and the central two-level glazed arch/entry on the Engineering Mall face. Keep the separate hidden-wing opening schedules unresolved. Represent skyways only after confirming their attachment and ownership. Do not use the 2014 “EE–MSEE Study” as MSEE evidence: the report's own scope states it is an interior renovation within the older Electrical Engineering building; the existing copy is indexed in the neighboring Electrical Engineering dossier.

No geometry, building library, placement or master asset was edited for this research checkpoint.

## Gaps, conflicts and next evidence

1. **Three non-Mall faces and skyway junctions:** M05 improves the Mall-facing run but provides no camera coordinates and its trees obscure some lower openings; M01/M04 also do not cover the opposing, end or service faces. No current opposite, end, service or elevated photos were located. Search independent campus photographers and Purdue archives; use the two archived skyways as wayfinding leads, not proof of their extents. This gap prevents a full perimeter opening schedule and hides major connections.
2. **Face orientation/footprint fit and GIS metrics:** M01 and M05 lack camera coordinates/heading. Match FID646 to a current north-up orthophoto, then assign the Mall face and two skyway endpoints to the approximate 34.7×75.0 m ring. Resolve why its coordinate-derived ~2,600 m²/219 m metrics differ from `Shape__Area`/`Shape__Length` (4,494 m²/288 m). The ring is not a surveyed facade drawing.
3. **Drawings/floor plans/roof:** Purdue Archives locate MSEE in the Purdue Building Images collection (UA 149, Box 2, Folder 6, slides dated 1989–1997), Office of Marketing and Media negatives (UA 62, Series 1, Box 14, Folder 1: two MSEE Atrium images from September 1988; Box 19, Folder 2: two MSEE images from September 1989; and Series 3, Box 87, Folder 24: a MSEE window view), and Purdue University Architect records as “MSEE Construction, 1988” (UA 154, Box 4, Folder 30, archival object 24324). None of these photographs/drawings was inspected. The 1989 Exponent catalog also indexes “New MSEE corridor will be official entryway to Purdue” (March 3, p. 1) and “New building relieves space crunch, pleases both students and faculty” (March 15, p. 3); a separate 1988 entry is titled “MSEE, Civil Engineering buildings ready for use: classrooms, offices await campus occupants” (August 19, p. 4F). These records expose metadata, not article text or scans. Later Exponent issues are only viewable in the Archives reading room. Request or inspect the original archive materials to resolve completion terminology and obtain drawings/photos. The 2013 emergency plan says floor plans are in “Attachment 2,” but the saved PDF does not contain that attachment; Appendix F instead sends readers to ECE's separate route-sheet link, now redirected. The similarly titled 2014 EE–MSEE Study is for the adjacent EE building and is excluded. Missing roof, end elevations, sections and floor-to-facade registration block reliable dimensional reconstruction.
4. **Older independent image lead:** Shih-Pei Chang's Flickr MSEE photo is dated 2008-10-20 but its static image request returned HTTP403 in this pass; only the page metadata was read, so no viewpoint or facade detail from it is claimed. M01 and M05 are the only full-resolution inspected facade views; both show the Mall-facing side, so no full-resolution opposing/end view is available.
5. **Materials/current condition:** compare a contemporary sun/shade view, current atrium entrance and clear roof imagery. The 2019 project documents interior updates, not a verified exterior scope; the 2007 image cannot establish the present-day envelope.
6. **Vertical level conflict:** resolve four GIS levels versus the five named emergency-plan floors plus attic, and determine grade changes around the perimeter, with an as-built section or measured survey. Do not assume a basement is visible on every face.
7. **Archive summary access:** the Purdue Archives corporate-entity page and container record were discoverable through search but direct access returned HTTP403 here. Their summaries establish source leads; obtain the actual photographs/drawings before promoting any unviewed detail to evidence.

Pass boundary: the strongest available Mall facade evidence now includes a full-size 2007 view and a separately captured, 2013 oblique image, plus an independently hosted entrance image; the opposite, end and service faces, roof plan, skyway joints and measured elevations remain unsupported. The 1988/1989 milestone discrepancy and the GIS ring-versus-area/perimeter conflict also remain open. This “prepared with gaps” status is only a bounded research pass; it is not research readiness, modeling approval or a new visual score.


## Second pass (Rossen next30, 2026-12-07)

Second-pass agent conversation `6176010b-89b2-4773-ad59-77df84da53b4`. Builder: `modular/buildings/build_materials_science_and_electrical_engineering_msee_second_pass.py` (per-revision copies `_rNN.py`). Source ids below refer to `audit/materials_science_and_electrical_engineering_msee/second_pass/reference_index.json` (first-pass ids map as: P01/P02 = `BEP`, D01 = `ECN_TEXT`, D02 = `ECE2019_TEXT`, D03 = `IMPRINTS2018`, G01 = `GIS_FID646`, M02 = `ECN_EXT`). Interior evidence and estimates are in `interior_layout.md` (this folder). Coverage: `coverage_matrix.md`; viewpoints: `viewpoint_log.json`; open conflicts: `discrepancy_checklist.md`.

### Compass registration (measured, GIS + LiDAR)

- The GIS footprint (BuildingShapesZip4, `BLDG_ABBR='MSEE'`) is a 75.0 x 34.67 m rectangle. The long facade with the half-round arch faces the Engineering Mall and fountain to the **SW** (face-normal bearing 230.6 deg true), not "south".
- NE long face: Northwestern Avenue (50.6 deg). SE end: toward Electrical Engineering, 2nd-floor skybridge (140.8 deg). NW end: toward Physics, 2nd-floor skybridge (320.8 deg).
- Consequence for the official render set: `southwest` is the near-frontal Mall view, `northeast` the near-frontal Northwestern Avenue view, `southeast` / `northwest` the end walls; north/south/east/west are all obliques.
- Modelling frame F'': X'' along the long axis (+ toward the SE end), Y' across (+ toward the NE face); bay k (1..18 from the NW end) has its centre at X'' = (k - 9.5) x 3.71 m.

### Bay count: 18, not 16 (supersedes the first-pass note)

- The first-pass note "M05 shows 16 upper openings" is wrong. The second pass recounted **18 bays** on the SW face in M01 (frontal, 2007; ruler crops `M01_center_ruler_measure.jpg`, `M01_right_ruler_measure.jpg`), in DD19 (2012, oblique from the S) and in M05 (2013, oblique from the W).
- 3rd floor: 18 windows. 2nd floor: 14 regular windows (bays 1-7 and 12-18) plus the two tall glazed bays 8 and 11; bays 9-10 are taken by the arch. Why the first pass counted 16 is not recorded; at M05's oblique angle the windows toward the far (SE) end are strongly foreshortened, and both near-frontal views (M01 with ruler crops, DD19) show 18 windows in the 3F row.
- Bay pitch 3.71 m and end pieces 4.11 m (measured on M01 at 14.66 px/m horizontal, anchored to the 75.0 m GIS facade length; uncertainty about +-0.05 m per bay).

### Opening schedule per face and floor

**SW, Engineering Mall (measured: M01, DD19, M04, M05)**

| Floor | Openings | Width (m) | Sill / head z (m) | Notes |
| --- | --- | ---: | --- | --- |
| 3F | 18, one per bay | 1.19 | 11.39 / 12.93 | stone sill band 11.22-11.61 notched to the sills; stone ears 12.88-13.16 |
| 2F | 14 (bays 1-7, 12-18) | 1.60 | 7.02 / 8.79 | band 6.58-7.13; ears 8.75-9.08 |
| 2F+1F | tall glazed bays 8 and 11 | 2.32 (abs X'' 4.42-6.74) | 4.48 / 9.01 | two transoms (6.55-6.65, 7.05-7.15) with a dark spandrel between; door-height glazing below (0-3.74) |
| 1F+2F | half-round arch over bays 9-10 | R 3.67 | springing 4.48, crown 8.22 | soldier-brick ring to R 3.86; fanlight with transom, centre bar, two radials, rings at 0.43R and 0.30R; door opening abs(s) <= 1.025, h 3.74; side lights 1.565-3.65 |
| 1F | bays 1 and 18: single windows; bay pairs 2/3, 4/5, 6/7, 12/13, 14/15, 16/17: 4-light windows 4.4 m wide | - | 0.85 / 2.75 | lintel band 3.10-3.77 with dropped ears 2.80-3.10; stone sills 0.70-0.85; plinth -0.15-0.70; soldier band 3.74-4.48 and impost blocks 3.70-4.31 across the entrance zone (abs X'' <= 6.74) |

**NE, Northwestern Avenue (estimated; no public photo of this face was found)**

- 3F 18 and 2F 18 windows (no arch; same sizes and lines as SW, because the LiDAR eave and the aerials show the same cornice and band lines all round).
- 1F: single windows at bays 1, 11 and 18; 4-light windows at the six bay pairs and at bays 9/10; entrance door at bay 8 (X'' -5.565, 2.3 m wide, 2.95 m high).
- The door position is **supported** by the Purdue GIS accessible-entry point MSEE2 (BldgAccessibleEntry_view), which falls at X'' ~ -5.0, Y' ~ +15.9, i.e. on the NE wall line at bay 8 within the layer's ~2 m precision.

**SE end, toward EE (estimated, partly constrained)**

- 3F: 7 windows at Y' 0, +-3.71, +-7.42, +-11.13. 2F: 5 windows; Y' 7.42 and 11.13 are omitted for the skybridge portal (Y' 8.4-11.6 from LiDAR +-1 m, z 6.31-9.10, stone surround). 1F: centre door 2.3 m (GIS accessible entry MSEE4 at Y' ~ -0.2), 4-light windows at Y' +-5.565, single windows at +-11.13.
- EE Street View 2025 (EE dossier) shows the SE skybridge but no usable view of the MSEE 2F end windows.

**NW end, toward Physics (estimated, partly constrained)**

- As SE, but the Physics skybridge portal is at Y' 5.62-9.22 (LiDAR) and only the 2F window at Y' 7.42 is omitted. Centre door supported by GIS accessible entry MSEE1 (Y' ~ -0.4). M05 shows the NW corner obliquely.
- GIS accessible entries MSEE5 (NW wall, Y' ~ 6.6) and MSEE6 (SE wall, Y' ~ 9.3) lie on the two skybridge lines, matching PHYS1 (Y' 6.6) and EE3 (Y' 10.1) at the far ends of the bridges. They mark the bridge connections or doors beneath the bridges; which of the two is unresolved.

### Vertical schedule (z above the SW terrace = 1st floor; measured on M01 at 15.07 px/m vertical unless noted)

| Element | z (m) |
| --- | --- |
| plinth | -0.15 to 0.70 |
| 1F window sill / head | 0.85 / 2.75 |
| 1F lintel band (dropped ears 2.80-3.10) | 3.10 to 3.77 |
| 2F floor (GIS F02) | 6.31 |
| 2F band / sill / head / ears | 6.58-7.13 / 7.02 / 8.79 / 8.75-9.08 |
| 3F floor (GIS F03) | 10.79 |
| 3F band / sill / head / ears | 11.22-11.61 / 11.39 / 12.93 / 12.88-13.16 |
| brick corbel | 14.00 to 14.32 |
| modillions (0.62 m pitch) | 14.78 to 14.91 |
| soffit / fascia / gutter | 14.91 / 14.91-15.26 / 15.26-15.45 |
| roof slab (GIS R) / membrane deck (LiDAR) | 15.27 / 15.42 |
| top of the hipped tile band (LiDAR) | 18.69 |
| penthouse tops (LiDAR) | 19.68 |

### Roof (measured from LiDAR; `audit/<id>/second_pass/roof_spec.json`)

- A red barrel-tile hipped band rises about 24 deg from the gutter to a flat ring at z 18.69 (ring at X'' +-31.0, Y' +-10.75). Inside the ring the roof is a recessed flat membrane well (deck 15.42) with metal-panel inner walls from 15.27 to 18.69.
- Two mechanical penthouses (tops 19.68): B at X'' 6-15.5, Y' -3 to 6.5; A at X'' 20.5-30.5, Y' 0.5-7.5 (it houses the SE stair head). Rooftop units sit on the deck.
- No downspouts are visible on the SW face in M01, M04 or DD19 (internal drainage assumed).

### Materials and colour (photo comparison, M01, DD19, M04, M05)

- Wall: red-brown brick in running bond, with soldier courses at the arch ring and the entrance band.
- Trim: pale limestone or precast for the bands, sills, ears, imposts, modillions and corbel caps.
- Roof: terracotta barrel tile, warm orange-red, with hip caps.
- Windows: dark bronze frames, dark grey glass (low daytime transmission). Fascia is dark bronze and the gutter grey-green.
- Modelled sRGB values are in the builder (`build_materials`); the matched comparisons in `audit/<id>/second_pass/rNN/comparisons/` show the colour check.

### Datum

- LiDAR: Indiana statewide point cloud (NAD83(HARN) Indiana West, US survey feet, NAVD88 Geoid12B), converted with x 0.3048006 and registered to the GIS footprint with a shift of x -0.76 m, y +1.25 m.
- The eave (gutter top) is about 15.45 m above the SW terrace. The GIS Elevation attribute (624.8 ft) suggests the NE grade is about 0.7 m lower than the SW terrace; this is unverified, so the model keeps one grade line at z 0.

### Interior (summary; details in `interior_layout.md`)

- Levels: SB -11.70 and B -4.85 (existence from the 2013 Building Emergency Plan, depths estimated), 1F 0.00, 2F 6.31 and 3F 10.79 (GIS floor attributes), roof slab 15.27.
- Evidence-based spaces: the two-storey Max W. Brown Atrium behind the arch (ECE 2019 photos, IMPRINTS 2018, archive "two-story glass atrium"), the Bill and Shirley Rice Design Studio (MSEE 190), the café at the atrium edge and the 1F ECN corridor finishes. Everything else (corridor position, room modules, stairs, elevator core, labs, offices, lecture hall) is an estimate consistent with the exterior.

### Gaps after the second-pass research

1. No licensed or public photo of the NE face or of either end wall at close range; those schedules are estimates constrained by LiDAR, the aerials, GIS entry points and the M05 oblique.
2. M04 and M05 (and the ECE 2019 interior photos) have no reuse licence; they are cache-only and are not committed.
3. No public floor plan of any level.
4. Opening date: sources give both 1988 and 1989 (see `discrepancy_checklist.md`); GIS NUM_LEVELS = 4 while the emergency plan lists five levels including the sub-basement.
