# Glenwood Cooperative — exterior second pass (#64)

**Research status (updated 2026-12-09):** **Construction-ready exterior + interior dossier** (`AGENT.md` 10/10 exterior & interior target), preserving the 2026-10-30 baseline dossier in **Part I**, the 2026-12-08 exterior specification in **Part II**, and adding full second-pass interior evidence in **`interior_layout.md`**: (1) full 4-side exterior visual coverage (`AXD-SV-SW26`/`NW26`, `GLEN-WEEBLY-S1`/`S2`, `GLEN-ORT-23`, `GLEN-ESRI-Z20`) plus **10 interior photographic, archival *Purdue Debris* (1987–2003), and Tippecanoe County GIS sources (`GLEN-WEEBLY-INT1..INT4`, `GLEN-DEBRIS-*`, `GLEN-TIPP-PARCEL`)**; (2) LiDAR single/last-return plane & dormer segmentation (`GLEN-LIDAR-18`) and calibrated floor/ceiling datums (`+0.62 m`, `+3.52 m`, `+6.46 m`); (3) calibrated per-face/per-floor opening schedules, architectural profiles, and signature interior room specs (`interior_layout.md`); and (4) an updated discrepancy checklist (`discrepancy_checklist.md`), coverage matrix (`coverage_matrix.md`), viewpoint log (`viewpoint_log.json`), and indexed snapshot set (`audit/massing_house_301841249_f827941/second_pass/reference_index.json`). No Blender asset, builder, placement, or master scene was changed.

---

## Part I — Preserved 2026-10-30 Baseline Research Record

## Identity, reference condition, and boundary

Purdue BuildingShapes **FID 794** is named **Glenwood**, abbreviation **SOGL**, owner `COOP`, address **503 University St**. Glenwood's historic site gives its current location as 503 University Street; the contact page spells it 503 N University Street. Purdue Agriculture also identifies the pictured house as Glenwood Cooperative. These sources and OSM way **301841249** (house number 503; `amenity=social_centre`) resolve the former queue's ambiguous manifest proxy to the actual cooperative house. The fresh Oct. 30, 2026 GIS feature matches the Oct. 28 snapshot. Its GIS-derived centroid is `(-86.91706714, 40.42943729)` WGS84, or `(-285.5690, 226.2204) m` in the repository's approximate campus plane. The priority was recomputed and Glenwood remains rank 64.

The official eight-unique-vertex ring, transformed with the repository's local campus conversion, bounds a roughly **28.97 m east–west by 10.43 m north–south** envelope and **272.68 m²** ring area. The OSM way has eight unique vertices, **286.35 m²** ring area, centroid separation **0.29 m**, and boundary Hausdorff separation **0.58 m** from the GIS ring. The broad outline agreement supports identity and placement; neither line is a surveyed wall trace. Purdue's `Shape__Area=471.38 m²` materially disagrees with area calculated from its returned ring. Keep ring-derived plan dimensions separate from this attribute and do not scale the building to match it. The 2018 overhead crop includes projections and neighboring surfaces that are not cleanly separable at its resolution.

The historic page says the cooperative was founded in 1939, occupied earlier addresses, and “moved to its current location at 503 University Street” in 1969. This is cooperative site history, **not** evidence that the present building was built, moved, or completed in 1969. The two street addresses are formatting variants. No reliable construction year for the extant house was found. GIS `NUM_LEVELS=1` and `CountOfFLO=1` conflict with the directly observed two occupied-looking facade levels and dormered attic; field semantics are undocumented. `Extrution=12` has no documented units or method.

The mapped white, horizontally sided house is the target. In northeast-station views, the larger red-brick/timbered **Alpha Xi Delta** house is the separate neighbor to the right; it is outside Glenwood's outline and must not be joined to the cooperative. Minor porch/entry projections and steps may extend beyond a wall-footprint polygon. The overhead crop cannot reliably assign every eave, small outbuilding, walk, or service object; keep unverified site items separate.

## Viewpoint register

Retained Google Street View thumbnails are 900 × 600. Yaw rotations are headings at one pano station, **not** new camera positions. Capture month is what Google Maps displayed during inspection; local retrieval was Oct. 30, 2026. Camera height and exact exposure timestamp were not supplied. Original yaw images are retained under `sources/streetview/`; `sources/source_manifest.json` maps each file to its station, pano, heading, capture month, hash, and limitations.

| View ID | Station, date, heading | Inspected evidence | Limits |
|---|---|---|---|
| GLEN-SV-S26 | 903 5th St; pano `Z6Z3HXdLaFHgsd8xhaDm-g`; approx. `40.4292582, -86.9170921`; Apr. 2026; yaw 0° north | Near-frontal current south / 5th Street facade; best present opening and porch evidence. | Tree masks west/left run; crop clips east/right continuation; low street position and perspective; no camera height or scale. Other rotations mostly show context. |
| GLEN-SV-S23 | Same station; pano `PMF7obsfuKPsv0aRlySOIg`; same approx. coordinates; Jul. 2023; yaw 0° north | Same south face before the triangular-gable porch state; Glenwood sign and curved/arched canopy visible. | Seasonal foliage, shadow and crop differ; not an elevation drawing. Same station, not a second location. |
| GLEN-SV-NE26 | 509 N University St; pano `1h3Ywq1HzNg-ffCeexwJ3w`; approx. `40.4295484, -86.916706`; Apr. 2026; yaw 270° west | Distant oblique across north/rear and end region: siding, partial windows/base/roof, plus separation from Alpha Xi Delta. | Large foreground tree and evergreen mask the wall/corner; not a complete or orthogonal elevation. Camera height unknown. |
| GLEN-SV-NE23 | Same station; pano `kW5raFvrIsB1ttBNvtx_Cw`; approx. `40.429546, -86.9167057`; Jul. 2023; yaw 270° west | Dated comparison of the same partly screened rear-side view and neighbor separation. | Summer foliage further obscures wall; same station as GLEN-SV-NE26. Other yaw rotations do not establish missing faces. |
| GLEN-ORT-18 | Indiana 2018 orthophoto export; north-up, 1,400 × 1,400 crop; bounds and request in `sources/indiana_2018_ortho_glenwood_request.json` | Broad roof-plan arrangement, connected roof areas and context; cross-check against GIS plan. | Soft image; only 2018 year known. Does not establish roof material, height, small equipment, facade, porch phase, or surveyed wall lines. |
| GLEN-FSCL-UND | Purdue FSCL official hero image; capture date unknown | Oblique identity/appearance: light siding, dark shutters, repeated windows, entry/sign, dormers and low base. | Unknown orientation/date; may show earlier porch condition; no measured elevations or full coverage. |
| GLEN-2008 | Indiana Connection photo retained from prior audit, labeled 2008 | Broad historic white-house identity only. | Small/low-resolution; not used for opening counts, roof joints or material assignment. |

**Coverage result:** a strong current front view, a dated same-station front comparison, and one partly blocked rear-side oblique pair exist. No full walkaround was found. Yaw 0°/90°/180° from 509 N University and 90°/180°/270° from 903 5th mostly frame road, nearby property, or context; they are not counted as additional Glenwood elevations.

## Face and opening schedule

Counts are source-relative visual positions/groups, not measured rough openings. Use GLEN-SV-S26 for present south-face layout and GLEN-SV-S23 only for the earlier porch. Read the frontal photo left-to-right (west-to-east is provisional from street registration; verify compass orientation before construction). Tree, crop and perspective make edge counts uncertain.

| Face / zone | Observed sequence and relationships | Confidence / unresolved portions |
|---|---|---|
| South / 5th Street, upper wall — GLEN-SV-S26 | About **five** rectangular dark-glazed window positions with dark shutters across the visible upper wall; westmost region is tree-obscured and east crop incomplete. A broad central shed/box dormer projects from the roof with **two** side-by-side windows. Separate narrow arched-top eyebrow dormers sit to either side, each with a small window. Keep the four dormer windows separate from wall-floor openings. | Strong central run; provisional end count. Sash divisions, reveals, exact heads/sills and total wall count unresolved. |
| South, lower wall — GLEN-SV-S26 | From west/tree side: one wide grouped glazing unit with multiple divisions; a central grouped unit of roughly two lights; recessed entry/porch; another wide grouped unit near east crop. At least three primary grouped window locations are visible. Low shrubs/base landscaping conceal portions of the foundation. | Group-level sequence only; exact panes, widths, east continuation, basement and service openings unknown. Do not treat each mullion as a building bay. |
| South entry, Jul. 2023 — GLEN-SV-S23 | Near the east half: curved/arched canopy or pediment with visible Glenwood sign; door set beneath it, reached by steps/walk with metal rails. Lower grouped windows flank entry. | Outline/sign are clear; column count, profile and dimensions are not. The view does not establish whether the 2024 permit describes this exact change. |
| South entry, Apr. 2026 — GLEN-SV-S26 | Same station now shows triangular gable/portico with white trim, shallow projection, recessed door, concrete approach/steps and dark metal handrails. The 2023 sign is not legible/visible. Stair/rail arrangement differs. | Direct date-bounded change, likely porch alteration between Jul. 2023 and Apr. 2026. Permit log is consistent but has no drawings; exact permit-to-as-built attribution is unresolved. |
| North / rear long face — GLEN-SV-NE26 / NE23 | Fragments show light horizontal siding, upper/lower rectangular window positions, low dark base and roof continuation behind a large tree and evergreen. A small porch/entry-like projection appears near the left of the oblique; its connection and exact corner cannot be resolved. | Partial only: no full sequence, door count, corner tie, level schedule, vents or service openings. Two dates are one station. |
| East and west short ends | No retained orthogonal face view. 2018 overhead crop is plan-only. | Unknown; do not infer blank ends, gables, openings or symmetry from south facade. |
| Corners, foundation and grade | South view shows a low dark reddish/brown masonry-looking band below pale siding; rear oblique suggests similar base. Grade, shrubs, steps and sidewalk obscure true base/corner lines. | Photo-level appearance only; no measured foundation height, bond, material or section. |

### Porch chronology and permit cross-check

West Lafayette's August 2024 permit log (page 28 of the retained PDF extract) lists permit **27013**, issued **14 Aug. 2024**, Glenwood Co-Op / Heartland Contractors Inc., 503 N University St, parcel `79-07-19-127-060.000-026`, scope “Place front porch, electrical upgrade, insulation,” estimated value **$83,000**. The same 5th Street station shows the curved-sign canopy in Jul. 2023 and a triangular gable in Apr. 2026. These records strongly support a porch change during the interval and make the permit a plausible explanation; the log alone does not prove which geometry was built or when. Apr. 2026 is the current visual reference, not the undated FSCL hero or 2023 porch.

## Roof, massing, and dimensions

The mapped outline is an elongated E–W house with small east-end steps; it is not a surveyed above-grade wall trace. The 2018 crop shows several connected roof planes, including a long main field and intersecting/offset sections. The front projection is not cleanly separable at this resolution. Frontal and oblique photographs show a low-pitched dark gray/brown shingle-looking roof and three prominent front dormer forms: two narrow arched eyebrow dormers and a wider central shed/box dormer with paired windows. A chimney appears near the east/right end in street views; exact plan location and cross-section need elevated corroboration. Trees and soft aerial pixels prevent a reliable count of valleys, small equipment, or every eave.

The south elevation visually reads as two facade levels plus dormered attic, while GIS reports one level and the previous audit/model used an estimated **9.15 m** roof/ridge height. A targeted 2018 COPC query supplies a bounded surface-height distribution (method below), but no plan, elevation, section, roof survey, or eave datum was obtained. Keep 9.15 m as a prior illustrative estimate; its proximity to the new class-1 median does not independently validate it. GIS `Extrution=12` has no documented units or method. The orthophoto remains plan evidence only.

### Plan comparison method

The Oct. 30 Purdue ring is EPSG:4326. Unique vertices were converted with the repository's approximate local campus transform documented in `modular/AGENTS.md`: `X=(lon+86.9137)*111412.84*cos(40.4274°)`, `Y=(lat-40.4274)*111040`. OSM way 301841249 was compared using the same transform. Calculated results: GIS ring **272.6846 m²**, OSM ring **286.3458 m²**, centroids **0.2873 m** apart, maximum boundary Hausdorff separation **0.5821 m**. The GIS ring matches the Oct. 28 snapshot. These are map calculations, not a survey or eave/porch dimensions. `Shape__Area=471.3789 m²` does not reconcile with either ring and is not a scaling input.

### 2018 LiDAR height constraint

A bounded COPC range query was made against the Indiana 2018 3DEP Tippecanoe tile `in2018_29951885_12.copc.laz`, hosted by iDiF at Purdue. The retained crop `sources/indiana_2018_copc_glenwood_12m_buffer.las` contains 8,598 returns selected within the official GIS polygon plus a 12 m buffer; `sources/indiana_2018_copc_glenwood_stats.json` records the URL, query, CRS, classifications, counts, statistics and SHA-256. The footprint was transformed from EPSG:4326 to **EPSG:2968, NAD83(HARN) / Indiana West (ftUS)**. The vertical coordinate is **NAVD88 height – Geoid12B (ftUS)**, read from the LAS compound CRS. The 0.5 source-unit query resolution is 0.5 ftUS.

For a conservative interior sample, class-1 returns inside the GIS polygon eroded by 3 m were compared with class-2 ground returns in a 5 m outer ring. There are **338** interior class-1 returns (z median **657.405 ftUS**, p95 **658.434 ftUS**, p99 **661.530 ftUS**) and **1,217** nearby class-2 ground returns (median **625.400 ftUS**). Their median-ground differences are **9.755 m** at the class-1 median, **10.069 m** at p95 and **11.012 m** at p99. There are **zero class-6 building returns** inside the polygon. Class 1 is unclassified and can include vegetation, residual wall returns or other surfaces; the p99 is especially vulnerable to isolated tree points. These distributions constrain the 2018 roof/surface scale only and do not establish eave, ridge, floor-to-floor height or current roof shape. No point-derived roof plane was fitted.

## Facade materials and color evidence

| Element | Supported appearance | Evidence and limitations |
|---|---|---|
| Main walls, front and rear fragments | Pale/white horizontal lap siding with regular narrow shadow lines | Current front and rear oblique plus FSCL hero. Pattern and appearance are visible; wood/vinyl/fiber cement or underlying substrate is unknown. |
| Windows / shutters | Dark near-black shutters flank many front openings; light trim; blue-gray/dark reflective glass | Front strongest, rear partial; glazing tone changes with sky/tree reflections. Frame material, exact sash pattern and reveals unresolved. |
| Foundation/base | Low dark reddish-brown masonry-looking band | Front and rear oblique; shrubs/shadow hide bond, material, thickness and full height. |
| Roof | Dark gray/brown shingle-like appearance in 2023/2026 views | Color varies with exposure; 2018 overhead is not reliable color evidence. Shingle type, fascia, soffit, gutter and flashing unknown. |
| Porch / rails | Current white-trim triangular gable; dark metal rails; concrete steps/approach | Current front image; 2023 canopy differs. Permit log has no drawings; support count, sections, projection, and rail layout unresolved. |
| Chimney | Reddish/brown masonry-looking stack near east/right roof end in front view | Perspective/crop make exact position/height and roof junction provisional; no close view. |

These are photographic appearances, not calibrated colors or product specifications. Lighting and reflections vary. The undated FSCL image may show another porch phase. No uninspected rendering or previous model color was treated as material evidence.

## Evidence-led construction brief

Preserve the mapped long E–W outline as a plan constraint while keeping porches, steps, eaves and foundation offsets separate from the unresolved wall trace. The current south facade is pale-sided, two levels under a low sloped roof with dormered attic; it has shuttered upper openings, grouped lower glazing and a recessed entry near the east half. The north/rear is also sided and fenestrated, but evidence is too masked to copy the south schedule. Keep the three front dormer families distinct (two narrow arched eyebrow forms and one wider paired-window shed/box form), retain the likely east-end chimney as provisional, and treat current triangular-gable porch, approach and rails as projecting architecture. The low dark base is distinct from siding. Current porch evidence is Apr. 2026; Jul. 2023 shows a curved canopy and sign. Do not merge Alpha Xi Delta or incidental site objects into Glenwood.

**Discrepancy checklist against prior audit/model evidence:**

- Former GIS match was unresolved and used a manifest proxy. FID 794 is now supported by official name, COOP owner/address, cooperative pages and OSM; queue location now uses mapped centroid. Rank remains 64.
- Cooperative move history in 1969 is not an extant-house construction date.
- GIS one-level fields conflict with visible two-level facade and dormered attic; count and field meaning remain unresolved.
- GIS Shape__Area (471.38 m²) is unsupported by returned-ring area (272.68 m²); use mapped vertices only as a plan constraint, not survey truth.
- Prior 9.15 m ridge, roof pitch, facade compass placement, dormer sizes, exact window bays and hidden faces were illustrative. Current evidence adds a registered south face and rear oblique, but does not verify those dimensions or other faces.
- Porch change is visually bounded by Jul. 2023 and Apr. 2026. The Aug. 2024 permit log is consistent but not an as-built drawing.
- The 2018 roof crop and COPC distribution add plan and bounded vertical evidence; neither validates exact current roof material, equipment, eave/ridge datums or porch form.

## Gap and conflict register

| Priority / affected element | Why evidence is inadequate / tried | Evidence needed | Effect on accuracy |
|---|---|---|---|
| High — complete north/rear elevation and entrance | Only a tree/evergreen-screened two-date oblique pair from one station; official photos do not show the full rear. | Mapped daylight rear walkaround with near-frontal and opposite obliques; permit/as-built drawings if a rear porch is related. | Doors, opening sequence, grade shifts and offsets remain unknown; no symmetry assumption is justified. |
| High — east/west ends and corner ties | No clear short-end view; aerial is plan-only and soft. | Street-level positions beyond both ends, elevated corner views, or dated elevations. | Gable/roof termination and return openings cannot be placed reliably. |
| High — levels, eave/ridge, pitch and roof junctions | One-level GIS conflicts with photos; extrusion units undocumented; 9.15 m is old estimate; aerial has no elevation. | As-built/renovation elevations/sections, permit drawings or datum-tied survey; resolve the 2018 class-1 vegetation/surface ambiguity with roof-specific returns or an independent measured elevation. | Silhouette and floor proportions remain unverified. |
| High — exact opening/sash schedules on every face | Front is perspective/cropped/tree-obscured; rear masked; group-level counts only. | Orthogonal high-resolution corner-to-corner photos and original plans/elevations; close views of muntins/reveals. | Bay spacing, alignment, concealed openings and sash pattern are uncertain. |
| High — 2024 porch as-built | Log records work but has no plan/elevation; photos bound change but do not tie it definitively to permit. | City permit drawings/inspection record, contractor/cooperative records, close current side/front views. | Pediment, supports, projection, rails and steps cannot be dimensioned. |
| Medium — roof planes, chimney, fascia and small equipment | Overhead supports broad plan only; street view too low to show valleys and fixtures. | High-resolution current aerial/drone, roof plan, chimney-side oblique or survey. | Roof intersections and attached features may be missed or misplaced. |
| Medium — siding, base, roof and frame specifications | Photographs reveal appearance but not composition; daylight and reflections differ. | Close daylight details, permit/specification notes, maintenance records or product data. | Materials remain appearance-level; no calibrated color or texture scale. |
| Medium — construction/alteration chronology | Cooperative history dates moves, not the current house; street dates establish only porch-state interval. | Local permit/property archive, cooperative records, dated historic photos and plans. | Building phase history cannot be resolved. |
| Medium — mapped ring versus wall, porch and attribute area | GIS/OSM outlines broadly agree but do not locate eaves/porch; GIS area attribute conflicts. | Survey/as-built site plan and authoritative GIS field metadata; check walks/steps separately. | Footprint is useful for orientation, not exact above-grade perimeter or wall thickness. |

## Source package

`sources/source_manifest.json` inventories retained bytes with SHA-256, provider, URL or retrieval lead, source/retrieval date, role, limitations, and camera grouping. The four Street View pano IDs each represent one position; saved yaw files are rotations from that point. Exact capture day, camera height and full original Google metadata were not supplied. The City permit file is page 28 of the 255-page August 2024 log; it preserves the cited record, not permit drawings. Research only; no model, builder, placement or master asset was altered.


---

## Part II — Construction-Ready Exterior Specification (2026-12-08 Extension)

### II.1 Coordinate Contract, Footprint Decomposition, and `sp_render` Grade Constraint

- **Asset contract (`audit/glenwood_fid794/fresh_open_validation.json`, `audit/tobin_glenwood_master_integration_2026-10-28.json`):**
  - Asset path: `modular/buildings/massing_house_301841249_f827941.blend`
  - Scene: `Building_massing_house_301841249_f827941` · Exported collection: `Asset_massing_house_301841249_f827941`
  - Coordinate frame: **Campus world coordinates** (`+X` east, `+Y` north, `+Z` up; direct-linked massing convention where `AssetRoot`—if added by `sp_kit`—stays at `(0, 0, 0)` identity while mesh vertices reside at `X ∈ [-300.3, -270.4] m`, `Y ∈ [219.0, 232.0] m`, `Z ≥ 0.0 m`). Check whether `AssetRoot` exists in the baseline `.blend` before saving (`fresh_open_validation.json` lists single mesh `House_301841249`; `AGENT_BRIEF.md` §5/§10 rule 9 requires `Asset_massing_house_301841249_f827941` with `AssetRoot` at identity as parent of everything).
- **Building-aligned local metric frame `(u, v, z)` for layout:**
  - Origin `(u = 0, v = 0)` at **SW main corner `v1 = (-299.7981, 221.7884) m`**;
  - **`+u` axis** = Eastward along the South main wall (`v1 → v0`, unit vector `u_hat = (+0.99958, -0.02884)`, azimuth **`91.65°`**, i.e. rotated **`1.65°` clockwise** from cardinal East);
  - **`+v` axis** = Northward along the West main wall (`v1 → v2`, unit vector `v_hat = (+0.02884, +0.99958)`, azimuth **`1.65°`**);
  - **`+z` axis** = Elevation above immediate house foundation grade (`z = 0.00 m` corresponds to `z0 = 190.64 m` NAVD88 from 2018 3DEP class-2 ground around the immediate perimeter).
- **`sp_render.py` Ground-Plane Constraint (`AGENT_BRIEF.md` §1.5 / §1.6):**
  - In reality, a landscaped grass berm drops **~1.10 m** from the South foundation (`190.64 m` NAVD88) down to the W. 5th St sidewalk (`189.52 m` NAVD88), bridged by a 2-flight concrete stair (`3 + 7 risers`).
  - **CRITICAL:** `scripts/second_pass/sp_render.py` places `SP_Ground` at the **minimum `Z` of all geometry in `Asset_<id>`**. Do **not** place steps, berm, or foundation geometry below `Z = 0.0 m`, or `SP_Ground` will drop and expose an artificial plinth around the entire house. Keep `Z_min = 0.00 m` at the base of the foundation course (`top of concrete porch deck at Z ≈ +0.59 m`, `3` exterior porch steps descending cleanly to `Z = 0.00 m` at `v ≈ -3.2 m`).

| GIS Vertex | WGS84 `(lon, lat)` | Campus `(X, Y)` m | Building `(u, v)` m | Massing Assignment (`GLEN-ORT-23-OVR`, `GLEN-SV-S26`, `GLEN-SV-NE26`) |
|---|---|---|---|---|
| `v1` (SW) | `(-86.9172349, 40.4293974)` | `(-299.798, 221.788)` | `(0.000, 0.000)` | **Main 2.5-story hip-roofed block** SW corner |
| `v0` (SE main) | `(-86.9169295, 40.4293906)` | `(-273.899, 221.041)` | `(25.910, 0.000)` | **Main 2.5-story block** SE corner (`South wall = 25.910 m`) |
| `v7` (S step) | `(-86.9169292, 40.4293993)` | `(-273.872, 222.001)` | `(25.910, 0.960)` | Junction of Main East wall & **1-story East sunroom** South wall (`0.960 m` N setback) |
| `v6` (SE wing) | `(-86.9168960, 40.4293986)` | `(-271.052, 221.920)` | `(28.732, 0.960)` | **1-story East sunroom** SE corner (`projects 2.822 m` East) |
| `v5` (NE wing) | `(-86.9168933, 40.4294676)` | `(-270.830, 229.591)` | `(28.732, 8.635)` | **1-story East sunroom** NE corner (`East face = 7.675 m`) |
| `v4` (N step) | `(-86.9169265, 40.4294684)` | `(-273.645, 229.673)` | `(25.915, 8.636)` | Junction of **1-story East sunroom** North wall & Main East wall (`1.052 m` S setback) |
| `v3` (NE main) | `(-86.9169262, 40.4294778)` | `(-273.615, 230.724)` | `(25.913, 9.688)` | **Main 2.5-story block** NE corner (`East main depth = 9.688 m`) |
| `v2` (NW) | `(-86.9172316, 40.4294846)` | `(-299.518, 231.474)` | `(0.000, 9.690)` | **Main 2.5-story block** NW corner (`West depth = 9.690 m`, `North wall = 25.913 m`) |

---

### II.2 Measured LiDAR Roof, Wing, Dormer, and Chimney Constraints (`GLEN-LIDAR-18`, `GLEN-ORT-23`)

Filtering the 8,598-point 2018 3DEP COPC crop (`indiana_2018_copc_glenwood_12m_buffer.las`) to **single/last returns (`return_number == number_of_returns`, `n = 1,317` over footprint)** removes multi-return canopy noise and yields direct plane measurements relative to `z0 = 190.641 m` NAVD88 (`audit/massing_house_301841249_f827941/second_pass/sources/lidar_2018_roof_and_sections.jpg`):

| Roof / Mass Element | Plan Extent in `(u, v)` m | Measured Vertical Constraints (`z` above `z0`, `±0.10 m`) | Pitch / Geometry Notes |
|---|---|---|---|
| **Main 2.5-Story Hip Roof** | Walls `u ∈ [0.00, 25.91]`, `v ∈ [0.00, 9.69]`; boxed eaves overhang `~0.45–0.55 m` on all 4 sides | Boxed soffit/frieze at wall: **`z = 6.50 m`**; outer fascia/gutter top: **`z = 6.75 m`** (`eave surface z = 6.49 m`); horizontal main ridge: **`z = 10.02 m`** along `v = 4.845 m`, **`u ∈ [4.95, 20.95] m`** (`16.00 m` ridge length) | **4-sided hipped roof** (NO gable ends!). S/N slope `dz/dv = 0.654` (**`33.2°`**, `7.9:12`); E/W hip slope `dz/du = 0.590–0.640` (**`30.5–32.6°`**, `~7.3:12`). |
| **South West Eyebrow Dormer** | Center **`u = 7.25 m`**, width `~1.45 m` (`u ∈ [6.52, 7.98]`), front wall `v ≈ 0.55 m` | Sill `z ≈ 7.10 m`; arched barrel roof crest **`z = 8.70 m`** (slopes slightly back into South hip) | Curved barrel/segmental-arch roof with white curved crown molding; single arched-head window (`no shutters`). |
| **South Central Box/Shed Dormer** | **`u ∈ [10.80, 16.40] m`** (`width = 5.60 m`, centered at `u = 13.60 m`, `+0.65 m` E of wall midpoint); front wall **`v ≈ 0.25 m`** | Dormer front eave **`z = 9.03 m`** (overhang to `v = -0.15 m`); shallow shed roof rises to **`z = 9.93 m`** at `v = 4.20 m` (`~12.5°`) | Clad in white horizontal lap siding on front & triangular cheek walls; **2 double-hung 1/1 windows**, each flanked by black shutters. |
| **South East Eyebrow Dormer** | Center **`u = 19.75 m`**, width `~1.45 m` (`u ∈ [19.02, 20.48]`), front wall `v ≈ 0.55 m` | Sill `z ≈ 7.10 m`; arched barrel roof crest **`z = 8.75 m`** | Identical profile to West eyebrow dormer (`no shutters`). |
| **North Continuous 3F Shed Dormer** | **`u ∈ [5.20, 21.00] m`** (`width = 15.80 m`, spanning between W & E hip apexes); front wall **`v ≈ 9.45 m`** (`0.24 m` S of North main wall, right behind `v = 10.11 m` 2F gutter) | Dormer front eave **`z = 8.89 m`** (overhang to `v = 9.83 m`); shed roof `h(v) = 11.28 - 0.243·v` (**`13.6°`**, `2.9:12`) meeting main ridge at `z = 10.02 m` | White lap siding on North wall & E/W triangular cheek walls; **6 unshuttered 1/1 windows** grouped in `3` pairs (`2 + 2 + 2`). |
| **West Hipped Attic Dormer** | **`v ∈ [2.60, 6.70] m`** (`width ~4.10 m`, center `v = 4.65 m`); front wall flush at **`u ≈ 0.00 m`** | Dormer eave **`z = 8.70 m`**; hipped cap rises eastward along `v = 4.65 m` to intersect West hip at `u ≈ 3.95 m, z = 9.85 m` | White lap siding; opens onto **black steel 3F fire-escape balcony** (`AXD-SV-SW26`, `AXD-SV-NW26`). |
| **1-Story East Sunroom Wing** | Walls `u ∈ [25.91, 28.73] m`, `v ∈ [0.96, 8.64] m`; `~0.42 m` eave overhang | Outer eave **`z = 3.40 m`** on S, E, and N; 3-sided hip roof slopes up to **`z = 4.40 m`** along East 2F wall (`~19.5°`) | Dark charcoal-brown shingles matching main roof; white fascia & corner downspouts. |
| **Chimney A (Central-East Ridge)** | **`u ∈ [17.75, 18.45] m`**, **`v ∈ [5.05, 5.85] m`** (`~0.75 × 0.80 m` brick stack just N of ridge, `1.35 m` E of box dormer) | Top **`z = 11.03 m`** (`~1.01 m` above main ridge) | Red-brown running-bond brick with thin pale mortar/cap (`GLEN-SV-S26`, `GLEN-ORT-23`). |
| **Chimney B (East Main Wall)** | 2F breast `u ≈ 25.91 m` (projects `~0.25 m` E), **`v ∈ [3.85, 5.65] m`** (`~1.80 m` wide at 2F); narrows above `z = 6.6 m` to `~0.95 × 0.70 m` stack centered at `v = 4.65 m` | Top **`z = 10.85 m`** (`~4.35 m` above 2F eave!) | Red-brown brick; 2F East face carries the **white-bordered purple inverted-triangle Glenwood crest (`▼`)** (`GLEN-SV-NE26`). |

---

### II.3 Complete Per-Face, Per-Floor Opening Schedules

#### A. South Principal Elevation (`v = 0.00 m`, `u = 0.00 → 25.91 m` West-to-East)
Calibrated directly on the `v = 0` plane in `GLEN-SV-S26` (`3.49 cm/px` horizontal, `3.46 cm/px` vertical; cross-checked against `GLEN-FSCL-UND` and `GLEN-WEEBLY-S1/S2`):
- **Vertical datums (`±0.08 m`):** Foundation brick band `z = 0.00..0.48 m` · **1F sills `z = 1.31 m`, heads `z = 3.11 m`** (`height = 1.80 m`) · **2F sills `z = 4.43 m`, heads `z = 5.98 m`** (`height = 1.55 m`) · Boxed white frieze/soffit `z = 6.32..6.50 m` · White K-style gutter `z = 6.50..6.75 m`.
- **Six aligned vertical bay axes (`Columns 1–6`):**

| Bay Axis | 1st Floor (`z = 1.31..3.11 m`) | 2nd Floor (`z = 4.43..5.98 m`) | 3rd Floor / Roof Slope (`z = 7.10..9.03 m`) | Supporting Views |
|---|---|---|---|---|
| **Col 1 (`u ≈ 2.64 m`)** | **`S1-1`**: Paired/2-part window (`glazed u = 1.92..3.31 m`, width `1.39 m`), white trim + flanking **black louvered shutters** (`0.36 m` each). | **`S2-1`**: **Paired double-hung `[1/1][1/1]` window** (`glazed u = 1.99..3.31 m`, width `1.32 m`, center mullion) + **black shutters** (`GLEN-FSCL-UND`). | *(Unbroken hip roof slope)* | `GLEN-FSCL-UND`, `GLEN-SV-S26`, `AXD-SV-SW26` |
| **Col 2 (`u ≈ 7.73 m`)** | **`S1-2`**: **Tripartite `[1/1|1/1|1/1]` Chicago window** (`frame u = 6.84..8.68 m`, width `1.84 m`: `0.38m + 0.88m + 0.38m` lights + `0.10m` mullions) + **black shutters** (`u = 6.46..6.82` & `8.70..9.06 m`). | **`S2-2`**: Single `1/1` double-hung window (`frame u = 7.21..8.20 m`, width `0.99 m`) + **black shutters** (`0.36 m` each). Small white alarm/sensor box at top-left of left shutter. | **West Eyebrow Dormer (`u = 7.25 m`)**: Round-arched upper sash (`fan/3-pane`) over single lower sash (`width ~0.72 m`, `z ≈ 7.15..8.35 m`), no shutters. | `GLEN-SV-S26`, `GLEN-FSCL-UND` |
| **Col 3 (`u ≈ 10.89 m`)** | **`S1-3`**: **Tripartite `[1/1|1/1|1/1]` window** (`frame u = 9.98..11.85 m`, width `1.87 m`) + **black shutters** (`left shutter u = 9.60..9.96 m` sits within `~0.5 m` of `S1-2` right shutter, creating a tight double-shutter rhythm). | **`S2-3`**: Single `1/1` double-hung window (`frame u = 10.39..11.34 m`, width `0.95 m`) + **black shutters**. | **Central Box Dormer (`u = 10.80..16.40 m`)**: **2 single `1/1` windows** (`z ≈ 7.45..8.75 m`) centered at **`u ≈ 12.15 m`** and **`u ≈ 15.05 m`**, each flanked by **black shutters**. | `GLEN-SV-S26`, `GLEN-FSCL-UND` |
| **Col 4 (`u ≈ 15.48 m`)** | **`S1-4`**: **Tripartite `[1/1|1/1|1/1]` window** (`frame u = 14.51..16.45 m`, width `1.94 m`) + **black shutters**. | **`S2-4`**: Single `1/1` double-hung window (`frame u = 14.99..15.98 m`, width `0.99 m`) + **black shutters** (window A/C unit in lower sash in `GLEN-SV-S26`). | *(Covered under E half of Central Box Dormer above)* | `GLEN-SV-S26`, `GLEN-FSCL-UND` |
| **Col 5 (`u ≈ 19.55 / 19.98 m`)** | **Main Entrance Assembly (`u = 19.01..20.96 m`, center `19.98 m`)**: White **9-lite over 2-panel door** (`~0.96 × 2.10 m`, `z = 0.62..2.72 m`), flanked by **half-glazed paneled sidelights** (`0.32 m` wide each) and topped by a **3-part dark-glazed transom** (`z = 2.82..3.15 m`), framed by **2024 Gable Portico** (`columns u = 18.69, 21.45 m`). | **`S2-5`**: Single `1/1` double-hung window (`frame u = 19.07..20.02 m`, center `19.55 m` — `0.43 m` W of door centerline!) + **black shutters**. | **East Eyebrow Dormer (`u = 19.75 m`)**: Round-arched upper sash over single lower sash (`width ~0.72 m`, `z ≈ 7.15..8.35 m`), no shutters. | `GLEN-SV-S26`, `GLEN-WEEBLY-S1/S2` |
| **Col 6 (`u ≈ 23.49 m`)** | **`S1-5`**: **Tripartite `[1/1|1/1|1/1]` window** (`frame u = 22.64..24.47 m`, width `1.83 m`) + **black shutters**. Below in brick base (`u ≈ 23.3..24.1 m, z = 0.08..0.40 m`): **1 horizontal 2-pane white basement hopper window**; gray gas meter piping at `u ≈ 22.1 m`. | **`S2-6`**: Single `1/1` double-hung window (`frame u = 22.91..23.93 m`, width `1.02 m`) + **black shutters**. White downspout at `u = 25.85 m` corner. | *(East hip slope + Chimney B rising behind at `u = 25.3 m`)* | `GLEN-SV-S26`, `GLEN-WEEBLY-S1` |

#### B. East Elevation (`1-Story Sunroom Wing u = 28.73 m` + `2nd-Story Main Wall u = 25.91 m`)
- **1-Story East Sunroom (`v ∈ [0.96, 8.64] m`, foundation `z = 0.00..0.62 m` painted tan-brown block, lap siding `z = 0.62..3.40 m`):**
  - **South Return Wall (`v = 0.96 m`, `u = 25.91..28.73 m`):** **1 wide 2-light horizontal sliding/casement window** (`u ≈ 26.55..28.15 m`, `z = 1.35..2.75 m`) flanked by **black louvered shutters** (`GLEN-WEEBLY-S1`, `GLEN-AG-25`); low 2-step concrete terrace pad at `u = 25.9..26.9 m`; white downspout at `u = 28.7 m`.
  - **East Front Wall (`u = 28.73 m`, `v = 0.96..8.64 m` facing N. University St, `GLEN-SV-NE26`):** **Zero shutters**; **2 wide multi-light horizontal sunroom window bands** (`z ≈ 1.35..2.75 m`): South band `v ≈ 1.6..4.1 m` (`3` equal vertical panes) and North band `v ≈ 4.9..7.8 m` (`3` equal vertical panes, white interior curtains). Enclosed `~3.2 m` east by a **`~1.1 m` white vinyl picket patio fence** (`GLEN-SV-NE26`, `GLEN-ORT-23`).
  - **North Return Wall (`v = 8.64 m`, `u = 25.91..28.73 m`, `GLEN-SV-NE26`):** **1 paired 2-light window** (`u ≈ 26.6..28.0 m`, `z ≈ 1.35..2.75 m`), white trim, **no shutters**.
- **2nd-Story Main East Wall (`u = 25.91 m`, visible above sunroom roof `z = 4.40..6.50 m`, `GLEN-SV-NE26`, `GLEN-AG-25`):**
  - **Center (`v = 3.85..5.65 m`):** Projecting **red-brown brick chimney breast** (`~0.25 m` projection) carrying the **inverted triangular Glenwood crest (`▼`, `~1.05 m` wide × `1.05 m` tall, white border, purple interior, white `G` & twin pine trees)** at `z ≈ 4.55..5.60 m`, narrowing above the `z = 6.50 m` eave into the `10.85 m` chimney stack.
  - **Flanking Bays:** **South-East 2F window (`v ≈ 2.0..3.1 m`)** and **North-East 2F window (`v ≈ 6.3..7.5 m`)**, each a wide `1/1` double-hung sash (`z = 4.43..5.98 m`) flanked by **black louvered shutters**.

#### C. North Rear Elevation (`v = 9.69 m`, `u = 25.91 → 0.00 m` East-to-West, `GLEN-SV-NE26`, `GLEN-ORT-23`)
- **Zero shutters** anywhere on North 1F, 2F, or 3F. Red-brown brick foundation band (`z = 0.00..0.52 m`) protected by `~6` yellow steel pipe bollards along the parking lot edge.
- **1st Floor (`z = 1.31..3.11 m`, East-to-West):**
  1. `N1-1` (`u ≈ 23.0 m`): **Wide tripartite `[1/1|1/1|1/1]` window** (unshuttered, white frame).
  2. `N1-2` (`u ≈ 19.2 m`): **Wide tripartite `[1/1|1/1|1/1]` window** (unshuttered).
  3. `N1-3` (`u ≈ 15.8 m`): Single `1/1` double-hung window; vertical utility conduits/meter cluster just west at `u ≈ 14.3 m`.
  4. `N1-4` (`u ≈ 12.4 m`): Single `1/1` window.
  5. **North Rear Entry (`u ≈ 9.8 m`)**: Single white pedestrian door (`~0.95 × 2.10 m`) sheltered by a **small projecting white gabled/bracketed hood canopy** at `z ≈ 2.85 m`.
  6. `N1-5` (`u ≈ 7.0 m`): Single `1/1` window; westmost `u = 0..5.5 m` appears blank white lap siding (`AXD-SV-NW26`).
- **2nd Floor (`z = 4.43..5.98 m`, East-to-West):** **6 single `1/1` double-hung windows** aligned at `u ≈ 23.0, 19.2, 15.8, 12.4, 9.8, 6.8 m` (westmost `u = 0..5 m` foreshortened/blank). Continuous white boxed 2F eave & gutter (`z = 6.50 m`, overhanging to `v = 10.11 m`).
- **3rd Floor — Continuous North Shed Dormer (`v = 9.45 m`, `u = 21.00 → 5.20 m`, `z = 6.65..8.89 m`):** **6 unshuttered `1/1` windows arranged in 3 distinct pairs (`2 + 2 + 2`)**: East pair (`u ≈ 19.6, 18.2 m`), Center pair (`u ≈ 13.6, 12.1 m`), and West pair (`u ≈ 8.2, 6.7 m`).

#### D. West Alley Elevation (`u = 0.00 m`, `v = 0.00 → 9.69 m` South-to-North, `AXD-SV-SW26`, `AXD-SV-NW26`)
- **Foundation (`z = 0.00..0.60 m`):** Painted tan/gray-brown masonry band above grass strip and concrete alley curb; gray utility/HVAC enclosure near `v ≈ 5.5..7.5 m`.
- **1st & 2nd Floors (`z = 0.60..6.50 m`):** White horizontal lap siding, **no shutters**. North bay (`v ≈ 6.5..8.5 m`) is **blank at 1F** and has **1 single `1/1` window at 2F (`v ≈ 7.3 m, z = 4.43..5.98 m`)** (`AXD-SV-NW26`). Center/south bays (`v ≈ 1.5..6.0 m`) are partly screened by an ornamental tree and steel fire-escape structure (`1` egress door/window at 2F landing `v ≈ 4.8 m` estimated from stair geometry).
- **3rd Floor West Hipped Dormer & Steel Fire Escape (`v = 2.60..6.70 m`):** Flush white-sided dormer (`eave z = 8.70 m`) with central egress door/window opening onto a **black painted structural steel external fire escape** (`projecting ~1.1 m` west to `u = -1.1 m`, supported on vertical steel posts, X-braced iron railings at 3F balcony `z ≈ 6.7 m`, steel stair flights descending southward/downward to 2F landing `z ≈ 3.6 m` and north-westward to grade).

---

### II.4 Defining Architectural Profiles and Geometric Depths

1. **Current 2024 South Entrance Portico (`GLEN-SV-S26`, `GLEN-PERMIT-24`, `GLEN-WEEBLY-S1/S2`):**
   - **Plan & Projection:** Centered at `u = 20.07 m`; concrete deck spans `u ≈ 18.25..21.85 m` (`3.60 m` wide) and projects `~2.05 m` south (`v = 0.00 → -2.05 m`), top at `z = 0.59 m`.
   - **Columns & Pilasters:** **2 round white Tuscan columns** (`shaft diameter ~0.28 m`, square plinth base `0.40 × 0.40 × 0.14 m`, molded capital/abacus `0.38 × 0.38 m`) centered at `u = 18.69 m` and `u = 21.45 m`, `v = -1.78 m` (`2.76 m` center-to-center). Matched against `v = 0` wall by **2 flat fluted/molded white pilasters** (`0.24 m` wide × `0.06 m` deep); vertical black numerals **`5 0 3`** mounted on the west pilaster, black carriage lantern at `u = 18.42 m, z = 2.45 m`, white post mailbox at `u = 18.65 m, v = -2.25 m`.
   - **Gable Roof over Barrel-Vaulted Soffit (Signature Profile):** Outer roof is a crisp **triangular gable** (`overall eave span ~3.65 m`, `eave z = 3.60 m`, `ridge peak z = 4.74 m`, pitch `~32°`, dark charcoal-brown asphalt shingles, white molded rake cornice with classical **eave returns** `~0.35 m` inward on both sides, white gutter on west eave + white downspout down west pilaster edge). Beneath the triangular rake, the **portico ceiling/tympanum is cut out as a smooth white segmental barrel arch** (`springing at z = 3.60 m`, crown at `z ≈ 4.18 m`), with `1` warm-white recessed circular downlight at the vault center. **Do not include the superseded 2023 purple `Glenwood` plaque on the portico.**
   - **Steps & Black Wrought-Iron Railings:** Under the `Z ≥ 0.00 m` `sp_render` constraint, model the **3 concrete risers** descending south from the `z = 0.59 m` porch deck to `z = 0.00 m` (`v = -2.05 → -3.15 m`, width `~1.95 m`), with **black painted square-tube wrought-iron picket handrails** (`height ~0.90 m`, `0.10 m` picket spacing, `0.05 m` newel posts) flanking/stepping down the west side (`GLEN-SV-S26`).
2. **Arched Eyebrow Dormers vs. Central Shed/Box Dormer (`GLEN-SV-S26`, `GLEN-FSCL-UND`):**
   - **Eyebrow Dormers (`u = 7.25 m` & `19.75 m`):** Cheek walls clad in narrow white horizontal lap siding; semicircular barrel roof (`radius ~0.72 m`) wrapped in dark shingles with a bold projecting **white curved crown-molded architrave (`~0.12 m` face × `0.10 m` projection)** and short horizontal eave ears (`~0.12 m` each side). Window inside is round-headed (`fan/3-pane arched upper sash` over `1-pane lower sash`, white casing, recessed `~0.08 m`, **no shutters**).
   - **Central Box Dormer (`u = 10.80..16.40 m`):** Rectangular front wall (`5.60 m` wide, white lap siding, white corner boards `0.11 m` wide), boxed white eave (`z = 9.03 m`, `0.35 m` overhang), `2` single `1/1` windows (`0.98 × 1.30 m`) with **black louvered shutters**.
3. **Lap Siding, Trim, Windows & Shutters (`GLEN-FSCL-UND`, `GLEN-WEEBLY-S2`):**
   - **Clapboard / Lap Siding:** Very regular **`~0.19 m` (`7.5 in`) weather exposure** (`~29–30` courses between `z = 0.48 m` foundation top and `z = 6.32 m` frieze board), crisp `~0.015 m` bottom shadow lip. White corner boards (`0.11 m`) and continuous white frieze board (`0.18 m`) under `0.45–0.55 m` horizontal boxed soffits.
   - **Windows & Shutters:** Exterior white casings (`0.09 m` wide × `0.03 m` proud of siding), projecting sloped white sills (`0.05 m` thick × `0.06 m` projection), glass recessed `~0.07 m` behind outer casing plane, central horizontal meeting rail (`0.045 m`). Shutters (`0.36 m` wide × `0.035 m` thick, mounted on South 1F/2F/box-dormer, East 2F, and East 1F South return **only**) have outer stiles/rails framing subtle horizontal louvers.

---

### II.5 Multi-View Material and Color Comparison

Unkown/uncalibrated photographic sRGB values vary with sky illumination; compare across overcast (`GLEN-SV-S26`, `GLEN-SV-NE26`), direct summer sun (`GLEN-SV-S23`, `GLEN-FSCL-UND`), and close daylight (`GLEN-WEEBLY-S1/S2`) to separate intrinsic material albedo from lighting:

| Material Zone | Overcast Apr 2026 (`SV-S26`, `SV-NE26`) | Direct Sun (`SV-S23`, `FSCL-UND`, `WEEBLY`) | Recommended Linear / Procedural Target (Estimate) |
|---|---|---|---|
| **Horizontal Lap Siding** | Cool off-white / pale warm gray (`sRGB ~215, 217, 214`) | Crisp warm off-white (`sRGB ~238, 238, 233`), distinct from pure-white trim only by shadow lines | Matte/satin painted off-white (`linear RGB ~0.76, 0.76, 0.73`, roughness `0.62`), `0.19 m` horizontal bevel/lap geometry or normal profile |
| **Exterior Trim, Columns, Doors & Gutters** | Bright neutral white (`sRGB ~228, 230, 228`) | Clean semi-gloss white (`sRGB ~246, 246, 244`) | Semi-gloss white (`linear RGB ~0.84, 0.84, 0.82`, roughness `0.42`) |
| **Louvered Shutters & Iron Railings** | Charcoal-black (`sRGB ~36, 39, 41`), iron rails slightly glossier | Deep matte charcoal-black (`sRGB ~32, 36, 38`, subtle dark-slate/forest undertone in `WEEBLY-S1`) | Shutters: satin near-black (`linear RGB ~0.022, 0.025, 0.027`, roughness `0.55`); Iron rails/fire escape: painted black metal (`roughness 0.38, metallic 0.25`) |
| **Asphalt Shingle Roofs (Main, Dormers, Sunroom, Portico)** | Medium-dark neutral weathered gray (`sRGB ~105, 107, 106`) | Warm weathered charcoal-brown gray (`sRGB ~118, 115, 110`); **never blue!** | Granular weathered charcoal-taupe (`linear RGB ~0.14, 0.135, 0.128`, roughness `0.86`, fine shingle tab/granule variation; replace baseline's blue-gray roof) |
| **Brick Chimneys & S/N Foundation Course** | Variegated dark russet / red-brown (`sRGB ~112, 74, 62`) | Classic Purdue red-brown running-bond brick (`sRGB ~128, 72, 56`) with gray-buff mortar (`WEEBLY-S1`) | Running-bond red-brown brick (`linear RGB ~0.20, 0.075, 0.052`, mortar `~0.38, 0.36, 0.32`, roughness `0.84`) |
| **East Sunroom & West Wall Foundation** | Painted tan / warm gray-taupe CMU/parge (`sRGB ~132, 122, 108`) | Warm tan-gray masonry (`AG-25`, `AXD-SV-SW26`) | Painted warm gray-tan masonry (`linear RGB ~0.24, 0.20, 0.16`, roughness `0.82`) |
| **East Chimney Glenwood Crest (`▼`)** | Royal/plum purple field (`sRGB ~88, 66, 118`) + crisp white border & `G`/trees | Matches cooperative purple on historic sign (`WEEBLY-S2`) | Purple painted panel (`linear RGB ~0.10, 0.05, 0.18`, roughness `0.50`) + white trim border & relief |
| **Window Glazing & Interior Backing** | Dark reflective sky-gray upper sash; pale white blinds/curtains visible behind several lower/1F sashes | Dark tinted reflection (`sRGB ~35, 48, 56`) with faint white sheer curtains in 1F tripartite & sunroom windows | Reflective architectural glass (`IOR 1.50, roughness 0.06, low transmission/dark interior backing` + subtle pale curtain/blind planes behind 1F/2F windows so no black voids or slab intersections show) |

---

### II.6 Interior Evidence Summary (Updated 2026-12-09 — Full Specification in `interior_layout.md`)

- **Scope update (`AGENT.md` 10/10 exterior + interior target):** Second-pass interior research on 2026-12-09 uncovered **4 uncropped color interior photographs** from Glenwood's official Weebly site (`GLEN-WEEBLY-INT1..INT4`) and **6 archival *Purdue Debris* yearbook interior records (1987–2003)** (`GLEN-DEBRIS-*`), alongside Tippecanoe County parcel records (`GLEN-TIPP-PARCEL`, confirming private cooperative ownership by `GLENWOOD COOPERATIVE ASSOCIATION INC` and absence of public architectural floor plans).
- **Verified interior spaces & levels (`interior_layout.md`):**
  1. **Floor datums:** `1F` at **`z = +0.62 m`** (ceil `+3.22 m` main / `+3.15 m` East sunroom), `2F` at **`z = +3.52 m`** (ceil `+6.18 m`, **main `25.91 × 9.69 m` block only — never inside `1F` East sunroom!**), `3F` dormered attic **"Cold-Air Dorm"** (`1996 Debris` p. 148) at **`z = +6.46 m`** (collar ceil `+8.82 m`), and below-grade basement (`z ≈ -2.10 m`, TV lounge in `2003 Debris` p. 180) **omitted below `Z = 0.00 m`** per the `sp_render.py` ground constraint (`AGENT_BRIEF.md` §1.5).
  2. **Signature `1F` spaces:** **East Formal Living Room** (`u = 21.20..25.91 m`, painted brick Chimney B fireplace, fluted white classical mantel, round wood clock, symmetric **twin white 15-lite French doors** opening into the **East Sunroom / Sitting Room** with historic inlaid crest tile floor, walnut hardwood floor, dove-gray walls, white crown molding; `GLEN-WEEBLY-INT1`, `1987/1998 Debris`), **Main Entrance Foyer & Colonial Stair Hall** (`u = 17.60..21.20 m`, `~1.35 m`-wide wood stair with dark newel/rail & square white balusters; `GLEN-DEBRIS-88/93-STAIR`, `GLEN-WEEBLY-INT2`), **Communal Dining Hall / Study Tables** (`u = 5.60..17.60 m` along `S1-2..S1-4`), and **NW Commercial Kitchen** (stainless dish sink & sprayer; `GLEN-DEBRIS-92-KITCH-DIN`). Follow **`interior_layout.md`** in full.

---

### II.7 Residual Gaps and Explicit Uncertainties (Post-2026-12-08 Pass)

All high-impact massing, compass-orientation, roof-type, dormer-count, chimney, and East/North/South facade gaps from the 2026-10-30 dossier have been resolved. Remaining bounded uncertainties to document honestly:

1. **Lower/Middle Center of West Alley Wall (`u = 0.00 m, v ≈ 1.5..6.0 m`, `z = 0.6..6.0 m`):** Partially screened in `AXD-SV-SW26` by a flowering ornamental tree and in `AXD-SV-NW26` by distance (`~39 m`) and a parked pickup truck. At least `1` egress opening at the 2F steel fire-escape landing (`v ≈ 4.8 m`) is inferred from the fire-escape stair geometry; whether an additional 1F or south-half 2F window exists behind the tree crown is unverified.
2. **Exact Westmost 5 m of North Main Wall (`v = 9.69 m, u = 0.0..5.5 m`):** Steep oblique foreshortening in `GLEN-SV-NE26` (`~12°` grazing angle at far west end) confirms white horizontal siding and no projecting wings, and `AXD-SV-NW26` shows the NW corner; exact spacing of the westernmost `N1-5` / `N2-6` bays has `±0.5 m` horizontal uncertainty.
3. **2024 Portico As-Built Depth (`v` projection):** `GLEN-PERMIT-24` has no published architectural drawings, and `GLEN-ORT-23` / `GLEN-LIDAR-18` predate August 2024. Width (`u = 18.25..21.85 m`) and heights (`deck z = 0.59 m, eave z = 3.60 m, peak z = 4.74 m`) are calibrated on the `v = 0` plane (`±0.10 m`), while southward projection (`~1.95–2.10 m`) is estimated from oblique column/deck perspective and preserved concrete pad footprint (`±0.25 m`).
4. **Site Berm Truncation Below `Z = 0.00 m`:** The real `-1.10 m` grass berm drop and lower 7-riser sidewalk stair along W. 5th St lie below the house foundation datum and are intentionally omitted below `Z = 0.00 m` due to the shared `sp_render.py` ground-plane constraint (`AGENT_BRIEF.md` §1.5).
