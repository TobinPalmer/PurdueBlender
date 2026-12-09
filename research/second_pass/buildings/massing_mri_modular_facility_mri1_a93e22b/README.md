# MRI Modular Facility (`massing_mri_modular_facility_mri1_a93e22b`) — Second-Pass Exterior Research Dossier

- **Queue rank:** 116 · **Stable ID:** `massing_mri_modular_facility_mri1_a93e22b` · **Asset owner:** Rossen
- **Mode:** `exterior_only` (`SESSION_2026-12-08.md` section C / `AGENT_BRIEF.md` section 1.6)
- **Official Purdue GIS identity:** `BuildingShapesZip4` Feature **`FID = 918`** (`BuildingShapes_view` `FID = 917`), code **`PMRI`**, alternate Office of Research / campus code **`MRI1`**, building number **`1697`** (`4000-WADM-1697`), **Purdue Magnetic Resonance Imaging Facility** (*MRI Modular Facility*), **750 S. University Street**, West Lafayette, IN 47907.
- **Dossier date:** 2026-12-09 · **Status:** Construction-ready second-pass exterior dossier (all measured GIS/LiDAR/homography values separated from constrained estimates on occluded service zones in Section 8).
- **Companion files:** [coverage_matrix.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/massing_mri_modular_facility_mri1_a93e22b/coverage_matrix.md), [viewpoint_log.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/massing_mri_modular_facility_mri1_a93e22b/viewpoint_log.json) (`V01`–`V08`), [discrepancy_checklist.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/massing_mri_modular_facility_mri1_a93e22b/discrepancy_checklist.md), [research_report.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/massing_mri_modular_facility_mri1_a93e22b/research_report.md), and [reference_index.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/massing_mri_modular_facility_mri1_a93e22b/second_pass/reference_index.json) (`S01`–`S14`).

---

## 1. Identity, Modular Design-Build Chronology, Reference Era & Site Boundaries

### 1.1 Institutional Identity & Construction Chronology
1. **Program & Dual-Scanner Mission (`S09, S11, S12, S13, S14`):** Built in **Summer–Fall 2016** (`Purdue GIS BUILT = 2016-10-01`, `OCCUPIED = 2016-10-10`; scanner interior photo `mri_3.jpg` EXIF `2016-10-14`) for the **Purdue Research Foundation / Purdue University** (`Owner's Representative: The Veridus Group`; `Design-Build Contractor: Meyer Najem Construction`). Named **`PMRI`** (*Purdue Magnetic Resonance Imaging*) in Purdue GIS and **`MRI1`** (*MRI Modular Facility*) in Purdue Office of Research core-facility directories and OpenStreetMap (`Way 886348187`). It houses two research-dedicated whole-body 3-Tesla MRI suites under one roof:
   - **Life Science MRI Facility** (College of Health and Human Sciences, NIH S10 grant `OD012336`): **Siemens MAGNETOM Prisma 3T** scanner (`Control Room 118A`, `S12`).
   - **Engineering MRI Facility** (Weldon School of Biomedical Engineering): **GE Discovery MR750 3T** scanner (`Control Room 122A`, `S11`).
   *(Note: Purdue's third MRI unit, the Small Animal Bruker Biospec 7T scanner, is housed separately in the basement of Bindley Bioscience Center `BIND`, `S14` — do not confuse with `MRI1`.)*
2. **Four-Box Modular Fabrication & Site Assembly (`S01, S03, S13`):** As documented by Meyer Najem (`S03`), **four `14'-0" × 68'-0"` (`4.267 × 20.713 m`) structural modular units** were framed, wired, plumbed, and interior-finished at a plant in **Elkhart, Indiana**, trucked to West Lafayette, and craned side-by-side onto a tight foundation pad (`4 × 14'-0" = 56'-0" = 17.069 m` N–S × `68'-0" = 20.713 m` E–W = **`3,805.6 sq ft` / `353.56 m²`**, matching Meyer Najem's `"3,800 SF"`). Both 3T superconducting magnets were lowered by crane through temporary roof openings before the EPDM roof closed around them, and the exterior was clad on-site in **Purdue red-brown running-bond brick veneer and Indiana limestone belt courses** intentionally harmonized with immediately adjacent **Philip E. Nelson Hall of Food Science (`NLSN`, built 1996–1998)** (`S03, S05`).
3. **Target Reference Condition & Temporal Reconciliation (`2016` vs. `2026`):**
   - **`S03` (`Meyer Najem 0002Exter_medium.jpg`, Oct 2016)** captures theWest and South facades with zero vegetation obstruction immediately upon substantial masonry completion, **prior to** installation of the SW corner `MRI` lettering and interior mini-blinds.
   - **`S04` (`Purdue HHS MRI-Facility.JPG`, post-occupancy)** and **`S05–S08` (`March 2026` leaf-off Street View)** capture the **intended contemporary occupied state (`2017–2026`)**: pin-mounted brushed aluminum **`MRI`** block letters on both faces of the SW corner (`S04`), pale horizontal interior mini-blinds behind windows (`S04, S05`), and weathered vertical-board wooden privacy fences closing off the NW service alley (`S07, S08`) and East MRI chiller pad (`S05, S06`). No structural additions or fenestration changes occurred between 2016 and 2026.

### 1.2 Neighboring Assets & Strict Footprint Boundaries (`no_footprint_regression`)
- **North (`2.44 m` GIS clearance; `0.88–1.8 m` visual/master clearance):** **Philip E. Nelson Hall of Food Science (`philip_e_nelson_hall_of_food_science_nlsn_6b2ba6b`, `NLSN`)** 2-story South High-Bay Pilot Plant brick wall (`Z = 10.60 m` parapet). A wooden privacy fence closes the West mouth of this `2.44 m` gap (`S03, S07, S08`).
- **East (`u = +10.36 .. +16.4 m`):** Concrete entry walk, two visitor spaces labeled `"MRI"` (`S09, S14`), a **wood-fenced MRI process-chiller yard** (`u = +10.4..+15.2 m, v = -0.2..+8.5 m`, fence `Z ≈ 1.95 m`, chillers `Z ≈ 2.32 m`, `S01, S02, S05`), and NLSN's tan `GENERAC` emergency generator (`S05, S06`). **Keep the wooden chiller fence, external chillers, and generator OUTSIDE `Asset_massing_mri_modular_facility_mri1_a93e22b`** so asset world bounds do not regress beyond `FID 918`; model only the flush wall-mounted chiller pipe risers (`<= 0.12 m` projection) on the East brick wall.
- **South (`v < -8.53 m`):** Concrete sidewalk and surface parking lot north of W. Harrison Street.
- **West (`u < -10.36 m`):** Concrete sidewalk and **S. University Street**, facing **Lyles-Porter Hall (`lyles_porter_hall`, 113 m WSW)** and **Agricultural & Biological Engineering (`ABE`, 116 m WNW)**.

---

## 2. Footprint Geometry (`FID 918`), Building Frame & Datum Alignment Notes

### 2.1 Official 4-Vertex Purdue GIS `FID 918` Polygon (Measured)
`Asset_massing_mri_modular_facility_mri1_a93e22b` retains **campus world coordinates (`location = (0,0,0)`, identity transform)**. Converting `feature_918_raw.json` (`S13`) via the project Geographic-to-Campus formula (`X = (lon + 86.9137) * 111412.84 * cos(40.4274°)`, `Y = (lat - 40.4274) * 111040.0`) yields an exact rectangle rotated **`1.3405°` clockwise** from cardinal (matching neighbor `NLSN`'s `-1.3405°` axis to `< 0.01°`):
- **Centroid (`FID 918`):** `(X_c, Y_c) = (-147.2623, -690.9442) m` (`WGS84 40.4211775°N, 86.9154364°W`).
- **Building-local orthogonal axes `(u, v)`:** `+u` = Building East `(cos(-1.3405°), sin(-1.3405°)) = (+0.99973, -0.02339)` [az `91.34°`]; `+v` = Building North `(+0.02339, +0.99973)` [az `1.34°`].
- **Ground area:** **`353.555 m²`** (`3,805.64 sq ft`; `u ∈ [-10.3567, +10.3567] m`, `v ∈ [-8.5345, +8.5345] m`).

| Corner / Edge ID | Campus `(X, Y)` Start -> End (m) | Local `(u, v)` Start -> End (m) | Exact Span | Outward Normal `(n_x, n_y)` & Azimuth |
| :--- | :--- | :--- | :--- | :--- |
| **`E0_North`** (`V0_NW -> V1_NE`) | `(-157.4166, -682.1695) -> (-136.7089, -682.6545)` | `(-10.357, +8.535) -> (+10.357, +8.535)` | **`20.7134 m`** (`67.96 ft` ≈ `68'-0"`) | `(+0.02341, +0.99973)` · az **`1.34°`** |
| **`E1_East`** (`V1_NE -> V2_SE`) | `(-136.7089, -682.6545) -> (-137.1081, -699.7189)` | `(+10.357, +8.535) -> (+10.357, -8.535)` | **`17.0690 m`** (`56.00 ft` = `4×14'-0"`) | `(+0.99973, -0.02339)` · az **`91.34°`** |
| **`E2_South`** (`V2_SE -> V3_SW`) | `(-137.1081, -699.7189) -> (-157.8157, -699.2338)` | `(+10.357, -8.535) -> (-10.357, -8.535)` | **`20.7133 m`** (`67.96 ft` ≈ `68'-0"`) | `(-0.02342, -0.99973)` · az **`181.34°`** |
| **`E3_West`** (`V3_SW -> V0_NW`) | `(-157.8157, -699.2338) -> (-157.4166, -682.1695)` | `(-10.357, -8.535) -> (-10.357, +8.535)` | **`17.0689 m`** (`56.00 ft` = `4×14'-0"`) | `(-0.99973, +0.02338)` · az **`271.34°`** |

### 2.2 Critical Datum Offset Discovery (`FID 918` vs. `2023 IGIO Ortho` & `2018 3DEP LiDAR`)
Overlaying `Purdue GIS FID 918` (`S13`), verified neighbor `NLSN FID 250`, the `2023-02-11` `0.0762 m` Indiana GIO leaf-off orthophoto (`S01`, `accuracy = 0.15 m`), and `2018-04-20` 3DEP QL2 LiDAR (`S02`, `NAD83(HARN) / Indiana West ftUS`) reveals ([s01b_igio_2023_gis_lidar_overlay.jpg](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/massing_mri_modular_facility_mri1_a93e22b/second_pass/sources/s01b_igio_2023_gis_lidar_overlay.jpg)):
- `FID 918` has **exact CAD plan dimensions (`20.713 × 17.069 m`) and orientation (`1.34°` CW)**, but its polygon in `BuildingShapesZip4` was placed **`Δu = -1.77 m` West and `Δv = +1.02 m` North** (`ΔX = -1.75 m, ΔY = +1.06 m`) of the physical structure in `S01` and `S02` (`centroid (-145.51, -692.00) m`).
- **Rule for Second-Pass Modeler (`no_footprint_regression` gate):** **Build the asset strictly on `Purdue GIS FID 918` (`X ∈ [-157.816, -136.709] m, Y ∈ [-699.719, -682.170] m`, plus `<= 0.035 m` stone band/coping relief)** so `fresh_open_check.py` and reviewer `no_footprint_regression` gates pass against `manifest.json`. All rooftop RTU/vent positions in Section 3.2 have already been transformed into **building-centered `(u, v)` coordinates** (`u ∈ [-10.357, +10.357] m, v ∈ [-8.535, +8.535] m`) so they land in their exact real-building roof positions when placed relative to `FID 918`'s center! Record the `(+1.75 m East, -1.06 m South)` GIS-to-ortho shift in `TODO_handoff.md` for **Tobin-only** master placement review.

---

## 3. Reconciled Vertical Datums, Masonry Coursing, Shed Roof & Rooftop MEP

### 3.1 Unified Vertical Datum Table (`Z` above Entrance Threshold Datum `188.52 m` NAVD88)
Cross-calibrating **2018-04-20 Indiana 3DEP QL2 LiDAR** (`S02`, `1,370` elevated building returns; Class-2 West sidewalk median `188.48 m` NAVD88, lower East/South parking curb median `g0 = 188.20 m` NAVD88) with **direct brick-course counting on zero-tilt photo `S03`** (`5.412 px/course` at SW arris, standard modular brick `3 courses = 8.0 in = 0.2032 m`, `1 course = 0.06773 m`) yields **6 mm agreement (`4.720 m` vs. `4.726 m`)**:
- **`SP_Ground` Hard Constraint:** Keep **`min_z = 0.000 m` strictly** (all 3 door thresholds `W1, S3, E2` and wall bases start at `Z = 0.000 m`).

| Elevation `Z` (m) | Brick Courses | Architectural Feature / Band (`E1` East, `E2` South, `E3` West, `E0` North) | Basis & Verification (`S01–S10`) |
| :--- | :---: | :--- | :--- |
| **`0.000 m`** | `0` | **Concrete Sidewalk / All 3 Entrance Door Thresholds (`W1, S3, E2`)** | **Measured (`S02, S03, S04, S05`):** `188.52 m` NAVD88 walk datum (`min_z = 0.000 m`). *(No base stone plinth exists.)* |
| **`0.000 .. 1.016 m`** | `1–15` (`15`) | **Base Red-Brick Skirt** (`3'-4"` tall at doors; slopes gently `10–16` courses on real walk) | **Measured (`S03` `14–15` courses at `S3/W1`, `S05` `15.6` at `SE`).** |
| **`1.016 .. 1.219 m`** | `16–18` (`3`) | **Continuous Smooth Indiana Limestone Sill Band** (`8.0"` = `0.203 m` H) | **Measured (`S03, S04, S05, S10`):** Flush/slight `+0.015 m` sill lip on `E1, E2, E3`; **interrupted across doors `W1, S3, E2`**. |
| **`1.219 .. 2.371 m`** | `19–35` (`17`) | **Window Zone & Clear Window Opening Height** (`1.152 m = 3'-9.3"` H; **Doors `0.000..2.371 m`**) | **Measured (`S03` `92.0 px = 17.00 courses`):** All `8` windows span `Z = 1.219..2.371 m`; all `3` door frames top out at `Z = 2.371 m`. |
| **`2.371 .. 2.574 m`** | `36–38` (`3`) | **Continuous Smooth Indiana Limestone Lintel / Head Band** (`0.203 m` H, `+0.012 m` proud) | **Measured (`S03–S08, S10`):** Unbroken horizontal band across `E1, E2, E3`. |
| **`2.574 .. 3.590 m`** | `39–53` (`15`) | **Spandrel Red-Brick Zone** (`1.016 m = 3'-4"` H) — **Sconces (`Z ≈ 2.95 m`) & `MRI` Letters (`3.12..3.52 m`)** | **Measured (`S03, S04, S05, S10`):** Hides interior ceiling/truss plenum. |
| **`3.120 .. 3.320 m`** | — | **North Wall (`E0_North`) Metal Eave Fascia & Box Gutter** *(North wall ends at `Z = 3.28 m`!)* | **Measured (`S02` LiDAR `E0 p50 = 3.28 m`, `S01`, `S06`):** **No parapet on North `E0`!** |
| **`3.630 -> 3.280 m`** | — | **Sunken Dark EPDM Shed Roof Deck** (`slope = 1.18° = 2.07%` South-to-North) | **Measured (`S02` LiDAR `n = 937`, `RMSE = 0.019 m`):** `Z(v) = 3.452 - 0.02065 * v` (`3.63 m` at `v=-8.53 m` -> `3.28 m` at `v=+8.53 m`). |
| **`3.590 .. 3.793 m`** | `54–56` (`3`) | **Lower Split-Face (Rock-Faced) Indiana Limestone Frieze Band** (`0.203 m` H, **`+0.035 m` proud**) | **Measured (`S03, S04, S05, S06`):** Rough quarry-pitched ashlar blocks on `E1, E2, E3` only. |
| **`3.793 .. 4.064 m`** | `57–60` (`4`) | **Frieze Separator Red-Brick Band** (`0.271 m = 10-2/3"` H) | **Measured (`S03` `22.0 px = 4.06 courses`).** |
| **`4.064 .. 4.267 m`** | `61–63` (`3`) | **Upper Split-Face (Rock-Faced) Indiana Limestone Frieze Band** (`0.203 m` H, **`+0.035 m` proud**) | **Measured (`S03, S04, S05, S06`):** Matches `NLSN` double belt-course motif. |
| **`4.267 .. 4.606 m`** | `64–68` (`5`) | **Top Parapet Red-Brick Band** (`0.339 m = 13-1/3"` H) | **Measured (`S03` `26.5 px = 4.90 courses`).** |
| **`4.606 .. 4.720 m`** | Coping | **Smooth Precast/Limestone Parapet Coping Cap** (`0.114 m = 4.5"` H, `~0.42 m` W, `+0.025 m` drip) | **Measured (`S01, S02` `193.25 m NAVD88 = 4.726 m`, `S03, S06`):** U-shaped along `E3` (West), `E2` (South), and `E1` (East), terminating flush at `V0_NW` and `V1_NE`. |

### 3.2 Sunken Roof Well, Modular Seams & Rooftop Equipment Schedule (`S01, S02`)
Inside the `~0.40 m` thick West, South, and East parapet walls (`inner roof well u ∈ [-9.95, +9.95] m, v ∈ [-8.13, +8.53] m`), the dark EPDM membrane slopes `1.18°` northward (`Z_deck(v) = 3.452 - 0.02065 * v`) and shows **3 subtle East–West modular mate-line batten seams** at **`v = -4.27 m, 0.00 m, +4.27 m`** (`4 × 4.267 m` Elkhart modular boxes, `S01`). All rooftop units sit on `0.15–0.20 m` curbs and stay below/at the `Z = 4.72 m` parapet sightline (`0` units visible from street cameras `S03–S05`):

| Unit ID | Type & Visual Form (`S01, S02`) | Center `(u, v)` (m) | Footprint `W_u × D_v` (m) | Base `Z_deck` -> Top `Z` (m) | Verification Basis |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`RTU-W1`** | Packaged white/light-gray HVAC RTU (top fan grille on SE quadrant) | **`(-5.01, +5.72)`** | **`2.10 × 1.95 m`** | `3.33 -> 4.56 m` (`1.23 m` H) | **Measured (`S01` ortho + `S02` Cluster 4, `n=18`)** |
| **`RTU-W2`** | Packaged white/light-gray HVAC RTU (top fan grille on SE quadrant) | **`(-4.57, +2.87)`** | **`2.15 × 1.80 m`** | `3.39 -> 4.78 m` (`1.39 m` H) | **Measured (`S01` ortho + `S02` Cluster 3, `n=21`)** |
| **`RTU-W3`** | Packaged white/light-gray HVAC RTU (top fan grille on SE quadrant) | **`(-5.10, -3.67)`** | **`2.25 × 1.55 m`** | `3.53 -> 4.68 m` (`1.15 m` H) | **Measured (`S01` ortho + `S02` Cluster 5, `n=15`)** |
| **`RTU-E1`** | Larger East packaged white/light-gray HVAC RTU (fan on SW quadrant + West duct curb) | **`(+8.09, +3.35)`** | **`2.55 × 1.55 m`** | `3.38 -> 4.85 m` (`1.47 m` H) | **Measured (`S01` ortho + `S02` Cluster 2, `n=25`)** |
| **`Vent-1`** | White vertical exhaust / cryogen pipe + curb | **`(+0.23, +6.72)`** | `0.35 × 0.35 m` (`Ø 0.20 m`) | `3.31 -> 4.15 m` (`0.84 m` H) | **Measured (`S01` shadow + `S02` Cluster 8)** |
| **`Vent-2`** | Square light-gray exhaust hood / curb west of `RTU-E1` | **`(+4.50, +3.37)`** | `0.85 × 0.85 m` | `3.38 -> 3.95 m` (`0.57 m` H) | **Measured (`S01` + `S02` Cluster 6, `n=6`)** |
| **`Vent-3`** | Tall slender vertical stainless/white **MRI helium quench vent stack** (gooseneck/weather cap) | **`(+4.80, -0.55)`** | `Ø 0.22 m` pipe | `3.46 -> 4.94 m` (`1.48 m` H) | **Measured (`S01` long N shadow + `S02` Cluster 10)** |
| **`Vent-4`** | West MRI helium quench / plumbing vent pipe (NW of `RTU-W3`) | **`(-7.94, -2.25)`** | `Ø 0.22 m` pipe | `3.50 -> 4.15 m` (`0.65 m` H) | **Measured (`S01` shadow + `S02` Cluster 7)** |

---

## 4. Defining Architectural Families, Profiles, Depths & Signage

1. **`WIN_SQ_115` — Punched Square Single-Pane Aluminum Window (`8` total: `W2`, `S1, S2, S4, S5, S6`, `E1, E3`):**
   - **Masonry opening:** **`1.15 m` W (`1.12 m` on `S4–S6`) × `1.152 m` H (`Z = 1.219 .. 2.371 m`)**, seated directly on top of the continuous smooth limestone sill band (`1.016..1.219 m`) and flush beneath the smooth limestone lintel band (`2.371..2.574 m`).
   - **Reveal & Frame Profile (`S03, S04, S05, S10`):** Recessed **`0.10 m` (`4"` = 1 brick wythe)** behind the outer brick plane; perimeter anodized champagne/olive-taupe aluminum frame (`0.055 m` face width × `0.06 m` depth), **single undivided insulated low-E glass pane (zero vertical or horizontal mullions!)**, backed `~0.04 m` inside the glass by **pale warm-gray horizontal venetian mini-blinds** (`S04, S05`).
2. **`DOOR_SOUTH_ASYM` — South Glazed Entrance Storefront (`Door S3` on `E2_South`):**
   - **Masonry opening:** **`1.82 m` (`6'-0"`) W × `2.371 m` (`7'-9.3"`) H (`Z = 0.000 .. 2.371 m`)**, recessed **`0.10 m`** behind brick face, interrupting the `Z = 1.016..1.219 m` limestone sill band (`S03, S04, S10`).
   - **Asymmetric 2-Bay Storefront Division:**
     - **Left/West Active Door Leaf (`1.20 m` W frame-to-mullion, `s = 8.45..9.65 m`):** Medium champagne/olive-bronze aluminum stiles (`0.11 m` W), tall **`0.25 m` bottom kick rail (`Z = 0.00..0.25 m`)**, horizontal push/crash bar + pull handle at **`Z = 1.02 m`**, clear tempered vision glass (`Z = 0.25..2.18 m`), and `0.19 m` top rail + header (`Z = 2.18..2.371 m`).
     - **Right/East Full-Height Sidelight (`0.62 m = 2'-0"` W, `s = 9.65..10.27 m`):** Matching `0.055 m` frame with clear full-height glass (`Z = 0.08..2.29 m`).
   - **Hardware & Accessories:** Square dark card-reader / ADA actuator plate (`0.13 × 0.16 m`) mounted on the brick pier just East of the right jamb at **`s = 10.48 m, Z = 1.05 m`**, small stainless outlet cover at `s = 10.80 m, Z = 0.48 m`, and `1` overhead dark-bronze architectural LED wall-pack sconce (`0.26 m W × 0.11 m H × 0.15 m D`, trapezoidal/wedge cutoff profile) centered at **`s = 9.36 m, Z = 2.95 m`**.
3. **`DOOR_EAST_SINGLE` — East Subject/Visitor Glazed Entrance (`Door E2` on `E1_East`):**
   - **Masonry opening:** **`1.00 m` (`3'-3"`) W × `2.371 m` H (`Z = 0.000 .. 2.371 m`)**, recessed `0.10 m`, interrupting the limestone sill band (`S05, S10`).
   - **Single Full-Glass Storefront Door (no sidelight):** Matching champagne/olive-taupe aluminum stiles (`0.10 m` W), `0.25 m` bottom kick rail, horizontal push bar at `Z = 1.02 m`, clear glass vision panel, and `1` overhead LED wall-pack sconce at **`s = 4.05 m, Z = 2.95 m`**.
4. **`DOOR_WEST_FLUSH` — West Solid Painted Service Door (`Door W1` on `E3_West`):**
   - **Masonry opening:** **`1.00 m` (`3'-3"`) W × `2.371 m` H (`Z = 0.000 .. 2.371 m`)**, recessed `0.10 m`, interrupting the limestone sill band (`S03, S04, S10`).
   - **Solid Hollow-Metal Leaf:** Flush painted warm sage-taupe metal leaf (`no glass`) in `0.05 m` hollow-metal frame with lever latch on South side, topped by `1` overhead LED wall-pack sconce at **`s = 4.05 m, Z = 2.95 m`**.
5. **`SIGN_SW_MRI` — Pin-Mounted Brushed Aluminum Corner Signage (`S04, S10`):**
   - **Two identical 3-letter signs (`M R I`)** mounted directly onto the red-brick spandrel (`Z = 3.12 .. 3.52 m` = `0.40 m` tall = `6` brick courses, `0.07 m` below the `Z = 3.590 m` lower split-face limestone band) wrapping **both faces of the Southwest Corner (`V3_SW`)**:
     - **West Face (`E3_West`):** `s = 15.85 .. 16.75 m` (`0.90 m` W, ending `0.32 m` north of `V3_SW`), facing S. University Street.
     - **South Face (`E2_South`):** `s = 0.18 .. 1.05 m` (`0.87 m` W, starting `0.18 m` east of `V3_SW`), facing the South approach.
   - **Profile:** Clean geometric sans-serif capital block letters (`stroke width ~0.065 m`, depth `0.025 m`, pin-mounted `0.015 m` proud of brick with **no backing plate**; East and North walls carry **zero** signage, `S05, S06`).

---

## 5. Complete Per-Face Opening & Feature Schedules

All horizontal distances `s` (metres) are measured along each `FID 918` edge in the stated travel direction (`S10` `60 px/m` homography precision `±0.05 m` on South/West, `±0.10 m` on East).

### 5.1 South Facade (`Edge E2_South`, West to East: `V3_SW -> V2_SE`, `20.7133 m`) — **Measured (`S03, S04, S05, S10`)**
- **Masonry & Trim:** Full `4.720 m` parapet height with all `5` limestone courses (`Sill 1.016..1.219 m` broken at `S3`; `Lintel 2.371..2.574 m`; `Lower Split-Face 3.590..3.793 m`; `Upper Split-Face 4.064..4.267 m`; `Coping 4.606..4.720 m`). Subtle vertical mortar control joints at `s = 2.60 m`, `9.40 m`, and `16.50 m`.
- **Ordered West -> East Sequence (`s = 0.000 .. 20.713 m`):**
  1. `s = 0.00 .. 3.45 m` (`3.45 m`): Solid brick corner pier `SP1`; carries **`SIGN_SW_MRI` (`MRI`)** at **`s = 0.18 .. 1.05 m, Z = 3.12 .. 3.52 m`**.
  2. **`s = 3.45 .. 4.60 m` (`1.15 m` W):** **`Window S1`** (`WIN_SQ_115`, `Z = 1.219 .. 2.371 m`, `0.10 m` reveal, pale blinds).
  3. `s = 4.60 .. 5.68 m` (`1.08 m`): Brick pier `SP2`.
  4. **`s = 5.68 .. 6.83 m` (`1.15 m` W):** **`Window S2`** (`WIN_SQ_115`, `Z = 1.219 .. 2.371 m`).
  5. `s = 6.83 .. 8.45 m` (`1.62 m`): Brick pier `SP3`.
  6. **`s = 8.45 .. 10.27 m` (`1.82 m` W):** **`Door S3`** (`DOOR_SOUTH_ASYM`, `Z = 0.000 .. 2.371 m`: `1.20 m` West active glass door `8.45..9.65 m` + `0.62 m` East sidelight `9.65..10.27 m`); overhead LED wall-pack sconce at **`s = 9.36 m, Z = 2.95 m`**.
  7. `s = 10.27 .. 11.05 m` (`0.78 m`): Brick pier `SP4` carrying dark card-reader box (`s = 10.48 m, Z = 1.05 m`) + small stainless outlet box (`s = 10.80 m, Z = 0.48 m`).
  8. **`s = 11.05 .. 12.17 m` (`1.12 m` W):** **`Window S4`** (`WIN_SQ_115`, `Z = 1.219 .. 2.371 m`).
  9. `s = 12.17 .. 13.12 m` (`0.95 m`): Brick pier `SP5`.
  10. **`s = 13.12 .. 14.24 m` (`1.12 m` W):** **`Window S5`** (`WIN_SQ_115`, `Z = 1.219 .. 2.371 m`).
  11. `s = 14.24 .. 15.36 m` (`1.12 m`): Brick pier `SP6`.
  12. **`s = 15.36 .. 16.48 m` (`1.12 m` W):** **`Window S6`** (`WIN_SQ_115`, `Z = 1.219 .. 2.371 m`).
  13. `s = 16.48 .. 20.713 m` (`4.23 m`): Solid brick corner pier `SP7` to `V2_SE`.

### 5.2 East Facade (`Edge E1_East`, South to North: `V2_SE -> V1_NE`, `17.0690 m`) — **Measured (`S05, S06, S10`)**
- **Masonry & Trim:** Full `4.720 m` parapet height with all `5` limestone courses (`Sill 1.016..1.219 m` broken at `E2`; upper courses run unbroken to `V1_NE`, terminating cleanly at the NE corner `S06`).
- **Ordered South -> North Sequence (`s = 0.000 .. 17.069 m`):**
  1. `s = 0.00 .. 0.85 m` (`0.85 m`): Solid brick SE corner pier `EP1`.
  2. **`s = 0.85 .. 2.00 m` (`1.15 m` W):** **`Window E1`** (`WIN_SQ_115`, `Z = 1.219 .. 2.371 m`, `0.10 m` reveal, pale blinds).
  3. `s = 2.00 .. 3.55 m` (`1.55 m`): Brick pier `EP2`.
  4. **`s = 3.55 .. 4.55 m` (`1.00 m` W):** **`Door E2`** (`DOOR_EAST_SINGLE`, `Z = 0.000 .. 2.371 m`, single full-glass storefront door, **no signage overhead**); LED wall-pack sconce at **`s = 4.05 m, Z = 2.95 m`**.
  5. `s = 4.55 .. 10.05 m` (`5.50 m`): Solid brick pier `EP3` (`lower Z < 1.5 m` partly behind shrubs; sill band estimated continuous).
  6. **`s = 10.05 .. 11.20 m` (`1.15 m` W):** **`Window E3`** (`WIN_SQ_115`, `Z = 1.219 .. 2.371 m`, upper half visible above chiller fence `S05`); LED wall-pack sconce above at **`s = 10.75 m, Z = 2.95 m`**.
  7. `s = 11.20 .. 17.069 m` (`5.87 m`): Solid northern brick wall backing the fenced MRI chiller pad, carrying **two surface-mounted vertical silver insulated refrigerant/power riser groups** (`<= 0.10 m` proud of brick):
     - **Riser Pair 1 (`s = 12.60 .. 12.95 m`):** `2` vertical `Ø 0.09 m` silver/aluminum jacketed pipes (`Z = 0.20 .. 3.18 m`, elbowing into brick spandrel at `Z = 3.18 m`).
     - **Riser Group 2 (`s = 15.10 .. 15.85 m`):** `3` vertical `Ø 0.08 m` silver conduits/pipes (`Z = 0.20 .. 3.05 m`) + wall disconnect box (`Z ≈ 1.5 m`).

### 5.3 West Facade (`Edge E3_West`, North to South: `V0_NW -> V3_SW`, `17.0689 m`) — **Measured (`S03, S04, S07, S08, S10`)**
- **Masonry & Trim:** Full `4.720 m` parapet height with all `5` limestone courses (`Sill 1.016..1.219 m` broken at `W1`; upper courses run unbroken from `V0_NW` to `V3_SW`).
- **Ordered North -> South Sequence (`s = 0.000 .. 17.069 m`):**
  1. `s = 0.00 .. 3.72 m` (`3.72 m`): Solid brick NW corner pier `WP1` (`S03, S08`).
  2. **`s = 3.72 .. 4.72 m` (`1.00 m` W):** **`Door W1`** (`DOOR_WEST_FLUSH`, `Z = 0.000 .. 2.371 m`, solid flush painted sage-taupe metal service door); LED wall-pack sconce centered above at **`s = 4.05 m, Z = 2.95 m`**.
  3. `s = 4.72 .. 12.82 m` (`8.10 m`): Solid red-brick magnet-room wall `WP2` (vertical mortar control joints at `s ≈ 5.8 m` and `11.6 m`).
  4. **`s = 12.82 .. 13.97 m` (`1.15 m` W):** **`Window W2`** (`WIN_SQ_115`, `Z = 1.219 .. 2.371 m`, `0.10 m` reveal, pale blinds).
  5. `s = 13.97 .. 17.069 m` (`3.10 m`): Solid brick SW corner pier `WP3`; carries **`SIGN_SW_MRI` (`MRI`)** at **`s = 15.85 .. 16.75 m, Z = 3.12 .. 3.52 m`** (`S04`).

### 5.4 North Service Alley Facade (`Edge E0_North`, West to East: `V0_NW -> V1_NE`, `20.7134 m`) — **Measured Eave / Constrained Wall (`S01, S02, S06, S08, S11, S12`)**
- **Measured Geometry:** **Zero parapet!** Brick wall rises only to **`Z = 3.12 m`**, capped by a **continuous prefinished dark-bronze/taupe metal eave fascia + box gutter (`Z = 3.12 .. 3.32 m`, `+0.10 m` projection)** receiving the `1.18°` northward-sloping EPDM roof (`S02` `Edge E0 p50 = 3.28 m`, `S01`, `S06`).
- **Constrained Wall Articulation (See Gap Register Section 8.1):** Encloses the two windowless RF/lead-shielded 3T magnet rooms (`S11, S12`) facing a fenced `2.44 m` non-public gap against `NLSN`. Model **zero windows, zero doors, and zero signage**; carry horizontal running-bond red brick across `Z = 0.00 .. 3.12 m` (returning the `1.016..1.219 m` and `2.371..2.574 m` smooth limestone bands `0.40 m` around `V0_NW`/`V1_NE` or flush across `E0_North`), plus **`3` vertical dark-bronze square rainwater downspouts (`0.10 × 0.10 m` at `s = 1.0, 10.35, 19.7 m`, `Z = 0.05..3.15 m`)** draining the North box gutter.

---

## 6. Multi-View Material & Color Comparison (Photographic sRGB Estimates)

All sampled hex values (`sampled_colors.json`) are **uncalibrated photographic sRGB appearance estimates** compared across WSW afternoon sun (`S03`), SSE midday sun + West shade (`S04`), ESE spring sun (`S05`), and winter nadir ortho (`S01`):

| Material Zone | Sunlit Appearance (`S03, S04, S05`) | Shaded / Oblique Appearance (`S04, S01`) | Recommended Procedural PBR Target (`sRGB`, Roughness, Metallic) | Surface Scale & Shader Guidance |
| :--- | :--- | :--- | :--- | :--- |
| **Purdue Red-Brown Brick Veneer** | `#926953` (`S03` W), `#8F604C` (`S05` E), `#8A6353` (`S04` S mortar-avg) | `#2E1F1B` deep shade (`S04` W); `#7B5644` grazing (`S03` S) | Brick face **`#8C4938`** (`±12%` unit variation `#72382B`–`#A15843`) + buff-gray mortar **`#BFB6A8`**, `rough = 0.84`, `met = 0.0` | **World-scale cubic/box UV mapping**: `0.203 m × 0.0677 m` modular running bond, strictly horizontal courses matching `NLSN`. |
| **Smooth Indiana Limestone (`Sill, Lintel, Coping`)** | `#BDB3A9` (`S03` lintel), `#C2B29F` (`S05` E), `#B9B9B0` (`S03` coping) | `#71746F` weathered coping top (`S01` ortho) | **`#C4B8A6`** (`coping #C8C4B8`), `rough = 0.74`, `met = 0.0` | Cut ashlar joints every `~0.90–1.20 m` horizontally (`S03, S04`), subtle fine grain bump. |
| **Split-Face (Rock-Faced) Limestone (`2 Frieze Bands`)** | `#B9AC9C` sunlit (`S03, S04`) with crisp dark bottom shadow line | `#7E756B` shaded (`S04` W) | **`#C0B3A0`**, `rough = 0.82`, `met = 0.0` | Model **`+0.035 m` real geometric projection** + procedural Musgrave/Voronoi quarry-pitched rock bump (`~0.60 m` block joints). |
| **Champagne / Olive-Taupe Anodized Frames & `Door W1`** | `#8C8574` (`S04` `S3` frame, `S05` `E2` frame); `#928770` (`S03` `Door W1` satin paint) | `#343831` grazing shadow (`S03` `S3` stile) | Frames: **`#7E796B`** (`rough = 0.38, met = 0.70`); `Door W1`: **`#8A816D`** (`rough = 0.52, met = 0.15`) | Single unified champagne-olive anodized family across all windows (`W2, S1–S6, E1, E3`) and doors (`S3, E2`). |
| **Pin-Mounted `MRI` Letters & East Chiller Risers** | `#958379`–`#D2D5D8` sky/brick-reflecting brushed aluminum (`S04`, `S05`) | — | **`#C8CCCE`**, `rough = 0.28`, `met = 0.88` | Brushed satin aluminum on SW `MRI` letters (`0.025 m` thick) and East pipe jackets. |
| **LED Wall-Pack Sconces & Card Reader** | `#3C2B22` dark architectural bronze (`S03, S04, S05`) | `#221B17` | **`#332822`**, `rough = 0.45`, `met = 0.55` | `4` sconces total (`W1, S3, E2, E3`) + `1` card reader (`s=10.48 m` South). |
| **Dark Gray EPDM Roof & Light-Gray RTU Cabinets** | EPDM: `#707470` dusty dark slate-gray (`S01`); RTUs: `#C2C6C3` (`S01`) | Dark fan grilles `#2E3133` | EPDM: **`#46494A`** (`rough = 0.88`); RTUs: **`#C4C8C5`** (`rough = 0.55, met = 0.35`) | Include `3` subtle E–W batten strips (`0.06 m` W × `0.02 m` H) at `v = -4.27, 0.00, +4.27 m`. |
| **Low-E Window & Door Glazing + Pale Mini-Blinds** | Faint green-gray tint reflecting sky/trees over `#B8B8B0` horizontal blinds (`S04, S05`) | — | Glass: **`#BFD0CC`** (`IOR = 1.52, rough = 0.05, alpha/trans`); Blinds: **`#C2C0B8`** (`rough = 0.70`) | Place slatted/ribbed blind backing `0.04 m` behind all `8` windows; dark-lit vestibule box behind `S3` and `E2`. |

---

## 7. Evidence-Led Construction Brief for Second-Pass Modeler

1. **Hierarchy & Portability (`fresh_open_check.py`):** Start from clean `--factory-startup`, create scene `Building_massing_mri_modular_facility_mri1_a93e22b` and collection `Asset_massing_mri_modular_facility_mri1_a93e22b`, place empty **`AssetRoot` at `(0,0,0)`**, parent all meshes to `AssetRoot`, use 100% procedural shaders (0 external images, 0 linked libraries), and enforce **`min_z = 0.000 m`**.
2. **Exact Perimeter (`no_footprint_regression`):** Construct outer structural brick faces directly along the **4 vertices of Purdue GIS `FID 918`** (`20.7134 × 17.0690 m`, `u ∈ [-10.3567, +10.3567] m, v ∈ [-8.5345, +8.5345] m`). Keep coping drip (`+0.025 m`), split-face friezes (`+0.035 m`), sconces (`+0.15 m`), and East pipe risers (`+0.10 m`) tight to the walls; **never** add the old `1.018×` roof overhang or external wood fences.
3. **Asymmetric Parapet vs. Shed Roof Geometry:** Extrude `E3_West`, `E2_South`, and `E1_East` as `0.40 m` thick parapet walls to **`Z = 4.606 m`** + **`0.114 m` smooth coping cap (`Z = 4.720 m`)**, while terminating `E0_North` at **`Z = 3.120 m`** + **`0.20 m` metal fascia/box gutter (`Z = 3.320 m`)**. Span the interior roof well (`u ∈ [-9.95, +9.95], v ∈ [-8.13, +8.53] m`) with the **`1.18°` sloped EPDM plane (`Z = 3.63 m` South -> `3.28 m` North)**, `3` modular seams, `4` RTUs (`RTU-W1..W3, RTU-E1`), and `4` vents/quench stacks (`Vent-1..4`).
4. **Cut Openings & Exterior-Only Glazing Support (`AGENT_BRIEF.md` 1.6):** Boolean/bmesh-cut all `8` windows (`0.10 m` brick reveals) and `3` doors according to Section 5; back all `8` windows with recessed horizontal mini-blind planes (`Z = 1.22..2.37 m`) and back glazed doors `S3` and `E2` with an enclosed `~2.5 m` deep vestibule box (matte floor at `Z = 0.01 m`, warm off-white walls `#D8D4CA`, acoustic ceiling at `Z = 2.60 m`) so zero black voids, light leaks, or clipping slabs appear in any exterior view.

---

## 8. Explicit Gap & Conflict Register

| Gap ID | Affected Face / Feature | Why Current Public Evidence Is Incomplete | Sources / Methods Tried | Controlled Modeling Rule & Impact |
| :---: | :--- | :--- | :--- | :--- |
| **`G1`** | **North Service Alley Wall (`E0_North`, `20.713 m`, `Z = 0..3.12 m`)** | Enclosed inside a non-public **`2.44 m` (`8'-0"`) utility gap** against `NLSN`, fenced off at both West (`S03, S08`) and East (`S05, S06`) ends; overhead ortho (`S01`) is in shadow and GSV cannot enter. | Checked `S01` ortho, `S02` LiDAR (`65` rim pts prove `Z = 3.28 m` open eave & zero parapet), `S06/S08` corner views, `S11–S12` interior magnet photos, Purdue GIS, and Wayback CDX. | **Eave height (`3.28 m`) and absence of parapet/public entries are measured.** Model windowless running-bond brick (`Z = 0..3.12 m`, backing shielded magnet bays), `0.40 m` corner returns of smooth stone bands, `Z = 3.12..3.32 m` metal box gutter, and `3` alley downspouts. Low visual impact in isolated renders; nearly hidden in campus context. |
| **`G2`** | **Lower East Wall Behind Wood Chiller Fence (`E1_East`, `s = 5.5..17.07 m`, `Z = 0..1.85 m`)** | Screened from public parking/street views (`S05, S06`) by foundation shrubs and the `~1.95 m` vertical-board wood chiller-yard fence. | Rectified `S05` (`60 px/m`, confirming `Window E3` at `s = 10.05..11.20 m`, sconce at `10.75 m`, and vertical chiller risers at `12.6..12.95 m` & `15.1..15.85 m` above fence), plus `S01` & `S02`. | Continue base red brick (`0..1.016 m`) and smooth sill band (`1.016..1.219 m`) unbroken beneath `Window E3` to `V1_NE`, and extend the two verified silver pipe riser groups down to a small wall-flush manifold block at `Z = 0.25 m` (omitting any unverified hidden louvers). |
| **`G3`** | **`FID 918` vs. Ortho/LiDAR `1.75 m` Datum Shift** | `Purdue GIS FID 918` (`S13`) sits `1.75 m` West and `1.06 m` North of the roof in `2023 IGIO Ortho` (`S01`) and `2018 3DEP LiDAR` (`S02`). | Cross-checked `FID 918`, `OSM Way 886348187`, `NLSN FID 250`, `S01` (`OBJECTID 1294854`, `0.15 m` accuracy), and `S02` (`EPSG:2968` WKT). | **Keep asset walls on `FID 918` (`no_footprint_regression` gate)** while using `(u, v)` local coordinates for all bays/RTUs; hand off the `(+1.75 m E, -1.06 m S)` offset to Tobin in `TODO_handoff.md`. |

---

## 9. Exterior-Only Scope Note & Existing Interior Evidence

Per `SESSION_2026-12-08.md` section C and `AGENT_BRIEF.md` section 1.6 (`mode: exterior_only`), interior room layout modeling (`interior_layout.md`) is out of scope.
- **Current Baseline Asset Interior Status:** `none` (`reopen_check.json` and `build_massing_mri_modular_facility_mri1_a93e22b.py` confirm a hollow single-mesh shell with 0 interior slabs, partitions, or backing planes).
- **Available Public Interior Evidence Indexed for Future Pass (`S11, S12`, plus cached `meyer_najem_0008Purdue_MRI_medium.jpg` and `www.purdue.edu_mri_mri_3.jpg`):**
  - **GE Discovery MR750 3T Magnet Room (`S11`) & Control Room `122A` (`0008`):** Windowless RF/lead-shielded scan room with two-tone pale blue/teal sheet-vinyl flooring, `2×2` non-ferrous acoustic tile ceiling (`Z ≈ 2.65 m`) with perimeter blue LED cove lighting, wood-grain RF door with copper contact fingers, and wide RF-shielded observation window from Control Room `122A`.
  - **Siemens MAGNETOM Prisma 3T Magnet Room (`mri_3.jpg`, EXIF `2016-10-14`) & Control Room `118A` (`S12`):** Cream sheet-vinyl floor with blue patient transfer mat, `2×2` acoustic drop ceiling with circular recessed LED downlights and blue cove perimeter, oak-veneer RF door bearing `DANGER: STRONG MAGNETIC FIELD` signage next to room plaque `118A`, and built-in laminate operator console facing the RF window.
