# American Railway Building — exterior research

**Queue rank:** 22 · **stable ID:** `american_railway_building` · **model owner:** Unassigned
**Asset:** `modular/buildings/american_railway_building.blend`
**Pass status:** Focused exterior research saved with significant gaps; no modeling or model-readiness claim.

## Identity and current use

Purdue calls the building the American Railway Building (RAIL), at 500 3rd Street. The Purdue Historic Campus Facilities and Buildings Database records it as constructed in 1926 and still present, with two mapped footprint phases: 1926–1997 and 1997–present. Purdue Mechanical Engineering’s history says the American Railway Association built and equipped it for railway draft-gear research. The association later moved; Purdue’s historic record says the building became a Mechanical Engineering annex. The exact transfer and re-designation dates were not established in this pass.

Purdue’s current emergency-preparedness page describes a very small, two-storey Mechanical Engineering graduate workspace: first-floor student-organization office, focus booth, touchdown desks and work café; second-floor resident and hot desks. This is occupancy evidence, not an exterior survey.

## Footprint and height evidence

The cached Purdue campus GIS snapshot contains two records named American Railway Building at the same address. Their layer and geometry attributes resolve their roles:

| Feature | GIS classification | Snapshot geometry | Use in this pass |
| ---: | --- | --- | --- |
| FID 107 | `BLDG Building Primary`, occupied `Y`, 2 levels | 226.99 m² shape area; 63.46 m perimeter; 5-point closed ring | Primary building footprint candidate |
| FID 110 | `BLDG Building Equipment`, `RefName=Equipment`, occupied `N` | 19.93 m² shape area; 17.91 m perimeter; 6-point closed ring | Equipment feature; exclude from wall/roof outline pending a separate field identification |

The queue’s centroid uses FID 107. Its GIS shape area and the model audit’s retained local footprint area (~142.83 m²) do not agree. The model audit also cites a 2015 planning study’s approximate 2,500 gross square feet, which does not reconcile cleanly with either area when treated as two floor plates. Coordinate conversion, survey/source date, and footprint-phase differences have not been resolved; do not silently scale or combine these measurements. GIS `NUM_LEVELS=2`, its extrusion field, the historic photo, and the 2015 narrative all support two storeys. The project model’s estimated roof heights are not survey measurements.

The database’s 1926–1997 and 1997–present phase labels establish that the outline changed. This pass did not retrieve or register the two historical polygons, so it cannot describe what was added, removed, or rebuilt in 1997. FID 110 is an equipment-layer polygon in the cached campus GIS, not evidence of the earlier/later footprint relationship.

## Exterior evidence and view register

| View / source | What it supports | Limits |
| --- | --- | --- |
| Undirected corner view, Purdue ME history page, image captioned “American Railway Association building 1926” | Compact rectangular, two-storey brick mass; pronounced horizontal upper and lower trim; upper segmental/round-headed window group; smaller rectangular lower windows; a glazed entry at one end; low parapet-like roof edge. | Historic black-and-white image; camera direction, dimensions, materials beyond visible appearance, and later alterations are unknown. It is not a current condition record. Retained as `audit/american_railway/purdue_rail_history_1926.jpg`. |
| West elevation photograph reproduced in the 2015 Purdue/MSKTD ME–RAIL–HAMP study, printed p. 104 | Red/brown brick appearance, light-colored horizontal coping/belt, upper arched window family, lower rectangular openings, and a glazed door at the visible west end. The photograph provides a partial face-level opening schedule. | Small embedded photograph and oblique framing obscure the complete end and exact counts. The PDF is a planning study, not a measured as-built elevation. Retained page image: `audit/american_railway/study_page104_architecture_narrative.jpg`. |
| 2015 study, printed pp. 105–106 | Proposed first- and second-floor arrangements and a west-end entry/stair relationship; the narrative describes the existing west-side entrance and notes a potential south-side accessible ramp. | Proposed plans distinguish new work from program retained; they are not verified current/as-built plans and must not be used to assert exact exterior opening coordinates. |
| Purdue ME history and 2026 Emergency Preparedness page | Identity, approximate era, current departmental context and current occupancy. | No complete façade survey, roof plan, dimensions, or finish schedule. |
| Structurepoint project page | Renovation context: earlier renovations in 1950 and 1979; later graduate workspace conversion; site survey informed wall locations; stair relocation and new restroom/workspace planning were in the design scope. | The page text and project photos document design/renovation context, but do not constitute an as-built elevation or a fully dated condition survey. |

### Partial facade schedule

- **West (as labeled in the 2015 study):** the reproduced photograph shows repeated upper arched openings above lower rectangular windows and a glazed entrance. At least two upper arches and two lower windows are clear in the small view; the crop is insufficient for a reliable whole-face count. The study narrative identifies the west-side entrance and existing stair. Do not infer exact bay spacing from the image.
- **Historic corner view (direction unregistered):** both visible faces are brick. The face with the entry includes a narrow glazed door and small square/rectangular side lights or adjacent openings; the longer face shows a repeated upper arched row over small rectangular lower openings. The historic photo is useful for the original pattern, not current counts.
- **Other current faces:** no complete, registered north, south, east, or service-side photo set was obtained. The 2015 narrative mentions a possible south accessible ramp as a design consideration; it does not prove the ramp was built.

### Materials, roof, and massing

Visible sources support a red/brown brick exterior with light-colored horizontal belt/coping and contrasting window trim. The historic view and 2015 photograph show a simple low, flat-looking roof edge/parapet. No source inspected here establishes the concealed roof construction, parapet profile, drainage, rooftop equipment, or exact trim stone. The project audit’s “limestone” and roof/elevation measurements remain model-side interpretations or estimates, not independently verified material/survey facts. The small primary GIS ring is an irregular quadrilateral in geographic coordinates and should be resolved against the 1997-present historical footprint and a current survey before changing the existing asset outline.

## Gaps to preserve

1. Register both historic-database footprint phases to the current Purdue GIS FID 107 polygon; determine the exact 1997 shape change and whether FID 110 represents an actual rooftop/ground equipment pad.
2. Resolve the FID 107 GIS area versus the existing asset polygon and the 2015 study’s approximate gross floor area. Confirm measurement units, building/footprint phase, and whether the reported GSF includes all floors.
3. Obtain current, orientation-registered photographs of all four faces, corners, entry, and adjoining ME connections; establish present opening counts and any accessible-ramp work.
4. Obtain as-built elevations, a current roof plan, floor plans, measured dimensions, parapet/eave heights, and rooftop equipment/drainage evidence. Keep 2015 proposed layouts separate from construction records.
5. Verify brick, stone/trim, window-frame, glazing, and entry materials and identify the dates and visible exterior scope of renovation work.

## Sources consulted

- [Purdue Mechanical Engineering — History](https://engineering.purdue.edu/ME/AboutUs/History), including the image captioned “American Railway Association building 1926”; accessed 2026-10-30. Image URL: `https://engineering.purdue.edu/ME/AboutUs/History/railbldgext2.jpg`.
- [Purdue Historic Campus Facilities and Buildings Database — Buildings](https://collections.lib.purdue.edu/campus/buildings), American Railway Building (RAIL) entry; accessed 2026-10-30. Reports 1926–present and footprint phases 1926–1997 and 1997–present.
- [Purdue ME–RAIL–HAMP Study](https://engineering.purdue.edu/~frosch/Renderings/Masterplans/ME-RAIL-HAMP%20Study.pdf), Purdue Project 14607 / MSKTD Project 6682, dated June 30, 2015 (revision noted). Printed pp. 104–106 inspected directly; pp. 104–105 include the west-elevation photograph and narrative, followed by proposed plans.
- [Purdue Office of Emergency Preparedness — RAIL](https://www.purdue.edu/operations/emergency-preparedness/rail/), page revision 2026-03-30; accessed 2026-10-30.
- [American Structurepoint — Purdue University American Railway Building Renovations](https://www.structurepoint.com/product-page/purdue-university-american-railway-building-renovations); accessed 2026-10-30.
- `research/second_pass/shared/official_purdue_buildings_wgs84_snapshot.json`: cached official GIS attributes and rings for FIDs 107 and 110. Snapshot age and layer-specific semantics remain relevant limits.
- Existing asset review: `audit/american_railway/REVIEW.md`; used only to identify prior project claims and unresolved model-side discrepancies, not as independent physical evidence.

## Research-only disposition

Focused pass complete with gaps. No building geometry, master Blender file, placement, owner assignment, or grade was changed. The existing audit discrepancy and estimated heights remain unresolved; this dossier is not a modeling approval.


---

## Second-pass addendum (Rossen second pass, 2026-12-07, exterior-only mode)

Full source register: `audit/american_railway_building/second_pass/reference_index.json` (S01–S16). Detailed request/gap measurements: `findings_r02_requests.md` and `research_report.md` (this folder). Modeler checklist/matrix: `audit/american_railway_building/second_pass/{coverage_matrix.md,viewpoint_log.json,discrepancy_checklist.md}`.
Sources added in the second pass: current Purdue Emergency Preparedness photo (S03), 2017 American Structurepoint exterior + outward-window views (S05), six 2015 MSKTD plan sheets (S02 pp.105/106/109–112), 2018 Purdue CoE *Re-Envisioning* leaf-off SW+SE photo (S10), 2018-05-28 Flickr SW+NW alley photo (S11), 2005-11-19 Flickr frontal SW + full NW raking photo (S12), e-Archives 1926 scan (S13), Indiana 2018 LiDAR (S07), Esri aerial (S06), Indiana GIO 2023 3-inch leaf-off and 2025 6-inch leaf-on CC0 orthophotos (S14, S15), and Purdue Historic Campus DB phase polygons OBJECTID 50 & 52 (S16).

### Frame and footprint (resolved, including 1997 phase)

- GIS FID 107 is a rectangle 15.855 m x 8.282 m (true area 131.3 m2; the GIS shape area 226.99 is Web-Mercator m2, factor 1.725). Long axis rotated 39.37 deg from east (ex = (0.7731, 0.6343), pointing NE). Corners in the local frame: A (3.0249, 7.5735) N, B (8.2753, 1.1682) E, C (-3.9811, -8.8892) S, D (-9.2315, -2.4840) W.
- Faces: **SW** entrance face D->C (8.28 m), **SE** long face C->B with the side storefront door, **NE** short face B->A toward the ME building (about 3.8 m away), **NW** long face A->D facing the paved alley behind ME.
- GIS FID 110 ('Building Equipment', unoccupied) is a fenced equipment yard against the north half of the NE face, in line with the NW face, projecting 3.67 m; LiDAR returns there are 2.0–2.7 m.
- **1997 footprint phase resolved (S16):** Purdue Historic Campus DB `OBJECTID=50` (1926–1997, 2,800 sq ft; named *Mechanical Engineering Annex* 1955–1986, *Student Services Annex #2* 1986–1994, *American Railway Building* 1994–present) matches FID 107 at all four corners within 0.03 m. `OBJECTID=52` (1997–present, *"In 1997 an air conditioning unit was added to the American Railway building"*) is FID 107 unioned with FID 110 (247.19 vs 226.99 Web-Mercator m2). The 1926 brick shell never changed. The small bronze door canopy seen at the far right of S05 belongs to Mechanical Engineering's adjacent south entrance (~8 m east of B; S14, S15), not RAIL.

### Measured opening schedule (2015 plans at 76.7 px/m + S05, S10, S11, S12; centres u in m from left corner seen from outside)

| Face (left corner) | Upper floor | Ground floor |
| --- | --- | --- |
| SE (C) | 6 round-arched windows, 1.17 m wide, at u 2.05, 4.17, 6.85, 9.01, 11.68, 13.81 (pairs; piers 0.99 within a pair, 1.50 between pairs) | 4 windows 1.17 m at u 2.05, 4.17, 11.68, 13.81; matte-black/dark-bronze aluminium storefront at u 6.62–9.06 (2.44 m wide, head 2.35 m: fixed left sidelight u 6.67–7.41, single door leaf u 7.47–8.32 with left-stile pull, fixed right sidelight u 8.38–9.01; mullions at u 7.44 and 8.35 plumb with upper Arch 3 right jamb and Arch 4 left jamb; soldier lintel u 6.40–9.25; S05, S10) |
| NW (A) | 6 round-arched windows, 1.17 m wide, at the same u as SE (confirmed by S02 p.104, S12 full-face raking view, S05 spoint_00/04, and S11 post-2017 view of bays 5–6); **plus a dark 8-blade rectangular louver vent (~0.41 m W x 0.50 m H, z ~7.10–7.60 m) in the NW frieze centred over the 6th arch at u_NW = 13.81 m** (S11) | 6 windows 1.17 m at the same u; **no door** and all pre-2017 window AC units removed (S11, S12, S15) |
| SW (D) | rect windows 0.87 m at u 1.91 and 6.37; centre round arch 1.52 m at u 4.14 (the pre-2015 louver left of the tablet was bricked in during the 2017 renovation; S10, S11) | windows 0.87 m at u 1.91 and 6.37; entrance door ~0.98 m wide at u 4.14 inside a limestone surround (S03, S10, S11) |
| NE (B) | rect 0.87 m at u 1.91, centre arch 1.50 m at u 4.14, rect 0.87 m at u 6.37 (post-2017 black/dark-bronze sash divisions confirmed from inside by S05 spoint_00, from outside foreshortened by S05 spoint_02) | 2 windows (~0.9 m) at u 1.89 and 4.18 (heads and soldier lintels visible above the ~1.95 m yard fence in S05); north half (u > 5, behind Mech room and FID 110 yard) is blank |

### Vertical datums (m above grade)

Measured from the fitted 2017 photo (S05, anchored to LiDAR coping 9.66 m and the door threshold), brick course counts (0.0715 m/course in S03, S10, S11), and 2023/2025 orthophotos:
- **Base course:** continuous 3-course (~0.21 m) vertical-soldier brick water-table band near grade (z ~0.05–0.26 m above a thin ~0.05–0.08 m concrete foundation edge exposed near corner C, flush with mulch elsewhere; S10, S11).
- **Ground openings:** window masonry 1.39–2.35 with stone sills (bottom ~1.21) and 3-course brick soldier lintels to 2.57; SE storefront head 2.35 with concrete landing pad (~0.14 m curb, ~2.6 m wide x ~1.7 m deep, dark mat; S10, S14).
- **Upper openings:** sill top 3.48 (stone sill ~3.30–3.48); lower glazing bar 4.12; transom/spring 5.37 (5.43 on wider SW/NE arch); arch crown 6.06 on 1.17 m arches; narrow rectangular limestone keystones (~0.22 m wide) rising to 6.675.
- **Frieze, tablet, cornice & parapet:** continuous lower frieze band of vertical running-bond bricks z 6.68–7.035 on all four faces, terminated by limestone corner blocks (~0.33 m per face, z 6.675–7.095); SW limestone tablet z ~7.11–7.60; continuous upper frieze belt under the cornice = proud stretcher course z 7.615–7.695 plus rowlock course z 7.705–7.83; limestone cornice band 7.83–8.31 (projection ~0.20); brick parapet to limestone coping top 9.66 (LiDAR); roof membrane sloped ~2.1% toward SE (mean ~9.25 m, z = 9.16 + 0.021*v_from_SE in LiDAR).

### Signature details (photos S01, S02 p.104, S03, S05, S10, S11, S12, S13)

- **SW inscription tablet & BOTH '1926' date stones:** limestone tablet **AMERICAN RAILWAY | ASSOCIATION | BUILDING** centred on the SW arch (~5.45–5.68 m wide, z ~7.11–7.60 m), formed of **three stones** with two vertical mortar joints (between `RAILWAY` / `ASSOCIATION` and `ASSOCIATION` / `BUILDING`), a shallow recessed rectangular panel border (~3.5–4 cm margin), and incised Roman serif capitals (~65–72% of tablet height). **Both** limestone blocks over the left (u 1.91 m) and right (u 6.37 m) upper SW rectangular windows (~0.41 m wide = 2 bricks, ~0.26–0.30 m tall, z ~5.96–6.25 m) are **symmetrically centred on their window axes and BOTH are incised `1926`** (proved by grazing-sun S11 and S10; overcast glare hid the left `1926` in S03).
- **Frieze & masonry trim:** two continuous brick frieze belts wrap all four faces; narrow rectangular limestone keystones and small limestone impost blocks on every arch; brick rowlock arch rings; 3-course soldier lintels over rectangular windows and SE storefront; limestone sills and corner blocks; 3-course vertical-soldier base course. NW frieze carries a dark 8-blade louver vent (~0.41 x 0.50 m) centred over bay 6 (u_NW = 13.81 m; S11).
- **Windows (all four faces post-2017):** matte-black / dark-bronze aluminium frames; arched windows have a dark clear semicircular fanlight, springing transom bar, tall pale-green/clear vision pane (often with interior white roller shades partially drawn), lower bar and short bottom pane; upper rectangular windows have one horizontal bar at 4.12 m; ground windows are single frosted/pale-green panes (vision glass + white curtain in SW centre arch).
- **Entrances:** SW entrance has a full-lite black aluminium door in a limestone surround, card reader on left, two black domed gooseneck barn lights (~1.9 m), concrete stoop and mat. SE storefront (2.44 m, single door + two sidelights) has two matching domed gooseneck barn lights at the frame edges (u 6.44, 9.19) and a concrete landing pad with mat (S10, S14).
- **Roof (S07 LiDAR + S14 2023 3-inch ortho + S15 2025 6-inch ortho):** light-grey membrane, **no roof hatch** and **no rooftop HVAC**; **two matching dark vertical pipe vents** (~0.20–0.25 m dia, ~0.40–0.45 m high, well below the 9.66 m coping) near the longitudinal centreline at `(u_from_SW = 5.92 m, v_from_SE = 3.94 m; local -1.90, -2.09)` and `(u_from_SW = 9.23 m, v_from_SE = 3.71 m; local +0.80, -0.17)`, plus a low roof drain strainer (<0.10 m) at `(u_from_SW = 1.74 m, v_from_SE = 3.73 m; local -5.01, -4.90)`.

### Materials

Blended red to purple-brown brick with dark flashed units and mid-grey mortar (~71.5 mm course pitch); light buff Indiana limestone for tablet, `1926` blocks, keystones, imposts, sills, door surround, corner blocks, cornice and coping; matte-black / dark-bronze anodized aluminium window frames and doors; pale-green/frosted glazing on ground windows, lightly tinted vision glass with dark fanlights above; tan/khaki-bronze vertical-slat gate (~1.95 m high) on the SE side of the FID 110 equipment yard transitioning to dark bronze/black metal security fencing on the NE/NW perimeter (S03, S05, S10, S15).

### Remaining gaps

- **NW bays 1–4 post-2017:** bays 5–6 near corner D are directly photographed post-2017 in S11, all 6 upper arches are seen from inside in S05 (`spoint_00`/`04`), and all 6 bays are seen pre-2017 in S12 and S02 p.104; bays 1–4 exterior masonry details post-2017 are confirmed continuous by S15 (2025 alley ortho) and interior outward views, with minor uncertainty on whether a second frieze louver exists near corner A (none visible in S02 p.104).
- **NE lower wall & FID 110 yard interior:** NE upper windows (`rect-arch-rect`) and ground window heads/lintels are confirmed by S05 (`spoint_00` inside + `spoint_02` outside), and the 1997 AC yard origin and perimeter are confirmed by S14–S16, but the lower NE brick wall below the 1.95 m fence and exact condenser housing geometry inside the shadowed FID 110 enclosure remain estimated from plans, LiDAR (2.0–2.7 m) and 2025 ortho.
- **No architectural section drawings:** vertical datums are photogrammetric + brick-course-counted anchored to 2018 LiDAR coping (9.66 m, ±0.03 m). Interior remains out of scope (exterior-only rule of 2026-12-07).
