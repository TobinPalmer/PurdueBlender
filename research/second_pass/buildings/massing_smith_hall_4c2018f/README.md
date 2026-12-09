# Smith Hall (`massing_smith_hall_4c2018f`) — Second-Pass Exterior Research Dossier

- **Queue rank:** 70 · **Stable ID:** `massing_smith_hall_4c2018f` · **Second-pass owner:** Rossen
- **Mode:** `exterior_and_interior` (`AGENT.md` 10/10 Exterior + Interior target; extended with full second-pass interior dossier [interior_layout.md](interior_layout.md) on 2026-12-09)
- **Official Purdue GIS identity:** `BuildingShapesZip4` Feature `FID = 249` (`BuildingShapes_view` `FID = 572`), code **`SMTH`**, building number `1195` (`4000-WADM-1195`), **Smith Hall** (historically **William C. Smith Hall** / **Dairy Building** / **Purdue University Creamery**), **901 Mitch Daniels Boulevard** (formerly **901 West State Street**), West Lafayette, IN 47907-2089.
- **Dossier date:** 2026-12-08 · **Status:** Construction-ready exterior dossier with explicit `Measured` vs. `Photo-calibrated` vs. `Estimated` classifications and a bounded gap register (§8).
- **Companion files:** [interior_layout.md](interior_layout.md), [coverage_matrix.md](coverage_matrix.md), [viewpoint_log.json](viewpoint_log.json) (`VP-01`–`VP-12`), [discrepancy_checklist.md](discrepancy_checklist.md), [research_report.md](research_report.md), and [reference_index.json](../../../../audit/massing_smith_hall_4c2018f/second_pass/reference_index.json) (`S01`–`S26`).

---

## 1. Identity, Construction Chronology, Boundaries, and Coordinate Frame

### 1.1 Multi-Era Architectural & Renovation Chronology (`S01–S16`)
Smith Hall is **not** a uniform 3-story flat-roofed block. Archival Board of Trustees minutes, Purdue Annual Reports, Historic Campus Buildings DB `#211`, 1912–1978 photographs, 2023 3-inch orthophotography, and 2018 USGS 3DEP QL2 LiDAR establish **three distinct construction campaigns** forming **five exterior structural masses (`M1`–`M5`)**:

1. **1912–1913 Original Construction (`M1` Main Block + `M2` Rear Creamery & Neck — `S06–S11`, `S13`):**
   - **Architect:** **R. P. Daggett & Co.** of Indianapolis (plans approved by Purdue Board of Trustees July 8 / Sept. 14, 1912, `bot/29570–29573` — the same architect who designed neighboring `AGAD` in 1908).
   - **Funding & Purpose:** Completed **June 1913** under President Winthrop E. Stone using the `$50,000.00` cash bequest of **William C. Smith** of Williamsport, Warren County, Indiana (`ua35/5816, 5828, 6269`), plus `$28,000` state equipment funds (`php/1155`), to house Dairy Husbandry and the commercial **Purdue Creamery** under Prof. Otto F. Hunziker.
   - **Published 1913 Dimensions (`ua35/5816` p. 40 & Historic DB `#211` Structure 58):**
     - **Front 2-story (+ raised basement) academic block (`M1`):** **`60 × 120 feet`** (`18.29 × 36.58 m`), constructed of dark red-brown wire-cut brick, Bedford Indiana limestone plinth/sill/capital trim, reinforced concrete floors, and a steep **`26.3°` (`6:12`) hipped clay-tile roof**.
     - **Connecting neck:** **`23 × 30 feet`** (`7.01 × 9.14 m`, 1 story + basement).
     - **Rear Creamery plant (`M2`):** **`70–72 × 118–120 feet`** 1-story (+ basement) cross-hipped pavilion housing butter, ice cream, cheese, refrigeration, and boiler rooms. Its tall 1913 brick boiler stack (`S06, S09`) was demolished after commercial Creamery operations ended in **1969** (`S01, S03, S12, S15`).

2. **1949–1950 Symmetrical East & West 1-Story Front Additions (`M3` NE Wing + `M4` NW Wing — `S04, S05, S12, S13`):**
   - **Contractor:** **Kuhne-Simmons Construction Association** (`$775,000.00`, authorized Oct. 20, 1948 `bot/12749`, accepted March 16, 1950 `bot/18288`, Historic DB `#211` Structure 252, raising building gross area from `17,953` to `49,689 sq ft`).
   - **Form:** Added **two symmetrical 1-story (+ basement) flat-roofed red-brick and Indiana limestone wings** wrapped onto the East (`M3`, `E10–E20`) and West (`M4`, `E04–E08`) ends of `M1`, projecting `8.12–8.21 m` further north toward State Street than `E09` to frame a shallow U-shaped north entrance forecourt. Crucially, `M3` and `M4` attach **outside** `M1`'s original `120 ft` corner pilasters, leaving **all 11 original North bays (`E09`) and all 6 East/West L2 clerestory bays** intact (`S04, S05`).

3. **1971–1977 Southwest 2-Story Food Sciences Addition (`M5` — `S01, S03, S12–S15`):**
   - **Architect:** **Scholer Corporation (Walter Scholer & Associates, Inc.)** (hired Nov. 9, 1971, `bot/26524–26525`).
   - **Contractors:** Phase I exterior shell & core (**1971–1972**, `$950,000`, **J. L. Simmons Company, Inc.** et al., raising gross area to `67,568 sq ft`); Phase II interior laboratory completion (**1974–1977**, `$1,381,000`, **Kemmer Construction Company, Inc.**, `bot/2480, 2702`, Historic DB `#211` Structure 329). Food Science relocated to Nelson Hall in late 1998; **Entomology** and the **Purdue Entomological Research Collection (PERC)** now occupy Smith Hall.
   - **Form:** A **2-story** flat-roofed brick laboratory bar extending `38.79 m` south along the southwest edge (`E35–E45` + `E01–E02`), overlapping the west edge of `M4` at `Y = -440.6..-430.6 m` and stepping down at a **1-story South Entrance Vestibule (`E41–E43`)** and **1-story East Service Canopy/Projection (`E36–E38`)**.

4. **Contemporary Exterior Condition (`2018–2026` Target — `S01–S04`):**
   - Historic white-painted wood sashes (`S05–S10`) have been replaced across `M1` by **dark olive-bronze anodized aluminum** frames (with recessed dark-bronze upper spandrel panels on `M1` L1 and 2×2 four-pane vision sashes below, `S04`), and on `M3/M4` by dark frames with **light-grey/off-white insulated upper spandrel panels** (`S04` left edge).
   - The North main portal (`SMTH2`) now has a **projecting red-brick forecourt terrace enclosed by low brick cheek walls with bush-hammered limestone coping** (`S04`, absent in `S05/S06`).
   - Roofs: `M1` carries a **terracotta-salmon standing-seam/architectural hipped roof** with **twin square dark flat-roofed south-slope monitors** (`S01, S03, S15`); `M2` carries a **charcoal-brown architectural-shingle cross-hipped T-roof** (`S01, S02`); `M3, M4, M5` carry **light off-white TPO/PVC flat membranes** (`S01, S02`).

### 1.2 Campus Context, Neighbor Boundaries & Coordinate Frame
- **Neighbors (`S01, S02, S16`):**
  - **North** across Mitch Daniels Blvd (`Y > -385 m`): Marriott Hall (`900 Mitch Daniels Blvd`) and Matthews Hall (`812 Mitch Daniels Blvd`).
  - **West** across a `~13 m` tree-lined pedestrian lawn mall (`X < -320.9 m`): Lilly Hall of Life Sciences (`915 Mitch Daniels Blvd`).
  - **Southeast** across the paved service drive/parking lot (`X > -274.2 m, Y < -472.3 m`): Biochemistry Building (`175 S. University St`). **Zero physical connection, tunnel portal above grade, or skybridge** links Smith Hall to Biochemistry or Lilly Hall (`S01, S02`).
  - **South** across the Smith Hall surface parking lot (`Y < -544.7 m`): Hansen Life Sciences Research Building.
- **Coordinate Frame & Asset Structure (`modular/AGENTS.md` & `AGENT_BRIEF.md` §1.5, §5):**
  - `modular/manifest.json` registers `massing_smith_hall_4c2018f` with `"kind": "massing"` and `"placement_transform": "identity; object coordinates retained in campus world space"`. Keep all geometry in **campus world XY meters** (`origin 40.4274°N, -86.9137°E`; `X = (lon + 86.9137) * 111412.84 * cos(radians(40.4274))`, `Y = (lat - 40.4274) * 111040.0`), parented under an identity-transform **`AssetRoot`** inside collection **`Asset_massing_smith_hall_4c2018f`**.
  - **`sp_render.py` Ground Datum Rule:** `sp_render.py` places `SP_Ground` at `min_z` of all geometry in `Asset_massing_smith_hall_4c2018f`. Set **`Z = 0.000 m`** to the perimeter bare-earth LiDAR median **`g_ref = 189.635 m` NAVD88** (`622.16 ft`; GIS `Elevation = 622.6 ft`), and **terminate all wall plinths, ramps, and steps at `Z >= 0.000 m`** (never model below-grade basement walls or sunken areaway pits below `Z = 0.000 m`).

---

## 2. Exterior Walk-Around & Viewpoint Summary (`VP-01`–`VP-10`)

Ten distinct camera/sensor positions (`viewpoint_log.json`, excluding cropped duplicates such as Wikipedia `File:Smith_Hall_3.jpg` = `pbuildings/1301`) constrain the building:
- **Close Contemporary Color (`VP-01 / S04`):** From the NNW Y-walk (`[-274.5, -398.5]`, looking SE), resolves `M1`'s limestone `SMITH HALL` portal, brick forecourt cheek walls, wall sconce, Daggett tripartite L1 sill band, high-contrast red-brick/cream-mortar bond, pilaster limestone capital blocks, dark olive-bronze 4-pane + spandrel windows, 7 of 11 North bays, and `M3`'s West courtyard return (`E10`) with its modern white-spandrel window.
- **Post-1950 Winter NE Oblique (`VP-02 / S05`):** Leaf-off view across State Street (`[-234, -380]`, looking SW) capturing all **5 North bays** of `M3` (`E11`), the double limestone parapet fascia, `M1`'s East L2 clerestory windows above `M3`'s flat roof, `M1`'s North bays `W1–W5` + `E4–E5`, and `M4`'s East courtyard return (`E08`).
- **Pre-1950 Historic Ground Views (`VP-03..VP-07 / S06–S11`):** Four distinct NE/ENE/ESE/East angles (`1912–1929`) proving `M1`'s full `11-bay` North (`2+3+1+3+2`) and `6-bay` East (`3+3`) layouts, 6 rectangular basement plinth windows, boxed eave overhang, and `M2`'s East Creamery elevation.
- **Post-1972 Elevated Oblique Aerials (`VP-08 / S12` NNE 1978-09-16; `VP-09 / S15` South 1978-11-04):** Prove the completed 5-mass silhouette: `M3` East window bays along `E14`, `M4` North bays on `E07`, `M5`'s 2-story flat-roofed step-up above `M4`, `M5`'s sunlit 2-story East/South window bands and 1-story South vestibule (`E41–E43`), and `M1`'s sunlit 2-story South facade and twin south roof monitors.
- **Overhead 3-Inch Orthophotos & 3DEP QL2 LiDAR (`VP-10 / S01–S03`):** 2023 leaf-off orthophoto (`0.071 m/px`, slight S-to-N off-nadir) + 2018 LiDAR (`18,226` returns inside `FID 249`) lock every horizontal edge, roof pitch, ridge, eave overhang, parapet height, monitor/penthouse box, and South wall ramp/vestibule footprint.

---

## 3. Footprint Decomposition (`FID 249`) & 3DEP LiDAR Massing Constraints

### 3.1 Official 46-Vertex Footprint & Decomposition into 5 Structural Masses (`Measured — S01, S03, S16`)
Purdue GIS `FID 249` has 46 distinct vertices (`v00..v45`, campus AABB `X = [-307.759, -229.442] m` [`78.32 m` E–W], `Y = [-484.476, -403.034] m` [`81.44 m` N–S], net polygon area `3,404.3 m²`). Its building axes are rotated **`~0.8°` clockwise** from true East–West (`North normals az = 0.7°–1.0°`). Decompose the polygon cleanly into **5 interlocking volumes** (preserving the exact outer perimeter of `v00..v45`):

| Mass ID | Era & Role | Plan Footprint Bounds / Defining GIS Edges (Campus XY m) | Stories | Local Grade `rz` (m) | Measured Roof / Eave / Ridge `Z` above `Z=0` (`189.635 m` NAVD88) |
|---|---|---|:---:|:---:|---|
| **`M1`** | **1913 Main Academic Block** (R. P. Daggett & Co.) | Brick walls: `X = [-285.62, -249.24]` (`36.38 m = 119.4 ft`, `E09` North front at `Y = -411.51..-411.95`) × `Y = [-432.89, -411.51]` (`~21.1 m` overall; original `60 × 120 ft` = `18.29 × 36.58 m` core, East/West L1 enclosed by `M3/M4`, L2 clerestories exposed) | **2F + raised B** | N `+0.54` (`190.18` NAVD) | **Walls/Boxed Eave:** `Z = +9.10 m` (`8.56 m` above N turf). **4-Sided Hip Roof (`26.3°`, RMSE `0.047 m`):** Eave tips `X = [-287.12, -247.50]`, `Y = [-434.38, -410.85]` at `Z = +8.95 m` (`~0.9–1.4 m` overhang); E–W ridge from `(-276.0, -423.13)` to `(-256.8, -423.13)` at **`Z = +14.87 m`**. **Twin South Roof Monitors:** West `X=[-273.76,-269.90], Y=[-429.82,-426.43]`, East `X=[-264.26,-260.31], Y=[-429.61,-426.68]`, flat tops **`Z = +13.28 m`** (`+13.70 m` vents). |
| **`M2`** | **1913 Creamery Pavilion & Neck** (R. P. Daggett & Co.) | **Pavilion:** `E24–E27`, `X = [-279.04, -256.35]` (`22.67 m`), `Y = [-451.02, -438.63]` (`12.20 m`). **Connecting Neck:** `X = [-279.0, -262.3]`, `Y = [-438.63, -432.89]` (`5.74 m` N–S; includes small West courtyard jogs `E28–E33`). | **1F + B** | S `+0.13` (`189.76` NAVD) | **Cross-Hipped T-Roof (`25.6°`, RMSE `0.06 m`):** Perimeter eaves (`~0.45 m` overhang) at **`Z = +4.15 m`**; main E–W hipped bar peaks along `Y = -446.8 m`, `X = [-270.0, -265.5]` at **`Z = +8.86 m`**; N–S cross-hip stem (`X = [-271.2, -263.8]`, ridge `X = -267.5 m` at `Z = +5.44..+8.86 m`) runs north into `M1` south wall; flat side decks on neck at **`Z = +4.88 m`**. |
| **`M3`** | **1950 Northeast Wing** (Kuhne-Simmons) | `E10–E21`: North lobe `E10–E12` (`X = [-249.12, -233.79]`, `15.26 m` W, `Y_max = -403.82`); East step `E13–E15` (`X_max = -229.44`, `18.93 m` N–S); South lobe `E16–E20` (`X = [-249.61, -234.24]`, `15.35 m` W, `Y_min = -441.27`); inner return `E21` (`Y = -433.12`). | **1F + B** | E `+0.19` (`189.82` NAVD) | **Flat White-TPO Roof Deck:** **`Z = +5.08 m`** (`593–1,492` LiDAR pts, matches GIS `R = 16.4 ft = 5.00 m`!). **Perimeter Parapet Coping:** **`Z = +6.00 m`** (`0.92 m` high parapet wall, `~0.42 m` thick). **Mechanical Penthouse:** `X = [-242.83, -239.16]`, `Y = [-436.12, -431.91]`, **`Z = +7.73 m`** (+ 7 smaller exhaust fans `+5.8–6.2 m`). |
| **`M4`** | **1950 Northwest Wing** (Kuhne-Simmons) | `E04–E08` + `E34`: North lobe `E06–E08` (`X = [-301.00, -285.60]`, `15.31 m` W, `Y_max = -403.03`); West step `E04–E05` (`X_min = -305.77`, `18.44 m` N–S to `Y = -430.61`); South inner courtyard connector `Y = [-439.35, -430.61]`, `X = [-300.2, -282.5]` (`E31–E34`). | **1F + B** | W `-0.06` (`189.57` NAVD) | **Stepped Flat White-TPO Roof:** Main North/West deck (`Y > -430.5 m`) at **`Z = +5.58–5.62 m`**, parapet coping at **`Z = +6.00 m`**; steps down across an E–W curb at `Y = -430.5 m` to **`Z = +5.07 m`** (`parapet +5.45 m`) over the `SMTH7` courtyard connector; 3 inline roof vents along `X = -296.2 m` (`+6.1 m`). |
| **`M5`** | **1972 Southwest Food Sciences Wing** (Scholer Corp.) | Main 2F bar: `X = [-307.25, -286.07]` (`~21.1 m` W), `Y = [-479.68, -439.35]` (`E35, E39, E40, E44, E45`), plus NW L-overlap `E00–E03` (`X = [-307.76, -300.2]`, `Y = [-440.58, -430.64]`). Projections: **South Vestibule `E41–E43`** (`3.47 × 4.90 m` to `Y = -484.48`); **East Dock/Canopy `E36–E38`** (`2.08 × 5.49 m` to `X = -284.07`). | **2F** (+ 1F addenda) | W `-0.06`, S `-0.11`, E `+0.15` | **Main 2F Flat White-TPO Deck:** **`Z = +6.62 m`** (`+6.72 m` on NW overlap; `3,856` LiDAR pts). **Perimeter Parapet Coping:** **`Z = +7.08–7.15 m`**. **Central Exhaust Spine:** ~11 fume-hood stacks along `X ≈ -297.0 m`, `Y = -474..-446 m` (`Z = +7.8` to `+9.77 m`). **1F South Vestibule (`E41–E43`):** flat roof **`Z = +4.16 m`** (`parapet +4.45 m`). **1F East Projection (`E36–E38`):** flat roof **`Z = +4.07 m`**. |

### 3.2 Fitted 3D LiDAR Roof Plane Equations (`Measured — S03`)
All coordinates `(x, y)` in campus meters, `Z` in meters above `Z = 0.000 m` (`189.635 m` NAVD88):
- **`M1` North Hip Slope:** `Z = -0.0070*x - 0.4935*y - 195.819` (`slope = 26.27°`, `951` inliers, `RMSE = 0.049 m`)
- **`M1` South Hip Slope:** `Z = +0.0072*x + 0.4951*y + 226.281` (`slope = 26.34°`, `449` inliers, `RMSE = 0.045 m`)
- **`M1` West Hip Triangle:** `Z = +0.4873*x - 0.0069*y + 146.413` (`slope = 25.98°`, `446` inliers, `RMSE = 0.049 m`)
- **`M1` East Hip Triangle:** `Z = -0.4880*x + 0.0049*y - 108.970` (`slope = 26.01°`, `347` inliers, `RMSE = 0.078 m`)
- **`M2` Creamery Cross-Hip Slopes:** Symmetrical **`25.6°`** (`~6:12`) hip planes from perimeter eave `Z = +4.15 m` (`X = -279.5, -255.9`, `Y = -451.5, -438.2`) to E–W ridge `Z = +8.86 m` at `Y = -446.8 m`, intersected on the north by a **`25.6°`** N–S gable/hip stem centered at `X = -267.5 m` (`width ~7.4 m`).

### 3.3 Calibrated Vertical Elevation Schedule on `M1` & `M3/M4` (`Measured + Photo-Calibrated — S03, S04, S06, S16`)
Calibrated from `S06` (`0.03721 m/px` unforeshortened NE corner corner-line from North grade `Z = +0.54 m` to North eave `Z = +9.10 m`), cross-checked against `S04` brick-course counts (`1 course ≈ 0.067 m`) and Purdue GIS `F02 = 12.9 ft` (`3.932 m` floor-to-floor):

| Architectural Datum | Height above North Lawn (`+0.54 m`) | Model `Z` above `Z = 0.000 m` (`g_ref`) | Basis & Notes |
|---|:---:|:---:|---|
| Global model ground / lower walk grade | `-0.54 m` | **`0.00 m`** | `189.635 m` NAVD88 (`sp_render` base plane; **no geometry below `Z = 0.00 m`**) |
| North lawn / forecourt approach grade | `0.00 m` | **`+0.54 m`** | Measured `S03` LiDAR median (`n = 3,333`, `190.18 m` NAVD88) |
| Top of Bedford limestone base plinth (`M1, M3, M4`) | `+0.45 m` | **`+0.99 m`** | Photo-calibrated `S04, S05, S06`; matches 1913 basement window heads on exposed plinths (`S10`) |
| Bottom of Daggett tripartite L1 sill belt (`M1`) | `+0.82 m` | **`+1.36 m`** | `6` brick courses (`0.37 m`) above limestone plinth (`S04`) |
| **L1 Window Sill** (top of Daggett belt / `M3, M4` sill band) | **`+1.19 m`** | **`+1.73 m`** | Continuous across `M1`, `M3`, and `M4` (`S04, S05`) |
| `M1` L1 Window Transom Bar (bottom of upper spandrel) | `+2.93 m` | **`+3.47 m`** | `4-pane` vision sash height `1.74 m` below transom (`S04`) |
| **L1 Window Head** (`M1` soldier lintel; `M3, M4` head) | **`+3.61 m`** | **`+4.15 m`** | Total L1 opening height `2.42 m` (`M1`) to `2.50 m` (`M3/M4`); also `M2` eave & `M5` 1F vestibule roof! |
| `M1` North Portal Cornice Top / L2 Tripartite Sill | `+4.35 m` | **`+4.89 m`** | Steps below standard L2 sill so `SMITH HALL` frieze sits between L1 head & L2 (`S04, S06`) |
| **`M3` NE Wing Flat Roof Deck / `M4` NW Wing Flat Deck** | `+4.54 / +5.04 m` | **`+5.08 / +5.58 m`** | Measured `S03` LiDAR + GIS `R = 16.4 ft (5.00 m)` |
| **`M1` L2 Window Sill** (`3.87–3.93 m` above L1 sill) | **`+5.06 m`** | **`+5.60 m`** | Matches GIS `F02 = 12.9 ft (3.93 m)` within `0.06 m`! |
| **`M3` & `M4` Parapet Coping Top** | **`+5.46 m`** | **`+6.00 m`** | Measured `S03` LiDAR (`+6.00 m`); grazes base of `M1` East/West L2 clerestories (`S05`) |
| **`M5` 1972 SW Wing 2F Flat Roof / Parapet Coping** | `+6.08 / +6.58 m` | **`+6.62 / +7.12 m`** | Measured `S03` LiDAR (`3,856` deck pts, `245` parapet pts) |
| **`M1` L2 Window Head / Pilaster Frieze Bottom** | **`+7.59 m`** | **`+8.13 m`** | `M1` L2 masonry opening height `~2.35–2.50 m` (`S04, S06`) |
| `M1` Limestone Pilaster Capital Top | `+8.11 m` | **`+8.65 m`** | Stepped stone capital blocks + vertical brick frieze (`S04, S06`) |
| **`M1` Boxed Eave Soffit / Gutter Line** | **`+8.56 m`** | **`+9.10 m`** | Measured `S03` LiDAR eave plane (`+8.95 m` at outer drip edge) |
| **`M1` Main Hip Roof Ridge (`Y = -423.13 m`)** | **`+14.33 m`** | **`+14.87 m`** | Measured `S03` LiDAR plane intersection (`max return +14.81 m`) |

---

## 4. Per-Face & Per-Floor Opening Schedules (`M1`–`M5`)

### 4.1 `M1` — 1913 Main Block (`X = [-285.62, -249.24] m`, `Y = [-432.89, -411.51] m`)
1. **North Principal Facade (`E09`, `L = 36.380 m`, East `v10 = (-249.243, -411.947)` → West `v09 = (-285.620, -411.509)`) — `Verified (S04, S05, S06, S08)`:**
   - **11-bay symmetrical composition (`2 + 3 + [Portal] + 3 + 2`)**, organized by 6 shallow brick pilasters (`+0.07 m` projection): wide East/West corner pilasters (`~0.95 m` wide), intermediate downspout pilasters (`~0.65 m` wide, carrying black rainwater pipes), and portal-flanking pilasters (`~0.65 m` wide).
   - **Bay centers along `E09` measured westward from East re-entrant corner `v10` (`u = 0` at `v10`, `u = 36.38 m` at `v09`):**
     - **Outer East Group (`2 bays`):** `Bay N-E1` (`u = 2.25 m`), `Bay N-E2` (`u = 5.20 m`) → **Downspout Pilaster** (`u = 7.05 m`).
     - **Inner East Group (`3 bays`):** `Bay N-E3` (`u = 8.90 m`), `Bay N-E4` (`u = 11.85 m`), `Bay N-E5` (`u = 14.80 m`) → **East Portal Pilaster** (`u = 16.35 m`).
     - **Central Portal Bay (`Bay N-C6`, `u = 18.19 m`, campus `X = -267.43 m`, `SMTH2`):**
       - **Level 1:** Classical Indiana limestone entrance surround (`outer width = 3.25 m`, `height to cornice top = 4.35 m` above North grade / `Z = +4.89 m`), deeply recessed open brick-lined vestibule (`~1.70 m` deep × `2.15 m` clear opening width) containing dark olive-bronze double automatic glass doors + transom. Modern vertical lantern sconce on West Portal Pilaster (`u = 20.03 m`, `Z = +2.65 m`).
       - **Level 2:** Wide **tripartite (`1 : 2 : 1`) stairwell/hall window** (`width = 2.85 m`, `Z = +4.89..+8.13 m`), divided by two heavy dark-bronze mullions into narrow flanking sidelights (`~0.62 m` each, 1×2 panes) and a wide center sash (`~1.45 m`, 2×2 panes) (`S04, S05, S06`).
     - **Inner West Group (`3 bays`):** `Bay N-W7` (`u = 21.58 m`), `Bay N-W8` (`u = 24.53 m`), `Bay N-W9` (`u = 27.48 m`) → **West Downspout Pilaster** (`u = 29.33 m`).
     - **Outer West Group (`2 bays`):** `Bay N-W10` (`u = 31.18 m`), `Bay N-W11` (`u = 34.13 m`).
   - **Standard Window Geometry (`N-E1..E5`, `N-W7..W11`):**
     - **Level 1 (`10` windows):** Masonry opening **`1.55 m` W × `2.42 m` H** (`Z = +1.73..+4.15 m`), recessed `0.14 m` into brick wall, flat brick soldier lintel (`0.22 m` H), projecting limestone sill (`0.10 m` H, `+0.06 m` proud). Frame: dark olive-bronze aluminum; upper `0.68 m` (`Z = +3.47..+4.15 m`) is a recessed solid dark-bronze metal spandrel panel above a bold transom bar; lower `1.74 m` (`Z = +1.73..+3.47 m`) is a **2-wide × 2-high (`4-pane`)** vision unit (`S04`).
     - **Level 2 (`10` windows):** Masonry opening **`1.55 m` W × `2.38 m` H** (`Z = +5.60..+7.98 m`), projecting individual limestone sill (`0.10 m` H), dark olive-bronze **2-wide × 2-high (`4-pane`)** sash + shallow upper transom/spandrel rail (`S04`).
     - **Basement Plinth Windows:** None exposed above the raised North turf/mulch berm (`Z_grade = +0.54 m`, `S04`).

2. **East & West Upper Clerestory Elevations (`X = -249.24 m` and `X = -285.62 m`, `Y = [-432.89, -411.51] m`) — `Verified (S05, S06, S07, S10)`:**
   - L1 of both original `60 ft` side walls is enclosed inside the 1950 `M3`/`M4` wings (`Z <= +6.00 m`).
   - **Level 2 (`6` clerestory bays on East, `6` clerestory bays on West):** Symmetrical **`3 + 3` bay rhythm** separated by a central pilaster strip at mid-depth (`Y = -422.2 m`): North group at `Y ≈ -414.2, -417.0, -419.8 m`; South group at `Y ≈ -424.6, -427.4, -430.2 m`. Because `M3/M4` parapets reach `Z = +6.00 m`, the exposed clerestory openings span **`Z = +6.05..+8.13 m`** (`1.55 m` W × `~2.08 m` exposed H, 2×2 dark-bronze sash, `S05`), crowned by corner and center limestone pilaster capitals under the `Z = +9.10 m` boxed eave.

3. **South Elevation of `M1` (`Y = -432.89 m`, `X = [-285.62, -249.24] m`) — `Partially Verified / Estimated (S01, S15)`:**
   - **Level 2:** Exposed across the full `36.38 m` width above the connecting neck (`Z = +4.88..+5.44 m`), replicating `M1`'s **11-bay (`2 + 3 + 1 + 3 + 2`)** dark-bronze window rhythm (`S15` confirms continuous sunlit L2 window row).
   - **Level 1:** Exposed only in the East courtyard gap (`E21`, `X = [-262.27, -249.49]`, `12.78 m` W → **4 standard `M1` L1 windows**) and narrow West courtyard notch (`X ≈ [-285.6, -279.0]` → **1–2 standard L1 windows**), where `M2`'s connecting neck does not cover `M1`.

---

### 4.2 `M2` — 1913 Creamery Wing & Connecting Neck (`E24–E27`, `X = [-279.04, -256.35] m`, `Y = [-451.02, -432.89] m`)
- **South Facade (`E26`, `L = 22.668 m`, East `v26` → West `v27`, `Y = -450.9 m`) — `Partially Verified (S01, S15, S16: SMTH6)`:**
  - **Center Accessible Entrance (`SMTH6` at `X = -267.63 m`):** Double dark-bronze/aluminum glass entrance doors (`~1.85 m` W × `2.25 m` H, threshold `Z ≈ +0.75 m`) fronted by an exterior concrete landing (`X = [-269.0, -266.2]`, `Y = [-453.2, -450.9]`), east concrete steps, and a **westward-sloping concrete ADA ramp** (`X = [-273.0, -269.0]`, `Y = [-452.8, -451.0]`, pipe handrails, `S01`).
  - **Flanking L1 Windows (`S15`):** Symmetrical **3 bays East + Entry + 3 bays West** (`~2.8 m` spacing; `1.45 m` W × `2.10 m` H, `Z = +1.65..+3.75 m`, limestone sills, flat brick heads under the `Z = +4.15 m` overhanging hipped eave).
- **East Facade (`E25`, `L = 12.192 m`, `X = -256.36 m`) & West Facade (`E27`, `L = 12.207 m`, `X = -279.02 m`) — `Historic + Estimated (S06, S09, S10)`:**
  - **4 evenly spaced L1 bays** (`~2.75 m` spacing, `1.45 × 2.10 m`, `Z = +1.65..+3.75 m`) per side; historic East central creamery triple-window monitor (`S10`) was simplified under the modern continuous `25.6°` hip slope (`S01, S03`).
- **West Courtyard Accessible Entrance (`SMTH7` on `E29–E33`, `X = -281.23 m, Y = -438.14 m`) — `Verified Location (S16)`:**
  - Recessed single/double accessible aluminum-glass door at grade (`Z = +0.15 m`) in the inner courtyard corner between `M2` and `M5`.

---

### 4.3 `M3` (1950 NE Wing) & `M4` (1950 NW Wing) — Symmetrical 1-Story Flat-Roofed Additions (`S01, S04, S05, S12, S16`)
- **Shared 1950 Window Type (`S04` left edge, `S05`):** Masonry opening **`1.60 m` W × `2.42 m` H** (`Z = +1.73..+4.15 m`), recessed `0.12 m` in red brick above a continuous `0.10 m` Indiana limestone sill band (`Z = +1.63..+1.73 m`) and limestone base plinth (`Z = 0.00..+0.99 m`). Modernized frame: **upper `0.95 m` (`Z = +3.20..+4.15 m`) smooth light-grey/off-white insulated metal spandrel panel** + **lower `1.47 m` (`Z = +1.73..+3.20 m`) dark-bronze vision sash with mid-height horizontal muntin** (`S04`).
- **`M3` North Facade (`E11`, `L = 15.256 m`) & `M4` North Facade (`E07`, `L = 15.312 m`) — `Verified (S05, S12)`:**
  - **5 evenly spaced L1 window bays** on each (`3.05 m = 10.0 ft` module; bay centers `1.53, 4.58, 7.63, 10.68, 13.73 m` from corner).
- **`M3` West Return (`E10`, `L = 8.124 m`) & `M4` East Return (`E08`, `L = 8.205 m`) — `Verified (S04, S05)`:**
  - **2 L1 window bays** each (`centers ~2.3 m and ~5.7 m` from North corner; southern bay of `E10` is directly photographed in `S04`).
- **`M3` East Facades (`E12` `9.21 m`, `E14` `18.93 m`, `E16–E17` `9.09 m`) & `M4` West Facade (`E04` `18.44 m`, `E06` `9.15 m`) — `Partially Verified (S12, S16)`:**
  - `E12`: **2 L1 bays** + secondary pedestrian entry at `E12/E13` corner (`OSM 3066644658: [-233.79, -412.07]`).
  - `E14` (`18.93 m`) & `E04` (`18.44 m`): **6 evenly spaced L1 window bays** (`3.05 m` module, confirmed along `E14` in `S12`).
  - `E06` (`9.15 m`) & `E16–E17` (`9.09 m`): **2 L1 window bays** each; `E05` (`4.63 m`), `E13` (`4.35 m`), `E15` (`4.56 m`) corner steps are solid brick piers (`1` optional narrow bay or blank brick, `S12` shows solid corner piers).
- **`M3` South Facade (`E18`, `L = 15.345 m`, `Y = -441.2 m`) — `Partially Verified (S01, S16)`:**
  - East half (`X = -243.2 m`, `OSM 3066644656`): **SE pedestrian entrance** with exterior concrete landing/steps (`Z = +0.19..+0.85 m`) + 1–2 L1 windows.
  - West half (`X = [-249.2, -244.5]`): **service/basement delivery zone** (`S01` shows concrete retaining apron along wall; keep base at `Z >= 0.00 m` per `sp_render` rule).

---

### 4.4 `M5` — 1972 Southwest 2-Story Food Sciences Wing (`Scholer Corp.`, `S01, S03, S12, S15`)
- **Vertical Organization (`Z = 0.00..+7.12 m`):** Limestone/precast base (`Z = 0.00..+0.45 m`), **Level 1 windows** (`Z = +1.05..+2.85 m`, `1.80 m` H), brick spandrel (`Z = +2.85..+4.15 m`), **Level 2 windows** (`Z = +4.15..+5.95 m`, `1.80 m` H), brick frieze + limestone/precast parapet coping (`Z = +6.75..+7.12 m`).
- **East Service Drive Facade (`E35` `20.14 m` + `E36–E38` 1F Dock Projection `5.49 m` + `E39` `14.70 m`) — `Partially Verified (S01, S15)`:**
  - `E35` (`20.14 m`): **5 bays** (`~3.65 m` module, dark-bronze `1.50 × 1.80 m` 2-pane lab windows on L1 & L2, `S15`).
  - `E36–E38` (`Y = [-464.97, -459.48]`, projecting `2.08 m` east to `X = -284.07`, flat roof `Z = +4.07 m`): **1-story service/receiving dock vestibule** with double metal/overhead service doors on South/East and L2 windows continuing on the main wall above `Z = +4.15 m` (`S01` shows box truck staged at dock).
  - `E39` (`14.70 m`): **3–4 bays** on L1 & L2 (`~3.65 m` module, `S15`).
- **South Facade (`E40` `8.72 m` + `E41–E43` 1F South Vestibule `3.47 × 4.90 m` + `E44` `8.93 m`) — `Partially Verified (S01, S15)`:**
  - Flanking brick walls `E40` & `E44`: **2 bays** each on L1 & L2 (`1.50 × 1.80 m`), centered on each `~8.8 m` wing (`S01, S15`).
  - **1-Story South Entrance Vestibule (`E41–E43`, `X = [-298.46, -294.90]`, `Y = [-484.48, -479.57]`, `Z = +4.16 m` roof):** Red-brick stair/exit vestibule with centered South double aluminum-glass doors on `E42` (`3.47 m` W) opening onto a concrete sidewalk (`S01`).
- **West Mall Facade (`E45` `38.79 m` + `E01–E02` `9.94 m`) — `Estimated from Scholer Module (Gap G1)`:**
  - Regular **10-bay Scholer laboratory grid** along `E45` (`3.65 m` spacing, `1.50 × 1.80 m` dark-bronze 2-pane windows on L1 & L2; solid corner bays near `v45`/`v00` stairwell), plus **2 bays** on L1 & L2 along `E01–E02`.

---

## 5. Signature Architectural Details, Profiles & Depths (`S04, S05, S06`)

1. **R. P. Daggett Tripartite L1 Sill Belt (`M1` — `S04`):**
   - Total height `0.37 m` (`Z = +1.36..+1.73 m`):
     - Lower continuous smooth Indiana limestone stringcourse: `0.08 m` H, `+0.03 m` proud of brick wall.
     - Middle vertical red-brick **soldier course** band: `0.19 m` H, flush with brick wall, interrupted under each L1 window by the sill block.
     - Upper continuous Indiana limestone stringcourse / window sill course: `0.10 m` H, `+0.03 m` proud on piers and stepping out to `+0.07 m` proud with drip kerf beneath each window opening.
2. **North Classical `SMITH HALL` Entrance Portal & Brick Forecourt (`SMTH2` on `E09` — `S04`):**
   - **Forecourt Terrace (`X = [-270.3, -264.6]`, `Y = [-414.9, -411.7]`):** Concrete deck at `Z = +0.62 m` (accessible flush/gentle ramp entry from Y-walk on west/center), enclosed along North and East/West returns by **low red-brick cheek walls** (`0.32 m` thick, rising to `Z = +1.38 m`) capped by overhanging **`0.10 m` thick bush-hammered Indiana limestone coping slabs** (`0.38 m` W, `Z = +1.38..+1.48 m`). Free-standing monolithic limestone bench (`~2.0 × 0.50 × 0.45 m`) sits on mulch just north of the west cheek wall (`S04`).
   - **Limestone Portal Surround:** Outer width `3.25 m`, projecting `+0.16 m` proud of `E09`. Two stepped flat limestone jamb pilasters (`0.48 m` W each) support a `0.74 m` tall entablature (`Z = +4.15..+4.89 m`): moulded lower architrave (`0.12 m`), recessed frieze panel (`0.38 m` H) inscribed **`SMITH HALL`** in centered V-cut Roman serif capitals (`letter height ~0.18 m`), and a stepped classical **cornice hood** (`0.24 m` H, projecting `+0.32 m` proud of wall) serving directly as the sill of the L2 tripartite window (`S04`).
   - **Deep Vestibule Reveal:** Open outer portal leads into a **`1.70 m` deep brick-lined exterior vestibule** (running-bond red brick side walls visible in `S04`) before the recessed dark-bronze aluminum double automatic doors +glazed transom.
3. **`M1` Pilaster Capitals, Frieze & Boxed Eave (`S04, S06`):**
   - Shallow brick pilasters (`+0.07 m` projection) rise from `Z = +1.73 m` to `Z = +8.65 m`. At `Z = +8.13..+8.65 m`, each pilaster carries a **3-part stone/brick capital**: `0.09 m` lower limestone necking band + `0.24 m` vertical brick soldier frieze + `0.19 m` stepped upper limestone capital block.
   - Above `Z = +8.65 m`, a dark olive-brown/painted fascia (`0.45 m` H) meets the **horizontal boxed eave soffit** (`Z = +9.10 m`, overhanging **`1.05 m`** beyond wall faces on all 4 sides of `M1`) with perimeter box gutter and round dark metal downspouts at the `2|3` North bay breaks and `3|3` East/West midpoints.
4. **1950 Wing Double-Band Limestone Parapet Fascia (`M3, M4` — `S05`):**
   - Near top of `Z = +6.00 m` brick parapet: two parallel `0.10 m` Indiana limestone belt courses separated by `2` brick courses (`Z = +5.35..+5.70 m`), topped by `3` brick courses and a `0.08 m` dark bronze/grey sheet-metal parapet coping cap (`Z = +5.92..+6.00 m`).

---

## 6. Facade-Specific Material & Color Map (`S01, S02, S04`)

Photographic color references below are **uncalibrated daylight visual estimates** (cross-checked across sunlit vs. shaded areas in `S04` and sunlit nadir orthophotos `S01, S02`), never claimed as spectrophotometric measurements:

| Element / Zone | Material & Bond / Surface Scale | Neutral Daylight Estimate (Linear / sRGB Guide) | Supporting Sources |
|---|---|---|---|
| **Primary Brick Walls (`M1–M5`)** | Wire-cut / pressed red-brown clay brick (`~203 × 57 mm` face, `~10–12 mm` recessed **bright cream-white lime mortar joints** creating strong micro-contrast; `15 courses ≈ 1.00 m`) | Brick faces: warm russet/terracotta red-brown (`sRGB #8B3E2F`–`#A14B39`, roughness `~0.82`); Mortar: warm cream (`sRGB #DDD6C7`, roughness `~0.90`). Note: `M3/M4/M5` brick matches `M1` tone closely (`S01, S04`). | `S04` (sun & shade), `S01` (S walls) |
| **Trim, Plinths, Sill Belts & `SMITH HALL` Portal** | Smooth-planed **Bedford Indiana limestone** (bush-hammered top/cheek-wall copings) | Pale warm buff-grey (`sRGB #D6CFC2` sunlit, `#BEB7AA` shade; roughness `~0.72`) | `S04, S05, S13` |
| **Window Frames, Mullions & `M1` L1 Spandrels** | Anodized **dark olive-bronze** extruded aluminum (`mullion width ~0.055 m`, perimeter frame `~0.075 m`) | Deep olive-umber bronze (`sRGB #3B392E`–`#464336`, roughness `~0.42`, metallic `~0.35`) | `S04` |
| **`M3 / M4` 1950 Wing Upper Window Spandrels** | Smooth insulated painted aluminum/enamel spandrel panel (upper `~40%` of L1 opening) | Cool light off-white / pale silver-grey (`sRGB #DCE0E2`, roughness `~0.45`) | `S04` (far left `E10`) |
| **Window Glazing** | Clear/lightly tinted insulated double glazing (faintly reflective, showing interior ceiling/blinds rather than black voids) | Dark neutral-greenish glass (`sRGB #1F2826`, roughness `~0.08`, IOR `1.52`, partial transmission/backing) | `S04` |
| **`M1` 1913 Main Hip Roof (`26.3°`)** | Terracotta-salmon architectural metal / tile-profile roofing (replaces 1913 clay tile in matching hue); **twin south monitors** in matte dark charcoal (`sRGB #3A3B3C`) | Warm muted terracotta-salmon (`sRGB #AC6E54` sunlit S slope, `#7D5242` shaded N slope; roughness `~0.62`) | `S01, S02, S09` |
| **`M2` 1913 Creamery Cross-Hip Roof (`25.6°`)** | Weathered charcoal-brown architectural asphalt shingle / standing-seam | Dark warm slate-brown (`sRGB #58524D` sunlit, `#423E3B` N slope; roughness `~0.78`) | `S01, S02` |
| **`M3, M4, M5` Flat Roof Decks** | Single-ply **light grey-white TPO/PVC membrane** with galvanized/aluminium rooftop exhaust housings | Light weathered off-white (`sRGB #D2D3D0`, roughness `~0.75`); mechanical housings medium grey (`sRGB #8E9294`) | `S01, S02` |

---

## 7. Second-Pass Interior Layout Cross-Reference & Glazing Coordination (`interior_layout.md`)

Full second-pass interior evidence (`S17`–`S26`) is documented in **[interior_layout.md](interior_layout.md)**:
- **Current Baseline Asset Interior Status:** `none` — `modular/buildings/massing_smith_hall_4c2018f.blend` contains a single hollow exterior shell object (`'Smith Hall'`) with zero interior floors, rooms, stairs, or backing planes.
- **Authoritative Interior Evidence Added (`2026-12-09`):**
  - **Official Purdue `FIRST FLOOR PLAN` (`Sheet 2 of 3`, `1/16" = 1'-0"`, `S17/S17b`, registered to GIS `FID 249` with `RMSE = 0.68 m`)**, **Purdue Registrar `SMTH 108` Seating Chart (`S18`: `205` stations across `15` tiered rows `A–O`)**, **1951 LOC Sanborn `Sheet 65` (`S19`)**, **2026 OEP BEP (`S16` + contemporary leaf-off North photo `S20` & South Creamery photo `S21`)**, and **contemporary Entomology interior photos (`S23` Student Success Studio, `S24` Teaching Lab, `S25` `PERC B22`, plus `S26` 1950s Creamery)**. *(Note: Flickr `english106/4357601664` was verified via its Flickr metadata tags `mccutcheon + tunnel` and photographer surname `smith` to be a residence-hall tunnel, not Smith Hall, and is excluded.)*
  - **Key Exterior–Interior Reconciliations (`S16, S17, S21`):** (1) `S21` (`south_entrance.jpg`) directly photographs `M2` South wall `E26`, showing `SMTH6` flush at grade between yellow bollards, brick-infilled side bays, and an olive-green exterior steel stair ascending W-to-E to an upper gable loft door (`threshold Z ≈ +4.0 m`); (2) `S16` BEP + `S17` prove `M5` (`1972 SW Wing`, `+6.62 m` roof) consists of **West Basement (`B70–B83`) + a single high-bay First Floor (`170–183`)** (`elevator 1E02 goes only between 1F and West Basement`), while occupied **Second Floor (`200s`, incl. `SMTH 202 & 208`) exists solely inside `M1` (`FFL_2 = +4.85 m`, ceiling `+8.25 m`)**.

---

## 8. Explicit Gap & Conflict Register

| Gap ID | Affected Face / Feature | Why Unresolved & Sources Exhausted | Modeling Impact & Conservative Default |
|---|---|---|---|
| **`G1`** | **`M5` (1972 SW Wing) West Facade (`E45`, `38.79 m`) & NW Overlap (`E01–E02`)** | Screened by tree canopy in `S01/S02` and faces away from `S12` (NNE) and `S15` (South); zero public photos on Wikimedia Commons, Flickr, Purdue News/Events, or e-Archives show the Lilly–Smith green mall from ground level. | **Medium (opening count/rhythm on West view).** Apply the verified 1972 Scholer Corp. laboratory module seen on `M5`'s East/South walls in `S15` (`2 stories`, `3.65 m` bay spacing → `10 bays` on `E45`, `1.50 × 1.80 m` dark-bronze 2-pane lab windows with brick spandrels and `Z = +7.12 m` limestone-coped parapet). Label as an **architectural-continuity estimate**. |
| **`G2`** | **Close Mullion & Door Details on South/East Rear Elevations (`M5` `E35–E44`, `M2` `SMTH6` on `E26`, `M3` `E18`)** | Overall 1F/2F massing, window rows, `E41–E43` South vestibule, `E36–E38` East dock projection, `SMTH6` ADA ramp/landing, and `E18` SE entrance/ramp are verified in `S01, S03, S15, S16`, but `S15` (`1978` distant aerial) cannot resolve fine door transoms or modern replacement muntins. | **Low–Medium.** Use `S01/S03` exact footprints and heights (`+4.16 m` vestibule, `+4.07 m` dock, `SMTH6` ramp), pair double dark-bronze aluminum entrance doors at `SMTH6`, `SMTH7`, `E42`, and `E18`, and match `M1/M3` dark-bronze sash profiles on `M2/M3` and 2-pane Scholer aluminum lab sashes on `M5`. |
| **`G3`** | **`M4` (1950 NW Wing) Modern Window Spandrel Color (`E04, E06, E07, E08`)** | `M4` is proven in `S01, S03, S05, S12` to be the symmetrical 1950 twin of `M3`, and `S04` proves `M3` (`E10`) carries light-grey/off-white upper insulated spandrels, but `S04` crops just east of `M4`. | **Low.** Apply the exact `M3` modernized window assembly (`light-grey/off-white upper spandrel + dark-bronze lower vision sash`, `5 bays` on `E07`, `6 bays` on `E04`, `2 bays` on `E06/E08`). |
| **`G4`** | **GIS `Shape__Area = 5884.43 m²` vs. Ring Polygon Area `3404.33 m²` & `Extrution = 26`** | Purdue GIS `FID 249` stores Web-Mercator-inflated `Shape__Area = 5884.43` (`3404.33 / cos²(40.42°)`!) and an undocumented `Extrution = 26` (`26 ft = 7.92 m` average 2.5D extrusion), while `F02 = 12.9` and `R = 16.4` are in feet. | **Resolved (Zero Modeling Ambiguity).** Use the true 46-vertex projected ring (`3,404.33 m²`) for XY walls and **2018 USGS 3DEP QL2 LiDAR (`S03`)** for all roof/parapet/ridge heights rather than GIS `Extrution`. |
