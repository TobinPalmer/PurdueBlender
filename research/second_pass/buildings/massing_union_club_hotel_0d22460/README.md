# Union Club Hotel — exterior research dossier

**Second-pass rank:** 32 at start of pass; current rank 31 after the live GIS centroid correction · **stable ID:** `massing_union_club_hotel_0d22460` · **asset owner:** Rossen
**Asset:** `modular/buildings/massing_union_club_hotel_0d22460.blend`  
**Pass status:** Prepared with substantial gaps; research pass completed 2026-10-30. This is not a model-ready certification. Research only; no Blender asset, builder, placement, manifest geometry, or master scene was changed.

## Identity, parcel, and current reference phase

The stable asset is the **Union Club Hotel**, represented in Purdue GIS as **Purdue Memorial Union Club (PMUC), FID 663**, at 201 N Grant Street. It is the hotel wing/addition adjoining the separate Purdue Memorial Union (PMU), not the main PMU building (GIS FID 644). The official 2025 campus map labels PMU and PMUC separately. A retained official Events listing names “Purdue Memorial Union Club”; Marriott and Circle Design Group photographs place the “Union Club Hotel” sign on the same brick-and-stone building. The identity crosswalk is recorded in `sources/reviewed_identity.json`. A candidate-name search also surfaced Purdue Softball Clubhouse at the same similarity score; that candidate is rejected by the address, PMUC abbreviation, campus-map distinction, and hotel signage evidence.

The intended visible condition is the completed **2020 renovation**. Purdue News records reopening on August 5, 2020 after a yearlong $35 million renovation and describes preservation of original Purdue architectural character. The Marriott and Circle Design Group views are completed-project photography, not design renderings. The hotel originated as a 1929 addition to PMU. Purdue’s 2020 release describes a 1939 second wing and a five-story, 130-room north wing in 1955. A Purdue Events page gives a broader “1929–1953” phase range, while a 2024 Purdue Stories transcript says additions in 1939 and 1955. Preserve this date conflict rather than treating 1953 as a reconciled construction date. The hotel has later mid-1980s and turn-of-century renovations; exact exterior scope by phase is not documented here.

### Footprint and orientation

Live Purdue GIS query saved as `sources/purdue_footprint_live_2026-10-30.geojson`; FID 663 matches the retained prior snapshot `sources/purdue_footprint.json` exactly: same GlobalID, one closed shell with 53 unique vertices, IoU 1.0 and Hausdorff distance 0 m in EPSG:26916. The irregular ring has area **2,465.87 m²**, perimeter **407.13 m**, and bounds E 507556.422–507597.241 m / N 4474915.288–4475034.684 m. The main axis is approximately north–south; the north–south extent is about 119.4 m and maximum east–west extent about 40.8 m. These are GIS shell measurements, not surveyed wall-face dimensions. The ring’s short steps and returns encode multiple attached wings; it should not be simplified into one rectangle. `sources/aerial_footprint_overlay.png` places it against the north-up 2024 aerial. Hotel and PMU footprints abut/connect: the boundary does not establish which shared wall, passage, or service elements belong to which building.

The queue’s former manifest proxy was (257.180, −224.069) m. The measured GIS centroid maps through the project’s campus tangent-plane formula to approximately (252.826, −224.087) m. This 4.35 m east-west correction is small geographically but changes the calculated rank priority enough to cross Physics Building; the queue ranking must be recalculated and the adjacent ranks checked before its completion state is committed.

Purdue GIS’s source record reports seven levels, `Level_=4`, an extrusion value of 72, floor fields in increments of 9.6, and unexplained elevation/base fields. Their units and field semantics are not established. Do not use them as verified floor heights, eaves, or roof elevations. The hotel is described by Purdue as five stories in the 1955 north-wing history; that statement need not describe every wing or the 2020 condition.

## Exterior walk-through and source observations

The retained photo viewpoints are distinct original gallery images, not crops counted as separate views. Capture dates and camera coordinates are not supplied. The two Marriott images have similar frontal street-side compositions (daylight/dusk); the Circle Design Group image is a separate oblique view. They strongly document the principal sign/entry frontage and a section of the long wing, but do **not** provide a complete walk around the hotel.

| View ID | File / source | Position and coverage | Observations and limits |
| --- | --- | --- | --- |
| MARR-EXT-01 | `sources/marriott_exterior.jpg`, 2000×1129; Marriott official hotel gallery | Low oblique from the street/approach, looking along the long entrance frontage; exact camera bearing, height, and date unknown | Readable hotel signage; canopy, entrance tower, adjoining gabled wings, brick/stone contrast, upper sash rhythm, road edge and planted foreground. Flags, lamps, parked cars, trees, dusk-style accent lighting are movable or lighting context. Deep shadows/foreground planting obscure lower walls. |
| MARR-EXT-02 | `sources/marriott_exterior_dusk.jpg`, 2000×1128; Marriott official hotel gallery | Similar street-side oblique, dusk; exact camera position/date unknown | Confirms same principal frontage, illuminated openings/signage and roof silhouette under different light. It is a similar direction, not an opposing elevation; exposure and artificial light make it unsuitable for calibrated color. |
| CDG-EXT-01 | `sources/circle_design_group_exterior.jpeg`, 1000×700; Circle Design Group project page, image credited to Union Club Hotel & White Lodging Services | Separate oblique toward the grand entry and adjoining hotel wings; exact camera pose/date unknown | Confirms entry tower/canopy massing and brick/stone, slate-like pitched roof appearance, gables and dormers. Foreground/site and perspective hide some lower and return walls. Project page names HKS as architect, Purdue/White Lodging as client, and 2020 completion. |
| AIR-01 | `sources/aerial_world_imagery.png` with `sources/aerial_footprint_overlay.png`; ESRI World Imagery export, extent/scale in `sources/aerial_export.json` (capture date not exposed) | North-up overhead | Shows the long north–south footprint, joined west-side PMU context, several massing offsets and a courtyard/step pattern. Roof detail, elevations and obscured wall openings are not resolved. |
| GIS-01 | `sources/purdue_footprint_live_2026-10-30.geojson` and matched snapshot | GIS ring | Defines one mapped parcel shell and its steps; not a facade/elevation drawing and not proof every step is an exterior wall. |

### Facade and opening schedule: what can be stated now

**Primary photographed frontage (Grant Street / likely east side; exact camera azimuth unreported).** Use the main entrance canopy as the start feature and move away along the wing visible to the right in MARR-EXT-01. The visible lower frontage is partly hidden by canopy, sign fascia, railings, raised planting and perspective. The principal entry is a deep, broad, gabled porte-cochère with a pale trim edge and dark underside. The photograph visibly shows brick-clad supports/piers and the recessed glazed door zone behind; exact support count, plan dimensions, door leaf arrangement, ramp/step configuration and canopy depth are not recoverable from the one oblique.

Immediately beside/behind the canopy is a taller red-brick entry block with a light-colored stone band and an upper rectangular-to-curved/angled bay. The photographed upper bay has paired tall multi-light openings, with arched heads on the prominent bay; a lower projecting pale-stone bay has vertically stacked rectangular windows. The source is too oblique to enumerate unseen returns or assign the visible bay unambiguously to one cardinal face. The long adjoining wing has repeated rectangular multi-light sash windows arranged in horizontal floor bands; brick piers separate openings, and stone lintels/sills or belt courses appear at selected levels. Gabled roof ends and projecting dormers interrupt the window rhythm. Tree cover, changing wing angles, the photo crop and low view angle prevent a full reproducible bay count or exact floor-by-floor schedule. Record this facade as a **partial visible-run schedule**, not a total.

| Face/run | Floor/opening evidence | Status |
| --- | --- | --- |
| Entry/canopy bay | Large sheltered entrance void beneath gabled canopy; sign band above; glazed entrance behind piers; adjacent entry block has paired tall arched upper openings and lower rectangular openings | Form and arrangement observed; exact widths, heights, counts on returns, door/step details and profile dimensions unknown |
| Long wing visible beyond entry block | Repeating multi-light rectangular windows at multiple levels, with masonry piers and stone horizontal trim; gables/dormers create local exceptions | Pattern observed; total bay count, exact story alignment, sash divisions and spacing unknown due oblique angle and tree occlusion |
| Opposite long face | No verified direct photo or elevation in this retained evidence set | Unknown; do not mirror the photographed frontage |
| North and south ends | No clear end-on photograph or measured elevation | Unknown; footprint indicates offsets but not end-wall opening pattern |
| PMU-facing/shared junction and inner/courtyard side | Aerial suggests attached/near-attached wings and an internal open space; no verified close wall coverage | Unknown; ownership and passage/party-wall treatment unresolved |
| Roof surfaces | Street photos show several pitched gable/hip-like slate-patterned planes, ridges, valleys, dormers and lower connecting roof sections; aerial suggests stepped plan | General silhouette observed; slopes, ridge/eave heights, hidden valleys, flat/service roofs and equipment inventory unknown |

### Signature details, materials, and massing

The recognizable sequence is: long red-brick hotel wing; repeated steep gabled roof sections with pale stone coping/edge trim; a taller, lighter stone-clad bay at the entrance; and a projecting gabled porte-cochère with hotel signage. The entry bay is the strongest silhouette break. In the photos the entry tower reads as a faceted or shallow-bay projection, with a brick upper mass, narrow pale horizontal courses, arched upper window heads, and a lower pale stone-clad projecting portion with rectangular windows. Exact plan polygon, stone profile, arch depth, coping projection, cornice and parapet profiles require a square-on close view or elevation. Do not add flags, freestanding lamps, bollards, traffic, seasonal lighting, or landscape to the architectural shell.

Photographs support **red/orange brick**, **light buff/gray stone trim and entry facing**, **dark gray slate-like roof tiles**, and **light-painted multi-light sash** as visual descriptions only. No specification, mortar/bond survey, stone identification, roof product, window material, or calibrated color source was found. Warm dusk lighting and sky reflections change apparent color. Compare MARR-EXT-01, MARR-EXT-02, and CDG-EXT-01 for material boundaries, not RGB values. The 2019 Purdue Board renovation document contains level plans but no verified exterior elevations or roof plan in the reviewed materials; it is not used to infer opening counts or roof geometry.

The 2018/2020 Purdue news releases and 2024 Purdue Stories transcript establish historical context, not exterior shape. In particular, broad Gothic Revival descriptions of PMU must not be transferred wholesale to the Union Club Hotel addition. The hotel's visible exterior is a composite of phased hotel wings and the renovated 2020 entry. Source chronology does not establish which visible gables or stone details belong to which original phase.

### LiDAR / height evidence

Collector retained the 2018-04-20 Indiana QL2 tile `in2018_30001885_12`, a clipped COPC extract and metadata under `sources/` and `data/lidar/`. The delivery uses compound CRS **NAD83(HARN) / Indiana West (ftUS) + NAVD88 height – Geoid12B (ftUS)**. The footprint clip contains 23,689 points total (5,662 inside polygon): class 1 = 13,516, class 2 = 10,072, class 7 = 101. Among class-1 returns inside the shell, heights above the clip’s class-2 median ground were p50 13.26 m, p90 18.58 m, p99 21.12 m after unit conversion. This is a broad surface/vegetation/equipment mixture, not a measured roof point set or a building height. The tile acquisition predates the completed 2020 renovation; no roof-surface segmentation, eave/ridge extraction, or post-renovation height comparison is available. Preserve native units, vertical datum and selection description from `sources/lidar_crop_summary.json` and `sources/lidar_delivery_tiles.json` when using these data.

## Evidence-led brief for a future exterior pass

1. Preserve the GIS shell's north–south elongated, stepped footprint, but verify wall/perimeter interpretation against a georegistered current orthophoto or survey.
2. Build from connected but visibly differentiated hotel wings with multiple pitched roof masses, not a single bar. Keep PMU as a separate adjacent asset and establish the actual join/shared-wall boundary before joining or overlapping assets.
3. Give the photographed principal entry a strong gabled porte-cochère, readable hotel sign fascia, brick supports, and a distinct taller masonry entry bay with light stone surfaces, paired arched upper openings and lower rectangular windows. Photo perspective is insufficient for dimensions or full bay counts.
4. The long photographed run has multi-light rectangular windows in repeated horizontal bands, brick piers, pale masonry courses, gables and dormers. Do not extend this schedule to the hidden/opposite faces by symmetry.
5. Treat brick, stone, sash and roof color/material as source-based but uncalibrated. Separate attached architecture from flags, lighting, planting and streetscape.
6. Keep floor heights, exact overall height, roof pitch/ridge positions, roof services, courtyard wall layout, service doors, and window counts unresolved until measured sources are secured.

## Gaps and conflicts that materially limit a faithful model

| Gap / affected area | Why the retained evidence is inadequate; work tried | Evidence that would resolve it; modeling effect |
| --- | --- | --- |
| Opposite long face; north/south ends; courtyard/shared PMU edge | Marriott/CDG views converge on similar entrance frontage; north-up aerial only exposes roofs; footprint cannot establish windows, doors, wall material or party-wall treatment | Current ground-level full-face photos, facility elevation sheets, georegistered obliques or a licensed street-level survey. Without them, opposite-face openings and connection ownership must remain unknown. |
| Complete opening schedule and floor count by wing | Perspective, vegetation, canopy and changing setbacks obscure runs; GIS summary-level fields conflict/are undefined; hotel history refers to a five-story 1955 north wing | Current measured elevations, level plans aligned to surveyed facade, or close orthogonal photographs with floor/bay position. Otherwise no exact count or assumed symmetry. |
| Roof geometry and equipment | Photos expose only portions of pitched roofs; aerial is not a reliable height surface; 2018 LiDAR predates 2020 and was not segmented | Current oblique roof views, roof plan, post-2020 point cloud or drone survey. Needed for ridges, hips/valleys, hidden flat roof, service units and eave/ridge elevations. |
| Entry and window profiles | Main photographs are distant obliques; no detail at arch, stone band, canopy soffit, sign, rail, jamb or sash | Close frontal/oblique details or architect as-builts/specifications. Needed for projection, mullion/sash layout, arch depth, trim sections and entrance steps/ramps. |
| Current material specifications/colors | Photos are warm dusk/varied exposures; renovation releases describe preservation intent but do not specify exterior finish product | Manufacturer/spec schedule or neutral daylight close views with known white balance. Current colors can only be approximated from imagery. |
| Construction chronology | Purdue Events phase range 1929–1953 differs from Purdue 2020 history (1929 origin, 1939 second wing, 1955 north wing); 2024 transcript corroborates 1939/1955 | Historic drawings or facilities chronology keyed to the present wing outline. Avoid assigning visible features to a single date until then. |
| Exact vertical dimensions | GIS summary fields have unclear units/semantics; LiDAR class-1 returns include non-roof surfaces and are from 2018 | Surveyed floor/eave/ridge elevations, as-built sections, or filtered post-renovation point cloud. Do not treat the broad LiDAR percentiles as height measurements. |

**Pass disposition:** source-backed identity, boundary geometry, broad massing, entry silhouette and principal-frontage material families are documented. Major faces, exact openings, roof dimensions/services, vertical constraints, and several identity/phase details remain unresolved. Status: **Prepared with gaps**. Continue the queue; this status does not mean exterior research is sufficient for modeling.

## Retained evidence

See [`sources/source_register.json`](sources/source_register.json) for original URLs, attribution, capture/retrieval limits, local paths and SHA-256 hashes. GIS, imagery overlay, aerial export, LiDAR metadata/clip summary, crop and tile catalog are retained with collector metadata. The relevant source originals are kept under `sources/`; the point cloud clip is under `data/lidar/`.


---

## December 2026 Second-Pass Research Addendum (Exterior-Only Mode)

**Updated:** 2026-12-07 · **Split-research lead:** `6aed8bfb` · **Modeler:** `f249dab7` · **Canonical source index:** [`audit/massing_union_club_hotel_0d22460/second_pass/reference_index.json`](../../../../audit/massing_union_club_hotel_0d22460/second_pass/reference_index.json)

### 1. Reconciled Coordinate Frame, LiDAR Registration, and 16-Wall Plan Calibration

- **Research-local frame:** `x` east from GIS ring west edge, `y` north from GIS ring south edge, `z = 0` at open grade; `campus_XY = (235.802 + x, -284.826 + y)`.
- **2018 QL2 LiDAR (`in2018_30001885_12`, `lidar_points_local.npz`) registration:**
  - Symmetry across `S_body` mansard slopes (`y = 22..28`: LiDAR mid-axis `x = 13.775 m` vs GIS `13.285 m`) and `Middle` mansard slopes (`y = 60..64`: LiDAR `22.75 m` vs GIS `22.38 m`) establishes **`x_lidar = x_gis + 0.43 m` (`+/-0.08 m`)**.
  - Sharp E-W roof drops at Tower S parapet (`LiDAR 40.35` vs `GIS 40.86`), Tower N parapet (`46.85` vs `47.30`), and North Face eave (`118.88` vs `119.38`) establish **`y_lidar = y_gis - 0.50 m` (`+/-0.10 m`)**, so **`y_gis = y_lidar + 0.50 m`**.
  - Ground `h` (`z_NAVD88 - 188.07 m`): open plaza/street median is `+0.01..+0.11 m` (`West plaza`, `North courtyard`, `North street`), while curbed sidewalk/planter strips read `+0.59..+0.68 m`. Roof heights in `lidar_roof_heights.json` require no vertical offset.
- **2019 Purdue BoT Architectural Plans (`purdue_bot_uch_renovation_2019.pdf`, printed scale `1/16" = 1'-0"`):**
  - Global 2D similarity fit of `L02` (`img_13.jpg`, `3175x2251`) to **16 exterior GIS-ring walls** across `x in [0.02, 34.92]`, `y in [0.41, 119.38]`:
    `S = 18.18623 px/m` (`0.05499 m/px`), `theta = +0.4980 deg`, `(sx0, sy0) = (905.42, 1401.11)`, **`RMS residual = 0.216 m`** (`max = 0.384 m`).
  - **Reconciles the ~1.0 m `r01` reviewer vs `r02` modeler discrepancy:** `r01` reviewer's `y = 44.3 + (sx - 1700)/18.25` placed the Oriel centre (`y = 44.31`) at `sx = 1700` instead of its true pixel centre `sx = 1708.5`, shifting reviewer plan readings `+0.40..+0.47 m` north; `r02` modeler subtracted `-1.0 m` to match uncorrected `lidar_points_local.npz` (`-0.50 m` south), shifting `r02` `-0.50..-0.70 m` south. True GIS-registered positions agree within **`+/-0.15 m`** across the 16-wall `L02` fit, `LiDAR + 0.50 m`, and Tower-anchored 7-DOF `CDG-EXT-01` photogrammetry.

### 2. Newly Recovered Exterior Photography (Closing West & North-Wing Gaps)

- **`PFL-PATIO-360` (`https://www.purdueforlife.org/union-club-hotel-virtual-tour/` -> `https://www.vpix.net/757664#413590`, official Purdue 2020 post-renovation 360 cubemap, 6x `1910x1910`):**
  - Captures the previously unphotographed **West outdoor patio (`x = 3.8, y = 15.8, z = 1.6 m`)** in bright daylight across 360 degrees (`audit/.../sources/purdue_vpix2020_patio_*.jpg`):
    1. **2-storey `8Eleven Bistro` glazed curtain wall (`S_body` W, `y = 12.51..19.00 m`, `z = 0..6.8 m`):** framed on left, right, and head by a smooth `~0.30 m` flush Indiana limestone band; subdivided into **3 bays by 2 intermediate square brick piers (`y = 14.50, 16.92 m`)** with limestone plinths and `z ~2.6 m` stone bands; dark bronze/black aluminum storefront frames, out-swinging glazed doors with tall brass vertical pulls in outer bays, fixed 3-pane curtain wall in centre bay; regular **F3 cream-framed paired window** directly above (`z = 7.3..8.95 m`) beneath limestone dentils and eave band.
    2. **`S_body` W north run (`y > 19.0 m`):** **F1 Pair at `y = 21.88 m` is brick-infilled (blind recessed brick panels inside the intact limestone surround & central stone mullion)**; F2-F3 pairs are 1-over-1 cream sash; **two continuous limestone string courses** run at `z ~3.55 m` (between F1 & F2) and `z ~6.95 m` (between F2 & F3); **`WBay` (`y = 36.09..41.55 m`, `+0.39 m` west)** has a white stone-coped gable; **`StairTower` (`y = 76.7..82.6`)** and the **sunlit 5-storey red-orange brick west face of the 1955 North Block (`x = 0.02`)** appear in the north background.
    3. **`SouthEnd` W (`y = 4.29..8.76`) & `CantedBay` (`x = 3.53..4.71, y = 0.41..4.29`):** **`CantedBay` is clad 100% in smooth buff Indiana limestone from grade to its flat stone parapet (`~10.75 m`)** (not brick), with ground louvre, tall multi-light divided sash on F1-F2, shorter multi-light sash on F3, and recessed carved limestone spandrel panels below the cornice.
- **`FLICKR-52518027190` (`2022-11-04`, post-2020 daylight Grant St view):** confirms 1955 North Block daylight brick is warm red-orange matching the 1929/1939 wings, shows `NCrossBay` louvred front gable and `N_proj` stone-coped mansard end, and separates `StairTower` (`y = 76.7..82.6`) in parallax above `MidBlock`'s roof.
- **`FLICKR-3667506224` (`2009-06-19`, CC BY-NC-ND 2.0, elevated Grant St Garage view) + `FLICKR-4176911402` (`2009-03-18`, leaf-off) + `FLICKR-143788689` (`2006-02-07`, leaf-off):** pre-2020 views exposing the porte-cochere north roof slope, `E_part` glowing `1x6` ridge skylight, `E_part` east & north ground-floor windows, and tree-hidden `S_body` east courtyard-notch windows.
- **`ESRI-Z20` (`2023-2024` leaf-off spring imagery with oblique lean):** directly resolves all 8 mansard dormers, the post-2020 6-pane `E_part` skylight, the Tower's 4-sided stone coping & west central peak shadow, the sunlit 5-storey west face (`12` windows/floor + `2` cross gables) and `N_cross` south courtyard face of the 1955 North Block, and `2` north-facing cross gables along `y = 119.38`.

### 3. Complete Verified Exterior Schedule (`+/-0.22 m` GIS-Ring Coordinates)

| Wing / Face | Verified Geometry & Opening Schedule | Primary Evidence |
| --- | --- | --- |
| **`S_body` East (`x = 21.35`) + `D_bay` + `F_bay`** | `D_bay` (`x 21.35..21.70, y 8.78..12.60`, coped gable `12.8 m`, no dentils/kneelers): F2-F3 pair at **`y = 11.31`**. Main wall (`x = 21.35`): **4 pair stacks** at **`y = 15.72`** (F2-F3), **`22.19`** (F2-F3), **`28.26`** (F1-F3), **`34.34`** (F1-F3). `F_bay` (`x 21.35..21.65, y 36.29..40.02`, recessed `0.83 m` brick strip `40.02..40.85`, coped gable `12.65 m`): F1-F3 pair & apex at **`y = 38.99`**. | `CDG-EXT-01`, `MARR-EXT-02`, `FLICKR-3667506224`, `FLICKR-4176911402`, `LIDAR-2018`, `PUR-BOT-2019` |
| **`S_body` West (`x = 5.22`) + `WBay` + `CantedBay`** | Single stack at **`y = 10.35`** (F1 door on L01, F2-F3 singles); **2-storey `8Eleven` glazed screen `y = 12.51..19.00`** (3 dark-framed bays, 2 brick piers `14.50, 16.92`, flush stone frame; F3 cream pair above at `~15.8`); north pairs at **`y = 21.88`** (**F1 brick-infilled blind pair**, F2-F3 glazed), **`28.02`** (F1-F3), **`34.13`** (F1-F3); **`WBay`** (`x 4.83..5.22, y 36.09..41.55`, coped gable `12.65 m`) pair at **`y = 38.73`**. Two string courses (`z ~3.55, ~6.95`). **`CantedBay` (`x 3.53..4.71, y 0.41..4.29`)**: **full 3-storey smooth limestone** to `10.75 m` parapet. | `PFL-PATIO-360` (`f, r, b, u`), `ESRI-Z20`, `LIDAR-2018`, `PUR-BOT-2019` (`L01-L03`) |
| **`E_part` (`x 21.35..30.0, y 8.85..26.2`) & Porte-cochere** | 1-storey brick (`eave 3.8, N-S ridge 7.2 at x 26.7`), stone-coped S & N gables (`EPartS`, `EPartN`), **post-2020 6-pane light-glazed ridge skylight** (`1x6` N-S row on east slope near ridge, `x ~26.8..28.3, y 19.0..23.0`); 3 east windows (`y ~20.5, 22.1, 23.8`) + 2 north windows (`x ~25, 28`, pre-2020 leaf-off + plan). Porte-cochere (`x 33.0..40.75, y 11.08..17.71, ridge 8.0`): bold `UNION CLUB HOTEL` on S stone beam (with 2 box lanterns) and E gable; N slope continuous slate over unlettered stone beam (est.). | `MARR-EXT-01/02`, `SHIEL-EXT/2`, `COMMONS-DD33`, `FLICKR-3667506224`, `FLICKR-4176911402`, `ESRI-Z20`, `LIDAR-2018` |
| **Landmark `Tower` (`x 24.5..30.67, y 40.85..47.3`) & `Oriel`** | Brick shaft to `14.0 m` deck + **flat stone-coped parapet (`14.9..15.1 m`)** with central Gothic peaked shield panels (`13.37..14.88 m`) and vertical stone strips on all 4 sides (`ESRI-Z20` shadow confirms W peak). **Paired round-arched belfry windows (`z 10.45..12.93 m`) on S (`x 27.6`) and E (`y 44.31`) ONLY** (`MidBlock` `12.8 m` mansard abuts N and W below `12.8 m`). `Oriel` (`y 42.47..46.15`, `x` to `32.17`): 3-storey limestone, dentilled cornice `~10.3 m` below belfry sill band. | `MARR-EXT-01`, `CDG-EXT-01`, `ESRI-Z20`, `LIDAR-2018`, `PUR-BOT-2019` (`L02, L04`) |
| **`Middle` Block East (`x 30.62`) & West (`x 14.16`)** | **East (`F1-F3`):** **4 pairs** at **`y = 50.60, 56.68, 62.72, 68.77`** + **`MidGableBay`** (`x 30.62..31.00, y 71.89..76.95`, flush with N corner, coped gable `12.9 m`) pair at **`y = 74.22`**. **West (`F1-F3`):** single at **`y = 46.0`** (`sx 1740`), **4 pairs** at **`y = 50.45, 56.43, 62.50, 68.68`**, + **`MidWestBay`** (`x 13.78..14.16, y 71.78..76.64`, coped gable `12.9 m`) pair at **`y = 74.00`**. South exposed segment (`y = 40.85, x 21.35..24.5`): pair at **`x = 22.9`**. | `MARR-EXT-01`, `CDG-EXT-01`, `FLICKR-3667506224`, `ESRI-Z20`, `LIDAR-2018`, `PUR-BOT-2019` |
| **Mansard Dormers (`S_body` & `Middle`)** | **8 broad (`~2.6-2.7 m`) louvred gable dormers** with limestone raking/horizontal trim (**2 per slope**, symmetric E/W): `S_body` E & W at **`y = 19.0, 31.3`**; `Middle` E & W at **`y = 53.6, 65.8`**. (`ESRI-Z20` + `LiDAR` confirm `Middle` W has 2 dormers, not 3; `y ~44.2` is the south hip corner and `y ~74.0` is `MidWestBay` gable.) | `MARR-EXT-01/02`, `CDG-EXT-01`, `COMMONS-DD33`, `ESRI-Z20`, `LIDAR-2018` |
| **`Connector` & `StairTower` (`x 4.55..17.5, y 76.7..82.6`)** | `Connector` (`10.3/12.0 m` hipped/mansard roof with 2 small diamond skylight curbs on `ESRI-Z20`, `L04`). **`StairTower` rises across its full perimeter to `20.4..21.5 m`** (`LiDAR`), and its east crown (`x ~17.5`, seen behind Tower NE in `MARR-EXT-01` `u=1215..1285` and in parallax in `FLICKR-52518027190`) has a **Gothic peaked stone-coped parapet (`~21.5 m`), vertical stone strips, stone string course (`~19.2 m`), and tall stone-framed louvre (`~17.0..18.8 m`)** — refuting any separate "lower stepped section north of the tower". | `MARR-EXT-01`, `FLICKR-52518027190`, `PFL-PATIO-360`, `ESRI-Z20`, `LIDAR-2018`, `PUR-BOT-2019` (`L04-L05`) |
| **1955 `NorthBlock` (`F1-F5`, `eave 16.3, mansard 18.6 m`) + `NCrossBay` + `N_proj`** | Warm red-orange brick, white stone sills/heads/surrounds, dentil/corbel eave band. **West (`x = 0.02`, 12 lights/floor):** S cross-gable step-out (`y 78.61..83.56, x -0.31`) shared pair at **`y = 81.09`**; 4 grouped pairs of separate windows at **`(85.21, 86.92), (92.42, 94.15), (99.62, 101.36), (106.88, 108.58)`**; N cross-gable step-out (`y 110.3..115.22, x -0.31`) shared pair at **`y = 112.67`**. **Courtyard E (`x = 15.33`, 6 lights/floor):** 3 grouped pairs at **`(85.22, 86.92), (92.48, 94.13), (99.72, 101.36)`**. **North Face (`y = 119.38`, 12 lights/floor + 2 N cross gables):** NW gable step-out (`x 6.59..10.5`) shared pair at **`x = 8.38`**; 4 grouped pairs on recessed wall at **`(11.33, 13.78)` / `(17.41, 18.92)` / `(20.68, 23.16)`** (6 middle lights: `(11.33, 13.78), (17.41, 19.75), (22.30, 24.81)` — see `cal_strips_north.jpg` row 3: **3 grouped pairs = 6 middle lights + 2 end pairs = 10 lights total**); NE gable step-out (`x 27.94..32.19`) shared pair at **`x = 29.59`**. **`N_cross` South Courtyard (`y = 103.92`):** 2 grouped pairs on straight wall at **`(16.68, 18.41)`** and **`(23.88, 25.70)`**, + **`NCrossBay` (`x = 27.94..32.25`, step-out `y = 103.58`, louvred stone-coped gable `~19.3 m`)** shared pair at **`x = 29.72`**. **`N_proj` (`x 32.46..34.94, y 106.51..116.57`):** exit stair under continuous `16.3/18.6 m` mansard with **stone-coped brick east end wall (`x = 34.94`)**, 1 central landing window stack on E (`y ~112.5`) and 1 on S return (`x ~33.7`). | `MARR-EXT-01`, `FLICKR-52518027190`, `PFL-PATIO-360`, `ESRI-Z20`, `LIDAR-2018`, `PUR-BOT-2019` (`L01-L05`) |

### 4. Materials & Finishes (Daylight Cross-Checked)

- **Brickwork:** 1929/1939 wings use warm red-orange / terracotta matte brick in **5:1 common (American) bond** with darker russet/flashed headers (`PFL-PATIO-360 pano_b`, `MARR-EXT-01`); 2020 renovated patio piers use matching red-orange brick in **running bond** (`PFL-PATIO-360 pano_r`); 1955 North Block uses matching warm red-orange brick in more uniform stretcher bond (`FLICKR-52518027190`, `PFL-PATIO-360 pano_f`). Mortar is light warm buff/cream-grey (~10 mm concave joints).
- **Stonework:** Smooth buff-cream **Indiana (Bedford) limestone** on `Oriel`, `CantedBay`, `CLinkUpper`, porte-cochere beams/copings, tower parapet coping & carved shield panels, window surrounds/sills/heads, plinths, string courses, and dentils.
- **Glazing & Frames:** Guestroom windows have **warm cream/off-white painted frames** (`1-over-1` sash; transoms on tall F1/public bays) with dark reflective glass showing sky/interior depth; `8Eleven Bistro` 2-storey west curtain wall and ground vestibule entrances have **dark bronze/charcoal aluminum frames** with clear reflective glass and brass hardware (`PFL-PATIO-360`).
- **Roofs:** Variegated **charcoal / blue-grey / purple-grey slate** courses on all mansard slopes, cross gables, dormers, `BlockA`, `E_part`, and porte-cochere; pale grey flat membrane on mansard decks and `Tower` deck.


---

## REQ 8–10 Precision Geometry & Feature Dimension Schedule (Verified 2026-12-07)

All values in research-local metres (`campus = (235.802 + x, -284.826 + y)`, `z = 0` at open grade). Every value is marked **measured** (with `±` and method) or **est.**

### A. `F_bay` and `D_bay` (`S_body` East Front-Gable Pavilions — REQ 8 & REQ 10c)

1. **`F_bay` (`S_body` NE bay, `x = 21.65 m`):**
   - **Masonry bay extent (`x = 21.35 -> 21.65`):** **`y = 36.29 .. 40.85 m`** (`4.56 m` wide, centre `38.57 m`, **measured `±0.15 m`** on `L02` `sx = 1560.5..1646.0` and `CDG` `u = 766..852`; there is **no** north return at `40.02 m` — `40.02` was the window's north jamb in a 1D scan; `F_bay` runs continuously into `MidBlock`'s south wall `y = 40.85 m`, with the rainwater leader in the recessed `x = 21.35` corner at `CDG u = 763`).
   - **Why the window pair & gable sit at `y ~ 38.95 m` rather than `38.57 m`:** `F_bay` was laid out as the `5.19 m` mirror twin of `D_bay` (`36.29 + 5.19 = 41.48 m`, matching `S_body` north wall `41.55 m`), with its interior corridor partition at `L02 sx = 1569.5` (`y = 36.70 m`) and `MidBlock`'s south wall (`y = 40.85 m`) truncating the north `0.63 m` shoulder.
   - **Window pair (`F1–F3`, `lw = 0.72 m, gap = 0.20 m`):** **`y = 38.95 m`** (`L02` `sx = 1593.5..1625.5`, mullion `1609.5` -> `38.90 m`; `CDG` stone jambs `u = 789..832`, mullion `u = 810.5`, **measured `±0.16 m`**). South brick pier `36.29..38.05` (`1.76 m`, `CDG` `23 px`); north brick pier `39.85..40.85` (`1.00 m`, `CDG` `20 px`).
   - **Stone-coped front gable above `z = 10.20 m` cornice:** **`y = 37.30 .. 40.60 m`** (`3.30 m` wide, **apex at `y = 38.95 m`, `z = 12.68 m`** — **measured `±0.18 m`** from `CDG` coping toes `u = 784..845`, apex `u = 815` at `x = 21.75`, `Esri z20 T` `v = 133..171` apex `v = 152`, and `LiDAR p90 = 12.66 m, max = 12.78 m`). Thus **both the gable apex (`38.95 m`) and the window pair (`38.95 m`) are mutually centred**, leaving a `~1.01 m` flat cornice shoulder on the south (`36.29..37.30`, `CDG u = 766..784`) and a `~0.25 m` notch on the north (`40.60..40.85`, `CDG u = 845..852`) against `MidBlock` S.

2. **`D_bay` (`S_body` SE bay, `x = 21.70 m`):**
   - **Masonry bay extent (`z = 4.5..10.2 m` above `E_part` roof):** **`y = 8.78 .. 13.97 m`** (`5.19 m` wide, centre **`11.37 m`**, **measured `±0.15 m`** on `L02` `sx = 1063..1156`, `MARR-EXT-02` `u = 561..792`, and `CDG` `u = 285..392`; `12.60 m` is only where ground-floor `E_part` meets `S_body`, whereas above `E_part`'s slate roof `D_bay` continues north to `y = 13.97 m`, just south of the `MARR-EXT-02 u = 797` downspout).
   - **Window pair (`F2–F3`):** **`y = 11.31 m`** (**measured `±0.15 m`**, `MARR-EXT-02` `u = 636..724` centre `680.0`, `CDG` `u = 319..358` centre `338.5`, `L02` `sx = 1091..1123` centre `1107`) — **centred on the `8.78..13.97 m` bay within `0.06 m`**.
   - **Stone-coped front gable:** **`y = 9.45 .. 13.25 m`** (`3.80 m` wide, leaving `~0.68 m` flat cornice shoulders on S and N; **apex at `y = 11.35 m`, `z = 12.75 m`**, **measured `±0.15 m`**, `MARR-EXT-02` toes `u = 593..763`, apex `u = 678`) — **centred on both the bay and the pair**.

---

### B. `CantedBay` (`x 3.53–4.71, y 0.41–4.29` — REQ 9.1)

Calibrated by 6-DOF cubemap ray-plane intersection on `PFL-PATIO-360` (`pano_b` `1910×1910`, `f = 955.0 px`, anchored on `GIS` corners `(3.53, 3.31)` & `(4.50, 4.28)` and `LiDAR` parapet `10.75 m`) + `L01–L03` plans (`18.19 px/m`):
- **Material:** Full 3-storey smooth buff-cream Indiana limestone ashlar from grade to parapet coping (`pano_b`).
- **Lights per face & floor:** **4 openings per floor × 3 floors = 12 openings** (**measured** on `L01, L02, L03` `sx = 912..986`):
  - **SW splay (`(4.10, 0.41) -> (3.54, 0.98)`):** 1 single opening (`w = 0.82 m ± 0.06 m`).
  - **W front (`x = 3.53, y = 0.98..3.31`, `2.33 m` wide):** 1 stone-mullioned pair of 2 lights (`lw = 0.72 m ± 0.05 m`, central stone mullion `0.24 m ± 0.04 m`, `y = 1.55..3.25 m`, centre `2.40 m`).
  - **NW splay (`(3.53, 3.31) -> (4.50, 4.29)`):** 1 single opening (`w = 0.82 m ± 0.06 m`).
- **Sash / muntin division (`pano_b` 2x zoom, measured):**
  - **F1 (`z = 0.35 .. 1.82 m`, `h = 1.47 m ± 0.07 m`):** Split horizontally at `z = 1.08 m`: lower half (`0.35..1.08 m`) is `2 cols × 2 rows` clear panes; upper half (`1.08..1.82 m`) on NW splay is dark horizontal intake louvre (glazed `3×2` **est.** on W/SW).
  - **F2 (`z = 3.08 .. 5.38 m`, `h = 2.30 m ± 0.07 m`):** **3 columns × 5 rows = 15 small panes** per single light (cream muntins, heavy meeting rail at `z ~ 4.45 m`: `3×2` upper + `3×3` lower).
  - **F3 (`z = 7.78 .. 9.40 m`, `h = 1.62 m ± 0.07 m`):** **3 columns × 4 rows = 12 panes** (`6-over-6`, `3×2` over `3×2`).
- **Spandrel panels & cornice (`pano_b`, measured `±0.06 m`):**
  - **F1->F2 spandrel (`z = 1.82 .. 3.08 m`, `1.26 m` tall):** Recessed limestone panel (`z = 1.98..2.68 m`, `0.70 m` tall, recessed `~0.04 m` est.), topped by a **5-block carved dentil/corbel course (`z = 2.68..2.82 m`)** and projecting F2 sill band (`z = 2.82..3.08 m`, proj `~0.05 m`).
  - **F2->F3 spandrel (`z = 5.38 .. 7.78 m`, `2.40 m` tall):** Smooth ashlar with a recessed rectangular panel (`z = 5.75..7.35 m`, `1.60 m` tall, recessed `~0.04 m` est.) and flush F3 sill course.
  - **Frieze & parapet (`z = 9.40 .. 10.75 m`, `1.35 m` tall; `LiDAR p50 = 10.70, p90 = 10.76 m`):** Recessed frieze panel (`z = 9.65..10.25 m`), projecting moulded cornice necking (`z = 10.30..10.48 m`, proj `~0.08 m`), and flat limestone coping cap (`z = 10.48..10.75 m`, `0.27 m` tall, proj `~0.05 m`).

---

### C. `8Eleven` Curtain Wall (`S_body` W), `F3` Pair Above, & Patio Planter Note (REQ 9.2 & REQ 10f)

Measured from `PFL-PATIO-360` (`pano_f, pano_r, pano_u` 6-DOF pose + direct brick-course counting at `0.068 m/course`) and `L01–L03`:
- **Overall opening & flush limestone frame:** Outer limestone surround spans **`y = 12.40 .. 19.05 m` (`±0.15 m`)**, **`z = 0.00 .. 6.54 m` (`±0.05 m`, 9 brick courses below `F3` `z = 7.15 m` stone sill)**. Limestone frame face width = **`0.34 m ± 0.03 m`** (5 brick courses), **flush to `+0.02 m` proud** of the `x = 5.22 m` brick wall; clear opening inside limestone = **`y = 12.74 .. 18.71 m`**, **`z = 0.00 .. 6.20 m`**.
- **Intermediate brick piers (`z = 0.00 .. 6.20 m`):** Two full-height running-bond red-brick piers **`0.54 m ± 0.03 m` wide** (2.5 stretchers in `pano_r u = 445..865`), flush with `x = 5.22 m`, centred at **`y = 14.48 m`** (`14.21..14.75`) and **`y = 16.90 m`** (`16.63..17.17`, **measured `±0.15 m`** on `L01/L02` + `pano_r`).
- **Dark bronze/charcoal aluminum mullion/transom grid across the 3 clear bays (recessed `~0.10 m` at `x = 5.32 m`, frame members `0.06–0.08 m` wide):**
  - **Bay 1 (South, `y = 12.74..14.21`, `1.47 m` wide):** F1 outward-swing glass door + narrow sidelight (`2 cols`) below main transom bar at **`z = 3.12 m ± 0.05 m`**; upper zone (`z = 3.12..6.20 m`) is `2 cols × 2 rows` (mid-transom at **`z = 4.66 m ± 0.06 m`**).
  - **Bay 2 (Middle, `y = 14.75..16.63`, `1.88 m` wide):** **2 equal columns** (central mullion at `y = 15.69 m`) × **3 tiers** (fixed lower glass `z = 0.00..3.12 m`, main transom `z = 3.12..3.24 m`, mid-transom at `z = 4.72 m`, top head `z = 6.20 m`).
  - **Bay 3 (North, `y = 17.17..18.71`, `1.54 m` wide):** F1 outward-swing glass door (`~0.95 m`) + south sidelight (`~0.59 m`) below `z = 3.12 m` transom; upper zone (`z = 3.12..6.20 m`) is `2 cols × 2 rows` (mid-transom at `z = 4.66 m`).
- **`F3` window above `8Eleven` (`pano_u u = 1190..1275, v = 550..965` & `L03 sx = 1158..1191`):** **1 standard limestone-surrounded pair** (two `1-over-1` cream-sash lights `lw = 0.72 m` sharing a `0.20 m` central stone mullion, **not** two separate windows), centred at **`y = 15.50 m ± 0.20 m`**, `z = 7.30 .. 8.95 m`.
- **Correction on "patio wing wall at `y ~ 20.1`" (REQ 9.2 & REQ 10f):** **No 1-storey building wing wall attaches to `S_body` W at `y ~ 20.1`!** `pano_f` (`u = 850..1400`) and `L01` (`sx = 1240..1310`) confirm `S_body` W (`x = 5.22 m`) runs completely flush northward from `y = 19.05 m` past the blind F1 pair (`y = 21.95 m`) to `WBay` (`y = 36.09 m`) (the `L01` U-jog at `y ~ 19.5` goes *east* into the interior bar, while the close brick in `pano_r` was Pier 2). Out in the courtyard (`x ~ -0.6 .. +2.5 m, y ~ 24..29 m`, `pano_f u = 180..435`) sits only a freestanding **`0.75 m ± 0.08 m` tall** brick landscape planter curb wall (`0.35 m` thick with `0.08 m` limestone coping, no piers) — pure site hardscape outside the building footprint (omit from building shell).

---

### D. `StairTower` (`x 4.55–17.50, y 76.74–82.60` — REQ 9.3)

Measured from `GIS` (`v00, v52`), `LiDAR` (`n = 159`: flat deck **`p50 = 20.44 m`**, side parapet **`p90 = 21.30 m`**, east peak **`max = 21.52 m`**), `MARR-EXT-01` 5x zoom (`u = 1185..1227, v = 456..535`), `PFL-PATIO-360` (`pano_f` 4x zoom `u = 751..780, v = 654..685`), and `Esri z20 N`:
- **Asymmetry across faces (measured, definitive):**
  - **East face (`x = 17.50 m`, width `5.86 m` across `y = 76.74..82.60`, centre `y = 79.67 m`):** Carries the Grant-Street ornamental crown (**central Gothic peak + vertical stone strips + louvred vent**).
  - **South (`y = 76.74`), West (`x = 4.55`), and North (`y = 82.60`) faces:** Direct daylight `pano_f` (`u = 751..780`) and `Esri z20 N` (`u = 68..188`) prove S, W, and N have a **plain horizontal limestone-coped parapet at `z = 21.25 m ± 0.10 m`** (`0.25 m` stone coping over `20.44 m` roof deck) and **continuous horizontal limestone string course at `z = 19.45 .. 19.70 m`** (`0.25 m` tall, proj `~0.06 m` est.), with **NO** Gothic peak, **NO** vertical stone strips, and **NO** upper louvred vent (`partC.py` already models the lower S-face stair windows).
- **East face (`x = 17.50 m`) dimensions (`MARR-EXT-01` + `LiDAR`):**
  - **Side parapet top:** **`z = 21.25 m ± 0.10 m`**; **Central Gothic triangular peak** centred at **`y = 79.67 m ± 0.20 m`**, base width **`1.90 m ± 0.25 m`** (`y ~ 78.72..80.62`), rising **`+0.35 m`** above side coping to **`z = 21.55 m ± 0.12 m`** (`LiDAR max = 21.52 m`, `0.22 m` sloped stone coping).
  - **Horizontal limestone string course:** **`z = 19.45 .. 19.70 m`** (`0.25 m ± 0.05 m` tall, proj `0.06 m` est.).
  - **Vertical limestone pilaster strips (`z = 19.70 .. 21.05 m` between string course and parapet coping):** **4 strips** across the `5.86 m` east face (**2 flanking the central peak** at `y ~ 78.85` & `80.50 m` measured `±0.25 m` in `MARR-EXT-01 u = 1196, 1212`, plus **2 near the S/N corners** at `y ~ 77.05` & `82.30 m` matching the `Tower` parapet motif), each **`0.25 m ± 0.05 m` wide**, proj `0.04 m` est.
  - **Tall rectangular louvred vent (below string course):** Centred at **`y = 79.67 m ± 0.20 m`**, **`z = 17.50 .. 18.85 m`** (`h = 1.35 m ± 0.15 m`, clear width **`0.95 m ± 0.15 m`**, surrounded by a flush 4-sided **`0.18 m ± 0.04 m`** limestone frame -> outer `1.31 × 1.71 m`).

---

### E. 1955 `NorthBlock` Windows, Trim, Step-Outs, `NCrossBay`, & `N_proj` (REQ 9.4, 9.6 & REQ 10a, b, d, e)

Measured from `MARR-EXT-01` (`marr01_nblock_e.jpg`), `FLICKR-52518027190` (`0.1430 m/px` full-height sidewalk-to-eave calibration), `L01–L05` (`18.19 px/m`), `GIS` (`v02–v12`), `Esri z20 N`, and `GIS-aligned LiDAR`:

1. **Typical `NorthBlock` windows & surrounds (`F1–F5`):**
   - **Floor-to-floor spacing & sills/heads (`FLICKR-52518027190` + `MARR-EXT-01`, measured `±0.10 m`):** Eave = **`16.30 m`**. `F2–F5` glass height **`h = 1.62 m ± 0.08 m`** with uniform **`3.08 m`** storey pitch:
     - **F1:** `z = 1.25 .. 3.05 m` (`h = 1.80 m ± 0.12 m`)
     - **F2:** `z = 4.45 .. 6.07 m`
     - **F3:** `z = 7.53 .. 9.15 m`
     - **F4:** `z = 10.61 .. 12.23 m`
     - **F5:** `z = 13.68 .. 15.30 m`
   - **Widths (`L02` + `MARR-EXT-01`, measured `±0.06 m`):**
     - **Single light** (used in grouped pairs and `N_proj` S return): clear opening **`w = 1.05 m`**, `1-over-1` dark-bronze sash. (In grouped pairs, the two clear openings are `1.70 m` centre-to-centre, leaving `0.65 m` centre-to-centre / `~0.29 m` exposed brick between their limestone surrounds.)
     - **Shared-mullion pair** (used in all 5 cross-gable step-outs): two **`lw = 0.76 m`** lights separated by a **`0.22 m`** central limestone mullion (`1.74 m` clear span, `2.10 m` outer surround span).
   - **Surround type (`marr01_nblock_e.jpg`, measured):** **Full 4-sided flush smooth Indiana limestone surround** on ALL `NorthBlock` windows (`head = 0.24 m`, `sill = 0.18 m`, `jambs = 0.18 m` nominal with alternating `0.15 / 0.24 m` quoin tabs — 3 long, 2 short per jamb, proj `0.02–0.03 m`).

2. **Limestone string courses on 1955 `NorthBlock` (`marr01_nblock_e.jpg` + `FLICKR-52518027190`, measured):**
   - **Plinth:** `z = 0.00 .. 0.55 m` (`±0.08 m`).
   - **Above-F1 string course:** `z = 3.85 .. 4.02 m` (`0.17 m` band visible across `NCrossBay` in `FLICKR-52518027190`, `±0.12 m`).
   - **Continuous F5 sill string course:** **`z = 13.48 .. 13.68 m`** (`0.20 m ± 0.06 m` continuous limestone band forming the sill under ALL F5 windows across both recessed walls and step-outs; **no** string courses between F2–F3 or F3–F4).
   - **Dentilled limestone eave frieze:** **`z = 15.75 .. 16.30 m`** (`0.20 m` dentil course `15.75..15.95` + `0.35 m` cornice band `15.95..16.30`, matching 1929/1939).

3. **All FIVE 1955 step-outs & cross-gables (REQ 9.4 & REQ 10a, b, d):**
   - **Which carry gables?** **ALL FIVE step-outs** (`W-S`, `W-N`, `N-NW`, `N-NE`, and `NCrossBay`) carry **full stone-coped cross-gables rising above the `16.30 m` eave to `18.65–19.00 m`** (**measured** in leaf-off `Esri z20 N` `req8_9_esri_T_N.jpg` + `LiDAR` `p90/max = 18.55..19.09 m`; none stop flat under the mansard! So add cross-gables to **`W-N`** and **`N-NW`** as well as `W-S`, `N-NE`, and `NCrossBay`).
   - **Exact extents, projections, gable centring, & window pair offsets (`L02` 4x zoom `18.19 px/m` + `GIS` + `marr01_nblock_e.jpg`):**
     1. **`W-S` (West face south):** `y = 78.58 .. 83.20 m` (`4.62 m ± 0.12 m` wide, centre `80.89 m`), steps west **`0.25 m ± 0.06 m`** (`x = 0.02 -> -0.23 m`, `r02`'s `0.31 m` is well within tolerance); gable & pair both centred (`pair y = 81.00 m`, apex **`z = 18.66 m`** LiDAR).
     2. **`W-N` (West face north):** `y = 110.31 .. 114.93 m` (`4.62 m ± 0.12 m` wide, centre `112.62 m`, `0.28 m` south of `v03 = 115.21`), steps west **`0.25 m ± 0.06 m`** (`x = 0.00 -> -0.25 m`); gable & pair both centred (`pair y = 112.62 m`, apex **`z = 18.55 m`** LiDAR).
     3. **`N-NW` (North face west):** `x = 6.59 .. 11.21 m` (`4.62 m ± 0.12 m` wide on `L02 sy = 1537..1621`, flush with `GIS v05 x = 6.59`), steps north **`0.25 m ± 0.06 m`** (`y = 119.32 -> 119.57 m`); **gable centred on bay at `x = 8.90 m` (`z = 18.88 m` LiDAR)**, while interior closet partition shifts the **shared window pair `-0.52 m` west to `x = 8.38 m` (`±0.12 m`)**.
     4. **`N-NE` (North face east):** `x = 27.86 .. 32.20 m` (`4.34 m ± 0.12 m` wide on `L02 sy = 1924..2003`, flush with `GIS v06 x = 32.20`), steps north **`0.25 m ± 0.06 m`** (`y = 119.42 -> 119.67 m`); **gable centred on bay at `x = 30.03 m` (`z = 19.00 m ± 0.15 m` LiDAR `max 19.09`)**, while interior corner partition shifts the **shared window pair `-0.37 m` west to `x = 29.66 m` (`±0.12 m`)**.
     5. **`NCrossBay` (Courtyard S face, `y = 103.92`):** **`x = 27.88 .. 32.22 m`** (`4.34 m ± 0.12 m` wide on `L02 sy = 1924..2003`, stopping **`0.25 m` west** of `N_cross` east edge `x = 32.47 m`, visible as a narrow corner step in `marr01_nblock_e.jpg` `u = 1638..1643`), steps south **`0.32 m ± 0.06 m`** (`y = 103.92 -> 103.60 m`); **gable & attic louvre ARE centred on the bay at `x = 30.05 m`** (`apex z = 18.75 m ± 0.12 m` from `LiDAR 18.73` & `FLICKR-2022 18.80`), while the **shared window pair sits `-0.35 m` west at `x = 29.70 m` (`±0.12 m`)** (directly verified in `marr01_nblock_e.jpg`, where the right brick pier of `NCrossBay` is nearly twice as wide as the left pier and the louvre sits `+0.35 m` east of the pair mullion!).
     - **Gable coping & louvre details (`marr01_nblock_e.jpg`, measured on `NCrossBay`; est. identical on the other 4 cross-gables):** Horizontal `15.95..16.30 m` limestone eave band wraps across the bay base (closed pediment), `0.24 m` sloped limestone gable copings with peak cap block, and a centred flush `0.16 m` limestone-framed horizontal-slat rectangular louvre (`clear 0.85 m wide × 0.80 m tall`, `z = 16.75 .. 17.55 m`, `±0.10 m`).
   - **No continuous raised N-S ridge across `y = 106..117` (REQ 10b):** `NCrossBay` and `N-NE` align at `x = 27.87..32.21 m` as opposing cross-gable bays, **but `LiDAR` (`1 m` bins along `x = 28..32.2, y = 106..117`: `med = 18.53..18.70 m, max = 18.52..18.80 m` vs main flat deck `med = 18.33..18.74 m`) and `Esri z20 N` prove there is NO continuous pitched ridge standing above the `18.6 m` flat mansard deck** — both gable ridges (`18.75–19.00 m` at their stone-coped front peaks) die into the flat `18.6 m` mansard deck within `2.0–2.5 m` of the N and S eaves.

4. **`N_proj` (`x 32.47–34.95, y 106.51–116.57`) window correction (REQ 9.6 & REQ 10e):**
   - **3x zoom on `L01, L02, L04, L05` (`sx = 2838..3009, sy = 2000..2052`) + `marr01_nblock_e.jpg` + `FLICKR-52518027190`:** `N_proj` contains two spaces separated at `y = 110.58 m`: a south guestroom alcove (`y = 106.51..110.58`) and the north `N.I.C.` enclosed fire stair (`y = 110.58..116.57`).
   - **East wall (`x = 34.95 m`) and North wall (`y = 116.57 m`):** **ZERO windows (`0` openings — completely blank brick end wall)** on all floors `L01–L05`! (Earlier mention of an E stair-landing stack is superseded by the 3x `L01–L05` check.)
   - **South return wall (`y = 106.51 m`):** **1 regular FLOOR-ALIGNED single guestroom window stack (`F1–F5`, NOT half-landings)** at **`x = 33.68 m ± 0.12 m`**, with the exact same `NorthBlock` single-window size (`w = 1.05 m, h = 1.62 m`) and `F1–F5` sill heights (`1.25, 4.45, 7.53, 10.61, 13.68 m`, sitting on the same `13.48 m` F5 continuous sill course in `marr01_nblock_e.jpg` `u = 1677` and `FLICKR-52518027190` `u = 684`).

---

### F. `MidBlock` South Face Pair (`y = 40.85 m` — REQ 9.5)

- **Floors (`L01 sx = 1642, sy = 1806..1838`, `L02 sx = 1646, sy = 1818..1848`, `L03`, & `CDG u = 874..909`):** **Full 3-storey (`F1, F2, F3`) limestone-surrounded pair** (NOT `F2–F3` only — `L01` explicitly draws the F1 pair facing the open SE lawn north of `E_part`; `CDG` only lost F1 behind foreground tree foliage).
- **Position & dimensions:** Centred between `F_bay` (`x = 21.65`) and `Tower SW` (`x = 24.50` in model / `25.0` on `L02`) at **`x = 23.08 m`** (in model `21.65..24.50` span; `23.39 m` on `L02`, **measured `±0.20 m`**), standard 1929/1939 pair (`lw = 0.72 m, gap = 0.20 m`) and standard sills/heads (**`F1: z = 1.00..2.90 m`, `F2: z = 4.20..6.00 m`, `F3: z = 7.30..8.95 m`**, matching `S_body E` across the `u = 852` corner in `CDG`).


---

## REQ 11 Follow-Up Clarifications & Corrections (Verified 2026-12-07)

1. **`CantedBay` SW Splay & Light Width (REQ 11a — measured):**
   - **GIS ring endpoints (`purdue_footprint_live_2026-10-30.geojson` `v38–v44`, measured `±0.05 m`):** The live UCH GIS ring includes the full symmetric SW splay down to `y = 0.00`: `[(4.71, 0.41), (4.71, 0.00), (4.50, 0.00), (3.53, 0.97), (3.53, 3.31), (4.50, 4.28), (4.70, 4.28)]`. Thus the true SW splay runs **`(3.53, 0.97) -> (4.50, 0.00)` (`1.37 m` long**, symmetric with NW splay `(3.53, 3.31) -> (4.50, 4.28)`, confirmed on 6x `L01–L03`). `partA` had `0.80 m` only because `CANTED` clipped `v41->v40` at `y = 0.41` (`(4.10, 0.41)`).
   - **Corrected splay single-light width (`pano_b` 5x `34/88 × 1.372 m` + 6x `L02`, measured `±0.04 m`):** **`w = 0.58 m ± 0.04 m`** (`0.82 m` in `9e109186` over-counted diagonal wall thickness on `L02`), recessed in a **`0.05 m` ashlar stone reveal** (no wide projecting surround, since `CantedBay` is all ashlar limestone). Either extend `CANTED` to `(3.53, 0.97) -> (4.50, 0.00) -> (4.71, 0.00)` with `w = 0.58 m` on both splays, or if keeping the `y = 0.41` clip (`0.80 m`), `r02`'s `0.55 m` light is already within `0.03 m` of measured.

2. **`CantedBay` Front Face Extent & Pair Centre (REQ 11b — measured):**
   - **Front face corners (`GIS v41–v42` + 6x `L01–L03`, measured `±0.05 m`):** **`y = 0.97 .. 3.31 m`** at `x = 3.53 m` (`2.34 m` wide).
   - **Front pair (`L01–L03` 6x `sx = 934..970`, mullion `sx = 952.0`, measured `±0.05 m`):** **Centred on the front face at `y = 2.14 m`** (`2.40 m` in `9e109186` carried a `+0.26 m` global-fit offset), with **`lw = 0.65 m ± 0.04 m`** and **`0.22 m ± 0.03 m`** central limestone mullion (`1.52 m` span `y = 1.38..2.90 m` + `0.05 m` ashlar reveal, leaving `0.36 m` solid limestone corner piers inside `0.97..3.31 m`).

3. **`NorthBlock` North Face (`y = 119.35 m`) Recessed-Wall Window Schedule (REQ 11c — measured):**
   - **Source (`L01` `img_9.png` anchored directly to `L01` `v05 = 6.59 m` at `sy = 1528.0` & `v06 = 32.20 m` at `sy = 1992.0`, `0.0552 m/px`, measured `±0.10 m`):** `L01` explicitly cuts all 6 exterior recessed-wall windows through the north masonry wall (`L02` omitted the north recessed window cuts, causing `9d4b8125`'s 1D scan to pick up the `11.30` step-back and `13.85` interior partition).
   - **True 3 grouped pairs on `x = 11.21 .. 27.86 m` (`w = 1.05 m`, uniform `5.44 m` bay pitch, `1.71 m` intra-pair c-to-c):**
     - **Grouped Pair 1:** **`(13.02, 14.73 m)`** — **first axis east of `N-NW` (`6.59..11.21`) is `x = 13.02 m ± 0.10 m`** (`1.29 m` clear east of the step-back).
     - **Grouped Pair 2:** **`(18.48, 20.19 m) ± 0.10 m`**.
     - **Grouped Pair 3:** **`(23.89, 25.60 m) ± 0.10 m`**.

4. **`E_part` Roof Elevations Near `D_bay` (REQ 11d — measured):**
   - `"4.5 m"` in `10(c)` was shorthand for the **`z = 4.00 m ± 0.05 m` flat west membrane valley strip** (`x = 21.35..23.60 m`, `LiDAR p50 = 3.99 m`) where `E_part` abuts `S_body`/`D_bay`.
   - **Measured `E_part` roof (`GIS-aligned LiDAR` + `MARR-EXT-02`):** East eave (`x = 29.80 m`) **`z = 3.85 m ± 0.10 m`** (`MARR-EXT-02 = 3.94 m`); west membrane strip (`x = 21.35..23.60 m`) **`z = 4.00 m ± 0.05 m`**; slate ridge (`x = 26.65 m ± 0.15 m`) **`z = 7.15 m ± 0.08 m`** (`LiDAR p90/max = 7.18..7.22 m`, `MARR-EXT-02 = 7.10 m`, just below `D_bay`'s `F3` stone sill). `r02`'s `3.7 m` wall, `3.70–3.86 m` membrane, `3.8 m` eave, and `7.2 m` ridge already match within `0.14 m`.

5. **`StairTower` Roof Deck — No Machine Room Box (REQ 11e — measured, remove box):**
   - **2D `1 m × 1 m` GIS-aligned LiDAR grid (`159` pts) + 5x `Esri z20 N`:** Across the entire interior `x = 6.5..15.5 m, y = 78.0..81.2 m` (covering `9.0..14.0 × 78.2..81.5`), `LiDAR max_z` is uniformly **`20.29 .. 20.49 m`** (`p50 = 20.40 m`), while the `21.18..21.55 m` returns form a hollow perimeter ring ONLY along the outer `StairTower` parapet walls (`x = 4.55, 17.50; y = 76.74, 82.60`). `Esri z20 N` confirms an open flat membrane roof inside the `21.25 m` perimeter parapet (only a tiny `~1 × 1 m` white roof-hatch curb at `x ~ 6.5, y ~ 79.5, z = 20.86 m`). **Remove the `x 9.0–14.0, y 78.2–81.5` brick machine-room box.**


---

## December 2026 Second-Pass Interior Evidence Pass (2026-12-09)

Complete interior layout, split-level structural slab/ceiling datums across all 12 wing shells (`0` window-slab intersections), `PUR-BOT-2019` (`L01–L05`) room-by-room schedules (`182` rooms incl. `5×26 = 130` in `1955 NorthBlock`), `FID 663` vs `FID 644` south boundary reconciliation (proving the `y = 12.40..19.05 m` 2-storey west curtain wall opens into the **2-storey Main Lobby Atrium**, while `Leaps Coffee`, `Boiler Up Bar`, `Show Kitchen`, and `8Eleven Bistro` sit south of `y = 0.41 m` inside `PMU` `FID 644`), photometric Cycles linear-RGB material targets, and glazing visibility rules are documented in **[`interior_layout.md`](interior_layout.md)**.
