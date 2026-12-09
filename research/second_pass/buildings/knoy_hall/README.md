# Knoy Hall — second-pass exterior research

**Queue rank:** 20 · **stable ID:** `knoy_hall` · **owner:** Rossen (preserved)
**Asset:** `modular/buildings/knoy_hall.blend`
**Status:** Prepared with gaps; provisional source package, not a build-readiness claim.
**Reference condition:** Latest available imagery (2025 Street View/recent orthophoto); no complete 2026 as-built survey. Research only; no model files changed.

## Identity and footprint

Purdue Campus GIS identifies **Maurice G. Knoy Hall of Technology**, 401 N. Grant Street, built in 1985. Queue/cache match **FID 243** is distinct from the later live MapServer record **OBJECTID 189 / buildingidlong 75 / ABBR KNOY**; do not conflate identifiers. Raw feature and provenance: `audit/batch4_knoy/purdue_campus_knoy_feature189_r23.json` and `official_gis_provenance_r23.json`.

The irregular, long cached boundary has 29 unique local vertices, approximate bounds **44.925 × 93.162 m**, and ring area around **2,632.7 m²** (`audit/batch4_knoy/gis_vertices_local.json`; derivation in `audit/complete_knoy/source_research_r23.md`). It is an approximate envelope, not a surveyed wall line. Current-service and cached polygons are close but not identical (maximum corresponding-vertex difference about 0.178 m; most are near 0.001 m); asset-to-cache match is about 0.000012 m. Those are GIS/cache/model comparisons, not physical wall validation. The plan/aerials indicate stepped, interlocking wings and re-entrant zones. Available sources do not resolve every inner edge as open court, lower roof or covered connector. No shared-asset boundary issue was resolved.

## Inspected source/view register

| ID | Provenance / view | Observations | Limitations |
| --- | --- | --- | --- |
| K-GIS | Purdue Campus MapServer live feature, retrieved 2026-10-25; raw JSON above | Identity and approximate boundary | Not an as-built survey; IDs differ from cached queue match |
| K-SV25 | Google Street View pano `37BzxutMJc4KJ68n5M55xw`, capture 2025-08; camera 40.4281078, -86.9106299; heading 244.316° true; approximate project XY (260.377, 78.594) | Oblique brick-heavy wall; thin horizontal glazing interrupted by broad opaque brick panels. Sight ray reaches candidate cached boundary segment 18 after ~28.745 m at approximate XY (234.472, 66.136). | Candidate edge registration only, not calibrated elevation; trees, perspective, distance and intervening walls prevent counts. Image not retained; source URL/metadata in `audit/complete_knoy/evidence_round20.json` and `evidence_round21.json`. |
| K-SV17 / K-SV09 | Same corridor historic panos `D6_nILpQqNtb2fZJUbaPJQ` (2017-09), `HBWd-zKUSYl9fdHHvzm21w` (2009-06), metadata in R20/R21 JSON | Broadly comparable brick/glazing vocabulary | Similar oblique/occluded view; no full count or condition reconciliation |
| K-ARCH1125 | Purdue Archives/eArchives item 1125, PPBUC01785; `audit/complete_knoy/purdue_archives_knoy_exterior_1125_r22.jpg`; catalog decade 1990s/2000s, capture date unknown | Stepped brick masses, pale coping/bands, long slit-window strip interrupted by broad brick panels | No camera pose or face registration; historic and partly occluded |
| K-ARCH1126 | Purdue Archives item 1126, PPBUC01786; `...exterior_winter_1126_r22.jpg`; catalog decade 1990s/2000s, capture date unknown | Winter entrance/wing junction, parapet steps, interrupted ribbon glazing, lower strip windows, ramp/landscape | Direction/date unknown; snow and trees obscure base |
| K-HIST18 | HIST 152 Purdue post, published 2018-08-09; `audit/complete_knoy/ref_knoy_main_entrance_hist152_2018.jpg`; capture date/pose unknown | Recessed dark glazed/door group under projecting canopy; ramp/rails, stairs, retaining/planter walls and planted approach | No compass registration or dimensions; planting obscures facade |
| K-POLY | Undated Purdue Polytechnic profile; `ref_purdue_profile_knoy_facade_r8.jpg` | Name wall, reddish-brown brick, narrow dark horizontal windows, light coping | Date/pose unknown; partial face only |
| K-PV17 | Purdue Polytechnic story published 2017-05-22, installation reported 2017-04-18; `knoy_pv_installation_2017_feature.jpg` | Roof close-up of tilted modules on silver rack rows. Purdue reports 28 panels replacing 24, peak 8 kW. [Source](https://old.polytechnic.purdue.edu/newsroom/new-knoy-rooftop-solar-array-generates-more-power-learning-opportunities-and-research) | Historical count; no measured plan, tilt, exact placement or confirmation of current array |
| K-ORTHO | Purdue/IndianaMap overheads `indiana_ortho_knoy_roof_detail_2023.jpg`, `indiana_ortho_knoy_current.jpg`; source metadata in roof assessment files | Multiple stepped roof areas/re-entrant spaces, broad mechanical or penthouse-like masses and a PV-like array | Roof view only; resolution/acquisition limits; not wall elevations or survey |
| K-GATEWAY | Purdue Gateway Formation Study dated 2018-05-31, retained `audit/complete_knoy/2018-05-31_knoy_massing_studies.pdf` | Typical Levels 2–4; existing L1–L4 at 14 ft 8 in (4.4704 m) floor-to-floor | Planning study, not record drawing; hand registration about ±1 m; no calibrated full elevations |

R19 glazing diagram mislabeled a 2009 ray as 2025; it is superseded. Use only corrected `facade_glazing_assignment_r20.svg/png`, an interpretive aid rather than evidence. The apparent “Berglund Project Overview and Plans” from Scribd is rejected in `audit/complete_knoy/source_research_r23.md`: metadata names a 2019 student project for a Chesterton office and its dimensions/elevations conflict with Purdue evidence. Do not use it as Knoy as-built documentation.

## Massing, levels, roof and dimensions

Photographs show long low wings and taller/stepped brick masses with changing parapet/coping heights. Orthophotos show distinct flat or low-slope roof fields and internal setbacks, but not exact roof edges, slopes, parapet sections or whether every apparent inner void is open to sky. Keep those roof areas separate until a registered roof plan or calibrated aerial/point survey resolves them.

The Gateway study supports four labeled levels, L1–L4, at 14 ft 8 in floor-to-floor. It does **not** label a fifth occupied story. The model/audit object `KNOY_FloorSlab_L5` remains **unverified/source conflict**; do not infer a fifth story from its name or assume it is a roof slab.

The cached GIS extrusion is 48 ft. A separate coarse LiDAR assessment (`audit/complete_knoy/roof_height_assessment_r8.json`) uses Indiana 2016–2020 QL2 3DEP, tile `in2018_30001885_12`, acquired 2018-04-20; 5 ft DSM cells, US survey feet, NAD83(HARN) / Indiana West (ftUS). Reported roof-footprint DSM quantiles p10 30.42 ft, p25 45.23, p50 59.88, p75 60.12, p90 63.90 above sampled terrain; DSM median is 680.94 ft and sampled bare-earth median 621.06 ft. Spread includes lower roofs, edges, voids and equipment. It is not a parapet or single-plane height. The 48 ft extrusion and LiDAR distribution conflict; neither provides a defensible as-built height.

PV evidence is limited to the 2017 reported 28 modules on tilted silver racks. Later overhead imagery suggests an array but does not verify current count, orientation, dimensions, zone or relation to the old installation.

## Face-specific partial opening and detail schedule

No source gives a registered continuous elevation of all sides. Record only what is visible; never mirror counts to unseen walls.

| Face/view key | Observed sequence | Confidence / gaps |
| --- | --- | --- |
| K-SV25 candidate edge 18 | Brick wall with thin horizontal glazing and broad opaque brick intervals | Medium for vocabulary, low for edge assignment; count, spacing, floor, sash/mullions and endpoints unknown |
| K-ARCH1125 visible long wall | At least one extended slit-window run broken by multiple broad brick panels/piers; pale horizontal coping | Medium for visible historic pattern; exact count, length, floor and current condition unknown |
| K-ARCH1126 entrance/junction | Dark/recessed entrance zone, lower strip glazing and interrupted upper ribbon near wing junction; ramp/rail approach | Medium for feature presence; door leaves, bay count, compass direction and current condition unknown |
| K-HIST18 entrance | Recessed glazed/door group under projecting canopy; ramp with rails, stairs and low retaining/planter walls | Medium for composition, low for dimensions; door count, canopy support/profile, ramp/stair dimensions and exact face unknown |
| K-POLY name zone | Brick, narrow dark horizontal windows, light coping, wall-mounted building-name treatment | Medium for presence; letter size/support/alignment and adjacent opening run unknown |
| Other outer/end/inner elevations | No continuous registered schedule in retained sources | Unknown; do not extrapolate from the partial runs above |

## Materials and signature details

- **Wall:** reddish/dark red-brown brick across profile, archive, entrance and street views. Color is uncalibrated and varies with lighting/age; bond, mortar, unit module and face-specific changes are not resolved.
- **Glazing:** dark, narrow horizontal slit/ribbon openings, interrupted by opaque brick panels; a lower strip appears in the archive entrance view. Frame finish, reflectance, mullions, reveals, sill/head details and counts are unknown.
- **Coping/trim:** pale cap/band at wall tops and stepped roof edges. Concrete, stone or metal cannot be distinguished; profile and projection unmeasured.
- **Entrance:** dark recessed glazing/doors beneath projecting canopy, stairs, accessible ramp/rails and low retaining/planter walls. Current close-ups and an oriented entry plan are needed for geometry. Trees and planting are seasonal context, not architecture.
- **Roof:** low-slope/flat fields with parapets, mechanical/penthouse-like masses and historically documented PV racks. Membrane, equipment schedule and parapet section unknown.

## Later-builder constraints

Use the irregular GIS envelope only as an orientation/registration constraint and verify actual wall offsets, setbacks and recesses independently. Preserve stepped low-wing and taller brick masses and varying parapet levels. The documented visual vocabulary is red-brown brick, horizontal dark glazing runs broken by broad brick panels, pale coping, and a recessed canopied entrance with ramp/stair approach. Tie every observed run to its named source and do not project its rhythm around corners. Keep court/roof topology, L5, height, equipment and current PV arrangement unresolved. The 14 ft 8 in interval applies only to documented L1–L4 in the planning study.

## Discrepancy and gap register

| Issue / affected area | Existing evidence and limitation | Evidence needed / effect |
| --- | --- | --- |
| Orientation and complete walkaround | Only K-SV25 has a pose; its ray is an approximate edge-18 candidate. Archive/profile views are unregistered. | Current geolocated corner-to-corner photos with heading and labeled faces; needed to assign all facade schedules. |
| Openings by face and floor | Photos are partial, distant, oblique or occluded; no continuous registered elevation. | Purdue/architect record elevations or straight-on current photos of every long, end and inner face; needed for counts, spacing and floor association. |
| Entrance/canopy/access | Presence is visible, but profiles, dimensions, face ownership and current condition are not. | Current close-ups plus oriented entry plan or survey; affects prominent silhouette and access geometry. |
| Roof/court topology and plant | Orthos show several fields and large masses but cannot classify all court/terrace/lower roof boundaries or equipment. | Georeferenced as-built roof plan, oblique roof photos, or classified point cloud; affects major massing. |
| L5 and building height | Study labels L1–L4 only; 48 ft cache extrusion conflicts with broad DSM distribution. | Original Purdue UA141 plans/sections or verified height survey; story count and roof datum remain unknown. |
| Current PV | 2017 article documents 28 panels; later ortho is suggestive only. | Current overhead photo or facilities PV record; affects roof detail, not primary volume. |
| Materials and condition | Brick and pale coping are visible but uncalibrated; exact brick/mortar, coping material, frame finish and repairs unknown. | Facilities specifications/material schedule or close daylight photos on multiple faces. |
| Renovation chronology | Archive images cataloged to 1990s/2000s but undated; entrance publication date is not capture date; Street View is 2025. | Dated owner photos and renovation/as-built records, especially for doors, glazing and roof. |
| Primary records | Purdue Archives UA141 floor-plan and UA62 construction-image leads are physical/catalog records, not digitized drawings inspected here. | Inspect or request scans of original files with sheet dates and provenance. |
| Scribd drawing lead | Repeated Knoy title blocks conflict with 2019 Chesterton student-project metadata and Purdue dimensions. | Do not reuse without authenticated Purdue/architect provenance; presently unsuitable. |

**Disposition:** the pass establishes broad massing and facade vocabulary, a partial entrance/roof record, and four planning levels. It does not establish complete elevations, opening counts, as-built dimensions, court topology or one defensible roof height. Significant gaps remain; no model or readiness decision is changed.

## Second-pass additions (2026-12-07, Rossen next30 run, exterior and interior)

This section adds to the text above; nothing above is withdrawn except where it says so. Full detail lives in these files:

- `audit/knoy_hall/second_pass/reference_index.json`: 18 sources with URL, provider, licence, dates, faces shown, viewpoint and local snapshot (`audit/knoy_hall/second_pass/sources/`).
- `audit/knoy_hall/second_pass/coverage_matrix.md`: exterior faces and interior spaces against sources, with gaps.
- `audit/knoy_hall/second_pass/viewpoint_log.json`: approximate camera position, target and lens for each key photo (asset-local metres).
- `audit/knoy_hall/second_pass/discrepancy_checklist.md`: first-pass discrepancies and their status per revision.
- `research/second_pass/buildings/knoy_hall/interior_layout.md`: levels, floors per zone, layout per level, finishes, evidence against estimate.

### Orientation and faces (resolved)

The east entrance photos (Purdue Polytechnic featured image, HIST 152 2018, Gateway 2018 p. 38), the eArchives views 1125/1126 and the campus-collection photo bldg 75 register against the GIS ring. The lettered entrance is the one-storey block on the **east** side (porch face ENT, between ring vertices v22 and v23, facing east). The tall chamfered corner above it (faces CH_A and D, facing north-east) carries four ribbon strips. The 25.9 m east face of the south block (SB_E, v24 to v25) carries four continuous ribbon strips, one per storey. The north-east wing steps down in three terraces (4, 3 and 2 storeys) to the one-storey entrance block. The west bar is four storeys with a blank brick mechanical penthouse on top. A separate blank brick stair/elevator tower at the north-west rises to the penthouse height and carries the flagpole (US flag above the Indiana flag, p. 38 photo).

### Levels and heights (measured)

- Floor-to-floor 4.47 m (14 ft 8 in, Gateway 2018 p. 24 "Existing Knoy Elevations: Levels 1-4").
- Indiana 2018 QL2 LiDAR raw-point roof percentiles per zone, relative to the plaza: service bumps 4.40, one-storey roof 5.32, two-storey 9.79, three-storey 14.27, four-storey 18.73, penthouse and tower 22.40 m.
- FFLs used: L1 0.45 (landing about three risers above the plaza; estimate), L2 4.92, L3 9.39, L4 13.86, L5 18.33 (penthouse and tower only).
- This resolves the "L5" question above: there are four occupied storeys plus a mechanical penthouse and a tower level at L5. The 48 ft cache extrusion is superseded by the zone heights.

### Face opening schedule (from the registered photos; estimate where marked)

| Face | Evidence | Openings |
| --- | --- | --- |
| SB_E (east, south block) | bldg 75, shorthand 1980s | four continuous ribbon strips (24 panes at 0.914 m module; see Round 3/3b below) |
| CH_A / D (NE chamfer) | featured, HIST 152, p. 38, 1125, 1126 | ribbon strips per storey that turn the corner at v23; strip length grows with height as the NE terraces step back |
| ENT (east porch) | featured, HIST 152, p. 38, Flickr | cantilevered fascia over open porch (no v23 pier), recessed 6-bay bronze storefront, short strip north of porch, flared-serif letters "KNOY HALL OF TECHNOLOGY" |
| SED (one-storey diagonal) | 1125, Flickr | 15–16-pane high-sill strip wrapping v22, flush 2.85 m brick pier at NE end |
| NE14 / NE16 / NE18 / NE20 (terrace ends) | p24 vector CAD, Liu L1 | NE14 blank brick; NE16/18/20 centred 6-pane strips (plan-measured; see Round 3 below) |
| S, W3, W_3_4, W_8_9, NW_13_14 (south, west, north-west) | **superseded by Round 3/3b below** (`cam67`/`cam68`, Flickr, `p24` vector CAD) | **measured in Round 3/3b below** (earlier Round-1 estimate superseded) |
| Risers, penthouse, tower | bldg 75, p. 38 | blank brick with pale coping |

Approach (HIST 152): a walk/ramp with brick side walls, limestone caps and black pipe rails, a brick planter and a large pot.

### Roof (evidence)

Light membrane roofs on every terrace. The 2017 PV array (28 modules on tall silver A-frames, steep south tilt) sits on the south-block roof; a lower rack of dark solar-thermal collectors and pavers lie north of it (Polytechnic news 2017, IndianaMap 2023 ortho, Esri z20).

### Interior (summary; details in `interior_layout.md`)

- **Evidence:** L1 plan (Liu dissertation Fig. 3.19(d), cross-checked with CERIAS 2012 Fig. 3.3); L2-L4 typical plan (Gateway p. 24); lobby finishes (eArchives psd 4198, 2009: terrazzo, exposed brick piers, 2x4 acoustic ceiling with troffers, blue lockers and rail); elevators near the back entrance (Purdue IT KB 2428); two basement levels (Building Emergency Plan).
- **Not modelled:** the basement (no plan or datum; it would also put the shared review cameras underground) and the windowless high-bay lab of eArchives pbuildings 4 (most consistent with the basement).
- **Estimates:** vestibule depth, lobby furniture, lab benches, elevator shaft size and position, penthouse and tower contents.

### Gaps still open

No registered photo of the south, west or north-west faces; opening counts there are estimates that continue the documented vocabulary. No public basement plan. Registration of the traced plans is about +/-1 m.


## Research round 2 (2026-12-07): site context

Sources: `rea_gateway_site_plan`, `polytechnic_gateway_dedication_2023`, `ie_mgl_history_2019`, `bsa_dudley_highbay_44`, `purdue_today_2022q3_construction`, `bsa_brickworks_gateway_context` (see `audit/knoy_hall/second_pass/reference_index.json`).

- **History.** Michael Golden Hall (the eastern part of Michael Golden Laboratories) was removed in 1982 and Knoy Hall replaced it. MGL and the Nuclear Engineering Building were demolished from 2020 for the Gateway Complex (Dudley + Lambertus halls, dedicated 2023-04-14).
- **Neighbours (REA landscape site plan, labelled "KNOY HALL (BUILDING INDEX #T-5)").**
  - West: the Gateway N-S wing (Dudley), about 10-12 m away across "06 Bike/Ped/Service Drive" and "07 Service Area".
  - South: the Gateway E-W wing (Lambertus), about 12 m away across "09 Outdoor Working Area".
  - Further out: Potter Engineering Center to the west, Electrical Engineering to the north, Brown Laboratory of Chemistry to the south.
- **Doors.** "02 KNOY Access" markers on the site plan:
  - on the west face near the NW end (local y about +25..+28, by the NW tower);
  - on the west face near the SW end (local y about -29);
  - at the east ENT notch (the main entrance).
  The positions are scaled from the plan (about +/-1.5 m).
- **Plan shape.** The site plan agrees with the verified ring on the west-face length (about 72 m vs 71.4 m), the NW tower bump, the NE terrace notch, the ENT notch and the flat south face. It draws the west face **straight**, and current Esri imagery shows paving where the ring has two 1-storey bumps (v4-v8 and v27-v1). Those bumps are probably former MGL connectors. They are **kept** because they are part of the verified footprint (no-footprint-regression rule); this is recorded as an uncertainty (discrepancy #15).
- **West-face windows (weak).** A BSA photo from inside Dudley's high bay shows a red-brown brick neighbour about 10-15 m away with continuous ribbon windows (operable hopper sashes) and deep brick spandrels. Its position fits Knoy's west face, but the source does not name the building, so it is treated as unconfirmed support for the estimated west-face ribbon windows.
- **Not Knoy.** These belong to the Gateway buildings and are not evidence for Knoy:
  - the cylindrical brick tower seen in several Gateway photos;
  - the long ribbon-window brick building in the BSA "Sutherland banner" photo.
- **Coverage gap unchanged.** After 72 more candidate images, there are still no photos of Knoy's S, W, N or NW faces. Those faces remain estimates.


## Research round 3 (2026-12-07, Split research lead): South, West, NW/NE, East Porch, Materials & Interior resolution

This section resolves the former `evidence_unobtainable` gaps on the South, West, North-West and North-East faces, refines the East entrance (`ENT` / `SED`) geometry, calibrates exterior colours against neutral snow, and adds 15 Purdue Polytechnic interior laboratory records. All new snapshots are in `audit/knoy_hall/second_pass/sources/` and indexed in `audit/knoy_hall/second_pass/reference_index.json` (`ecn_cam67_2020_south_west`, `ecn_cam67_mgl_bumps_timeline`, `ecn_cam68_2020_nw_west`, `flickr_69087768_west_nw`, `flickr_3609465860_east_porch`, `flickr_3608675023_east_sed_wrap`, `purdue_shorthand_1980s_east`, `gateway2018_p24_vector_cal`, `polytechnic_knoy_labs_2025`, plus proven `bsa_dudley_highbay_44`).

### 1. Neighbour identity correction and `bsa_dudley_highbay_44` proof
- **Lambertus Hall (`FID 433, LMBS`)** is the northern **N–S bar** immediately **west** of Knoy Hall across the service drive; **Dudley Hall (`FID 432, DUDL`)** is the southern **E–W bar** immediately **south** of Knoy Hall across the ~12 m Outdoor Working Area (verified from `audit/lambertus_hall` and `audit/dudley_hall` calibrated plans and GIS rings).
- In `bsa_dudley_highbay_44` (`bsa_n248`), factory-painted OSHA compass arrows (`N/S/E/W`) on the underside of the yellow CraneWerks bridge crane beam (`bsa_dudley_highbay_north_windows_knoy_south_proof.jpg`) prove the camera looks **West** inside Dudley's E–W Build@Scale High Bay, so the windows on the right are on **Dudley's North wall** looking directly **North** at **Knoy Hall's South face (`S`, `v25–v26`)**, corroborated by opposite-angle photo `bsa_n266`. (Note: vertical white lines on shaded brick in `bsa_n248` are an interior glass reflection of the green catwalk grating; `bsa_n266` and `cam67` confirm uniform running-bond brick.)

### 2. Universal masonry, window and coping rules (measured by brick-course counts + vector CAD)
- **Horizontal window module (`gateway2018_p24_vector_cal`, 6,253 vector segments fit to GIS `v0..v28` with 0.18–0.22 m residual):** **`3'-0"` (`0.9144 m`)** centre-to-centre mullion pitch across every ribbon window on the building (not 1.5 m). Operable bottom hopper sashes (~0.32 m tall) occur periodically (roughly every 3rd–5th pane).
- **Vertical storey module (`flickr_69087768_west_nw` direct brick count, 1 modular course = `2.67"` = `0.0677 m`, `66 courses = 4.470 m = 14'-8"`):**
  - **Ribbon window opening height:** **16 brick courses = `1.10 m`** (`FFL + 1.20 m` sill to `FFL + 2.30 m` head on typical L1–L4; `r01`'s 1.35 m height was ~0.25 m too tall).
  - **Signature double-soldier-brick sill apron (present directly under EVERY ribbon window on all faces, aligned with window jambs):** **8 brick courses = `0.54 m`** (`FFL + 0.66 m` to `FFL + 1.20 m`), consisting of:
    1. upper vertical soldier course (`8"` = `0.203 m`),
    2. two horizontal running-bond stretcher courses (`0.135 m`),
    3. lower vertical soldier course (`8"` = `0.203 m`).
    Wide vertical mortar joints make the two soldier courses read as two pale vertically-ribbed stripes separated by a thin red-brick band (`flickr_69087768`, `flickr_3609465860`, `cdm1125`, `cam67`).
  - **Running-bond brick spandrel:** **42 brick courses = `2.83 m`** between lower window head and upper sill apron.
- **Coping distribution (`ecn_cam67_2020_south_west`, `purdue_shorthand_1980s_east`, `bldg75`, `cdm1125`):**
  - **Pale light-grey/cream painted sheet-metal coping (`~0.16–0.18 m` face height with drip lip):** ONLY on the **1-, 2-, and 3-storey stepped East/NE terraces and entrance fascia** (`ENT`, `SED`, `R1_NE`, `R2_terr`, `R3_terrNE`).
  - **Thin flush dark-brown/bronze sheet-metal gravel stop (`~0.08–0.10 m`, NO pale band):** on **ALL 4-storey main parapets (`R4_south`, `R4_north`), the 3-storey SW setback (`R3_strip`), the Penthouse (`R5_PH`), and the NW Tower (`R5_T`)**.

### 3. Complete measured per-face opening schedule (Round 3 updates)

| Face (`u` along `FACE_LINES`) | Storeys | Measured / verified schedule (`0.914 m` pane module; `z = FFL + 1.20..2.30` unless noted) | Sources |
| --- | --- | --- | --- |
| **`S`** (`v25 -> v26`, `32.35 m`) | 4 (steps at `S4a` `u=25.73`) | **East `u = 0..6.91 m` (Stair `2S01`):** solid brick on L2–L4; at **L1** recessed double egress door `u ≈ 1.4..3.2 m` (`z = 0.45..2.70`) + wall sconce + concrete areaway rail. **L1–L3 ribbon strips:** `u = 6.91..31.60 m` (`24.69 m` = **27 panes** each). **L4 ribbon strip:** `u = 6.91..24.28 m` (`17.37 m` = **19 panes**, stopping 1.45 m east of `S4a`). | `ecn_cam67_2020_south_west`, `gateway2018_p24_vector_cal`, `bsa_dudley_highbay_44` |
| **`RS4S_e`** (`S4a -> S4b`, `30.46 m`, faces W over `R3_strip`) | L4 riser | **NOT blank!** From `S4a` (`u=0`, south) going north: **6-pane L4 strip** (`u ≈ 1.0..6.5 m`), **tan metal roof-access door/panel** (`u ≈ 6.5..8.3 m`, behind silver exhaust duct rising from `R3_strip` + 4 white roof curbs), then **22-pane L4 strip** (`u ≈ 8.3..28.4 m`). | `ecn_cam67_2020_south_west` |
| **`W3`** (`v26 -> v2`, `32.21 m`, 3 storeys to `R3_strip`) | 3 | **SW corner `u = 0..5.8 m`:** solid brick on all floors. **L1:** **6-pane strip** `u = 5.8..11.3 m`; former MGL connector / post-2021 double service door near `u = 13.8..15.8 m` (`y ≈ -31.8`); **14-pane strip** `u = 18.2..31.0 m`. **L2:** **0 windows (100% solid blank brick!)**. **L3:** **28-pane continuous strip** `u = 5.6..31.2 m`. | `ecn_cam67_2020_south_west`, `gateway2018_p24_vector_cal` |
| **`JOG_2_3`, `W_3_4`, south `W_4_Pw` & `PH`** (`v2 -> v3 -> v4` to `y = +4.85..+5.0 m`) | 4 + L5 PH | **0 windows (100% solid blank brick!)** housing offices `201–201A`, restrooms `200/299`, Stair `2S02` (`y = -2.0..+5.0 m`) and Penthouse above (`PH_N` at `y ≈ +4.85 m` is 100% blank; `PH_S` at `y = -3.75 m` carries the tan L5 door, safety-cage ladder and small louver). | `ecn_cam67_2020_south_west`, `ecn_cam68_2020_nw_west`, `gateway2018_p24_vector_cal` |
| **North West-bar wall (`W_N`)** (`y = +4.85..+5.0` to `v9` `y = +24.83`, `19.98 m`, wall at `x ≈ -15.76 m`) | 4 | Both LiDAR and `p24` put the square step east to `x ≈ -15.76 m` at `y ≈ +4.85–5.0 m` (coplanar with `PH_nw`, north face of Stair `2S02`). **L1:** recessed **4-leaf dark-bronze entrance** (`y ≈ +12.5..+16.2 m`, no transom, lintel head `z ≈ 2.65–2.75 m`) with wall sconces, paved walk and 5–6 square concrete bollard-seats. **L2, L3, L4:** continuous **18-pane ribbon strips** (`16.46 m`, symmetric `~1.76 m` brick piers at each end). | `ecn_cam67_2020_south_west`, `flickr_69087768_west_nw`, `gateway2018_p24_vector_cal`, `lidar_2018_ql2` |
| **West 1-storey GIS bumps** (`v4–v7`, `v27–v1`) | (demolished 2020) | Proven 1-storey MGL connectors (`cam67` 2019-12-21 present -> 2020-06-01 demolished scars -> 2021-03-17 brick wall repaired flush/straight). *Gate note:* preserve `x_min = -22.46 m` via `KNOY_Footprint_Reference_Wire` / ground-level paved pads rather than 4.4 m brick boxes if `no_footprint_regression` permits, or retain documented low pads. | `ecn_cam67_mgl_bumps_timeline`, `rea_gateway_site_plan` |
| **`NW_9_10`** (`v9 -> v10`, `5.42 m`) | 4 | **4-pane ribbon strips** (`u = 0.66..4.32 m`, `3.66 m`) on **L1, L2, L3, L4** (3+ panes and double-soldier apron directly visible on L1/L2 in `flickr_69087768`). | `flickr_69087768_west_nw`, `gateway2018_p24_vector_cal` |
| **`TW_*` NW Tower** (`v10..v13`, Freight Elevator `2E02`) | 5 | **100% solid blank brick** on outer street faces (`TW_10_11`, `TW_11_12`, `TW_12_13`) and on `TW_ne_sw`; on **SW-facing `TW_sw_10` (`T_sw -> v10`)** above `R4_north` sits the **tan L5 roof-access door** (`~0.5..1.5 m` NW of `T_sw`) + small sconce; on **NE-facing `TW_13_ne` (`v13 -> T_ne`)** sits the **galvanized caged walk-through roof ladder** (`u ≈ 3.8 m` from `v13`, `z = 18.73..24.52 m`); flagpole (`US` over `Indiana`) on roof (`§6`). | `ecn_cam67_2020_south_west`, `ecn_cam68_2020_nw_west`, `gateway2018_p24_vector_cal` |
| **`NW_13_14`** (`v13 -> v14`, `21.65 m`) | 4 | **L2–L4:** continuous **19-pane ribbon strips** `u = 0.60..17.97 m` (`17.37 m`); **solid brick** `u = 17.97..21.65 m` behind Stair `2S03` (`Stair A`). **L1:** recessed double egress door `u ≈ 1.0..2.8 m` + **15-pane strip** `u ≈ 4.25..17.97 m`. Interior windows confirmed in `KNOY 374/376`. | `gateway2018_p24_vector_cal`, `liu_dissertation_fig3_19d`, `polytechnic_knoy_labs_2025` |
| **`NE14`, `NE16`, `NE18`, `NE20` & `J15`, `J17`, `J19`** | 4/3/2/1 | **`NE14` (`v14–v15`):** **0 windows — 100% solid blank brick** on L1–L4 (Stair `2S03` + janitor `280`; confirmed by `p24` 0 ticks and `cdm1125` right edge). **`J15` (`v15–v16`):** Stair `1S03` double egress door at L1 (`Liu` plan), small 2-pane corridor/janitor window or blank above. **`J17`, `J19`:** blank brick. **`NE16` (L1–L3), `NE18` (L1–L2), `NE20` (L1):** centred **6-pane strips** (`5.49 m` at `0.914 m` pitch, ~1.7 m brick piers each side; `p24` + `Liu` + `K-SV25`). | `gateway2018_p24_vector_cal`, `earchives_pbuildings_1125`, `liu_dissertation_fig3_19d` |
| **`SB_E`**, **`CH_A`**, **`D`** | 4 | **`SB_E`:** `u = 1.25..23.20 m` (**24 panes** at `0.914 m`, 2.65 m brick pier at `v25` for Stair `2S01`). **`CH_A`:** L1 centred **6-pane strip** (`u ≈ 1.5..7.0 m`); L2–L4 **8-pane strips** wrapping corner `v23` from `D` (`u = 0..7.85 m`). **`D`:** stepped ribbon strips at `0.914 m` pitch wrapping `v23` (**L2 = 8 panes, L3 = 18 panes, L4 = 28 panes** with LiDAR risers `S1 x=+4.55`, `T32 x=-1.95`, `T43 x=-8.35`; `§5(a)`). | `gateway2018_p24_vector_cal`, `lidar_2018_ql2`, `purdue_shorthand_1980s_east`, `bldg75` |
| **`ENT` & `SED` (1-storey East entrance & diagonal)** | 1 | **Overhanging brick fascia (`z ≈ 3.35–3.40 m` soffit to `6.10 m` brick top + `~0.17 m` pale painted-metal coping to `6.27 m` LiDAR parapet):** projects ~`0.45–0.60 m` forward over the recessed lower `ENT`/`SED` walls and **cantilevers freely over the porch from `u ≈ 5.71–5.75 m` (projective cross-ratio on `p38`/`featured`) to `u = 13.443 m` (`v23`) with NO corner pier at `v23`**. Under the porch: north brick cheek wall at `u ≈ 5.73 m` (`~2.80 m` deep); south wall is the **straight NW continuation of `CH_A`** past `v23` to `(7.30, -12.25)` (`u ≈ 11.07 m`), with 4 square concrete bollard-seats in front; back wall at `2.80 m` depth (`u ≈ 5.73..11.07 m`, `5.34 m` = **6 bays × `0.89 m`**) is `[sidelite | double door | double door | sidelite]` dark-bronze storefront (`z = 0.45..2.60 m`) + 6-lite transom (`z = 2.60..3.38 m`); pale warm-grey/off-white flat soffit ceiling (`z ≈ 3.38 m`). **Signage:** cast brushed-aluminum **flared-serif** caps `"KNOY HALL OF TECHNOLOGY"`, cap height **`0.33–0.37 m`** (5–5.5 courses), projective span **`u ≈ 1.77..11.39 m` (`9.62 m`, modeler homography estimate on `p38`/`featured`; `K` inset ~2.05–2.4 m from `v23`, `Y` inset ~1.77 m from `v22`)**, centred at **`z ≈ 4.43 m`** on the `3.38..6.27 m` fascia. **North of porch (`ENT` `u = 0..5.73 m`) & `SED` (`v22 -> v21`):** `~1.9 m` brick pier (`u ≈ 3.83..5.73 m`), then **4–5-pane strip** (`u = 0.0..3.83 m`, dark glass `z ≈ 2.40..3.35 m` right under soffit, **permanent 8-course [`0.54–0.61 m`] double-soldier-brick masonry sill apron** `z ≈ 1.80..2.40 m` with vertical mortar joints every `0.068 m`, mullions stopping at the bronze sill on top of the soldier course) **wrapping re-entrant corner `v22`** into a **15–16-pane strip** along `SED` (`~14.5 m`), terminating against a **flush `2.85 m` brick pier** at the NE (`v21`) end! Confirmed unchanged through 2018–2023 photos. | `flickr_3609465860_east_porch`, `flickr_3608675023_east_sed_wrap`, `earchives_pbuildings_1125`, projective map (`p38`/`featured`) |

### 4. Snow-calibrated material colour reference (`flickr_3609465860` snow WB + daylight `p38`/`hist152`)
- **Red-brown modular brick (`8" × 2.25" × 3.63"`, running bond, ~15–20% dark brown/charcoal flashed stretchers):** snow-calibrated neutral-daylight blend sRGB `#8a6b63`–`#92746b` (`lin 0.25–0.29, 0.15–0.17, 0.12–0.15`, HSV `13°–17°, sat 0.28–0.42, val 0.54–0.58`; direct warm sun `p38` `#8d604e`, `HSV 16.9°, 0.44, 0.55`).
- **Mortar & double-soldier sill apron:** light warm grey-buff mortar (sRGB `~#b5aba2`, `lin ~0.45, 0.40, 0.36`, flush/slightly concave joints); soldier-apron macro blend ~12% lighter than field brick due to closely spaced `2.67"` vertical mortar joints.
- **L1–L3 terrace coping (painted metal):** off-white / pale warm grey (snow-WB `#b5aca9`–`#dcd6ce` on clean vertical face, `lin ~0.46–0.68`, low saturation `0.05–0.10`). **L4 / R3_strip / PH / Tower cap:** dark bronze-brown sheet metal (`#3a322e`, `lin ~0.04, 0.03, 0.025`).
- **Ramp low-wall cap & square bollard-seats (cut Indiana limestone):** neutral light grey-buff `#c0bfc2` (`lin 0.53, 0.52, 0.54`, `HSV sat 0.02–0.08`).
- **Window & storefront frames:** dark anodized architectural bronze `#2a2422` (`lin 0.023, 0.018, 0.016`, `HSV ~17°, sat 0.18, val 0.16`, satin metallic roughness ~0.35).
- **Porch soffit:** light warm grey-white plaster/panel (`~#c8c4c0` intrinsic albedo `lin ~0.55`, reading `#3e3232`–`#554c4a` in deep porch shade).
- **Approach-walk & plaza concrete:** medium-warm weathered concrete (`hist152` sunlit `#bdb6a8` `lin 0.47`; open-sky shade `p38` `#605d59`; intrinsic base albedo sRGB `~#9e988e` / `lin ~0.33, 0.31, 0.27` so it does not blow out white in Cycles daylight).


### 5. Round 3b precision geometry checks (Request 9: LiDAR + vector CAD + dual-webcam cross-check)
- **`(a)` `D`-face NE terrace risers (`knoy_lidar_local.npz` `zh = z - 188.87 m` just north of `D`, plus `30'-0"` = 10-pane `0.9144 m` structural step & `bldg75`):**
  - `S1/B21` (`R2 -> R1` step, `9.75 -> 5.28 m`): LiDAR parapet/cliff is at **`x = +4.55 m` (`±0.15 m`)** (`r01` `4.70 m`), NOT `3.42 m` (the schematic `p24` diagram simplified all three NE steps ~1.1 m west of `v17/v19/v21` and of the real LiDAR/Esri roof edges).
  - `T32/B32` (`R3 -> R2` step, `14.22 -> 9.75 m`): LiDAR parapet/cliff is at **`x = -1.95 m` (`±0.15 m`)**.
  - `T43/B43` (`R4 -> R3` step, `18.68 -> 14.22 m`): LiDAR parapet/cliff is at **`x = -8.35 m` (`±0.15 m`)**.
  - Resulting `D`-face pane counts at `0.9144 m` module (wrapping `v23` at `x = 10.10`): **L2 = 8 panes**, **L3 = 18 panes**, **L4 = 28 panes** (`+10 panes = 9.14 m` along `D` = `6.46 m` in `x` per terrace step, leaving ~`0.55 m` brick jamb before each riser and ~`1.65 m` pier before `PH_n`).
- **`(b)` Post-2020 West 4-storey wall step (`y ≈ 4.85–5.0 m`, NOT `6.67 m`):**
  - Confirmed by **both** raw 2018 QL2 LiDAR (`Penthouse` `zh > 20.5 m` ends at `y = 4.56 m`, and the `x ≈ -16.8 m` outer wall steps east to `x ≈ -15.6 m` at `y = 4.65–5.0 m`) **and** `p24` vector CAD (north face of Stair `2S02` at `y ≈ 5.0–5.3 m`), **and** `cam67`/`cam68` (the `W_3_4` solid brick wall rises unbroken into the NW corner of the Penthouse with no separate step; `y = 6.67` was only the demolished 1-storey MGL bump vertex `v7`). Along `W_N` (`x ≈ -15.76 m, y = 4.85..24.83 m`, length `19.98 m`), the 18-pane L2–L4 strips (`16.46 m`) leave symmetric `~1.76 m` brick piers at both ends.
- **`(c)` `ENT` / `SED` L1 clerestory strip `z` heights:**
  - Three-photo projective readings (**dark glass `z = 2.50..3.29 m`** [`0.79 m` = 12 brick courses], **double-soldier brick apron `z = 1.96..2.50 m`** [`0.54 m` = 8 brick courses]) match direct brick-course counts on `cdm1125` and `flickr_3608675023` (12 courses glass + 8 courses apron) to `±0.02 m` and supersede the rougher `2.40..3.35` text estimate. (Main-block L1–L4 strips on `CH_A`, `SB_E`, `D`, `S`, `W`, `NW` remain 16 courses = `1.10 m` glass over 8 courses = `0.54 m` apron.)
- **`(d)` Penthouse face equipment (`PH_S`, NOT `PH_N`) & `W_N` West entrance:**
  - Dual-webcam check (`ecn_cam68_2020_08_25` from NNW vs `ecn_cam67_2020_06_01` from SSW) proves **`PH_N` (`y ≈ 4.85 m, x = -17.0..-9.2 m`) is 100% solid blank brick**. The Penthouse door, ladder and louver are all on **`PH_S` (`y = -3.75 m`, facing south onto `R4_south`)**: tan metal door `x ≈ -11.8..-10.85 m` (`z = 18.73..20.83 m`), vertical pipe + safety-cage roof ladder `x ≈ -9.8..-9.2 m` (`z = 18.73..24.2 m`), small dark square louver `x ≈ -9.0..-8.35 m` (`z ≈ 20.6..21.25 m`), plus a curved galvanized exhaust hood on `R4_south` at `x ≈ -6.5..-4.8 m`.
  - **`W_N` West entrance (`flickr_69087768`, `cam67`):** recessed `~1.2–1.5 m` at `y ≈ +12.5..+16.2 m` (`~3.7 m` wide), **4 equal dark-bronze glazed leaves**, **no transom**, brick lintel head at **`z ≈ 2.65–2.75 m`** (`~2.2–2.3 m` above `FFL1 = 0.45 m`, ~4 courses below the adjacent `NW_9_10` L1 window head, NOT `3.15 m`), centered dark square wall-pack sconce at `z ≈ 3.25 m`. Pre-2020 concrete ramp wall on south was removed with the MGL bump in 2020–21 for the flat paved service walk; 5–6 low square precast concrete bollard-seats (`~0.55 × 0.55 × 0.45 m`) line the walk north of the door.


### 6. Round 3c: NW Tower (`R5_T`) roof ladder & L5 door two-camera triangulation (Request 10)
Cross-projecting the six `R5_T` vertices (`v10, v11, v12, v13, T_ne, T_sw`) onto **4K `cam67`** (from SSW `(-62, -135)`) and **4K `cam68`** (from NNW `(-95, +130)`) (`audit/knoy_hall/second_pass/sources/ecn_cam67_cam68_nw_tower_ladder_door_zoom.jpg`):
- **L5 tan roof-access door face & position:** In `cam67`, the vertical brick corner `T_sw (-7.49, 24.31)` sits at pixel `x = 1034`, and the tan flush metal door (`x = 1010..1026`, `~0.95 × 2.10 m`, `z = 18.73..20.83 m`) sits **strictly left (NW) of `T_sw`** on **`TW_sw_10` (`T_sw -> v10`, SW-facing onto `R4_north`, length `6.31 m`)**, at **`u ≈ 0.5..1.45 m` NW of `T_sw`** (with a small wall sconce at `u ≈ 2.6 m`, `z ≈ 21.3 m`). `TW_ne_sw` (`T_ne -> T_sw`, SE-facing) is blank brick.
- **`(a)` Roof ladder face:** **`TW_13_ne`** (`v13 (-9.82, 31.01)` -> `T_ne (-5.19, 26.61)`, length `6.39 m`, **NE-facing** onto `R4_north`). In `cam67`, `TW_sw_10` and `TW_ne_sw` are completely clear of any ladder, while the cage top rises behind the parapet at `screen_x = +2.75..+3.65 m` (`0.59` along back-facing `v13 -> T_ne`); in `cam68` (viewing `TW_13_ne` nearly edge-on, `cos = +0.10`), the cage projects NE from `TW_13_ne` between `T_ne` and `v13` (`screen_x ≈ -1.85 m`), intersecting at the same spot.
- **`(b)` Position & elevation:** Centered at **`u ≈ 3.8 m` from `v13` toward `T_ne`** (`~2.6 m` NW of `T_ne`, local XY `≈ (-7.1, 28.4)`), starting on the **`R4_north` roof (`z = 18.73 m`)** and climbing to the **`23.45 m` tower parapet**, with `1.07 m` (`42"`) walk-through side-rail extensions reaching **`z ≈ 24.52 m`**.
- **`(c)` Form:** **Caged OSHA fixed ladder** (~`0.45 m` rung width, ~`0.70 m` safety cage from `z ≈ 20.9 m` to `24.5 m` with 3 visible upper horizontal hoops and vertical cage bars) and **two vertical walk-through side-rail posts** (`~0.65 m` apart, open pass-through gap in the middle, horizontal return bars down to the parapet coping — **not** a closed single-hoop goose-neck).
- **`(d)` Material / colour:** **Unpainted mill-finish galvanized steel / silver-grey aluminum** (bright metallic silver highlight in low SW sun in `cam68 2020-01-08`; neutral medium silver-grey against sky in `cam67`).


### 7. Round 3d: Roof PV & Solar-Thermal Calibration + Interior Cores/Labs Reconciliation (Requests 11–13)
- **Roof PV & Solar-Thermal Racks on `R4_south` (`z = 18.73 m` membrane; `audit/knoy_hall/second_pass/sources/knoy_roof_pv_lidar_ortho_calibrated.jpg`):**
  - *Why `r01` was ~2–3 m off:* `esri_world_imagery_z20` is an off-nadir oblique aerial whose `18.73 m` roof plane is relief-displaced `~+3.0 m` north (`+Y`) and `~-0.6 m` west relative to the `z = 0` GIS ring. Registering `indianamap_ortho_2023_knoy_roof_detail.jpg` (`27.23 px/m`) directly on the `R4_south` parapet rim (`x = -8.60..+16.78 m`, `y_S = -46.09 m`) and overlaying the **zero-parallax 2018 QL2 LiDAR 3D point cloud** (`knoy_lidar_local.npz`, flown 2018-04-20, one year after the 2017-04-18 PV install; `z_roof = 207.55 m` NAVD88 = `18.73 m` local), cross-checked against `polytechnic_news_2017_knoy_rooftop_pv.jpg` and 4K `ecn_cam67_2020_08_04`:
  - **2017 Photovoltaic (PV) Array:** **`x = -5.00 .. +8.85 m` (`13.85 m`), `y = -45.15 .. -42.85 m` (`2.30 m` horizontal projection)**, leaving only a **`0.75 m` (`2.5 ft`) single-paver walkway** behind the inner face of the South parapet (`polytechnic_news_2017_pv` + `cam67` show the lower PV rail flush with the South parapet cap!). **Module layout:** **`14 columns × 2 portrait rows = 28 modules`** (white-framed polycrystalline, each **`0.99 m × 1.65 m`**, `3.30 m` total slant), **south-facing** (perpendicular to `S` parapet, azimuth `~179°`), **tilt `45°` (`45–47°`)**, rising from lower edge **`z = 19.50 m`** (`+0.77 m` above roof on steel I-beam sleepers) to apex **`z = 21.85 m`** (`+3.12 m` above roof; LiDAR `z_max = 21.86 m`!). Rear aluminum A-frame legs extend north to `y ≈ -41.7 m` (note: the dark 14-column band at `y ≈ -42.8..-40.0 m` in `indianamap_ortho_2023` is the winter north shadow of the PV rack on flat roof membrane `LiDAR z_med = 18.70 m`).
  - **Solar-Thermal Collector Rack (north of PV across a `~3.3 m` clear roof aisle):** **`y = -39.50 .. -37.70 m` (`1.80 m` horizontal projection)**, **south-facing (`~179°`)**, **tilt `~45°` (`42–48°`)**, rising from **`z = 19.35 m`** to **`z = 21.15 m`** (`+2.42 m` above roof in LiDAR), split into **two sub-racks** on shared E-W steel I-beam dunnage rails:
    1. **West/centre flat-plate group:** **`6` portrait glazed flat-plate collectors** (`~1.22 m × 2.44 m` [`4' × 8'`] each in silver aluminum frames: 1 west collector + `~0.3 m` pipe gap + 5 contiguous collectors) at **`x = -3.60 .. +4.40 m`** (`8.00 m` span).
    2. **East evacuated-tube unit:** **`1` evacuated-tube collector module** (`~1.50 m` wide × `2.2 m` slant, parallel glass tubes visible in `polytechnic_news_2017_pv` far right and `indianamap_ortho_2023`) across a `1.4 m` gap at **`x = +5.80 .. +7.30 m`**.
  - **Steel dunnage sleepers & paver bed:** E-W structural steel I-beam rails on pipe pedestals (`z ≈ 18.73..19.15 m`) over concrete walkway paver strips spanning **`x = -5.80 .. +11.20 m, y = -45.50 .. -36.80 m`**, plus a small white rooftop curb/box near SE (`x ≈ +13.0..+14.2 m, y ≈ -45.2..-44.0 m`).
- **Interior Cores, L1 Core Layout & Lab Rectangles (`audit/knoy_hall/second_pass/sources/p24_liu_cores_and_labs_calibrated.jpg`):** Full vector coordinates for `2S02`, `2E01`, `2E02`, `ENT` vestibule/lobby, L1 West-core walls (`x = -17..-2, y = -12..+9 m`), and all 11 above-grade Polytechnic labs (`106`, `114`, `155`, `206`, `228`, `238`, `304`, `346`, `374`, `376`, `425`) are tabulated in `interior_layout.md` §3.


## Research round 4 (2026-12-09): N/NW/NE multi-epoch leaf-off aerial proof, L4 `D`-under-`PH` photo proof, 8-zone rooftop equipment schedule & `review_r01` reconciliation

This section addresses the unconsumed independent review of `r01` (`audit/knoy_hall/second_pass/review_r01/result.json`, commit `bdd5bec9e`, **6.20 / 10.0 exterior · 6.75 / 10.0 interior**, where `reference_coverage` failed on N/NE exterior coverage and missing cutaways) and adds four new source snapshots in `audit/knoy_hall/second_pass/sources/` (`indiana_multiepoch_nw_ne_tw_proof.jpg`, `indiana_ortho_2013_2023_full_roof_comparison.jpg`, `flickr_3608643465_knoy_east_winter_elev.jpg`, `earchives_pbuildings_2618_2634_aerial_and_b038.jpg`) plus six new source records in `audit/knoy_hall/second_pass/reference_index.json` (total **39 sources**, **19 viewpoints** in `research/second_pass/buildings/knoy_hall/viewpoint_log.json`).

### 1. Visual resolution of `NE14–NE20`, `J15–J19`, `NW_13_14` and `TW_10_11..TW_12_13` (`indiana_multiepoch_orthos_2005_2013_2023` + `purdue_gis_zip4_and_accessible_entries`)
Exporting native 6-inch (`0.15 m/px`) leaf-off spring State of Indiana orthophotos across **opposing flight lines** (`Indiana_2005_Imagery` & `Indiana_2013_Imagery` flown NW of Knoy vs `Indiana_2023_Imagery` flown SE of Knoy; `audit/knoy_hall/second_pass/sources/indiana_multiepoch_nw_ne_tw_proof.jpg`) tilts both the North-East and North-West perimeter walls open with zero foliage obstruction:
- **`NE14` (`v14 -> v15`, `9.54 m`, 4 storeys):** Directly sunlit in `Indiana_2023_Imagery` — **100% solid unbroken red-brown brick from grade to parapet (0 windows)**, visually confirming the `gateway2018_p24` 0-tick CAD schedule behind Stair `2S03` (eliminating `r01`'s 16 phantom panes).
- **`NE16` (`v16 -> v17`, `8.94 m`, 3 storeys), `NE18` (`v18 -> v19`, `8.91 m`, 2 storeys), `NE20` (`v20 -> v21`, `9.16 m`, 1 storey):** Directly sunlit in `Indiana_2023_Imagery` — **3, 2, and 1 centred dark horizontal ribbon-window bands** respectively (`5.49 m` = **6 panes** at `0.9144 m` CAD pitch), flanked by symmetric `~1.7–1.8 m` solid brick corner piers.
- **`J15` (`v15 -> v16`), `J17` (`v17 -> v18`), `J19` (`v19 -> v20`):** `Indiana_2023_Imagery` shows a **concrete egress sidewalk spur leading from `J15` to Northwestern Ave** (matching Stair `2S03` L1 discharge on `Liu` Fig. 3.19d), whereas `J17` and `J19` meet planted beds with **no walk and no doors** (confirming `r01`'s door on `J19` was swapped with `J15`).
- **`NW_13_14` (`v13 -> v14`, `21.65 m`, 4 storeys):** Tilted open to the NW sensor in `Indiana_2013_Imagery` — shadow-gamma inspection directly shows **three parallel dark L2–L4 ribbon-window bands starting ~`0.6 m` NE of `v13` and terminating cleanly ~`3.7 m` SW of `v14`** (`u = 0.60..17.97 m` = **19 panes** at `0.9144 m` CAD pitch; `u = 17.97..21.65 m` solid brick behind Stair `2S03`). At grade, `Indiana_2023_Imagery` shows a **concrete walkway spur meeting `NW_13_14` at `u ≈ 1.0..2.8 m`** from `v13` (confirming the L1 double egress door + **15-pane** strip `u = 4.25..17.97 m`).
- **`TW_10_11`, `TW_11_12`, `TW_12_13` (NW Freight-Elevator Tower outer walls) & `KNOY` GIS Accessible Entries:** Both `Indiana_2005_Imagery` and `Indiana_2013_Imagery` expose the NW tower walls down to grade as **100% solid unbroken brick with a triangular planted bed and zero doors or walks** (resolving `review_r01/window_counts.md` line 36: `r01`'s ground door on `TW_11_12` was false — the tower interior is occupied by Freight Elevator `2E02` hoistway). Live Purdue GIS `BldgAccessibleEntry_view` (`purdue_gis_zip4_and_accessible_entries`) independently registers the building's two accessible entrances at **`KNOY4` `(-13.07, +14.98)`** (the `W_N` recessed 4-leaf West entrance at `y = +12.5..+16.2 m`) and **`KNOY9` `(+7.47, -4.91)`** (the `ENT` East main entrance), with zero entries on `TW`.

### 2. Frontal winter East elevation proving L4 `D` strip under Penthouse (`flickr_3608643465_east_winter_elev`)
`audit/knoy_hall/second_pass/sources/flickr_3608643465_knoy_east_winter_elev.jpg` (camera `~[62.0, -4.5, 1.6]`, looking due West across the Grant St plaza in winter leaf-off) directly resolves `review_r01/window_counts.md` line 14 (*"D under the penthouse | L4 | hidden by the R3 terrace in every photo | unverifiable"*): from this frontal East viewpoint, the **L4 `D` ribbon window is clearly visible running directly beneath the blank brick Penthouse (`PH`) above the `R3` terrace parapet**, stopping `~1.6–1.9 m` SE of `PH_n` (`u = 1.94..27.54 m` = **28 panes** at `0.9144 m` pitch). It also confirms the crisp white/pale painted-metal coping on `R1`, `R2`, and `R3` stepped parapets versus flush dark caps on `R4`, `PH`, and `TW`.

### 3. Complete 8-zone rooftop equipment & walkway schedule (`indiana_ortho_2013_2023_full_roof_comparison` + `cam67` + `LiDAR`)
Registering the razor-sharp leaf-off `Indiana_2013_Imagery` and `Indiana_2023_Imagery` full-building orthophotos (`audit/knoy_hall/second_pass/sources/indiana_ortho_2013_2023_full_roof_comparison.jpg`) to each roof zone's parapet rim resolves `review_r01`'s *"generic rooftop boxes"* deduction (`-0.10` ext):

| Roof zone (`ROOF_Z`) | Verified rooftop features & asset-local positions (`±0.4 m`, measured on roof plane) | Sources |
| --- | --- | --- |
| **`R4_south`** (`18.73 m`) | (1) **2017 PV array:** `14 × 2 = 28` south-tilted (`45°`) portrait modules on steel I-beam sleepers at `x = -5.00..+8.85, y = -45.15..-42.85 m` (`z = 19.50..21.85 m`; replaced the 2013 `24`-panel array visible in `2013` ortho). (2) **Solar-thermal racks:** `6` portrait flat-plate collectors (`x = -3.60..+4.40`) + `1` evacuated-tube collector (`x = +5.80..+7.30`) at `y = -39.50..-37.70 m` (`~45°` tilt, `z = 19.35..21.15 m`, unchanged 2013–2023). (3) **Curved galvanized exhaust hood:** `x ≈ -6.5..-4.8, y ≈ -11.5..-10.2 m` south of `PH_S`. (4) **White circular dome vent:** `(x ≈ -4.0, y ≈ -8.2 m)`. (5) **Paired square grey/white exhaust fans:** `x ≈ +8.0..+9.0, y ≈ -31.5..-28.5 m`. (6) **SE square white curb/hatch:** `x ≈ +13.0..+14.2, y ≈ -45.2..-44.0 m`. (7) **Walkway pavers:** `~0.75 m` tan concrete paver path running N–S along `x ≈ -6.2 m` from `PH_S` (`y = -3.75`) to the PV/thermal bed (`y = -45.5`). | `indiana_ortho_2013_2023`, `knoy_roof_pv_lidar_ortho_calibrated`, `cam67`, `polytechnic_news_2017_pv` |
| **`R3_strip`** (`14.27 m`) | (1) **Vertical silver exhaust duct + 4 white roof curbs** along `RS4S_e` (`x ≈ -10.5..-9.0 m`, near `u ≈ 6.5..14 m` on `RS4S_e`). (2) **`2 × 2` grid of 4 square white exhaust/AC curb units** at the south end (`x ≈ -14.4..-10.2, y ≈ -45.4..-39.8 m`, each `~1.1 × 1.1 m`). | `indiana_ortho_2013_2023`, `ecn_cam67_2020` |
| **`R4_north`** (`18.73 m`) | (1) **NE rectangular metal roof hatch / exhaust curb** over Stair `2S03` at `x ≈ +7.4..+8.9, y ≈ +39.4..+40.9 m`. (2) **Square curb + white dome ventilator** tucked in the notch SW of `TW_sw_10` at `(x ≈ -10.8, y ≈ +25.8 m)`. (3) **Small circular white vent** near `RS43` parapet at `(x ≈ +2.0, y ≈ +27.2 m)`, plus perimeter walkway pad strip along `W_N` -> `NW_13_14`. | `indiana_ortho_2013_2023`, `cam67`, `cam68` |
| **`R3_terrNE`** (`14.27 m`) | **2 clustered square white curb units** against `RS43` riser at `(x ≈ -2.4..-0.6, y ≈ +20.0..+22.4 m)` + **1 square white curb unit** at `(x ≈ +4.5, y ≈ +29.5 m)` + rectangular perimeter walkway pad loop inset `~1.5 m` from parapet. | `indiana_ortho_2013_2023` |
| **`R2_terr`** (`9.79 m`) & **`R1_NE`** (`5.32 m`) | Rectangular perimeter membrane walkway pad loops inset `~1.5 m` from parapets on both terraces; **2 small white plumbing/exhaust vents** near SW end of `R1_NE` at `(x ≈ +8.6..+9.8, y ≈ +2.6..+4.2 m)`. | `indiana_ortho_2013_2023` |
| **`R5_PH`** (`22.40 m`) & **`R5_T`** (`22.40 m`) | **`R5_PH`:** square white roof curb/hatch (`~1.2 × 1.2 m`) at `x ≈ -13.8..-12.6, y ≈ -1.2..0.0 m`. **`R5_T`:** circular white dome ventilator near NW end `(x ≈ -12.2, y ≈ +31.3 m)` and flagpole (`US` over `Indiana`, top `z ≈ 28.4 m`) near SE end `(-6.75, +25.75 m)`. | `indiana_ortho_2013_2023`, `p38`, `cam67`, `cam34` |

### 4. Official Purdue GIS sub-grade datums & remaining explicit gaps
- **Sub-grade elevations resolved (`purdue_gis_zip4_and_accessible_entries`, `FID 560`):** Official Purdue GIS attributes give **Upper Basement / Mezzanine `M = -10.4 ft` (`-3.17 m` below `F01`)** and **Lower Basement `B = -22.0 ft` (`-6.71 m` below `F01`)**, corroborated by `earchives_pbuildings_2618_2634` (`pbuildings:2634`, second interior photo of `KNOY B038` two-storey below-grade high bay). Both levels remain intentionally excluded from 3D geometry (`z_min = -0.15 m`) per brief section 1.5 (`sp_render` ground-plane constraint).
- **Remaining minor explicit gaps:**
  1. *Eye-level frontal street photos of `NW_13_14` and `NE16/NE18/NE20`:* Street-level camera lines from Northwestern Ave are partially screened by trees (`K-SV25`); however, **off-nadir 6-inch leaf-off State of Indiana orthophotos (`2005`/`2013`/`2023`)** now directly confirm every solid vs glazed wall span and floor band on `NE14–NE20`, `NW_13_14`, and `TW`, while individual mullion subdivisions follow the universal `0.9144 m` (`3'-0"`) `gateway2018_p24` vector CAD module (`±0.22 m`) and `KNOY 374/376` interior window photos.
  2. *Unphotographed interior rooms & below-grade room plan:* While 11 above-grade labs (`106, 114, 155, 206, 228, 238, 304, 346, 374, 376, 425`), the East Lobby (`psd 4198`), and rooms `145, 178, 202, 208, 242, 256` have documented functions/photos, remaining perimeter offices and standard classrooms use repeatable era-consistent fit-outs labelled as estimates in `interior_layout.md`.
