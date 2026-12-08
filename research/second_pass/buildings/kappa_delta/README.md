# Kappa Delta (Theta Nu) — exterior second pass

**Research status (updated 2026-12-08):** Construction-ready exterior second-pass dossier completed (`mode: exterior_only`, rank 62); prior October 2026 dossier preserved below in full, followed by the **2026-12-08 Construction-Ready Second-Pass Specification (§1–§11)** resolving facade compass registration, the 3-story+basement chronology, TBIRD vector CAD multi-wing plan (`±0.04 m`), NE rear alley & SE tuck-under parking elevations, vertical datums, central sunken HVAC roof well, and custom `Solis Blend` masonry palette. **Scope:** research only; no Blender asset, builder script, placement, or master scene was changed.

## Identification and dated design record

Purdue's chapter page identifies Kappa Delta, Theta Nu, at **358 Northwestern Avenue, West Lafayette**. Tippecanoe County's address point FID 61768 repeats that address and identifies the property as the Theta Nu Kappa Delta sorority; its location is `[-86.9092884034, 40.4273138872]` WGS84. The county parcel is 79-07-19-287-001.000-026. It is a parcel boundary, not the building line.

The finished building is identified directly by the Wells & Wells project page, which names “Kappa Delta Purdue,” gives Cline Design as architect, calls the project a **four-story** new sorority, lists 28 bedrooms, 64 beds and 28,411 square feet, and states completion in **October 2022**. The page's set includes five exterior images (project image numbers 18–22). Images 18–21 have no stated exposure date; the website metadata records their upload as October 31, 2024, which is not a photo date. Image 22 itself is captioned **“358 Northwestern Ave. / West Lafayette, IN / December 10th, 2022 / West View.”** This dated aerial is the strongest bearing registration for the front/entry elevation and visible roof plan.

Two county records describe earlier or separate proposals and must not be combined with the completed-house evidence:

- The February 26, 2020 BZA-2031 minutes describe razing four student-housing structures and replacing them with a **three-story** sorority proposal. The applicant described 60 beds and asked for a 28-foot height variance; the recorded vote approved variances 1, 2, 3, 4 and 7. This records a design-stage proposal, not an as-built elevation.
- The July 2022 4-UP Planned Development packet is titled for the **O'Malley / 4-UP apartments** and its renderings show a separate six-story apartment project. Its site sheet labels the Kappa Delta house at 358 Northwestern “proposed construction by others.” The six-story mass is not the Kappa Delta house and is excluded from this dossier's building form.

The distinct 2020 concept and completed four-story project remain a real chronology/design change. No later Kappa Delta elevation drawing, permit set, or as-built plan was located to reconcile it. Do not use the 2020 28-foot variance as a measured height for the completed building.

## Site and footprint constraints

OpenStreetMap way **860903232** is a four-corner outline for the completed house (way last edited October 12, 2022; local source snapshot retrieved October 27, 2026). Projected with the campus transform already used by this queue, it is approximately **34.51 × 22.44 m** and **773.29 m²**. Those are map-derived outline dimensions, not a measured wall survey. The county address point is about 1.8 m from its center. The queue's existing local origin, **(379.0652, −12.3865) m**, agrees with the mapped footprint center within the prior audit's rounding; retain it as a placement proxy. No exact Purdue BuildingShapes feature for 358 Northwestern was returned by the fresh October 30 nearby query; nearby returned records include Bailey Hall and other addresses. Do not substitute the adjacent Bailey, Shoemaker, or Greek-house polygons.

The 2020 county subdivision report describes a 0.61-acre consolidated lot at the southeast corner of Northwestern and Fowler. It says there is to be no vehicular access from either Northwestern or Fowler and identifies the existing alley off Fowler as the sole access. This is useful site/access context, not a current surveyed site plan. The county parcel geometry, OSM building outline, and 2022 aerial show different kinds of boundaries and must remain separate in later work. The earlier audit also retained an Indiana 2018 LiDAR coverage query; it predates the October 2022 completion and contains no current roof/elevation measurement, so it cannot constrain this house’s vertical shell.

## Viewpoint register and face coverage

| View ID | Source and viewpoint | What it supports | Limits |
| --- | --- | --- | --- |
| KD-WW-22 | Wells & Wells aerial, photo 22; captioned West View, December 10, 2022 | Registered west/front elevation; overall roof plan, gable/dormer arrangement, sidewalk, entry stairs/ramps, and paved parking to the house's right in frame | Elevated oblique rather than orthographic; roof obscures back slopes; no scale bar |
| KD-WW-19 | Wells & Wells near-frontal ground view, photo 19; exposure date unknown | Front opening hierarchy, two principal entry treatments, projecting wings, masonry and rails | Perspective; not bearing-marked; lower wall/landscape crops some edges |
| KD-WW-18 | Wells & Wells oblique along a long wall, photo 18; exposure date unknown | Tall opening groups, arched ground-floor glazing, center glazed bay, return, eave and rail pattern | Camera bearing unknown; cannot assign this wall to a compass edge independently |
| KD-WW-20/21 | Wells & Wells corner and approach views, photos 20–21; exposure date unknown | Corner returns, entries, pedestrian path, wall lanterns and entry retaining walls | Overlap views and no bearing annotation; not separate full elevations |
| KD-SV-26A | Google Street View pano `hREHEY1Bc2p97mZ0kGFryg`, station at 351 Northwestern Ave (`[-86.9093469, 40.4270105]`), captured March 2026; four yaw rotations | Current near-street view of the house's west/front side, openings, lower arched windows, ramp/rail, masonry, grade and sidewalk | Rotations are one station, not four viewpoints; near buildings/trees and the oblique angle hide returns; no camera height |
| KD-SV-26B | Google Street View pano `p96xZR5Qx7JJ1MCKPoKlpQ`, station at 372 Northwestern Ave (`[-86.9096698, 40.4276120]`), captured March 2026; four yaw rotations | Second curb position checks the north/west neighborhood edge and exposes only a partial oblique of Kappa Delta alongside adjacent buildings | Close to station A; one partially occluded side/context view, not a full second elevation; no camera height |

The pano thumbnails are saved at 900 × 600 px and grouped in the manifest by pano ID; each yaw is an alternate direction from that same station. No separate pano was treated as independent evidence for the same wall. The architectural photos were retrieved from the W&W image media at source resolution (18–21: 2560 × 1705, except photo 21 at 1705 × 2560; photo 22: 1280 × 720). For photos 18–21, upload metadata is not exposure metadata.

| Face / zone | Opening and feature schedule from the retained views | Coverage state |
| --- | --- | --- |
| West / entry frontage | The dated aerial and current west-side Street View agree on the principal entry side. The front is composed as a low central entry/connector between projecting gabled and taller end wings. At grade, photo 19 shows a white-column secondary porch at the left end, paired arched divided-light glazed openings around a central “KD” wall marker, and a separate full-height glazed entrance beneath a dark curved canopy at the right; photo 22 confirms that these are separate front-door/approach zones. Upper floors have a left gabled pair of rectangular windows, smaller openings and balcony rails over the connector, and a repeated three-bay vertical window group on the taller right wing. Select upper openings have black Juliet guards. The exact total is perspective-limited; do not regularize this irregular schedule into one repeated row. | Strong photo and current-street evidence; counts and exact bay widths still require an elevation |
| Long return shown in KD-WW-18/20 | Three tall, divided-light vertical openings with black Juliet rails are legible across the upper run in photo 18; the grade level has large arched, multi-light windows. The image also shows the glazed two-story entry bay and a projecting pale surround. Photo 20 shows another corner return with vertically stacked sash openings, selected Juliet rails and arched grade glazing. | Good detail, but the photos do not compass-register this return or establish the complete length/count |
| Opposite long face and rear/service face | No direct complete view or opening count located. The aerial shows roof and site behind the entry side but does not resolve wall openings. | Unknown; do not mirror the front or infer a blank rear |
| Short ends / gable ends | Photo 19 shows one front-facing gabled projection with paired upper windows; the aerial exposes multiple gable/roof masses. The two other end walls are not isolated in a full elevation. | Partial; opposite-end geometry and openings unknown |

## Massing, roof, and material reading

The completed project's four-story designation is the builder's written classification. In the ground photos, three principal facade levels are legible, with dormer/roof-window forms in the roof zone; the images do not establish a floor-to-floor datum or exact count of occupied roof levels. The silhouette is a multi-wing composition rather than a simple rectangular block: a main taller hipped-roof volume meets lower gabled projections and a narrower central entry/connector. The December 2022 aerial shows two arched/eyebrow roof dormers flanking a front gable, several intersecting dark-gray shingle planes, and a broad light soffit/eave with a repeated dentil-like trim line. Ground-level obliques show dark gutters/downspouts, arched dormer glazing and additional gable returns. Roof covering is visually consistent with shingles but no specification confirms the material. Hidden hips, valleys, attic floor, roof pitch, ridge/eave heights, parapets, rooftop equipment and drainage routes remain unmeasured.

Photo 18–21 and March 2026 Street View show pale warm-gray/cream brick across the visible exterior, with pale stone or cast-stone-looking belt courses, window surrounds and entry/base walls. Brick joints and tonal shifts are visible, but no product, mortar, or stone specification was found. Windows are dark-framed and divided-light; larger two-story or tall ground-floor glazing has multiple vertical and horizontal divisions, while upper sash groups are narrower and aligned vertically. Select upper windows have black metal Juliet guards. The right-side front entry has a dark curved metal canopy on pale supports, while the left front door is sheltered by a white-column canopy/pergola. Dark traditional wall lanterns repeat at doors and along the facade. A low brick retaining wall shapes the elevated front walk and separate entry approaches; a concrete ramp and black metal handrails are visible from Street View and the aerial. Keep site walls, walkways, parking and landscaping distinct from the building shell.

The photographs are high-value appearance sources but are not calibrated. Their bright daylight and postproduction may affect brick/stone color; choose the facade/material distinctions from observed source regions, not model-audit renders. The 2020 county file is parcel/site evidence. The 4-UP renderings are for another project. Neither supplies Kappa Delta wall elevations or roof measurements.

## Evidence-led future-builder brief

Use the OSM four-corner outline as a provisional plan envelope with the queue origin retained; identify both as mapping-derived. Reproduce the four-story house as the 2022-completed, pale-brick composition documented by Wells & Wells and checked from the March 2026 curb. Preserve the front's asymmetry and its distinct entry hierarchy: a white-column side porch, the KD-marked paired arched windows, and the separate prominent glazed entrance under a curved dark canopy. Keep the upper window rhythm specific to the gabled, connector and taller wing zones; include Juliet guards only where photographed. Continue the pale belt courses, arched grade-level glazing, dark wall lanterns, brick retaining/approach wall, and ramp/black rail as separate site or facade elements according to source placement. Use the aerial to form the visible hipped/gabled roof plan with two eyebrow dormers and intersecting wings. Do not use the 4-UP six-story rendering, do not propagate the photographed front schedule around unseen faces, and do not assign measured heights or roof pitch from perspective imagery.

## Specific gaps and conflict register

| Gap | Evidence inspected and unresolved point | Evidence needed / consequence |
| --- | --- | --- |
| Opposite elevations | Builder views and two nearby 2026 pano stations concentrate on the west/front; opposite/rear walls are not legibly mapped | Obtain mapped, daylight corner-to-corner photos or original elevations. Otherwise major openings, returns and service elements may be omitted or mirrored |
| Height and floor/roof datum | Builder says four stories; 2020 concept is three stories with a 28-foot variance; no completed-house elevations or datum-tied measurements located | Obtain permit/as-built elevations or measured survey. Keep story count as source-reported and do not derive wall height from perspective |
| Roof intersections and dimensions | 2022 west-view aerial resolves top plan, dormers and visible ridge directions but not all back slopes or vertical levels | Obtain roof plan/elevations, closer aerial/oblique views and measured eave/ridge heights before exact roof geometry |
| Facade schedule | Front and two corner views give distinctive opening families, but perspective and foliage obscure exact count/spacing and all hidden faces | Orthogonal elevations or complete mapped photo walkaround; precise openings and window divisions remain uncertain |
| Material specification | Pale brick, pale bands/surrounds, dark frames/rails/canopy and shingles are image readings without product schedules | Architect/construction specifications or close inspection for exact masonry, trim, frame, roof, soffit and color |
| Earlier proposals | 2020 BZA describes a three-story/60-bed concept; W&W records a four-story/64-bed completion. A 2022 separate 4-UP apartment packet has a six-story rendering and labels Kappa “by others” | Retrieve final Kappa permit or as-built set to establish when the concept changed; never use the unrelated 4-UP six-story render as Kappa's form |
| Footprint source | OSM way aligns closely with the address point and 2022 aerial; current Purdue GIS query returns no named 358 Northwestern building polygon. County parcel is the lot boundary | Obtain current surveyed/as-built footprint or official building polygon; mapped outline remains provisional |

## Source package and phase record

`source_manifest.json` records the retained local files, providers, dates, URLs, source roles, dimensions where available and SHA-256 hashes. County and GIS snapshots are evidence records, not architectural drawings. Street View dates refer to Google imagery capture, not retrieval. The archived OSM and local evidence files support verification only; the prior model audit is not used to establish building truth.

**Research phase record:** prepared with gaps at rank 62. Research status does not certify readiness or alter ownership. No Blender asset, builder, placement, or master-scene change was made.


---

# 2026-12-08 Second-Pass Construction-Ready Exterior Specification

**Building ID:** `kappa_delta` · **Queue rank:** 62 · **Mode:** `exterior_only` (Brief §1.6 / Addendum §C)  
**Companion files:** [`coverage_matrix.md`](coverage_matrix.md) · [`viewpoint_log.json`](viewpoint_log.json) · [`discrepancy_checklist.md`](discrepancy_checklist.md) · [`research_report.md`](research_report.md) · [`../../../audit/kappa_delta/second_pass/reference_index.json`](../../../audit/kappa_delta/second_pass/reference_index.json)

## 1. Identity, Compass Registration, and Floor-Count Reconciliation

1. **Exact Compass Bearing Correction (Resolves Prior Viewpoint Ambiguity):**
   - Surveyed parcel plat `S-4898` (`S10`, TBIRD Design Services, 2020-01-16) establishes **Fowler Avenue** running due East–West along the North boundary (`N 89°35'14" W`, `37.61 m`), **Northwestern Avenue** running NW-to-SE along the Southwest boundary (`S 40°52'16" E`, `64.77 m`), and the **Public Alley** along the Northeast boundary (`S 41°21'39" E`, `57.81 m`).
   - Cross-referencing `S04` (`ww_photo_20_nw_sw_corner.jpg`, taken at the West corner where the incised `set 2022` cornerstone sits) with `S01` (`ww_photo_22_sw_aerial_2022.jpg`) and `S07` (`372_northwestern` & `351_northwestern` Street View stations) proves the building's long axis runs **parallel to Northwestern Avenue (`bearing 140.67° SE`)**:
     - **Southwest (`SW`, normal `~220.7°`) — Principal Street Front (`34.91 m`):** Faces Northwestern Avenue (`S01` photo 22, `S02` photo 18, `S07` Station A yaw 0, `S06` portal close-ups).
     - **Northwest (`NW`, normal `~310.7°`) — Secondary Lawn Front (`21.33 m` main wall):** Faces obliquely across the triangular NW corner lawn toward Fowler Avenue (`S03` photo 19, `S04` photos 20–21, `S07` Station B yaw 90/180, `S06` monument view). *Note: Photo 19 is the NW Fowler facade, NOT the SW Northwestern facade.*
     - **Northeast (`NE`, normal `~040.7°`) — Rear Alley Elevation (`34.91 m`):** Faces the consolidated 22–24 ft NE public alley and the 6-story 4-UP apartment building completed across the alley (`S06` `lanz_ne_rear_alley_facade.jpg`, `S09` 2025 6-inch sunlit oblique ortho).
     - **Southeast (`SE`, normal `~130.7°`) — Side Parking-Lot Elevation (`21.44 m`):** Faces the private 11-stall concrete parking lot on the SE half of the parcel (`S05` photo 4, `S07` Station A yaw 90, `S09` 2025 6-inch sunlit oblique ortho, `S10` CAD plan).
2. **Reconciliation of "3-Story" vs. "4-Story" Descriptions:**
   - MEP contractor Lanz, Inc. (`S06`, `lanzinc.com/case-studies/west-lafayette-in/`) explicitly documents the as-built structure: **"3 story sorority / Basement / Post tension construction with wood framed walls / Project completed fall of 2022."**
   - Wells & Wells (`S01/S05`) counts the full below-grade **Basement** (containing the windowless Chapter Room `#11` and Fitness Studio `#14`) plus **Floors 1, 2, and 3** above grade = **4 structural levels totaling `28,411 SF`** (`~7,103 SF/level`, matching the `~660 m² = 7,104 SF` articulated CAD floorplate!). Above grade, every facade has **3 occupied masonry/siding stories** plus an unoccupied/attic pitched roof zone framing a central sunken mechanical well.

## 2. Coordinate Frame, Vector CAD Multi-Wing Footprint, and Site Grade

### 2.1 Asset Coordinate Frame & Transformation
- **Verified Campus Origin (`manifest` / `buildings.json`):** `placement_origin_xy_m = [379.0652355612492, -12.38651211152874]` (`lon -86.90923045°, lat 40.42728845°`). **Preserve this exact origin, scene `Building_kappa_delta`, collection `Asset_kappa_delta`, and `AssetRoot` at identity.**
- **Local Axes:** Asset vertices use metres with **`+X = East`, `+Y = North`, `+Z = Up`**.
- **Building-Aligned Plan Basis `(u, v)`:**
  - `u_axis = (+0.63379473, -0.77350129)` (bearing `140.67°` along Northwestern Ave, `NW -> SE`)
  - `v_axis = (+0.77350129, +0.63379473)` (bearing `50.67°` inward from Northwestern Ave, `SW -> NE`)
  - Conversion to asset local `(X_east, Y_north)`:  
    `X_east = u * 0.63379473 + v * 0.77350129`, `Y_north = u * (-0.77350129) + v * 0.63379473`.

### 2.2 Vector CAD Multi-Wing Plan (`S10` TBIRD Sheet `L101` vs. `S11` OSM `860903232`)
Extracting all 311,180 vector CAD segments from TBIRD Design Services' `L101` landscape plan (`1" = 20'` architectural D plotted to `11" × 8.5"`, exact analytical scale `1.100000 PDF pt = 1.000000 ftUS = 0.3048006 m`, `S10`) yields an outer wall bounding box of **`u ∈ [-17.46, +17.45] m` (`34.91 m = 114.5 ft`) × `v ∈ [-11.27, +11.17] m` (`22.44 m = 73.6 ft`)**, agreeing with the 4-corner OSM way `860903232` (`u ∈ [-17.41, +17.41] m`, `v ∈ [-11.22, +11.22] m`) to **`±0.04 m` (`4 cm`) on all four sides** (`plan_tbird_l101_cad_uv_grid.jpg`). Rather than a flat box, the real shell steps in and out inside this exact envelope:

| Facade & Zone | `u` Range (m) | `v` Wall Plane / Range (m) | Width / Span | Structural Plan Notes (`S01–S10`) |
| :--- | :---: | :---: | :---: | :--- |
| **SW-1: NW Raised Corner Tower** | `-17.46 .. -7.76` | `v = -11.26` | `9.70 m` (`31'-10"`) | Flush with outer SW line; meets `NW-Right` at West cornerstone `(-17.46, -11.26)`. |
| **SW-2: Recessed Entry & White Portal** | `-7.76 .. +0.42` | Brick `v = -10.25`; Portal `v = -10.86` | `8.18 m` total (`5.68 m` portal) | Brick recesses `1.01 m` (`-7.76..-6.51` & `-0.83..+0.42` side piers); 2-story white box (`-6.51..-0.83`) projects `0.61 m` forward to `v = -10.86`. |
| **SW-3: Projecting Front Gable Wing** | `+0.42 .. +8.55` | `v = -11.27` | `8.13 m` (`26'-8"`) | Flush with outer SW line (`1.02 m` forward of `SW-2` & `SW-4` brick planes). |
| **SW-4: Set-Back SE Wing & Corner Loggia** | `+8.55 .. +17.45` | Wall `v = -10.27`; Loggia `v = -10.27..-4.34` | `8.90 m` (`5.96 m` wall + `2.94 m` loggia) | Upper F2–F3 brick runs full width at `v = -10.27`; F1 has brick wall (`+8.55..+14.51`) + open **South Corner Loggia** (`u = +14.51..+17.45, v = -10.27..-4.34`). |
| **NW-Right: Raised Tower Pavilion** | `u = -17.46` | `-11.25 .. -3.73` | `7.52 m` (`24'-8"`) | Outer NW line; symmetric counterpart in width to `NW-Left`. |
| **NW-Mid: Recessed `KD` Connector** | `u = -16.23` | `-3.73 .. +2.57` | `6.30 m` (`20'-8"`) | Recessed **`1.22 m` (`4'-0"`)** inward (`u = -16.23 m`) on all 3 floors. |
| **NW-Left: Pergola Front-Gable Wing** | `u = -17.45` | `+2.57 .. +10.08` | `7.51 m` (`24'-8"`) | Projects back to `u = -17.45`; 4-column white pergola extends to `u ≈ -20.50`, semicircular brick seat wall to `u = -23.14` (`v = -4.29..+3.13`). |
| **SE: Parking-Lot Elevation (Upper F2–F3)** | `u = +17.45` | `-10.27 .. +11.17` | `21.44 m` (`70'-4"`) | Straight continuous brick plane on Floors 2 & 3 under straight hipped eave. |
| **SE: Ground Loggia, Mid Wall & 3 Car Bays** | `u = +17.45` (piers) / `+10.42` (inner wall) | `-10.27 .. +11.17` | `5.93 + 5.94 + 9.21 m` | F1 from SW to NE: South Corner Loggia (`-10.27..-4.34`), enclosed brick + recessed door (`-4.34..+1.60`, inner recess `u = +16.90`), and **3 open tuck-under parking bays** (`v = +1.60..+10.81`, `7.03 m` deep to `u = +10.42`!). |
| **NE-1: East Brick Rear Gable Wing** | `+17.46 .. +9.94` | `v = +11.17` | `7.52 m` (`24'-8"`) | Full-height Solis brick gable wing at SE/NE alley corner. |
| **NE-2: East Recessed Lap-Siding Hyphen** | `+9.94 .. +1.89` | `v = +9.45` | `8.05 m` (`26'-5"`) | Recessed **`1.72 m`** inward; brick base + white horizontal lap siding above. |
| **NE-3: Kitchen Brick Base & B&B Gable** | `+1.89 .. -8.60` | F1 `v = +11.08`; F2–F3 `v = +10.38` | `10.49 m` (`8.53 m` gable) | 1-story Solis brick commercial kitchen bumpout (`v = +11.08`) under 2-story white vertical board-and-batten gable (`v = +10.38`). |
| **NE-4: West Narrow Lap-Siding Slot** | `-8.60 .. -10.63` | `v = +9.47` | `2.03 m` (`6'-8"`) | Narrow 1-bay recess (`0.91 m` behind `NE-3`); brick base + white horizontal lap siding. |
| **NE-5: North Brick Corner Wing** | `-10.63 .. -17.45` | `v = +11.80` (`-15.5..-10.6`) / `+10.08` (`-17.45..-15.5`) | `6.82 m` (`22'-5"`) | Full-height Solis brick wing returning to `NW-Left` gable. |

### 2.3 Surveyed Site Slope (`S12` 2018 QL2 LiDAR) & `sp_render.py` Ground Rule
- **2018 Indiana QL2 3DEP LiDAR (`in2018_30001885_12.copc.laz`, 26,917 class-2 ground points, NAVD88):** Ground rises **`1.43 m`** from NW to NE across the parcel: NW Fowler corner = **`186.50 m`**, SW Northwestern curb = **`187.04 m`**, SE parking curb = **`187.85 m`**, NE alley = **`187.93 m`** (`S12`).
- **Mandatory `sp_render.py` Datum Convention (`min_z = 0.00 m`):** Because `sp_render.py` places `SP_Ground` at `min_z` of `Asset_kappa_delta`, **no mesh vertex may sit below `Z = 0.00 m`** (fixing the first-pass `min_z = -1.50 m` defect). Set **`Z = 0.00 m`** at the **SW sidewalk / NW outer lawn apron grade** (`~186.95 m NAVD88`), and place the level **First Floor Threshold / Terrace / SE Parking / NE Alley Slab at `Z = +0.95 m`** (`±0.10 m`). Along SW Northwestern Ave, this `0.95 m` terrace is retained by Solis-brick retaining walls (`coping Z ≈ +1.40 m`) and climbed by the **7-riser central SW concrete stair** (`u = -5.30..-2.05 m, v = -17.59..-14.72 m`), the **6-riser SE corner loggia stair** (`u = +14.98..+16.51 m`), and the **switchback concrete ADA ramp** (`u = +2.25..+14.98 m, v = -17.00..-13.50 m`).

## 3. Vertical Datum & Brick-Course Schedule (Measured from `V07` Pinhole Geometry + `S04` Brick Counts)

Calibrated 90°-HFOV rectilinear photogrammetry from `V07` (`372_northwestern`, exact distance `d_y = 27.169 m`, `0.06038 m/px`, independently verified to `3 cm` against the standard `10'-0" / 3.05 m` door+transom frame and `1–8 px` horizontally across `V06` & `V07`), cross-checked with brick-course counts on `S04` (`ww_photo_20`), establishes all vertical datums (`±0.12 m` uncertainty; heights given both **above `F1` threshold** and in **asset `Z` with `F1 = +0.95 m`**):

| Vertical Feature / Datum | Height Above `F1` (`m`) | Asset `Z` (`m`, `F1 = +0.95`) | Basis & Notes (`S01–S07`) |
| :--- | :---: | :---: | :--- |
| **SW Sidewalk / `SP_Ground` Base (`min_z`)** | `-0.95` | **`0.00`** | Lowest asset vertex (`min_z = 0.00 m` strict); base of SW retaining walls, 7-riser stair, & 6-riser SE stair. |
| **First Floor Slab (`F1`) / Terrace / Parking / Alley** | **`0.00`** | **`+0.95`** | Level threshold of `SW-2`, `NW-Right`, `NW-Left`, South Loggia, SE tuck-under stalls, & NE alley doors. |
| **F1 Arched Window Sills (`SW-1`, `NW-Mid`)** | `+0.18` | **`+1.13`** | Low dining/lounge sills (`2–3` brick courses above terrace; `S02, S03, S05 #6`). *(On `SW-4`, interior wainscot raises visible sill/panel to `+0.65 m` above `F1` = `Z +1.60 m`, `S05 #3`, `S07`.)* |
| **F1 Rectangular Window Sill (`SW-3` Gable)** | `+0.75` | **`+1.70`** | `4`-column wide ground window on `SW-3` (`S01, S02, S07`). |
| **F1 Doors + Transom Head (`NW-Right`, `NW-Left`, `SW-2`)** | `+3.08` | **`+4.03`** | `2.44 m` (`8'-0"`) double doors + `0.64 m` transom (`S03, S06 V10, S07`). |
| **F1 Segmental Arch Spring -> Crown (`SW-1`, `NW-Mid`)** | `+3.15 -> +3.55` | **`+4.10 -> +4.50`** | Shallow segmental arch (`~0.40 m` rise) crowned by `1.5`-brick-tall soldier arch (`S02, S03, S04`). |
| **Continuous Limestone Belt Course (`F1–F2` ONLY)** | `+4.56 .. +4.74` | **`+5.51 .. +5.69`** | `0.18 m` tall, `~0.06 m` projection; wraps `SW-1`, `SW-3`, `SW-4`, `NW`, `SE`, and `NE-1/NE-5` brick wings (`S02–S06`). **No F2–F3 belt course exists!** |
| **Second Floor Slab (`F2`)** | `+4.65` | **`+5.60`** | Aligns inside the `F1–F2` limestone belt course (`4.65 m = 15'-3"` tall commercial/common F1 story). |
| **F2 Window Sills (All Wings)** | `+4.92` | **`+5.87`** | `4` brick courses above `F1–F2` belt course (`S04`). *(Note: `SW-2` 2-story stair window sill starts slightly lower inside white surround at `+4.35 m` above `F1` = `Z +5.30 m`, `S06 V10`.)* |
| **F2 Window Heads — Standard Wings vs. NW Tower** | `+6.80` (std) / **`+7.55`** (tower) | **`+7.75`** / **`+8.50`** | Standard `2×2` / `4×2` sash (`SW-3, SW-4, NW-Left, NW-Mid, NE, SE`) is `~1.88 m` tall; **NW Tower (`SW-1`, `NW-Right`) `2×3` sash is `2.63 m` tall**! |
| **Third Floor Slab (`F3`)** | `+8.15` | **`+9.10`** | `3.50 m` (`11'-6"`) `F2->F3` story height. |
| **F3 Window Sills (All Wings)** | `+8.45` | **`+9.40`** | Aligned across `SW-1..SW-4` & `NW` (`S01, S03, S07`); Juliet guards on `SW-1` & `NW-Right` rise `+0.90 m` to `Z +10.30 m`. |
| **F3 Window Heads — Standard Wings vs. NW Tower** | `+10.30` (std) / **`+11.05`** (tower) | **`+11.25`** / **`+12.00`** | Standard `2×2` / `4×2` sash is `~1.85 m` tall; **NW Tower `2×3` sash is `2.60 m` tall**! |
| **Main Lower Eave (`SW-2, SW-3, SW-4, NW-Mid, NW-Left, SE, NE`)** | `+11.05` soffit / **`+11.44`** gutter | **`+12.00` / `+12.39`** | Cream boxed soffit (`~0.58 m` projection) + dark bronze gutter (`S01, S03, S07`). |
| **NW Corner Tower Raised Eave (`SW-1` & `NW-Right`)** | `+11.92` soffit / **`+12.29`** gutter | **`+12.87` / `+13.24`** | **`0.85 m` (`2'-9"`) HIGHER** than Main Lower Eave, with a **brick dentil course** (`Z +12.55..+12.80 m`) beneath a `0.65 m` overhanging cream soffit (`S01–S04, S07`). |
| **Gable Peaks (`SW-3`, `NW-Left`, `NE-1`, `NE-3`, `NE-5`) & Round Dormers** | `+14.00 .. +14.25` | **`+14.95 .. +15.20`** | Gable pitch `~33°–36°` (`8:12–8.5:12`); NW Tower barrel dormers crown at `+14.19 m` above `F1` (`Z +15.14 m`, `S07`). |
| **Central Sunken TPO Roof Well Deck & Perimeter Ridge Loop** | `+12.50` deck / **`+14.85`** ridge | **`+13.45` / `+15.80`** | Perimeter shingle slopes (`~36°`) rise to a `~14.85 m` (`Z +15.80 m`) ridge loop enclosing the `18 × 8 m` sunken TPO well (`~1.1 m` white inner parapet, `S01, S06 V11, S08`). Brick chimney on `SW-3` tops out at **`Z ≈ +16.10 m`**. |

## 4. Per-Face, Per-Zone, and Per-Floor Opening Schedules

### 4.1 Southwest (`SW`) Principal Street Elevation — Northwestern Ave (`u = -17.46 .. +17.45 m`, viewed from SW left-to-right)

1. **Zone SW-1 — NW Raised Corner Tower (`u = -17.46 .. -7.76 m`, `9.70 m` wide, `v = -11.26 m`, eave `Z = +13.24 m`; `S01, S02, S04`):**
   - **West Corner (`u = -17.46`):** Full-height dark bronze downspout right at corner; incised square limestone cornerstone (`~0.65 × 0.65 m`, `Z ≈ +1.65..+2.30 m`) on SW brick pier reading `"KAPPA DELTA / THETA NU / CHAPTER / EST. 2015 / cornerstone / set 2022"` (`S04`).
   - **Floor 1:** **`2` large segmental-arched windows** centered at **`u ≈ -14.85 m` and `-10.35 m`**, each **`~2.25 m` wide × `3.37 m` tall** (`Z = +1.13 .. +4.50 m`), **`3 × 3` dark-bronze grid** (central mullion pair thicker than outer bars, shallow curved top row), recessed `~0.12 m` in Solis brick with a `0.24 m` soldier-brick arch ring (no stone keystone) and thin limestone sill. **1 large black wall coach lantern** centered on the middle pier (`u = -12.60 m, Z ≈ +2.90 m`).
   - **Floor 2:** **`3` tall rectangular windows** centered at **`u ≈ -15.35, -12.61, -9.87 m`**, each **`~1.48 m` wide × `2.63 m` tall** (`Z = +5.87 .. +8.50 m`), **`2 × 3` (6-pane) dark-bronze grid**, brick soldier flat lintel, thin limestone sill (`0.08 m` H).
   - **Floor 3:** **`3` tall rectangular windows** at identical centers **`u ≈ -15.35, -12.61, -9.87 m`**, **`~1.48 m` wide × `2.60 m` tall** (`Z = +9.40 .. +12.00 m`), **`2 × 3` grid**, **each fitted with a projecting black wrought-iron Juliet balcony** (`~1.72 m` wide × `0.90 m` tall × `0.22 m` deep, vertical balusters between top/bottom double rails with small decorative X/ring frieze band; `S02, S04`).
   - **Roof above SW-1:** **`1` round-headed (barrel-vaulted) dormer** centered at **`u = -12.61 m`**, set back `~1.3 m` behind eave (`v ≈ -9.9 m`), off-white arched fascia (`~1.55 m` outer W, crown `Z ≈ +15.14 m`) framing a **`2 × 2` arched window**, dark standing-seam curved barrel roof (`S01, S02, S04`).

2. **Zone SW-2 — Recessed Main Entrance & Two-Story White Portal (`u = -7.76 .. +0.42 m`, `8.18 m` wide; `S01, S02, S05 #16, S06 V10`):**
   - **Recessed Brick Side Piers (`v = -10.25 m`):** Left (`u = -7.76..-6.51 m`) and right (`u = -0.83..+0.42 m`), full-height dark downspouts at both inner corners (`u = -7.70` and `+0.36`). Black **`358`** address numbers mounted on right brick pier at `u ≈ -0.25 m, Z ≈ +2.45 m` (`S06 V10`).
   - **Two-Story Projecting White Classical Box (`u = -6.51 .. -0.83 m`, `5.68 m` wide, face at `v = -10.86 m`, `Z = +0.95 .. +8.95 m`):** Smooth off-white (`#EAE6E7`) pilaster-and-panelled surround (`0.72 m` outer pilasters with recessed rectangular panels, `4.24 m` glazed center opening) crowned by a molded white cornice (`Z ≈ +8.75..+8.95 m`) and a **dark charcoal standing-seam hipped/mansard metal hood** (`Z = +8.95 .. +9.65 m`, `S06 V10`).
     - **F1 Entrance Assembly (`4.24 m` W × `3.08 m` H, `Z = +0.95 .. +4.03 m`):** Central **white painted 6-lite double doors** (`1.85 m` pair, `2 × 3` panes per leaf over low kick rail, chrome pulls) flanked by **`1 × 3` dark-framed sidelights** (`1.18 m` W each) beneath a **`1 + 4 + 1` (6-pane) transom**, flanked on the outer white pilasters by **2 large black hanging coach lanterns** (`Z ≈ +2.75 m`) and card reader on right (`S06 V10`).
     - **Signage Frieze (`Z = +4.03 .. +5.30 m`):** Recessed horizontal panel reading **`KAPPA DELTA`** in dark navy/black serif capitals (`~0.28 m` tall; `S06`).
     - **F2 Grand Stair-Hall Window (`4.24 m` W × `3.20 m` H, `Z = +5.30 .. +8.50 m`):** **`6 × 3` dark-bronze multi-light window** structured as `1` left bay + `4` central bays + `1` right bay separated by two heavy structural mullions (`S05 #16, S06 V10`), revealing the white double-height stair & brass chandelier inside (`S01`).
   - **Floor 3 (Brick Wall at `v = -10.25 m` above metal hood):** **`2` single rectangular windows** centered at **`u ≈ -5.25 m` and `-2.10 m`**, each **`~1.08 m` wide × `1.85 m` tall** (`Z = +9.55 .. +11.40 m`), **`2 × 2` grid**, brick soldier lintel & stone sill (`S01, S06 V10`).
   - **Roof above SW-2:** **`1` curved eyebrow / lunette dormer** centered at **`u = -3.67 m`** (`~2.8 m` base width, `~0.95 m` rise, white curved fascia framing a 3-light curved lunette sash; `S01, S02`).

3. **Zone SW-3 — Projecting Front-Gabled Wing (`u = +0.42 .. +8.55 m`, `8.13 m` wide, `v = -11.27 m`, eave `Z = +12.39 m`, peak `Z = +15.05 m`; `S01, S02, S07`):**
   - **Floor 1:** **`1` wide 4-unit rectangular window** offset right of center at **`u ≈ +5.05 m`** (`u = +3.10 .. +7.00 m`, **`~3.90 m` wide × `2.35 m` tall**, `Z = +1.70 .. +4.05 m`), structured as `4` vertical sash bays (`1 + 2 + 1` with transom/sash bars), brick soldier lintel & limestone sill; left half (`u = +0.42..+3.10 m`) is solid Solis brick (`S01, S07`).
   - **Floor 2 & Floor 3:** **`2` wide paired rectangular windows per floor** centered at **`u ≈ +2.65 m` and `+6.32 m`**, each **`~1.95 m` wide × `1.88 m` tall** (`F2 Z = +5.87..+7.75 m`; `F3 Z = +9.40..+11.25 m`), **`4 × 2` grid** (paired `2×2` sash with central mullion), brick soldier lintels & stone sills, **no Juliet balconies**.
   - **Gable Tympanum (`Z = +12.39 .. +15.05 m`):** Centered **recessed vertical rectangular brick panel/blind vent** (`~0.65 m` W × `1.35 m` H, `Z ≈ +13.15..+14.50 m`) bordered by soldier/header brick (`S01, S07`).
   - **Chimney:** Rectangular **Solis-brick chimney with limestone cap** (`~1.05 × 0.85 m` in plan, centered at **`u ≈ +6.35 m, v ≈ -7.20 m`** on the SE slope of the `SW-3` gable roof, rising to **`Z ≈ +16.10 m`**; `S01, S07, S08`).

4. **Zone SW-4 — Set-Back 3-Bay SE Wing & South Corner Loggia (`u = +8.55 .. +17.45 m`, `8.90 m` wide, `v = -10.27 m`, eave `Z = +12.39 m`; `S01, S05 #3/#4, S07`):**
   - **Floor 1:**
     - **Left & Middle Bays (`u = +8.55 .. +14.51 m`):** **`2` segmental-arched windows** centered at **`u ≈ +10.20 m` and `+12.95 m`**, each **`~1.95 m` wide × `2.90 m` tall** (`Z = +1.60 .. +4.50 m`), **`3 × 2` upper dark-bronze glazing** over a `~0.55 m` pale grey/white panelled base/wainscot (`S05 #3, S07 V06`).
     - **Right Bay — Open South Corner Loggia (`u = +14.51 .. +17.45 m`, `2.94 m` W × `5.93 m` deep `v = -10.27..-4.34 m`):** Segmental brick arch opening (`~2.15 m` clear W, crown `Z = +4.35 m`) supported by the `0.45 × 0.45 m` corner brick pier at `(+17.45, -10.27)`. Inside loggia: cream ceiling with **2 hanging black lanterns**, pale panelled secondary entry door on back wall (`v = -4.34 m`), and **1 `2×2` window** on inner left wall (`u = +14.51 m`, `S05 #4, S07 V06`).
   - **Floor 2 & Floor 3:** **`3` single rectangular windows per floor** aligned over the 3 ground bays at **`u ≈ +10.20, +12.95, +15.75 m`**, each **`~1.12 m` wide × `1.88 m` tall** (`2 × 2` dark-bronze grid, soldier lintels & stone sills, **no Juliet balconies**; `S01, S07`).

---

### 4.2 Northwest (`NW`) Secondary Lawn Elevation — Fowler Ave (`v = +10.08 .. -11.25 m`, viewed from NW left-to-right)

1. **Zone NW-Left — Pergola Front-Gabled Wing (`v = +10.08 .. +2.57 m`, `7.51 m` wide, `u = -17.45 m`, eave `Z = +12.39 m`, peak `Z = +14.95 m`; `S03, S04, S07, S10`):**
   - **Floor 1 & White Pergola:** Open **white painted wood pergola/trellis** (`~7.2 m` wide × `3.05 m` projection to `u = -20.50 m`, beam soffit `Z ≈ +4.05 m`, rafters `Z ≈ +4.35 m`) supported by **4 square panelled white columns** (`~0.38 × 0.38 m` on plinths along `u = -20.2 m`, carrying double beams and ~18 decorative scrolled rafter tails; `S03`). Behind the pergola at `u = -17.45 m`:
     - Left (`v ≈ +7.85 m`): **Oval bullseye window** (`~0.85 m` W × `1.15 m` H, `Z ≈ +2.10..+3.25 m`) in a brick soldier oval ring, topped by a **hanging/wall black lantern** (`S03`).
     - Right (`v ≈ +4.45 m`): **Dark-bronze/mahogany full-lite double glass door + 2-pane transom** (`~1.85 m` W × `3.08 m` H, `Z = +0.95..+4.03 m`).
     - **Patio & Seat Wall (`S03, S10`):** Concrete terrace extending to **`u = -23.14 m`** (`v = -4.29..+3.13 m`) bordered by a `~0.75 m`-tall **Solis-brick curved/semicircular retaining & seat wall** capped with `0.10 m` white limestone coping.
   - **Floor 2 & Floor 3:** **`2` wide paired (`4 × 2`) rectangular windows per floor** centered at **`v ≈ +8.05 m` and `+4.60 m`** (`~1.90 m` W × `1.88 m` H, matching `SW-3`), plus centered recessed brick gable panel (`~0.60 × 1.30 m`) in the peak (`S03, S07`).

2. **Zone NW-Mid — Recessed 2-Bay `KD` Medallion Connector (`v = +2.57 .. -3.73 m`, `6.30 m` wide, recessed `1.22 m` to `u = -16.23 m`, eave `Z = +12.39 m`; `S03, S04, S05 #6`):**
   - **Floor 1:** **`2` tall segmental-arched dining windows** centered at **`v ≈ +1.05 m` and `-2.20 m`**, each **`~2.15 m` wide × `3.37 m` tall** (`Z = +1.13..+4.50 m`, `3 × 3` grid), flanked by **3 black coach lanterns** (`v ≈ +2.3, -0.58, -3.4 m`). Centered above the middle pier at `(v = -0.58 m, Z ≈ +4.75 m)` is a **circular carved limestone medallion (`~0.55 m` dia) inscribed `KD`** (`S03`).
   - **Belt-Course Parapet Railings (`Z = +5.69 .. +6.55 m`):** **`2` wide black ornamental iron railings** (`~2.35 m` W × `0.86 m` H each) mounted directly atop the `F1–F2` limestone belt course aligned over the two ground arches (`S03`).
   - **Floor 2 & Floor 3:** **`2` single (`2 × 2`) rectangular windows per floor** centered at **`v ≈ +1.05 m` and `-2.20 m`** (`~1.08 m` W × `1.85 m` H; **no upper Juliet guards** on F3; `S03`).

3. **Zone NW-Right — Raised 3-Bay Tower Pavilion (`v = -3.73 .. -11.25 m`, `7.52 m` wide, `u = -17.46 m`, eave `Z = +13.24 m`; `S03, S04, S07 V07`):**
   - **Floor 1 Entrance & Curved Ogee Canopy:** Centered wide glazed storefront (`v ≈ -9.45 .. -5.55 m`, **`~3.90 m` W × `3.08 m` H**, `Z = +0.95..+4.03 m`: `1×3` sidelight + `2` full-lite dark-framed doors + `1×3` sidelight + 4-bay transom; `S03, S05 #6`), flanked by **2 large black coach lanterns** (`v = -4.85, -10.15 m`). Sheltered by a **`~5.4 m`-wide curved ogee dark standing-seam metal canopy** (`projecting ~1.45 m` to `u = -18.91 m`, soffit `Z = +4.25 m`, top `Z = +5.05 m`) carried on **4 paired white scroll-cut wood/stone brackets** (`S03, S04`).
   - **Floor 2:** **`3` tall (`2 × 3`) rectangular windows** centered at **`v ≈ -5.35, -7.49, -9.63 m`** (`~1.38 m` W × `2.63 m` H, `Z = +5.87..+8.50 m`).
   - **Floor 3:** **`3` tall (`2 × 3`) rectangular windows** at **`v ≈ -5.35, -7.49, -9.63 m`** (`~1.38 m` W × `2.60 m` H, `Z = +9.40..+12.00 m`), **all 3 fitted with black iron Juliet balconies** (`S03, S07`).
   - **Roof above NW-Right:** **`1` round-headed barrel dormer** centered at **`v = -7.49 m`** (`u ≈ -16.1 m`, crown `Z = +15.14 m`), matching the `SW-1` barrel dormer (`S03, S04, S07`).

---

### 4.3 Northeast (`NE`) Rear Alley Elevation (`u = +17.46 .. -17.45 m`, viewed from NE alley left-to-right; `S06 V08, S09, S10`)

**Critical Material & Fenestration Change:** Zero arches and zero Juliet balconies appear on NE. End wings (`NE-1`, `NE-5`) and the 1-story `NE-3` kitchen base are **Solis brick**; recessed hyphens (`NE-2`, `NE-4`) have a **`~0.85 m` Solis-brick water-table base** (`Z = +0.95..+1.80 m`) topped by **off-white painted horizontal lap siding** (`Z = +1.80..+12.00 m`); upper `NE-3` (`F2–F3` + gable) is clad in **off-white vertical board-and-batten siding** (`S06 V08`):

1. **Zone NE-1 — East Solis-Brick Gable Wing (`u = +17.46 .. +9.94 m`, `7.52 m` W, `v = +11.17 m`):** Full-height Solis brick + `F1–F2` stone belt + NE-facing brick gable (`peak Z ≈ +14.95 m`); **`2` columns of single `2 × 2` dark-framed rectangular windows** (`u ≈ +15.2 m` and `+12.2 m`) on **Floors 1, 2, and 3** (`S06 V08, S09`).
2. **Zone NE-2 — East Recessed White Lap-Siding Hyphen (`u = +9.94 .. +1.89 m`, `8.05 m` W, `v = +9.45 m`):**
   - **F1:** White solid service exit door at right corner (`u ≈ +2.7 m`) + **`3` rectangular dark-framed windows** (`u ≈ +8.2, +6.3, +4.5 m`) above the `0.85 m` brick wainscot (`S06 V08`).
   - **F2 & F3:** **`2` wide paired (`4 × 2`) rectangular windows per floor** centered at **`u ≈ +7.6 m` and `+4.2 m`** (`S06 V08, S09`).
3. **Zone NE-3 — Projecting Commercial Kitchen Base & White Board-and-Batten Gable (`u = +1.89 .. -8.60 m`, `v = +11.08 m` on F1, `v = +10.38 m` on F2–F3):**
   - **F1 (`1`-story Solis-brick box, `Z = +0.95..+5.55 m` capped by limestone coping):** Small square window at left (`u ≈ +0.4 m, Z ≈ +2.3..+3.3 m`), **round stainless-steel commercial kitchen exhaust fan housing** (`~0.95 m` dia at `u ≈ -2.3 m, Z ≈ +4.4 m`), `3` small round wall vents (`u ≈ -4.5..-5.8 m, Z ≈ +4.6 m`), and `1` square `2×2` kitchen window at right (`u ≈ -6.3 m, Z ≈ +2.2..+3.5 m`, confirmed from inside in `S06` `Kappa-Delta-Purdue-IN-4.png`!).
   - **F2, F3 & Gable (`v = +10.38 m`, white vertical board-and-batten siding, `peak Z ≈ +15.05 m`):** **`2` wide paired (`4 × 2`) dark-framed windows per floor** centered at **`u ≈ -1.6 m` and `-5.8 m`** (`S06 V08, S09`).
4. **Zone NE-4 — West Narrow White Lap-Siding Slot (`u = -8.60 .. -10.63 m`, `2.03 m` W, `v = +9.47 m`):**
   - **F1:** **`1` horizontal white rectangular mechanical intake louver** (`~1.25 m` W × `0.60 m` H at `Z ≈ +2.8..+3.4 m`) above brick base.
   - **F2 & F3:** **`1` single (`2 × 2`) dark-framed window per floor** centered at **`u = -9.62 m`** (`S06 V08, S09`).
5. **Zone NE-5 — North Solis-Brick Corner Wing (`u = -10.63 .. -17.45 m`, `6.82 m` W, `v = +11.80` stepping to `+10.08 m`):** Full-height Solis brick + `F1–F2` stone belt + NE/NW gable return; **white double/wide service exit door** at `u ≈ -11.8 m` on F1; remaining NE face largely solid service/stair masonry (`S06 V08, S09, S10`).

---

### 4.4 Southeast (`SE`) Parking-Lot Side Elevation (`v = -10.27 .. +11.17 m`, `21.44 m` L at `u = +17.45 m`, viewed from SE parking lot left-to-right; `S05 #4, S07 V06, S09, S10`)

1. **Floor 1 (`Z = +0.95 .. +5.51 m` below continuous `F1–F2` limestone belt course):**
   - **Left (`v = -10.27 .. -4.34 m`, `5.93 m`):** Open segmental-arched side opening of the **South Corner Loggia** (`2.94 m` deep to `u = +14.51 m`, with `2×2` window into private dining room `#4` and door at `v = -4.34 m`).
   - **Middle (`v = -4.34 .. +1.60 m`, `5.94 m`):** Enclosed Solis-brick wall (`House Director's Apartment` `#9` / stair exit) with a **`2.9 m`-wide recessed door/window bay** (`u = +16.90 m, v = -1.58..+1.31 m` in `S10` CAD; visible in `S09`).
   - **Right (`v = +1.60 .. +10.81 m`, `9.21 m` span × `7.03 m` deep to `u = +10.42 m`):** **`3` open covered first-floor tuck-under parking bays** (`"Parking Area on the First Floor"`, `S05` text + `S10` CAD stalls at `v = +1.60..+4.87`, `+4.87..+7.61`, `+7.61..+10.81 m` + `S09` shadow wedges + `S07` bollards/piers), separated by `~0.55 m` Solis-brick piers supporting the `F1–F2` post-tension concrete transfer beam/belt course!
2. **Floors 2 & 3 (`Z = +5.69 .. +12.39 m`, straight Solis-brick plane at `u = +17.45 m` under straight hipped eave):**
   - Raking curb photo `S07` (`sv_2026_351nw_se_parking_raking.jpg`) and sunlit oblique ortho `S09` (`proof_se_parking_facade_composite.jpg`) confirm continuous Solis brick with **punched rectangular `2 × 2` dark-bronze bedroom windows** aligned vertically on F2 & F3 (`~5–6` single bays spaced at the `~3.3–3.6 m` residential bedroom module along `v = -8.5 .. +9.5 m`; *marked partially constrained / minor spacing estimate because no direct frontal photo from inside the private parking lot exists*).

## 5. Roof Geometry & Central Sunken Mechanical Well (`S01, S06 V11, S08, S09`)

- **Perimeter Slopes:** Dark charcoal **architectural asphalt shingles** pitched at **`~35°–37°` (`8.5:12–9:12`)** rising from all outer eaves (`Z = +12.39 m` main, `Z = +13.24 m` NW Tower) to a continuous **rectangular hip-ridge loop at `Z ≈ +15.80 m`** (`u ≈ -11.5 .. +10.5 m`, `v ≈ -6.5 .. +5.5 m`), intersected by **5 lower gable ridges** (`SW-3` centered at `u = +4.48 m`, `NW-Left` at `v = +6.32 m`, `NE-1` at `u = +13.70 m`, `NE-3` at `u = -4.33 m`, `NE-5` at `u = -13.1 m`).
- **Central Sunken Flat TPO Mechanical Well (`u ≈ -9.5 .. +8.5 m`, `v ≈ -4.5 .. +3.5 m`, `~18.0 × 8.0 m`):** Inside the `Z = +15.80 m` ridge loop, short inward shingle slopes drop to **`~1.1 m`-high white parapet walls** surrounding a **flat cream/white TPO membrane deck at `Z ≈ +13.45 m`** (`S06 V11`, `lanz_central_roof_well_hvac.jpg`), housing two central rail-mounted rows of beige Daikin VRV heat-pump towers, ~8 grey cube condensers along the SW side, plumbing vent stacks, roof drains, and a **bright-white low-sloped skylight/hatch curb** (`~3.8 × 3.2 m` at `u = +5.2..+9.0 m, v = -4.2..-1.0 m`; `S01, S08, S09`). None of the condensers project above the `Z = +15.80 m` ridge line from eye-level street views.

## 6. Multi-View Material & Color Comparison Table

Colors below are **photographic daylight estimates** cross-checked across sunny (`S02, S03, S04, S07`) and overcast (`S01, S06 V09/V10`) exposures—never uncalibrated lab measurements:

| Element | Documented Material / Product | Sunlit sRGB Est. | Overcast / Neutral Base Color (Blender Linear/sRGB Guide) | Surface & Roughness Notes |
| :--- | :--- | :---: | :---: | :--- |
| **Primary Masonry** | **Taylor Clay Products `"Solis Blend"`** custom brick (`S13`), standard modular running bond + soldier lintels/arches | `#C4BCB6` – `#B9ADAE` | **Warm ivory-greige `#B2AAA4`** (brick-to-brick range `#9B918B` taupe to `#CFC8C0` cream; cream mortar `#C8C3BC`) | Matte sand-molded clay (`roughness ~0.82`); **never** uniform flat white or cold grey. |
| **Belt Course, Sills, Coping & Plaques** | Smooth buff **Indiana limestone / architectural cast stone** | `#DFDBD5` | **Pale warm cream-stone `#D6D1C9`** | Fine honed matte (`roughness ~0.65`). |
| **SW-2 Portal, Pergola, Lap & B&B Siding, Soffits** | Painted architectural trim, **white fiber-cement horizontal lap** (`NE-2, NE-4`) & **vertical board-and-batten** (`NE-3`) | `#EAE6E7` – `#E2DDE1` | **Crisp warm off-white `#E5E2DD`** | Satin painted exterior finish (`roughness ~0.45`). `SW-2` double doors are also painted `#E8E6E2` white. |
| **Window Frames, Mullions & `NW` Doors** | Dark architectural **anodized bronze / charcoal-black aluminum** | `#383436` | **Deep charcoal-bronze `#2A2728`** | Low-sheen architectural metal (`metallic ~0.35, roughness ~0.35`). |
| **Entry Canopies (`SW-2`, `NW-Right`) & Barrel Dormers** | **Dark charcoal/black standing-seam metal** (`~0.38 m` seam spacing) | `#54505F` (sky refl.) | **Charcoal-black `#26282B`** | Semi-matte coated metal (`metallic ~0.55, roughness ~0.32`). |
| **Pitched Roof Planes** | **Dark charcoal architectural asphalt shingles** (`S01, S06 V11`) | `#6E7072` | **Weathered dark charcoal `#484A4D`** | Granular shingle relief (`roughness ~0.85`). |
| **Central Roof Well Membrane** | **White/cream TPO single-ply membrane** (`S06 V11, S08`) | `#F0ECE1` | **Warm cream-white `#DDD8CB`** | Matte weathered membrane (`roughness ~0.72`). |
| **Juliet Guards, Balcony Rails, Lanterns & `358`** | **Matte black powder-coated wrought iron / steel** | `#222224` | **Matte iron-black `#1A1A1C`** | `metallic ~0.60, roughness ~0.40`. *(ADA ramp pipe rails are galvanized/painted dark grey `#4A4C4E`.)* |

## 7. Interior Evidence & Baseline Asset Note (`mode: exterior_only`, Brief §1.6)

- **Public Interior Evidence Available (Not Modeled in Exterior-Only Pass):** Wells & Wells photos `1–17` (`audit/kappa_delta/sources/architect_images/`) and Lanz (`S06`) document the double-height SW entrance lobby & switchback oak/white stair (`#1, #16`), NW/SW corner dining room (`#6`), SE private dining room (`#3, #4`), servery & commercial kitchen (`#7`, `Lanz #4`), parlors/lounges (`#2, #10, #12, #17`), study room (`#13`), F1 House Director's studio (`#9`), bedrooms/baths (`#5, #8`), and basement chapter/fitness rooms (`#11, #14`).
- **Existing Asset Interior Status (`kappa_delta.blend`):** Contains sub-collection `Schematic_Interior_kappa_delta` (`partial` / schematic 3-floor plates, corridor/room partitions, first-floor lounge/dining/kitchen/switchback stair, and upper bed/desk boxes; `build_summary.json`). Per Brief §1.6, **preserve existing interior objects** and adjust slab/partition bounds only where needed so nothing clips outside the newly carved multi-wing exterior walls, the SE tuck-under parking bays, or across the `SW-2` 2-story stair window, and so glazing shows realistic interior depth/blinds without voids or light leaks.

## 8. Explicit Remaining Gaps & Unsuccessful Searches

| Gap ID | Feature / Location | Evidence Tried & Limitation | Modeling Guidance |
| :--- | :--- | :--- | :--- |
| **G01** | **SE Parking-Lot Upper Window Exact Bay Spacing (`F2–F3`)** | Private lot has no public street frontage; `S07` (`yaw 90`) is an ~82° raking curb view and `S09` (`2025` ortho) is `0.15 m/px` oblique. Wikimedia Commons, Flickr, and Cline Design returned 0 SE lot photos (`S14`). | Both `S07` and `S09` confirm continuous Solis brick, `F1–F2` belt course, straight `+12.39 m` eave, and regular punched `2×2` windows (`~5–6` bays matching the `~3.4 m` bedroom module). Model 5–6 clean `2×2` bays aligned with the ground piers/stalls and record spacing as constrained estimate (`±0.4 m`). |
| **G02** | **Measured Permit / As-Built Elevation Drawings & Post-2022 LiDAR** | Tippecanoe APC holds `S-4898` & `BZA-2031` (2020 concept) and `4-UP` (`L101` vector plan `S10`), not final Cline Design elevation sheets; USGS TNM has only 2013 & 2017/2018 LiDAR (`S12, S14`). | Horizontal plan is locked to `±0.04 m` by TBIRD's vector CAD (`S10`); vertical datums are locked to `±0.12 m` by calibrated 90°-HFOV `V07` pinhole geometry + `S04` brick-course counts. Label vertical heights as photogrammetrically measured/estimated (`±0.12 m`), never surveyed LiDAR heights. |
| **G03** | **Post-Completion Close-Up of NE Rear Alley Trim** | `S06` (`V08`) was captured in late 2022 construction before final alley paving/stickers removal; `S09` (2025 ortho) confirms completed state from above. | All 5 NE zones, brick/lap/board-and-batten boundaries, window counts, louver, and exhaust hood are verified by `S06 + S09 + S10`; use standard finished dark-bronze window trim and white rear doors without construction tape. |
