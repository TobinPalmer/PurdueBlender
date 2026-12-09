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


---

## Third-pass / Post-`review_r02` Construction Addendum (2026-12-09, `S17`–`S20` & 4K `S11`)

- **Starting point (`bdd5bec9e` independent review):** Revision `r02` (`d3daff2cde170e842a3b2509231e2f0787f640d3e5be812c22a0643ab7e7051d`) scored **9.50 / 10.0 exterior** (`windows 2.85/3.0`, `signature 2.40/2.5`, `proportions 1.95/2.0`, `materials 1.35/1.5`, `consistency 0.95/1.0`) with **7/7 exterior gates PASS** in [review_r02/result.json](../../../../audit/american_railway_building/second_pass/review_r02/result.json).
- **Canonical dossier files in this folder:** [coverage_matrix.md](coverage_matrix.md), [viewpoint_log.json](viewpoint_log.json) (`V01`–`V14`), [discrepancy_checklist.md](discrepancy_checklist.md) (`D01`–`D29`), [findings_r02_requests.md](findings_r02_requests.md), and [research_report.md](research_report.md).
- **New sources indexed in [reference_index.json](../../../../audit/american_railway_building/second_pass/reference_index.json):**
  - **`S11` 4K master (`3262 × 3914`, `4.45 mm/px` on SW):** [photo_flickr_2018_sw_nw_4k_details.jpg](../../../../audit/american_railway_building/second_pass/sources/photo_flickr_2018_sw_nw_4k_details.jpg)
  - **`S17` Structurepoint native NE zoom + interior-outward windows (`spoint_00/02/03/04`):** [photo_structurepoint_ne_and_outward_windows.jpg](../../../../audit/american_railway_building/second_pass/sources/photo_structurepoint_ne_and_outward_windows.jpg)
  - **`S18` / `S19` Elevated obliques (ECN `cam18` Math roof + Purdue 2017 WALC opening + 2015 CC BY 2.0 aerial):** [photo_elevated_obliques_ecn_walc.jpg](../../../../audit/american_railway_building/second_pass/sources/photo_elevated_obliques_ecn_walc.jpg)
  - **`S20` Multi-view brick & limestone linear-RGB calibration:** [material_brick_limestone_calibration.jpg](../../../../audit/american_railway_building/second_pass/sources/material_brick_limestone_calibration.jpg)

### 1. Defining Profiles & Depths Resolved at 4.45 mm/px (`S11` 4K, `S10`, `S03`, `S17`)

1. **SW Shouldered ("Eared" / Crossette) Limestone Door Surround (`D28`):**
   - `r02` modelled three flat unjointed limestone slabs; `S11` 4K (`photo_flickr_2018_sw_nw_4k_details.jpg`), `S03`, and `S10` prove a classical **shouldered architrave** framing the `0.984 m × 2.35 m` door masonry opening (`u_SW = 3.65–4.63 m`):
   - **Base plinth stones (`z = 0.00–0.26 m`):** `0.238 m` wide × `~0.045 m` proud of brick, top joint aligned with the 3-course vertical-soldier brick water table (`z = 0.26 m`).
   - **Vertical jamb shafts (`z = 0.26–2.09 m`):** `0.222 m` wide × `~0.035 m` proud of brick, with horizontal mortar joints at **`z = 0.26 m`**, **`z = 1.00 m`**, and **`z = 2.16 m`**.
   - **Crossette ears (`z = 2.09–2.66 m`):** At `z = 2.09 m`, the monolithic lintel/upper-jamb surround steps **outward `+0.050 m` on each side** (total ear-to-ear width **`1.528 m`**, `u_SW = 3.376–4.906 m`) via a `~0.06 m` tall chamfered/concave underside return.
   - **Inner fascia & top cornice cap:** Continuous `0.135 m` wide smooth inner fascia band recessed `~0.015 m` inside the `0.085 m` outer raised frame margin around both jambs and head; topped by a **`0.067 m` tall overhanging drip cap (`z = 2.59–2.66 m`)** projecting `~0.025 m` forward of the lintel face with dark rainwater soot beneath the drip.
2. **Gooseneck RLM Barn Lamps (`D27`, SW & SE entrances):**
   - Measured on `S11` 4K (`224.5 px/m`): circular cast wall canopy `dia = 0.142 m`, `thickness = 0.025 m` centred at `z = 1.90 m` (`u_SW = 2.99, 5.33 m`; `u_SE = 6.44, 9.19 m`); `18 mm` 180° gooseneck tube (`peak z = 2.08 m`, `0.20 m` wall-to-axis projection); vertical cylindrical socket housing `dia = 0.080 m`, `z = 1.88–2.01 m`; **shallow flared saucer reflector brim `dia = 0.245 m` (`r = 0.122 m`, `-18.7%` smaller than `r02`'s `r = 0.150 m` dome) and only `0.045 m` vertical brim height (`z = 1.78–1.83 m`)** with flat horizontal rim.
3. **4-Stone SW Limestone Tablet (`D28`, `AMERICAN | RAILWAY | ASSOCIATION | BUILDING`):**
   - `S11` 4K (`4.62 mm/px`), cross-verified in `S10` and `S03`, reveals a tighter **first vertical mortar joint right between `AMERICAN` and `RAILWAY`** (`24.65%` = `1.400 m` from left end) that vanished in `853×1024` downscales, alongside Joint 2 (`46.70%` = `2.653 m`, `RAILWAY | ASSOCIATION`) and Joint 3 (`77.38%` = `4.395 m`, `ASSOCIATION | BUILDING`). Thus the `5.680 m × 0.471 m` (`z = 7.115–7.586 m`) tablet comprises **4 ashlar blocks (`1.400, 1.253, 1.742, 1.285 m`)**, matching the `~1.3 m` cornice stone module above it.
   - The `~0.039 m` raised flat border (`~10 mm` proud) runs **only along the outer top, bottom, far-left, and far-right perimeter** — there are **no vertical raised bars** at the three interior mortar joints. Inside sits the `0.319 m` tall (`67.6%`) V-incised condensed Roman serif inscription.
4. **Limestone Cornice, Coping, Capped Corner Blocks & Slender Tapered Keystones (`D28`):**
   - **Cornice (`z = 7.83–8.31 m`, `0.20 m` max projection):** 3-part profile — lower bed fillet (`z = 7.83–7.91 m`, `+0.08 m` projection), main vertical fascia (`z = 7.91–8.15 m`, `+0.16 m`), and overhanging drip crown (`z = 8.15–8.31 m`, `+0.20 m`) — jointed into **7 ashlar stones on SW/NE (`~1.28 m` joint pitch)** and **~11–12 stones on SE/NW (`~1.38 m` pitch)**.
   - **Parapet coping (`z = 9.48–9.66 m`):** `0.18 m` tall limestone coping stones jointed at `~1.35 m` pitch with subtle vertical rainwater soot streaks below joints (`S10`, `S11 4K`, `S20`).
   - **Corner blocks (all 4 corners `A, B, C, D`, verified on `A` & `B` in `S17`):** `0.33 m` per face main block (`z = 6.675–7.035 m`, `0.02 m` proud) topped by a **separate `0.070 m` overhanging cap slab (`z = 7.035–7.105 m`, `~0.345 m` wide, `+0.012 m` prouder)**. Corner B also exposes a `0.25 m` tall limestone foundation quoin at `z = 0.00–0.25 m` (`S17`).
   - **Keystones (all 14 arches):** Slender 3.8:1 slightly tapered trapezoidal prisms (`bottom width = 0.14 m` at crown `z = 6.06/6.09 m` flaring `4.2°` per side to `top width = 0.236 m` at `z = 6.675 m`, `0.035 m` proud; `S11 4K`).
5. **Glazing & Interior Roller-Shade System (`D26`, all faces):**
   - Every post-2017 window uses **clear / lightly green-grey Low-E reflective vision glass** (dark clear glass in semicircular fanlights above `z = 5.37/5.43 m`), paired with **interior white/cream translucent roller shades** behind the vision panes (`S10`, `S11 4K`, `S03`, `S17`).
   - Specifically on **SW**: both upper flanking rectangular windows (`u_SW = 1.91, 6.37 m`), the central arch (`u_SW = 4.14 m`), AND the **left ground window (`u_SW = 1.91 m`)** show clear reflective glass with interior visibility (roller shades ~35% drawn on upper bays, fully open on ground-left showing the stair rail, and fully drawn on ground-right `u_SW = 6.37 m`). Replacing uniform opaque frosted-mint glass on SW upper flanking windows directly resolves `review_r02`'s `-0.05` window deduction.

### 2. NE Face, NW Alley & `FID 110` Coverage Verification (`S17`–`S19`)

- **NE face (`B -> A`) is directly photographed, not symmetry-inferred (`S17`):** `spoint_02` native `2096×1034` zoom (`photo_structurepoint_ne_and_outward_windows.jpg`) directly captures Corner B and Corner A capped blocks, both continuous frieze belts, plain running-bond brick across the NE frieze (proving **no NE tablet or louver**), plain brick above NE upper flanking windows (proving **no NE `1926` date blocks**), all three NE upper windows (`rect - arch - rect` black frames & shades, cross-checked from inside in `spoint_00`), a small white wall sensor/conduit box (`u_NE ≈ 1.45 m, z ≈ 2.65–2.90 m`), AND **through the vertical slat gaps of the 1.95 m khaki gate reveals the glass panes and white limestone sills (`z = 1.21–1.39 m`) of both NE ground windows (`u_NE = 1.89, 4.18 m`)**.
- **NW bays 1–6 interior-outward & alley check (`S17`, `S15`):** `spoint_00` and `spoint_04` show all 6 NW upper arches from inside; `spoint_03` (1F Work Cafe) shows NW ground bays 4–5 with matte-black single-pane rectangular frames and top roller shades; `S15` (2025 unshadowed ortho) confirms paved alley floor with zero doors or exterior units.
- **`FID 110` vs ME `FID 108` boundary (`G3` resolved):** In building coordinates (`bldg_x` along `C->B`, `bldg_y` along `C->D`), RAIL `FID 107` spans `x = [-7.93..+7.93], y = [-4.14..+4.14]` and RAIL `FID 110` spans `x = [7.92..11.62], y = [0.97..4.14]` (north half of NE end, added in 1997 for AC per `S16`), while the 1.95 m khaki slat gate screens the south half from Corner B toward ME (`x = 7.93..11.6`). The black slatted fence seen at the far right of `S03` back-projects to `bldg_x ≈ 13.1–13.4, y ≈ -4.3..-7.1`, outside `FID 110` inside Mechanical Engineering's adjacent service court (`ME FID 857/108`), so it is neighboring site context, not part of `american_railway_building`.

### 3. Multi-View Calibrated Material & Colour Table (`S20`)

| Surface / Element | Multi-View Evidence (`S03` overcast, `S10` daylight, `S11 4K` morning sun, `S05` afternoon sun) | Target Linear RGB / Procedural Specification (`D25`, `D28`) |
| --- | --- | --- |
| **Face brick (4 unit classes, `71.5 mm` course pitch)** | `S03` overcast SW pier: `mean_lin [0.201, 0.111, 0.101]`, **`chroma [0.487, 0.270, 0.243]`**, **`std_lin [0.125, 0.091, 0.085]`** (`S10` `chroma [0.486, 0.293, 0.221]`; `S11 4K` `chroma [0.474, 0.298, 0.228]`). `r02` rendered too red (`chroma_R = 0.510`) and half contrast (`std_lin = 0.060`). | **20% Flashed Charcoal-Purple:** `[0.055, 0.021, 0.020]` (`roughness ~0.78`)<br>**20% Dark Purple-Brown:** `[0.095, 0.039, 0.035]` (`roughness ~0.82`)<br>**40% Mid Red-Brown:** `[0.155, 0.075, 0.066]` (`roughness ~0.84`)<br>**20% Warm Buff-Salmon:** `[0.270, 0.150, 0.130]` (`roughness ~0.85`) *(photographic albedo estimates)* |
| **Mortar joints (`~9–10 mm` bed/head)** | Weathered cool light-buff/grey recessed ~3–4 mm (`S03`, `S11 4K`); near-flush in soldier/rowlock frieze bands. | Linear RGB `~[0.44, 0.43, 0.41]`, `roughness ~0.90`, recessed bump on running bond. |
| **Indiana limestone trim** (cornice, coping, 4-stone tablet, `1926` blocks, eared door surround, capped corner blocks, keystones, imposts, sills) | Warm pale buff/cream limestone (`S03`, `S10`, `S11 4K`) with ~3–4 mm darker grey mortar joints every ~1.28–1.40 m on cornice/coping and subtle dark grey rainwater soot streaks beneath coping joints and door-cap drip (`S20`). | Base linear RGB `~[0.52, 0.48, 0.41]` with subtle low-frequency stone-to-stone value variation (`±6%`) + subtle vertical drip/joint darkening (`~[0.32, 0.30, 0.27]`) under coping & lintel caps, `roughness ~0.76`. |
| **Window/door frames, NW louver & barn sconces** | Post-2017 matte-black / charcoal-bronze anodized aluminium frames (`~6 cm` sightline, recessed `~5 cm`), satin-black painted RLM barn sconces (`S03`, `S05`, `S10`, `S11 4K`). | Frame linear RGB `~[0.022, 0.021, 0.020]`, `metallic ~0.35`, `roughness ~0.42`; underside of lamp saucer reflector white (`[0.75, 0.75, 0.75]`). |
| **Glazing + interior roller shades** | Dark clear semicircular fanlights; clear pale-green Low-E reflective vision panes (`IOR ~1.50`) backed by off-white translucent roller shades (`S10`, `S11 4K`, `S17`). | Clear Low-E tint `[0.78, 0.86, 0.83]` (`transmission ~0.78, roughness ~0.04`) + off-white shade planes (`[0.68, 0.70, 0.66]`, `roughness ~0.85`) behind drawn zones. |

### 4. Interior Evidence & Construction Brief (Full 10/10 Exterior + Interior Scope, 2026-12-09)

Complete interior layout, vertical level datums, room-use zoning, material/colour tables, through-glazing visibility rules, and `r02` interior discrepancy items (`I01`–`I08`) are documented in **[interior_layout.md](interior_layout.md)** (`S21`–`S25` in [reference_index.json](../../../../audit/american_railway_building/second_pass/reference_index.json), scale diagram [diagram_asbuilt_2017_interior_floorplans.jpg](../../../../audit/american_railway_building/second_pass/sources/diagram_asbuilt_2017_interior_floorplans.jpg)):
- **Post-2017 completed renovation photographs (`S21a–d` Structurepoint + `S22a–b` Purdue CoE *Re-Envisioning* p. 11):** Exterior-background registration against `S06` (Potter red lean-to on SE, WALC north gable on SW, Gatewood brick wall on NW) proves `spoint_00` (`S21a`) looks **SSW** and `spoint_04` (`S21b`) looks **WSW** across the 2nd-floor open graduate workspace (20 mixed resident cubicles & perimeter hot desks, 2 banks of 2-tier grey lockers, 4 white drywall structural pilasters, matte-black `z = 6.85 m` open plenum with white hanging acoustic baffles & linear LEDs, `z_2F = 2.84 m` finished floor) toward the **Corner D (`SW-NW`) 8+8 slate-blue steel/cable/oak dog-leg switchback stair & full-height Teal Shaft** (confirming `S11 4K` where the stair mid-landing `z = 1.46 m` shows through `SW` ground-left `u_SW = 1.91 m`). On Floor 1 (`z_1F = 0.08 m`, soffit `2.50 m` / white deck `2.68 m`), `S21c, S21d, S22a` document the SW entry LVT, under-stair oak kitchenette sink, Work Cafe waterfall high-top table (`6` orange-pad stools), `6-station` Touchdown Desk Island, **Corner A** sliding-glass Teaming Room (round oak table), **NE** sliding-glass Focus Booth (`u_NE = 4.18 m`), and **Corner C** `3`-oak-door Restrooms/Mech core.
- **Plans, SMAS schedules & occupancy (`S02`, `S23`, `S25`):** 2015 Existing (`pp. 98–99`) & Proposed (`pp. 105–106`) plans (`76.7 px/m`), SMAS room schedules (`pp. 102–103`), Gerdes Code Study (`p. 25`: 2 storeys, **zero basement / slab on grade**), Technology Narrative (`p. 116`: `BDF 109` retained intact in **Corner B**), and Purdue OEP BEP + OMEGA (`RAIL 114` student-org office adjacent to `BDF 109` in Corner B).
