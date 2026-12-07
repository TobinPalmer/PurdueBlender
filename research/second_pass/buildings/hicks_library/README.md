# Hicks Library — exterior research

**Second-pass rank:** 28 · **stable ID:** `hicks_library` · **asset owner:** Rossen
**Official Purdue GIS reference:** BuildingShapesZip4 FID 197, HIKS, John W. Hicks Undergraduate Library, 504 Mitch Daniels Blvd
**Reference condition:** current exterior intended after scheduled 2026 masonry repairs; completion and installed finish have not been verified.
**Pass status:** Prepared with substantial facade, level, opening, roof and post-renovation gaps. This is a provisional source package, not build readiness.

## 1. Identity, phases, plan and orientation

The live Purdue GIS feature queried 2026-10-30 identifies FID 197 as John W. Hicks Undergraduate Library. Its 20 unique perimeter vertices exactly match the retained 2026-10-22 Purdue GIS snapshot after reprojecting both rings to NAD83 / UTM zone 16N (EPSG:26916): IoU **1.0**, Hausdorff distance **0 m**. This establishes a data match, not survey accuracy. The outline is approximately **31.25 m east–west × 18.88 m north–south**, area **475.89 m²**, perimeter **120.88 m** in EPSG:26916. These are calculations from GIS plan geometry, not measured wall faces or gross floor area. `sources/geometry_summary.json` records the calculation, nearest mapped primary footprints, and comparisons.

The raw feature reports `Shape__Area=822.72` and `Shape__Length=158.88`, materially different from the projected polygon calculations. The layer says its geometry is in EPSG:4326 but does not explain these stored aggregate fields; use the independently reprojected plan measures as approximate constraints and retain the raw mismatch as a data-quality gap. The nearest other saved primary footprint is Stewart Center, about **8.84 m** edge-to-edge. A published campus-history account describes Hicks as an extension of Stewart Center, but this primary-footprint set does not capture any below-grade connector; no connector outline or section was found. The GIS polygons do not establish the extent of the underground library.

**Construction and naming phases.** Purdue Archives and campus records date completion/opening to **1982**; the archives authority record says the Hicks name was used from **1989**, while a secondary account gives **1990**. The live GIS `BUILT` and `OCCUPIED` milliseconds both decode to 1980-03-01 UTC, consistent with the construction-era archive records but not a documented opening date. Field definitions are absent, so those raw dates are not used as completion/name dates. Purdue documented a ground-floor renovation completed in **2013**. In 2025 the Board approved a **$2.1 million** exterior masonry project: mortar and sealant work plus metal coverings on four sloped masonry walls. The Board schedule anticipated construction May–August 2026; the state project document lists September 2026 as the occupancy/end date. These are planned dates, not proof of completion. The latest inspected exterior photographs predate this work, so the intended post-project appearance remains unverified.

The official GIS reports `NUM_LEVELS=3`, `CountOfFLO=3`, `Elevation=621.7`, `Extrution=8`, `B=-31`, `G=-17.4`, and `R=24`. It supplies no unit/field dictionary. A Purdue Libraries 2017 notice calls the basement one level below the ground/“underground” library; it does not define the complete current vertical arrangement. Do not interpret the GIS counts or values as three above-grade stories or calibrated elevations. Existing model basement extents and floor topology are not evidence of the real structure.

## 2. Inspected viewpoints and source coverage

| View ID | Viewpoint, date and source | Observed evidence | Limits |
| --- | --- | --- | --- |
| `H23-AERIAL` | North-up Esri World Imagery export; Indiana GIO source tile cited at the building as acquired **2023-02-11**, 0.0762 m source resolution and 0.15 m stated source accuracy. Export is 1200×1200 px over a 292.48 m EPSG:3857 extent (~0.244 m/px resampled). Source and citation-layer response are retained. | Locates the FID 197 outline in a landscaped plaza/entrance setting and supplies overhead context. A pale rectangular surface feature lies within the outline. | The footprint is below-grade/partly covered; imagery does not expose a roof plan for the full underground envelope or prove the number/shape of skylights. The pale feature is not classified as a skylight or canopy. Trees/shadows and resolution obscure smaller features. Pre-2026 project. `aerial_footprint_overlay.png` overlays the GIS outline on the unaltered export. |
| `H17-WEST-ENTRY` | Purdue Libraries page published **2017-10-13** links a 1200×1200 px image captioned “West entrance to Hicks Undergraduate Library.” Image capture date, camera position, direction beyond the west-entrance label, and photographer are not given. | Red/brown brick enclosure, broad dark recessed entrance glazing, a visible door zone, and sloped masonry apron surfaces are present. Adjacent wall portions are partly visible. | Flowering tree branches obscure the upper and side edges. No scale, exact door-leaf count, mullion schedule, lower-wall run or complete facade boundary. Predates the 2026 work. The copyrighted original is referenced, not duplicated. |
| `H23-EXTERIOR` | Purdue Physics “Interactions” Winter 2023 image, 616×409 px, already retained in the task audit. EXIF capture date, camera and author are absent. | Oblique view shows two adjoining sloped masonry faces and an upper red/brown brick enclosure, with dark openings recessed above the slope. | Cardinal direction and camera coordinates are unknown; perspective and small pixel size prevent a repeatable opening count or slope measurement. Publication season is not confirmed capture date. |
| `H21-GMAPS` | Google Maps user-contributed panorama by Kaho Sakaue, marked Sep 2021; opened near the library at 40.4245302, -86.9126436. | Inspected image is an interior study-space view. | It is not an exterior panorama and contributes no facade coverage or current-condition evidence. |
| `H82-MSP215` | Purdue Archives finding aid for the Hicks construction and Purdue Mall fountain photographs, mostly 1980–1982; describes 132 exterior construction photographs from June 1980–October 1981. | Strong lead for construction-era massing and sequence. | Individual photographs could not be retrieved/inspected in this pass. Historical construction views cannot establish the 2013 or 2026 condition. |
| `H82-UA62` | Purdue Archives Box 90 finding-aid entries include new-library exterior/contact-sheet material from May–June and August 1982, and exterior-with-landscape material in 1983. | Additional archived face and landscape coverage is catalogued. | Contact sheets/negatives not inspected; directions, lens positions, openings, and current relevance unknown. |

Only two inspected real exterior photographs are available here; one labels the west entrance, while the other is not cardinally registered. The saved Blender audit renders are visualizations of the existing asset and are not real-building viewpoints. Full current four-face and roof coverage is absent.

## 3. Face and level opening schedule

Purdue’s 2025 Board scope independently confirms **four sloped masonry walls**. The photos support sloped apron surfaces below the upper brick enclosure, but no dimensioned elevation or registered walk-around was found. The GIS plan and labeled west-entrance photo orient one entrance side; exact mapping of every photographed edge to the GIS wall runs remains incomplete. No opening totals are mirrored from one face to another.

| Face / level | Evidence-led schedule | Status |
| --- | --- | --- |
| **West entrance — ground/visible upper enclosure** | Broad recessed dark glazed entrance zone with a door area in `H17-WEST-ENTRY`; the photo also shows a narrow glazed/opening band near the wall edge. | West side is named by source caption. Total doors, leaf count, mullions, adjacent window count, sill/head heights, recess depth and ground threshold are unresolved. |
| **West sloped masonry apron** | A sloping masonry face is visible below/along the entrance enclosure. | Presence supported; surface course/bond, slope, base/head profile, projection and opening status are not measurable. Metal cover installation after 2026 is unknown. |
| **North — upper enclosure and sloped wall** | One exterior image includes an unregistered adjoining face; aerial supplies context only. | No source establishes which adjacent face is north. Opening sequence, blank bays, reveals, wall slope and floor correlation unknown. |
| **East — upper enclosure and sloped wall** | No cardinally registered direct elevation view. | Openings and slope profile unknown. |
| **South — upper enclosure and sloped wall** | No cardinally registered direct elevation view. | Openings and slope profile unknown. |
| **Other visible corner / returns** | `H23-EXTERIOR` shows two adjoining sloped faces but camera direction is missing. | Corner identity, wall lengths, returns and opening sequence unresolved. |
| **B1 basement** | Purdue Libraries’ 2017 description identifies a basement one level below the ground/underground library; historic rooms B848 and B853 are named. | No inspected exterior image, current plan or section ties basement rooms to facade openings. Door/window/vent count unknown. |
| **Deeper below-grade spaces / connectors** | Project and GIS records imply multiple levels, but do not define their arrangement. | Exact lower levels, Stewart connection, lightwells, retaining walls, openings and extents remain unverified. |
| **Roof / top enclosure** | The aerial places the GIS outline within the plaza but does not resolve the roof plane; photos show the upper brick volume without a useful top view. | Roof covering, edges, parapets, skylight count/form, mechanicals, and drainage are unknown. Existing model pyramidal skylights are not source-confirmed. |

This schedule records the visible families only; it does not satisfy exact per-face opening counts. A georeferenced walk-around, dimensioned exterior elevations and a current floor/section set would resolve the major gaps.

## 4. Facade families, signature details and materials

**Upper enclosure.** Both exterior images show a low red-to-brown brick upper volume. The west entrance photo shows dark glazing recessed into the brick wall. Brick bond, brick dimensions, joint color, frame material, frame divisions, glazing type and finish are not specified. Photo color is uncalibrated and changes with shade, foliage and exposure.

**Sloped walls.** The 2023 oblique and 2017 entrance image show broad sloping apron faces; the state project text calls the four faces sloped masonry walls and specifies mortar/sealant repair plus metal coverings. Their visible historic finish reads red-brown and brick-like in the photographs. No source provides a wall section, base/head detail, slope angle, or final 2026 cover color/profile. Do not depict proposed metal as installed without post-project verification.

**Entrance and openings.** The west entrance image supports a large shadowed glazing/door recess. Tree cover and deep shadow conceal the exact frame grid and number of door leaves. No separate source verifies a canopy, piers, bronze color, solar glass, lintels, sills or the entrance slab geometry. The asset’s detailed glazing/pier interpretation remains a model choice pending elevation evidence.

**Site and roof.** Campus imagery shows a planted/paved plaza around the footprint. A pale rectangular feature appears inside the GIS boundary in the overhead export, but its function is unknown. Aerial tone cannot identify a roof product. Treat walkways, trees, lawn and paving as site context; no source confirms the model’s gravel-ballasted roof, three pyramidal skylights, or the dimensions of any lightwell.

## 5. Dimensional, vertical and roof constraints

`geometry_summary.json` provides the approximate footprint dimensions and area in EPSG:26916 and the exact match to the retained official source. The source geometry does not provide exterior wall sections. The GIS has `Elevation=621.7` and `Extrution=8`, but meanings and units are unspecified; existing audit conversion of `Extrution` to a 2.438 m top edge is an inference, not an authoritative elevation.

Indiana 3DEP tile `in2018_30001885_12` (2018-04-20) is in NAD83(HARN) / Indiana West plus NAVD88 height, both in US survey feet. A 26,373-byte LAZ clip has 3,693 returns in its bounding rectangle, 2,950 inside FID 197; classes are 2,854 Class 1 and 839 Class 2. The nearby outside-ring Class 2 ground median is **621.66 ft** (427 returns). Within a one-meter-eroded footprint, Class 1 height deltas relative to that median have p05/p25/p50/p75/p95 of **1.02 / 4.20 / 4.23 / 4.26 / 4.75 m** (n=2,139). Class 1 is unclassified and can include walls, trees, roof and other returns. This pooled distribution is not a surveyed grade, upper wall top, roof elevation or wall slope; no point-class or plane segmentation is sufficient to establish them.

The planned 2026 repair concerns the four sloped masonry faces, not a documented roof replacement. It may change their finish and joints. No post-work image, closeout report or as-built section was found; use the post-project appearance as a specific unresolved condition rather than assuming the 2017/2023 finish remains current.

## 6. Evidence-led construction brief and prior-asset discrepancies

Evidence supports a largely below-grade library with a low brick enclosure and west entrance, surrounded by four sloped masonry faces. The approximate GIS outline constrains its principal plan footprint; photos support the warm brick/masonry family and a deeply recessed glazed entrance. One basement is reported below the ground/underground library. These sources do not support a complete opening array, exact basement topology, roof geometry or measured heights.

The prior asset’s upper perimeter matches the GIS outline closely, and its R2 audit independently reports an estimated lower slope scale and estimated wall rise. Preserve that distinction: an XY match does not validate heights, slope, room levels or roof equipment. The asset currently depicts three pyramidal skylights and a gravel roof deck; neither is confirmed by the inspected real-building views, and the overhead plaza image does not resolve them. Its west entrance glazing/pier interpretation, lower slab extents and room layout likewise need drawing-level evidence. Historical 2013 furniture images are not current layouts. No model, builder, placement or master asset was changed in this research pass.

## 7. Specific gaps and next evidence

| Gap / affected feature | Evidence tried and limitation | Evidence that would resolve it | Consequence |
| --- | --- | --- | --- |
| Four cardinal wall and corner registration | One west-entrance photo plus one unregistered oblique; overhead imagery is not an elevation. | Current registered walk-around with camera coordinates/directions and unobscured face photographs. | Cannot assign observed opening runs or slope profiles reliably to all four faces. |
| Openings by face and level | Photos show a recess and dark glazing but no reproducible start corner or complete run; below-grade openings are not exposed. | Dimensioned current elevations and basement plans/sections, cross-checked with close views. | Door/window/vent counts, dimensions and floor alignments remain unknown. |
| Slope profiles, wall heights and bases | Four walls confirmed in project text; model lower-ring scale is estimated; LiDAR classes mix surfaces. | As-built sections/elevations or survey tied to NAVD88 and a documented ground datum. | Wall silhouette and shell height cannot be modeled accurately from present evidence. |
| Roof, skylights, drainage and mechanicals | 2023 aerial lies over plaza/underground envelope; no roof-only photograph or as-built roof plan. | Roof plan/section or safe elevated current imagery, with feature IDs. | Existing three skylights, gravel deck and equipment are unverified. |
| 2026 metal-cover installation and current masonry condition | Board/CHE documents scope and planned May–Aug/Sep 2026 schedule; available exterior images are 2017/2023. | Post-completion dated photographs, project closeout/as-built details, or current inspection. | The current reference finish may differ from pre-project brick-like slopes. |
| Below-grade levels and Stewart connection | 2017 notice confirms a basement one level down; GIS level/vertical fields lack units; official footprint distance to Stewart is 8.84 m. | Current floor plans, connector plans and sections with datums. | Hidden extent, lower openings and neighboring interface are not established. |
| Archive construction elevations/photos | MSP 215 finding aid lists extensive 1980–81 exterior progress coverage; UA62 lists 1982–83 exterior/contact sheets, but images were not inspected. | Request/digitize MSP 215 item and UA62 contact sheets; record face, date and rights per frame. | Historical construction sequence and original face rhythm remain underused. |
| Wall and frame specifications | Photos provide uncalibrated color; CHE/Board text only addresses masonry, mortar, sealant and metal covers. | 2026 bid specifications/material submittals and closeout schedule. | Masonry bond, cover metal, joints, glass and frame finish are not verified. |

## 8. Sources and retained evidence

`[sources/source_register.json](sources/source_register.json)` records original URLs, provider, publication/capture/retrieval dates, image or coordinate metadata, limitations, retained paths and SHA-256 hashes. Raw FID 197, the service schema, 2023 aerial/citation response, 2018 LiDAR metadata/clip and geometry calculations are retained. Existing audit photos and planning PDFs remain in `audit/batch2_hicks/` and are hashed there without duplication.

### Primary references

- [Purdue GIS live FID 197](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=FID%3D197&outFields=*&returnGeometry=true&outSR=4326&f=json) and [layer schema](https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0?f=pjson).
- [Purdue Libraries west-entrance photo and 2017 article](https://blogs.lib.purdue.edu/news/2017/10/13/hicks-hours/); [Purdue Physics 2023 exterior photo](https://www.physics.purdue.edu/interactions/images/2023/Hicks-Undergraduate-Library-616x409.jpg).
- [Purdue Board of Trustees masonry-project memo](https://www.purdue.edu/bot/meetings/past-meetings/2025/06.%20august/PFC/Memo%20Resolution%20HIKS%20Masonry.pdf) and [Indiana CHE project approval file](https://secure.in.gov/che/files/September-25-Commission-Meeting.pdf).
- Purdue Archives: [MSP 215 construction-photo collection](https://archives.lib.purdue.edu/repositories/2/resources/589), [UA62 finding aid](https://archives.lib.purdue.edu/fa/UA62_Series3.pdf), and [Hicks authority record](https://archives.lib.purdue.edu/agents/corporate_entities/463).
- [Purdue Libraries 2013 renovation release](https://www.purdue.edu/newsroom/archive/releases/2013/Q3/purdue-libraries-celebrates-hicks-undergraduate-library-renovation-with-sept.-13-event.html), [Purdue Libraries 2017 basement notice](https://blogs.lib.purdue.edu/news/author/tkoltzen/page/18/), and [Purdue Libraries Master Plan, Vol. 2](https://lib.purdue.edu/wp-content/uploads/2024/03/Purdue_Libraries_Master_Plan_Vol2_Full_Doc_2023.09.29_Redacted_sm.pdf).
- [Indiana 3DEP COPC tile](https://giselevationingov.s3.amazonaws.com/copc/statewide/2018/SPW/ql2/in2018_30001885_12.copc.laz), [tile index](https://gisdata.in.gov/server/rest/services/Indiana_Statewide_3DEP_Lidar_Dates/MapServer/4), and [Esri World Imagery citation layer](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/4).


## 9. Second-pass additions (Rossen batch, 2026-12-07, exterior-only)

Added by the second-pass agent. Source ids refer to `audit/hicks_library/second_pass/reference_index.json`; see also `coverage_matrix.md`, `viewpoint_log.json` and `discrepancy_checklist.md` in this folder.

### 9.1 Corrected reading of the building

- **Form.** A plain brick entrance pavilion (box) about 26.2 × 13.9 m and 4.80 m tall, standing on grade over the underground library. Each side has a **mid-side notch**: the brick box overhangs a recessed, dark glazed band at grade. The four **corners** carry hipped brick **berms** (the "four sloped masonry walls" of the 2025 project) that rise from the lawn to about 1.55-1.76 m on the box faces (LiDAR 1.47-1.69 m, PHYS23 camera fit 1.76 m; 1.75 m modelled, D17). There is **no** sloped apron running all the way around, no skylight, no canopy and no lightwell.
- **Orientation of `PHYS23_NE`.** The photo is taken from the **NE corner** looking SW. The left face is the **east** face (berm contact ~1.5 m, recess 7.2 m, long SE berm beyond); the right face is the **north** face (berm contact ~4.6 m, 17.2 m recess, NW berm beyond). This registers the photo that the first-pass dossier could not orient.
- **Roof.** Flat white membrane (aerial, leaf-off 2023) inside a brick parapet with a sharp top edge; no skylights or mechanical units resolved.

### 9.2 Measured values (LiDAR 2018, GIS FID 197; ring frame = local asset frame)

| Item | Value | Source |
| --- | --- | --- |
| Roof field height above local grade | 4.25 m | LIDAR18 |
| Parapet top | 4.80 m (profile 4.795 at 0.1 m from the edge, 4.63 at 0.5 m, 4.28 at 0.9 m) | LIDAR18 |
| Roof outer edges (median of bins) | W -12.996, E 13.047, S -7.473, N 6.274 | LIDAR18 |
| Notch widths (cheek to cheek, ring) | N 17.17 m (x -8.672 to 8.500), S 7.09 m (x -3.595 to 3.497), E 7.18 m (y -2.327 to 4.849), W 7.08 m (y -2.498 to 4.577) | GIS_FID197 |
| Berm toe outline | GIS ring (20 vertices), rotated ~0.38° CCW | GIS_FID197 |
| Berm height at the box face | 1.47-1.69 m (typical 1.55) | LIDAR18 |
| Berm slope / toe distance from face | 30-35°, 2.1-2.7 m | LIDAR18 |
| Notch floors | at grade (h p50 ≈ 0) | LIDAR18 |
| Recess depth, lower bound | ≥ 1.12 m behind the north roof edge | LIDAR18 |

### 9.3 Estimated values (labelled estimates, used in the model)

| Item | Estimate | Basis |
| --- | --- | --- |
| Wall faces | about 0.08 m outside the LiDAR roof edges (W -13.08, E 13.13, S -7.55, N 6.35) | LiDAR edge blur |
| Soffit height | 2.40 m (storefront head 2.34 m; thin dark fascia band 2.40-2.50 m at the lintel edge) | PHYS23_NE perspective (2.2-2.45 m) and 5x zoom of the east recess head (D3, D4) |
| Recess depth | 1.6 m | PHYS23_NE perspective, LiDAR lower bound |
| Storefront | dark bronze frames, ~1.5 m module, door pairs in each recess | PHYS23_NE (mullions visible), LIB17_WEST (west door zone) |
| North recess piers | brick piers within the glazing line, positions from the matched-view fit | PHYS23_NE |
| Brick | wall: dark red-brown, running bond; berms: light salmon brick-on-edge pavers in running bond with their length down the fall line, a band of pavers laid across each hip, a toe band with a ~0.1 m curb and a small light stone cap (~0.2 m) at each hip toe (D11, D13; the earlier "45° herringbone" reading is withdrawn) | PHYS23_NE (4x zoom) |
| Coping | thin dark metal cap (no light coping visible) | PHYS23_NE |

### 9.4 Still unknown

South and west faces have no usable photo (west only as a caption). Exact mullion spacing, door leaves, door hardware and the soffit material are not measurable. The post-2026 berm finish (planned metal coverings) is unverified.
