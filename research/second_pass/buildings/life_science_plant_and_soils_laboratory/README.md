# Life Science Plant and Soils Laboratory (`life_science_plant_and_soils_laboratory`) — Second-Pass Exterior Research Dossier

- **Stable Building ID:** `life_science_plant_and_soils_laboratory` (Purdue Abbreviation: **`LSPS`**, Facility # **`1109`**, Code `4000-WADM-1109`)
- **Queue Rank / Owner / Mode:** Rank **106** | Owner: **Rossen** | Mode: **`exterior_only`** (`AGENT_BRIEF.md` §1.6, `SESSION_2026-12-08.md` §C)
- **Official Asset & Collection:** [life_science_plant_and_soils_laboratory.blend](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/modular/buildings/life_science_plant_and_soils_laboratory.blend) (`Asset_life_science_plant_and_soils_laboratory`, Scene `Scene`)
- **Companion Dossier Files:** [coverage_matrix.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/life_science_plant_and_soils_laboratory/coverage_matrix.md) | [viewpoint_log.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/life_science_plant_and_soils_laboratory/viewpoint_log.json) | [discrepancy_checklist.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/life_science_plant_and_soils_laboratory/discrepancy_checklist.md) | [research_report.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/life_science_plant_and_soils_laboratory/research_report.md)
- **Source Package (`S01`–`S15`, `D01`–`D06`):** [reference_index.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/life_science_plant_and_soils_laboratory/second_pass/reference_index.json) & `audit/life_science_plant_and_soils_laboratory/second_pass/sources/`

---

## 1. Identity, Reference Date, Chronology, and Boundaries

### 1.1 Architectural Identity & Multi-Era Chronology (`S01`–`S15`, `D01`–`D06`)
1. **Original Construction (`1950–1958`):** Designed by **Walter Scholer & Associates (Scholer Corporation)** and built by **Kettelhut Construction** (`D01`, `D05`, `D06`) as the dedicated Agronomy / Plant and Soils headhouse-laboratory bar of Purdue's post-war Life Sciences complex (constructed alongside Lilly Hall of Life Sciences to the north, Life Science Ranges `#1–#6` to the south, and the Life Science Animal Building to the southeast). Purdue GIS (`D01`) records `BUILT = 1950-07-01`.
2. **Address & Program Reconciliation (`D01`, `D02`, `D04`):** Three official Purdue addresses refer to this exact 12-vertex building:
   - `150 S Russell Street, West Lafayette, IN 47907-2043` (Purdue GIS `FID 917` / live `FID 916`, `D01`);
   - `177 S Russell Street, West Lafayette, IN 47906` (Purdue Emergency Preparedness `LSPS` Building Emergency Plan, revised `2026-05-05`, `D02`);
   - `915 Mitch Daniels Boulevard, LSPS 116, West Lafayette, IN 47907-2054` (Plant & Pest Diagnostic Laboratory `PPDL` mailing address shared with Lilly Hall, `D04`, verified on the interior door sign in `S01`).
3. **Target Exterior Reference Condition (`2023–2026 Contemporary State`):**
   - **Preserved 1950s Walter Scholer Envelope (`S01`–`S05`, `S15`):** Red-brown 6-course Common bond brick walls, continuous 4-sided buff Indiana limestone window ribbon surrounds (`South` & `North`), 4-sided limestone punched window surrounds & 3-sided exit door portals (`West`, `East`, `North Ramp`), continuous limestone parapet coping (`+8.28 m`), and the 2-story `+5.1°` sloped North Ramp Corridor (`V03–V06`).
   - **Window & Roof Upgrades (`S01`, `S02`, `S07`–`S10`, `S15`):** Original multi-pane steel/wood laboratory sash (`S03`, `S04`, ca. 1958) was replaced prior to 2013 with **clean white painted/anodized aluminum `1-over-1` sash** (plus one white horizontal aluminum mechanical louver in `W1` `F02` on the West wall, `S15`). The original dark built-up gravel main roof (`S03`, `S14`) was re-roofed prior to 2005 in **bright white TPO membrane** (`S02`, `S07`–`S10`), while the sloped North Ramp Corridor roof retains tan/grey aggregate ballast (`S07`, `S08`).
   - **2017–2018 South Connector & Neighbor Transition (`S02`, `S08`, `S10`, `S12`, `S15`):** In `2017–2018`, Purdue demolished western Greenhouse Range `#2` and built the **Ag Alumni Seed Phenotyping Facility (`AAPF`, 160 S Russell St)** immediately southwest of LSPS (`separated by a ~4.0 m gated service alley`). Simultaneously, the historic pitched-glass south greenhouse corridor (`S03`, `S07`) at `V09–V12` was replaced by the current **1-story flat-roofed, windowless dark-charcoal metal-panel South Connector** (`roof Z = +3.95 m`, `S02`, `S08`, `S10`). Model the **post-2018 contemporary connector**, NOT the demolished pre-2017 pitched glass corridor.

### 1.2 Neighbor Separation & Out-of-Footprint Boundary Rules (`D01`, `D06`, `S07`, `S08`, `S12`, `S15`)
- **North (`V04–V05`, `Y = +17.80 m`):** Clean vertical party-wall butt joint where LSPS's 2-story sloped North Ramp Corridor (`+8.96 m` parapet) meets the south brick wall of **Lilly Hall of Life Sciences** (`lilly_hall_e7fc13e`, `FID 581`, `+12.78 m` roof, near `AccessibleEntry LILY15`). Never model Lilly Hall geometry inside LSPS.
- **South & Southwest (`V10–V11`, `Y = -17.80 m`):** Clean vertical butt joint where LSPS's 1-story South Connector meets the headhouse spine of **Life Science Ranges & AAPF** (`massing_life_science_ranges_greenhouse_and_service_building_c96231f`, `FID 915`). **CRITICAL:** First-pass revisions (`D-01` in [discrepancy_checklist.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/life_science_plant_and_soils_laboratory/discrepancy_checklist.md)) mistook a 2019 S Russell St view of AAPF (`S15` bottom-right) for LSPS and pasted grey precast panels and a diagonal glass greenhouse onto LSPS. AAPF (`160 S Russell St`) is a completely separate 2018 building.
- **Out-of-Ring Site Features (Excluded to Preserve `no_footprint_regression` Gate):** Keep structural meshes strictly within the verified 12-vertex GIS footprint (`X = [-30.998, +30.998] m, Y = [-17.804, +17.804] m`). Three small utility enclosures sit outside `FID 917` and are excluded from the building shell:
  1. **East Fenced Chiller/Generator Pad (`S07`, `S08`, `S11`):** `X = [+31.0, +38.2] m, Y = [-11.2, -6.0] m` (`+3.70 m` skid height).
  2. **SW Green Pad-Mount Transformer & Yellow Bollards (`S07`, `S15`):** `X = [-33.5, -31.0] m, Y = [-11.5, -8.5] m`.
  3. **NE Re-Entrant 1-Story Green-Roofed Utility Shed (`S07`, `S08`):** `X = [+0.55, +3.10] m, Y = [+3.63, +10.10] m` tucked east of the North Ramp Corridor.

---

## 2. Exterior Walk-Around & Viewpoint Summary (`VP01`–`VP15`)

Full camera coordinates, bearings, distances, and visibility limits are logged in [viewpoint_log.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/life_science_plant_and_soils_laboratory/viewpoint_log.json):
- **East Close-Up (`VP01` / `S01`, ca. `2021–2024`, `3.9 m` distance):** Frontal eye-level `2700×1857` (`615.2 px/m`) close-up of East Hallway Exit double doors (`E3`), Room 116 window (`E4`), 6-course Common bond brick, Indiana limestone surrounds, bronze clamshell luminaire, and `PPDL Reserved Parking` sign.
- **West, Northwest & North Ramp Eye-Level Walk (`VP13`–`VP15` / `S15`, `2026-03` leaf-off & `2019-08`, `24–38 m` distance):** Three distinct ground stations archived in `origin/master`'s Lilly Hall dossier/audit (`read via git show`). `VP13` (`Lot 47`, `(-49.88, +11.43, 2.5) m`) exposes the **entire West Elevation (`V01–V02`) end-to-end**, the **North Elevation West Half (`V02–V03`)** in leaf-off color, the **North Ramp Corridor West Face (`V03–V04`)**, and the **AAPF boundary separation** to ±3 cm photogrammetric precision.
- **Southwest Contemporary Color Aerial Oblique (`VP02` / `S02`, ca. `2018–2022`, `215 m` distance, `Z=+26 m`):** Establishes current 2-story height relative to 3-story Lilly Hall and AAPF, South `F02` white `1-over-1` ribbon (`S07–S12`), white TPO roof, silver exhaust flues, and the 2018 dark-charcoal 1-story South Connector (`M3`).
- **Southeast Close Two-Point Archival Oblique (`VP03` / `S03`, `pbuildings:793`, ca. `1957–1959`, `32 m` distance, `Z=+14.5 m`):** Unobstructed elevated view proving the complete 12-bay South schedule (`S01–S12` on `F02` = 48 sashes; two 5-bay ribbons on `F01` = 40 sashes), East south column `E1` (`F01`+`F02`), basement areaways, and North Ramp East face (`V05–V06`).
- **Northwest Archival & Contemporary 4K Elevated Context (`VP04` / `S04` ca. `1958`; `VP05`–`VP06` / `S05`–`S06` `2026-12-07`):** Confirm North `F01`/`F02` continuous 4-sided limestone ribbon (`S04`) and current 2026 NW corner brick/coping height (`S05`).
- **High-Resolution Leaf-Off Orthophotos, 3DEP LiDAR & Campus Plans (`VP07`–`VP12` / `S07`–`S14`):** `S07` (`2013` 3-inch IGIO leaf-off ortho at `5.2 cm/px` with slight W->E lean) resolves all 4 North Ramp window bays (`RW1–RW4`), basement areaways, and all rooftop curbs/stacks; `S08`–`S10` (`2005–2023` orthos & Esri `z20`) verify GIS alignment and the 2018 South Connector; `S11` (`2018` 3DEP QL2 LiDAR) locks all roof/parapet/ramp elevations; `S12`–`S14` corroborate site boundaries and East/South massing.

---

## 3. Footprint Decomposition (`FID 917`/`916`) & 2018 3DEP QL2 LiDAR Constraints

### 3.1 Official 12-Vertex GIS Footprint & Local Coordinate Frame (`Measured — D01, S08`)
- **Transform (`modular/AGENTS.md`):** Campus origin `(lat 40.4274, lon -86.9137)`; placement marker `Placement_life_science_plant_and_soils_laboratory` at world `XY = (-426.819, -466.398) m` (`lat 40.4231997, lon -86.9187326`). Local `+X` = East, `+Y` = North, `+Z` = Up (`Z = 0.00 m` at reference perimeter datum `G_REF = 189.60 m` NAVD88).
- **Polygon Area & Rotation:** `1,091.77 m²` (`12` clockwise vertices, zero interior rings); long axis tilted **`-0.80°` clockwise from due East-West** (outward normals: North `0.6°–0.8°`, East `89.7°–90.9°`, South `180.7°–180.9°`, West `270.9°–271.4°`).

| Vertex | Local `X` (m) | Local `Y` (m) | WGS84 Longitude | WGS84 Latitude | Outgoing Edge | Edge Length (m) | Outward Bearing | Mass / Wall Role |
|---|---:|---:|---:|---:|---|---:|---:|---|
| **`V01`** | `-30.998` | `-12.442` | `-86.9190981` | `40.4230877` | `V01 -> V02` | `16.573` | `271.4°` (W) | **`M1` West End Wall** (Lot 47 & West Exit) |
| **`V02`** | `-30.588` | `+4.125` | `-86.9190933` | `40.4232369` | `V02 -> V03` | `27.628` | `0.8°` (N) | **`M1` North Wall — West Half** (NW Court) |
| **`V03`** | `-2.963` | `+3.717` | `-86.9187676` | `40.4232332` | `V03 -> V04` | `14.084` | `271.0°` (W) | **`M2` North Ramp — West Wall** |
| **`V04`** | `-2.721` | `+17.799` | `-86.9187647` | `40.4233600` | `V04 -> V05` | `3.191` | `359.9°` (N) | **`M2` Party Junction w/ Lilly Hall** (`FID 581`) |
| **`V05`** | `+0.470` | `+17.804` | `-86.9187271` | `40.4233601` | `V05 -> V06` | `14.170` | `89.7°` (E) | **`M2` North Ramp — East Wall** |
| **`V06`** | `+0.549` | `+3.634` | `-86.9187261` | `40.4232325` | `V06 -> V07` | `30.450` | `0.6°` (N) | **`M1` North Wall — East Half** (NE Parking) |
| **`V07`** | `+30.998` | `+3.337` | `-86.9183671` | `40.4232298` | `V07 -> V08` | `16.652` | `90.7°` (E) | **`M1` East End Wall** (`PPDL` & East Exit) |
| **`V08`** | `+30.806` | `-13.314` | `-86.9183694` | `40.4230798` | `V08 -> V09` | `30.413` | `180.7°` (S) | **`M1` South Wall — East Half** (N of Range #1) |
| **`V09`** | `+0.395` | `-12.926` | `-86.9187280` | `40.4230833` | `V09 -> V10` | `4.878` | `90.9°` (E) | **`M3` South Connector — East Wall** (`1S`) |
| **`V10`** | `+0.320` | `-17.804` | `-86.9187288` | `40.4230394` | `V10 -> V11` | `4.227` | `180.9°` (S) | **`M3` Party Junction w/ LSR/AAPF** (`FID 915`) |
| **`V11`** | `-3.906` | `-17.739` | `-86.9187787` | `40.4230400` | `V11 -> V12` | `4.878` | `270.9°` (W) | **`M3` South Connector — West Wall** (`1S`) |
| **`V12`** | `-3.831` | `-12.861` | `-86.9187778` | `40.4230839` | `V12 -> V01` | `27.170` | `180.9°` (S) | **`M1` South Wall — West Half** (N of AAPF) |

### 3.2 Decomposition into 3 Structural Masses & 2018 3DEP LiDAR Roof Planes (`Measured — S11, S01, S15`)
- **LiDAR Provenance (`S11`):** Indiana Statewide 3DEP 2018 QL2 COPC tiles `in2018_29951880_12.copc.laz` & `in2018_29951885_12.copc.laz` (acquired `2018-04-20`, horizontal CRS `EPSG:2968` NAD83 HARN Indiana West `ftUS`, vertical datum `NAVD88 Geoid12B ftUS`, converted via `1 ftUS = 1200/3937 m`; `55,104` clipped points in `140×140 m` box; `±0.08 m` vertical precision).
- **Perimeter Ground Grades (Class 2 Bare Earth, `S11`):** West Lot 47 asphalt `p50 = 189.37 m` (West concrete threshold walk `189.49 m`); NW Courtyard `p50 = 189.69 m`; NE Parking Court `p50 = 189.73 m`; East Service Drive `p50 = 189.71 m` (East door apron `189.63 m`). **Adopted Building Datum (`Z = 0.00 m`):** **`G_REF = 189.60 m` NAVD88** (within `±0.13 m` of all perimeter thresholds; GIS `Elevation = 621.4 ft = 189.40 m`).

| Mass ID | Plan Polygon & Dimensions | Story Count | Roof Form & Fitted LiDAR Elevation (`NAVD88` / Local `Z`) | Parapet Coping Top (`Local Z`) |
|---|---|---|---|---|
| **`M1` Main Lab Bar** | `V01–V02–(V03..V06)–V07–V08–(V09..V12)` (`61.81 m × 16.61 m`, `1,026.5 m²`) | **2 stories above grade** (`F01`, `F02`) + unmodeled basement (`D02`) | **Flat white TPO membrane** (`n = 1,206` bare-deck pts: `p50 = 197.26 m` = **`Z = +7.66 m`**, `std = 0.07 m`, 4 shallow drainage sumps at `(-20,-5), (-2,-5), (+6,-5), (+25,-5) m`) | **`Z = +8.28 m`** (`197.87 m` NAVD88; `0.31 m` tall cut limestone cap from `+7.97` to `+8.28 m`) |
| **`M2` North Ramp Corridor** | `V03–V04–V05–V06` (`3.51 m` outer width at S, `3.19 m` at N × `14.13 m` length, `45.9 m²`) | **2-story sloped ramp link** (`+5.1°` / `1:11.2` upward N slope) | **Sloped tan/grey ballasted flat roof** rising linearly with `Y`: `Z_deck(Y) = 7.40 + 0.089 × (Y - 3.68) m` (`+7.40 m` at `Y=+3.7 m` to **`+8.66 m`** at `Y=+17.8 m`) | **`Z_coping(Y) = 7.71 + 0.089 × (Y - 3.68) m`** (`+7.71 m` at LSPS `Y=+3.7 m` -> **`+8.96 m`** at Lilly `Y=+17.8 m`) |
| **`M3` South Connector** | `V09–V10–V11–V12` (`4.23 m` E-W × `4.88 m` N-S, `20.6 m²`) | **1-story enclosed exit link** (rebuilt `2017–2018`) | **Flat light-grey/white membrane roof** (`LiDAR 193.14–194.10 m` NAVD88 -> **`Z = +3.95 m`**), tucked `0.16 m` below `M1`'s `F02` ribbon sill (`+4.11 m`) | **`Z = +4.05 m`** low dark-charcoal sheet-metal edge coping/fascia |

### 3.3 Calibrated Vertical Elevation Schedule on `M1` (`Measured — S01 615.2 px/m + S15 Photogrammetry + S11 LiDAR`)
Cross-calibration between `S01` (`East wall`, `6 courses = 16.0 in = 0.4064 m`, `615.16 px/m`) and `S15` (`West wall Column W4`, `8.38 m / 203.0 px = 0.04128 m/px`) agrees to **±7 mm**:
- **`Z = 0.00 m`:** `F01` Finished Floor Slab & Perimeter Ground Datum (`G_REF = 189.60 m` NAVD88; **strictly enforce `Z_min >= 0.00 m`** so `sp_render.py` never drops ground!).
- **`Z = +0.61 m`:** `F01` Limestone Window Surround Bottom (`9` brick courses above grade).
- **`Z = +0.79 m`:** `F01` Inner Sash Sill (`top of 0.18 m tall limestone sill`).
- **`Z = +1.60 m`:** `F01` White `1-over-1` Sash Horizontal Meeting Rail Center.
- **`Z = +1.97 m`:** `F01` Double Exit Door Clear Opening Head (`top of 0.24 m limestone door lintel = +2.21 m`; clamshell bronze light `+2.45..+2.66 m`).
- **`Z = +2.42 m`:** `F01` Inner Sash Head (`1.63 m` = `24` brick courses sash opening height).
- **`Z = +2.63 m`:** `F01` Limestone Window Surround Top (`top of 0.21 m limestone lintel`; total outer surround height = **`2.02 m`** = `30` brick courses).
- **`Z = +2.63 m` to `+4.11 m`:** Solid Red-Brown Brick Spandrel Band (`1.48 m` = `22` brick courses).
- **`Z = +3.51 m` (`11'-6"`):** **`F02` Finished Floor Slab** (places `F02` sash sill `+0.78 m` above `F02` floor — identical to `F01` — and clears both `F01` window heads and `M3`'s `+3.95 m` connector roof!).
- **`Z = +4.11 m`:** `F02` Limestone Window Surround Bottom (`underside of sill`).
- **`Z = +4.29 m`:** `F02` Inner Sash Sill (`top of 0.18 m limestone sill`).
- **`Z = +5.11 m`:** `F02` White `1-over-1` Sash Horizontal Meeting Rail Center.
- **`Z = +5.92 m`:** `F02` Inner Sash Head (`1.63 m` sash height).
- **`Z = +6.13 m`:** `F02` Limestone Window Surround Top (`2.02 m` outer surround height).
- **`Z = +6.13 m` to `+7.97 m`:** Upper Red-Brown Brick Frieze / Exterior Parapet Wall (`1.84 m` = `27` brick courses; interior flat roof deck sits at **`Z = +7.66 m`**).
- **`Z = +7.97 m` to `+8.28 m`:** Continuous Cut Buff Indiana Limestone Parapet Coping Cap (`0.31 m` tall × `~0.42 m` deep, projecting `0.03–0.04 m` proud of brick face).

### 3.4 Rooftop Mechanical & Curb Inventory on `M1` (`Measured — S07 5.2 cm/px Ortho + S08 + S11 LiDAR + S02 + S15`)
All coordinates `(X, Y)` in local metres on the `Z = +7.66 m` white TPO deck (`heights ΔZ above +7.66 m deck`):
1. **West `2×2` Dark Quad Curb Cluster (`S07`, `S08`, `S11`):** Centered at `X = -27.8 m, Y = -1.6 m` (`3.2 × 3.2 m` overall footprint: four `1.1 × 1.1 m` dark flat curbs + low silver louver cap on NW unit, `ΔZ = +0.45 m`).
2. **East `2×2` Dark Quad Curb Cluster (`S07`, `S08`, `S11`):** Symmetrical counterpart centered at `X = +28.2 m, Y = -2.4 m` (`3.2 × 3.2 m` footprint, `ΔZ = +0.45 m`).
3. **South-Center Rectangular White Shaft/Penthouse Bulkhead (`S03`, `S07`, `S08`, `S11` Cluster 03):** `X = [+0.4, +2.6] m, Y = [-12.0, -9.8] m` (`2.2 × 2.2 m` plan, `ΔZ = +0.96 m` -> top `Z = +8.62 m`), white membrane/painted metal box immediately NE of the South Connector.
4. **Row of 4 Round Spun-Aluminum Mushroom Exhaust Fans (`S07`, `S08`, `S11`):** Aligned N-S at `X = +4.8 m`, `Y = -10.3, -9.2, -8.1, -7.0 m` (`diameter ~0.85 m`, `ΔZ = +0.75 m`).
5. **Laboratory Fume-Hood & Sample-Dryer Exhaust Blower/Stack Units (`S02`, `S07`, `S11`, `S15` — 12 primary units):**
   - **West Dryer/Grinder Group (`4` tall flues, visible above NW parapet in `S15`!):** `(-23.8, -5.1) m` (`tallest stack, ΔZ = +2.96 m -> Z = +10.62 m`), `(-21.6, -2.5) m` (`ΔZ = +1.85 m`), `(-21.4, -4.6) m` (`ΔZ = +1.65 m`), `(-18.6, -7.4) m` (`ΔZ = +1.50 m`), plus smaller vents at `(-19.5, -10.2) m`, `(-17.0, -1.6) m`, `(-10.2, -2.8) m` (`ΔZ = +1.1–1.4 m`).
   - **Central Lab Exhaust Group (`S02`, `S07`, `S11`):** `(-1.4, +0.2) m` (`ΔZ = +1.55 m`), `(-0.8, -6.5) m` (`ΔZ = +1.65 m`), `(+4.4, +0.4) m` (`2.8×1.2 m` twin blower curb, `ΔZ = +1.65 m`), `(+4.2, -3.5) m` (`ΔZ = +1.70 m`), `(+7.8, -6.2) m` (`ΔZ = +1.25 m`), `(+8.4, -3.8) m` (`ΔZ = +1.15 m`), `(+13.8, -6.4) m` (`ΔZ = +0.95 m`), `(+19.2, -6.2) m` (`ΔZ = +0.85 m`), `(+24.8, -2.4) m` (`ΔZ = +1.10 m`).

---

## 4. Per-Face & Per-Floor Opening Schedules (`M1`, `M2`, `M3`)

### 4.1 Walter Scholer `4.75 m` (`15'-7"`) Structural Ribbon Module (`South` & `North` Long Walls — `S02, S03, S04, S15`)
Along the `61.81 m` East-West length of `M1`, Walter Scholer organized the facade into **12 structural bays (`Bays 01..12` from West to East)** at a **`4.750 m` (`15'-7"`) center-to-center pitch**, flanked by **`2.40 m` solid red-brown brick corner piers** at the West (`X = -30.90 to -28.50 m`) and East (`X = +28.50 to +30.90 m`) ends:
- **Within each `4.750 m` bay:** Clear opening width inside the ribbon = **`4.17 m`**, divided into **four (`4`) equal `1-over-1` white aluminum sash units** (`~0.98 m` sash unit width, separated by three `0.08 m` white aluminum/steel vertical mullions), with **`0.58 m` wide red-brown brick structural piers** separating adjacent bays!
- **4-Sided Indiana Limestone "Picture-Frame" Ribbon Surrounds:** Continuous `0.21 m` limestone head lintel (`Z = +2.42..+2.63 m` on `F01`; `Z = +5.92..+6.13 m` on `F02`), continuous `0.18 m` limestone sill (`Z = +0.61..+0.79 m` on `F01`; `Z = +4.11..+4.29 m` on `F02`), closed at both ends of each multi-bay run by **`0.20 m` wide vertical limestone end jambs** (`projecting +0.025 m proud of brick`). **There are NO continuous brick-wrapping stone story bands outside the window ribbons.**

### 4.2 `M1` South Elevation (`V08 -> V09` East Half + `V12 -> V01` West Half; Total `61.81 m`, Outward `180.8°`)
Reproducible order from **West (`V01`, `X = -30.998 m`) -> East (`V08`, `X = +30.806 m`)** (`S02`, `S03` `pbuildings:793`, `S07`, `S08`):

| Bay / Segment (`W -> E`) | Local `X` Span (m) | Floor 1 (`F01`, `Z = +0.61..+2.63 m`) | Floor 2 (`F02`, `Z = +4.11..+6.13 m`) | Grade / Areaway Notes & Sources |
|---|---|---|---|---|
| **SW Corner Brick Pier** | `-31.00 .. -28.60` | Solid red-brown brick (`2.40 m`) | Solid red-brown brick (`2.40 m`) | Clean brick corner arris `V01` (`S03`, `S15`) |
| **Bays `S01`–`S05` (West 5-Bay Run)** | `-28.60 .. -5.43` | **Continuous 5-bay 4-sided limestone ribbon:** `5 × 4 = 20` white `1-over-1` sashes (`4` narrow `0.58 m` brick piers) | Western 5 bays of **12-bay continuous limestone ribbon:** `5 × 4 = 20` white `1-over-1` sashes | Concrete basement light-well areaways (`~1.6 × 0.9 m` curb, top flush w/ grade `Z=0.00..+0.12 m`) at `X ≈ -25.2 m` & `-16.2 m` (`S03`, `S07`); screened from S post-2018 by AAPF |
| **West Connector Pier** | `-5.43 .. -3.83` | Solid red-brown brick pier (`1.60 m`) | Pier + start of **Bay `S06`** | West junction `V12` of 1-story South Connector |
| **Bay `S06` (Connector Span)** | `-3.83 .. +0.40` | **Occupied by `M3` 1-Story South Connector** (`4.23 m` wide, flat roof `Z = +3.95 m`) | **Bay `S06` of 12-bay continuous limestone ribbon:** `1 × 4 = 4` white `1-over-1` sashes running unobstructed above `M3` roof! | `S02` + `S03` + `D02` (central 1st-floor exit to greenhouses) |
| **Bay `S07` (East of Connector)** | `+0.40 .. +5.22` | **Solid red-brown brick wall (`zero F01 windows`!)** | **Bay `S07` of 12-bay continuous limestone ribbon:** `1 × 4 = 4` white `1-over-1` sashes | Proven directly by `S03` (`pbuildings:793`) & `S02`! |
| **Bays `S08`–`S12` (East 5-Bay Run)** | `+5.22 .. +28.40` | **Continuous 5-bay 4-sided limestone ribbon:** `5 × 4 = 20` white `1-over-1` sashes (`4` narrow `0.58 m` brick piers) | Eastern 5 bays (`S08–S12`) of **12-bay continuous limestone ribbon:** `5 × 4 = 20` white `1-over-1` sashes | Small concrete basement vent/well pads at `X ≈ +7.5, +22.2, +26.5 m` (`S03`, `S07`);現代 color verified in `S02` |
| **SE Corner Brick Pier** | `+28.40 .. +30.81` | Solid red-brown brick (`2.40 m`) | Solid red-brown brick (`2.40 m`) | Clean brick corner arris `V08` (`S02`, `S03`) |

- **South Elevation Totals:** `F01` = **`40`** `1-over-1` sashes (two 5-bay limestone ribbons) + `M3` connector; `F02` = **`48`** `1-over-1` sashes (one continuous `57.0 m` 12-bay limestone ribbon).

### 4.3 `M1` West End Elevation (`V01 -> V02`, `16.573 m`, Outward `271.4°` — `OBS + MEAS` in `S15`, `S07`)
Reproducible order from **North (`V02`, `Y = +4.125 m`) -> South (`V01`, `Y = -12.442 m`)**, ray-calibrated from `S15` (`Lot 47`, `±0.05 m`):
1. **NW Stairwell Solid Brick Wall (`Y = +4.125` to `-0.71 m`, length `4.83 m`):** Uninterrupted red-brown brick on both `F01` and `F02` (`D02` west stairwell). Low concrete basement well curb in mulch bed at `Y ≈ +0.2 to -0.5 m`.
2. **Column `W4` (`Center Y = -1.38 m`, outer stone `Y = -0.71 to -2.04 m`):**
   - `F01` & `F02`: Single white `1-over-1` sash (`0.94 × 1.63 m`) inside 4-sided buff Indiana limestone surround (`1.33 × 2.02 m` outer).
3. **Brick Pier (`Y = -2.04 to -3.02 m`, width `0.98 m`):** Solid brick on `F01` (`1.25 m` on `F02` between `W4` & `W3` window surrounds).
4. **Column `W3` — Central Hallway Axis (`Center Y = -3.96 m`):**
   - `F01` (`Y = -3.02 to -4.89 m`): **West Hallway Double Exit Doors** — `1.47 × 1.97 m` silver/light-grey insulated metal double doors (`two 0.735 m leaves`, each with a `0.44 × 0.62 m` upper rectangular vision lite) recessed inside a **`1.87 m` wide × `2.21 m` high 3-sided Indiana limestone portal**, topped by a centered **dark-bronze clamshell wall-pack light** (`Z = +2.45..+2.66 m`), with a white rectangular directory board mounted on the brick to the south (`Y ≈ -5.2 m`).
   - `F02` (`Y = -3.29 to -4.62 m`): **Single white `1-over-1` sash window** in `1.33 × 2.02 m` 4-sided limestone surround, centered directly above the exit doors (`S15`).
5. **Brick Pier (`Y = -4.89 to -5.87 m`, width `0.98 m`):** Solid brick.
6. **Column `W2` (`Center Y = -6.54 m`, outer stone `Y = -5.87 to -7.20 m`):**
   - `F01` & `F02`: Single white `1-over-1` sash (`0.94 × 1.63 m`) in `1.33 × 2.02 m` 4-sided limestone surround.
7. **Brick Pier with Building Plaque (`Y = -7.20 to -8.45 m`, width `1.25 m`):** Carries the dark-green Purdue building identification sign (`LIFE SCIENCE PLANT AND SOILS LABORATORY`) centered at `Y = -7.82 m`, `Z ≈ +1.55 m` (`S15`).
8. **Column `W1` (`Center Y = -9.12 m`, outer stone `Y = -8.45 to -9.78 m`):**
   - `F01`: Single white `1-over-1` sash (`0.94 × 1.63 m`) in `1.33 × 2.02 m` 4-sided limestone surround.
   - `F02`: **White/light-silver horizontal-blade aluminum mechanical intake/exhaust louver** (`0.94 × 1.63 m` louver grille) set inside an identical `1.33 × 2.02 m` 4-sided buff Indiana limestone surround (`S15` top-center!).
9. **SW Corner Brick Pier (`Y = -9.78` to `-12.442 m`, width `2.66 m`):** Solid red-brown brick to `V01`.

### 4.4 `M1` East End Elevation (`V07 -> V08`, `16.652 m`, Outward `90.7°` — `OBS + MEAS` in `S01`, `S03`, `S14`)
Exact mirror-corridor Scholer composition (`shifted -0.80 m in Y` along the `-0.80°` building axis), ordered from **North (`V07`, `Y = +3.337 m`) -> South (`V08`, `Y = -13.314 m`)**:
1. **NE Stairwell Solid Brick Wall (`Y = +3.337` to `-1.50 m`, length `4.84 m`):** Solid red-brown brick (`D02` east stairwell; corroborated by `S14`). White/red **`RESERVED PARKING — Plant & Pest Diagnostic Lab Visitor` sign** (`0.31 × 0.46 m`) mounted on brick at `Y = -1.20 m`, `Z = +1.18..+1.64 m` (`0.19 m` north of `E4` surround, `S01`).
2. **Column `E4` — PPDL Room 116 (`Center Y = -2.17 m`, outer stone `Y = -1.50 to -2.83 m`, `OBS + MEAS` in `S01`):**
   - `F01`: Single white `1-over-1` sash (`0.943 × 1.626 m`) with pale seafoam/cream horizontal venetian blinds in upper sash, inside `1.333 × 2.016 m` 4-sided limestone surround (`S01`).
   - `F02`: Matching single white `1-over-1` sash in `1.33 × 2.02 m` 4-sided limestone surround (`PHOTOG-CORR` in `S14`).
3. **Brick Pier (`Y = -2.83 to -3.81 m`, width `0.980 m` measured at `615.2 px/m` in `S01`):** Solid red-brown brick.
4. **Column `E3` — East Hallway Exit (`Center Y = -4.75 m`, outer portal `Y = -3.81 to -5.68 m`, `OBS + MEAS` in `S01`):**
   - `F01`: **East Hallway Double Exit Doors** (`1.471 × 1.967 m` silver-grey vertical-grooved insulated metal double doors with `0.44 × 0.62 m` upper vision lites and lever hardware) inside **`1.869 × 2.211 m` 3-sided buff Indiana limestone portal**, with **dark-bronze clamshell wall-pack light** (`0.45 × 0.21 m`) centered above at `Z = +2.45..+2.66 m` (`S01`).
   - `F02`: Single white `1-over-1` sash in `1.33 × 2.02 m` 4-sided limestone surround centered at `Y = -4.75 m` (`EST` from `W3` Scholer symmetry).
5. **Column `E2` (`Center Y = -7.33 m`, outer stone `Y = -6.66 to -8.00 m`, `EST`):** Screened at `F01` from E by the out-of-ring fenced chiller/generator yard (`Y = -6.0..-11.2 m`); model matching single `1-over-1` limestone-surrounded window on `F02` (and `F01` or blind infill; see Gap `G-02`).
6. **Column `E1` (`Center Y = -9.95 m`, outer stone `Y = -9.28 to -10.62 m`, `OBS` in `S03` & `S14`):**
   - `F01` & `F02`: **Both** floors are glazed single `1-over-1` windows in `1.33 × 2.02 m` 4-sided Indiana limestone surrounds (`S03` `pbuildings:793` directly proves `E1` `F02` is a glazed window, NOT a louver!).
7. **SE Corner Brick Pier (`Y = -10.62` to `-13.314 m`, width `2.69 m`):** Solid red-brown brick to `V08` (small white parking sign at `F01` in `S03`).

### 4.5 `M1` North Elevation (`V02 -> V03` West Half `27.628 m` + `V06 -> V07` East Half `30.450 m`, Outward `0.6°–0.8°`)
1. **North — West Half (`V02 -> V03`, `X = -30.588` to `-2.963 m`, `OBS` in `S04` + `S15`):**
   - Ordered **West (`V02`) -> East (`V03`):** `2.40 m` solid brick NW corner pier (`X = -30.59..-28.19 m`, verified in `S05` + `S15`), followed by a **continuous `23.17 m` 5-bay 4-sided Indiana limestone ribbon (`N01–N05`, `X = -28.19..-5.02 m`)** on **BOTH `F01` and `F02`** (`5 bays × 4 white 1-over-1 sashes = 20 sashes per floor = 40 sashes total`, separated by `4` `0.58 m` brick piers), then a **`2.06 m` solid brick pier** (`X = -5.02..-2.96 m`) abutting the North Ramp Corridor at `V03` (`S15`).
2. **North — East Half (`V06 -> V07`, `X = +0.549` to `+30.998 m`, `EST` Constrained by `4.75 m` Scholer Module & `D02`):**
   - Deep north shadow in overhead orthophotos (`S07`–`S10`) and lack of public East-court street imagery conceal direct mullion counts (Gap `G-01`). Because `V06–V07` (`30.450 m`) is identical in length (`±3.7 cm`) to South `V08–V09` (`30.413 m`) and has the 1-story utility shed (`X = +0.55..+3.10 m`) tucked against its westernmost bay (`N07`), model the exact symmetrical counterpart of `V08–V09`:
     - **Bay `N07` (`X = +0.55..+5.38 m`):** Solid brick on `F01` (behind utility shed); on `F02`, either solid brick or a 6th ribbon bay (recommended default: **5-bay continuous limestone ribbon `N08–N12` on both `F01` and `F02`**, `X = +5.38..+28.55 m`, `5 × 4 = 20` sashes per floor, matching North-West `V02–V03` and clearing the `V06` shed, followed by `2.45 m` solid brick NE stairwell pier `X = +28.55..+31.00 m`).

### 4.6 `M2` Sloped North Ramp Corridor (`V03–V04` West `14.084 m`, `V05–V06` East `14.170 m`, `S15, S07, S03, S11`)
- **Geometry:** Enclosed 2-story brick ramp link (`3.19 m` wide) rising northward at **`+5.1°` (`ΔZ = +0.089 m` per `+1.0 m` in `Y`)** from LSPS (`Y = +3.68 m`) to Lilly Hall (`Y = +17.80 m`, party wall `V04–V05` has zero exterior openings). Interior ramp slabs follow `Z_ramp1(Y) = 0.00 + 0.078 × (Y - 3.68) m` and `Z_ramp2(Y) = 3.51 + 0.078 × (Y - 3.68) m`.
- **West Face (`V03 -> V04`, `OBS + MEAS` in `S15` + `S07`) & East Face (`V05 -> V06`, `OBS` on `F02` in `S03`, `EST` on `F01`):**
  - **4 stepped columns (`RW1..RW4` on West; `RE1..RE4` on East)** at **`3.15 m` center-to-center spacing**: **`Y = +5.65 m`, `+8.80 m`, `+11.95 m`, `+15.10 m`** (`1.93 m` solid brick margin at South `V03`/`V06`; `2.70 m` margin at North `V04`/`V05`).
  - **Each column (`F01` & `F02`):** Single white `1-over-1` sash (`0.94 × 1.63 m`) inside a level 4-sided buff Indiana limestone surround (`1.33 × 2.02 m`), **stepping upward `+0.28 m` per column northward** (`sill bottom Z = +0.78, +1.06, +1.34, +1.62 m` on `F01`; `Z = +4.28, +4.56, +4.84, +5.12 m` on `F02`) parallel to the sloped limestone parapet coping (`Z = +7.71 m -> +8.96 m`). *(Note: `RE1` `F01` at `Y = +5.65 m` on East may be solid brick behind the out-of-ring NE utility shed; see Gap `G-04`.)*

### 4.7 `M3` 1-Story South Greenhouse Connector (`V09–V10–V11–V12`, `4.23 × 4.88 m` — `OBS + MEAS` in `S02, S08, S10, S11`)
- **Geometry:** Rectangular 1-story enclosed corridor box (`Z = 0.00` to `+3.95 m` flat membrane roof, `+4.05 m` edge coping) projecting `4.88 m` south from `M1` Bay `S06` to the LSR/AAPF boundary `V10–V11`.
- **Openings:** **Zero exterior windows or doors** on East (`V09–V10`, `4.878 m`) or West (`V11–V12`, `4.878 m`); South (`V10–V11`, `4.227 m`) is an internal party-wall connection into the greenhouse headhouse spine (`S02`, `S08`, `D02`). Clad in horizontal/flat **dark-charcoal prefinished metal panels** (`S02`).

---

## 5. Signature Architectural Details, Profiles & Depths (`Measured — S01, S02, S03, S15`)

1. **6-Course Common Bond Brickwork (`S01`):** Brick size `~203 × 57 × 95 mm` (`67.7 mm` vertical course pitch with `~10–11 mm` flush/slightly concave pale buff-grey mortar joints); every 6th course (`every 0.406 m`) is a full **header course** (`5 stretcher courses + 1 header course`).
2. **4-Sided Indiana Limestone Window Surrounds (`Ribbon & Punched — S01, S02, S03, S15`):**
   - **Punched Single Unit (`West, East, North Ramp`):** `1.333 m` wide × `2.016 m` tall outer limestone frame (`0.195 m` left/right jambs, `0.211 m` head lintel, `0.179 m` sill with subtle `~1 cm` wash slope), projecting **`+0.025 m` (`2.5 cm`) proud of the brick plane**.
   - **Continuous Multi-Bay Ribbon (`South & North`):** Same `0.211 m` head lintel, `0.179 m` sill, and `0.20 m` outer end jambs (`+0.025 m` projection), running continuously across 5 bays (`23.17 m` on `F01` S & `F01`/`F02` N) or 12 bays (`57.00 m` on `F02` S), while the `0.58 m` intermediate red-brick piers sit flush with the main brick wall plane between sill and head!
3. **Recessed White `1-over-1` Sash & `W1` `F02` Mechanical Louver (`S01, S02, S15`):**
   - Sash outer frame recessed **`0.10 m`** behind the front face of the limestone surround (`0.075 m` behind brick face). Perimeter frame width `0.055 m`, horizontal meeting rail `0.045 m` thick at mid-height (`upper sash stepped ~0.02 m proud of lower sash`), clear neutral-grey low-E double glazing. In `W1` `F02` (`West wall south-most upper opening`), replace glazing/meeting rail with ~14 angled (`35°`) white/silver horizontal aluminum louver blades (`S15`).
4. **Double Exit Door Portals (`W3` West & `E3` East — `S01, S15`):**
   - **3-Sided Limestone Portal:** `1.869 m` outer width × `2.211 m` outer height (`0.199 m` jambs composed of 3 stacked ashlar blocks with `4 mm` mortar joints, `0.244 m` monolithic lintel, `+0.025 m` proud of brick).
   - **Doors & Hardware:** `1.471 × 1.967 m` recessed (`0.12 m` reveal) hollow-metal double doors painted light silver-grey with subtle vertical plank grooves (`~0.12 m` spacing), central astragal, satin-chrome lever handles/escutcheons, and `0.44 × 0.62 m` upper rectangular glass vision lites (`sill +1.12 m, head +1.74 m`).
   - **Luminaire:** Dark-bronze architectural clamshell/half-dome wall-pack light (`0.45 m` wide × `0.21 m` high × `0.22 m` deep) centered on brick at `Z = +2.45..+2.66 m` above both East (`S01`) and West (`S15`) exit portals.
5. **Continuous Indiana Limestone Parapet Coping (`S02, S03, S05, S15`):** `0.31 m` tall (`Z = +7.97..+8.28 m` on `M1`; sloped `+7.71 -> +8.96 m` on `M2`), projecting **`+0.035 m` proud of exterior brick** with crisp ashlar joint lines every `~1.20 m`.

---

## 6. Facade-Specific Material & Color Map (`Photographic Multi-View Comparison — Uncalibrated Estimates`)

Compared across overcast close-up (`S01`), sunny spring SW aerial (`S02`), winter noon 4K (`S05`), spring nadir orthos (`S07`, `S08`), and sunny March 2026 Lot 47 eye-level (`S15`). *Note: sRGB hex and PBR roughness values below are uncalibrated photographic appearance estimates for procedural shader authoring, not physical measurements.*

| Building Element | Supporting Sources | Surface Texture & Scale | Uncalibrated Daylight Appearance (`Approx. sRGB` / `Roughness`) | Weathering & Illumination Notes |
|---|---|---|---|---|
| **Walter Scholer Wire-Cut Brick (`M1`, `M2`)** | `S01` (overcast), `S02`, `S05`, `S15` (direct sun) | 6-course Common bond (`203×57 mm`, `10 mm` buff-grey mortar `#B7B1A6`) | Variegated warm red-brown to russet-plum range (`#7E3B31`, `#8E473B`, `#5E2F29`; `roughness ~0.82`) | Reads warmer terracotta-red in low March sun (`S15`) and deeper burgundy-russet under overcast sky (`S01`); never uniform flat orange. |
| **Cut Buff Indiana Limestone (`Surrounds, Portals, Coping`)** | `S01`, `S02`, `S03`, `S05`, `S15` | Smooth matte planar-cut ashlar blocks (`roughness ~0.72`) | Warm cream-buff (`#C8C0AE` to `#D4CCB9`) | Subtle dark grey rainwater staining directly beneath window sills and door lintel (`S01`). |
| **Replacement `1-over-1` Sash, Mullions & `W1` Louver** | `S01`, `S02`, `S15` | Painted/anodized extruded aluminum (`roughness ~0.35`, `metallic ~0.15`) | Crisp clean off-white (`#ECEEEF`; louver `#DCE0E3`) | Contrast sharply as bright white grids against dark interior glass (`S01`, `S02`, `S15` — NOT dark bronze/charcoal!). |
| **Insulated Double Exit Doors (`E3`, `W3`)** | `S01`, `S15` | Vertical-grooved painted steel (`roughness ~0.42`, `metallic ~0.35`) | Cool light silver-grey (`#BCC2C7`) | Reflects warm brick tones of facing Lilly Hall (`S01`). |
| **`M3` South Connector Cladding (`2018`)** | `S02`, `S08`, `S10` | Flat architectural metal panels & coping (`roughness ~0.48`, `metallic ~0.40`) | Dark charcoal-slate (`#3A3E44`) | Distinct modern dark-slate finish matching AAPF's connector trim (`S02`). |
| **`M1` Main Roof TPO Membrane & `M2` Ballast** | `S02`, `S07`–`S10` | `M1`: seamed white TPO (`#E5E6E2`, `roughness ~0.65` w/ grey drainage streaks); `M2`: gravel ballast (`#949186`, `roughness ~0.90`) | Bright off-white (`M1`) vs. medium warm grey-tan (`M2`) | Rooftop exhaust flues/fans are brushed galvanized/spun aluminum (`#B8BEC4`, `metallic ~0.80`, `roughness ~0.32`); quad curbs dark charcoal (`#36393E`). |
| **Window Glazing & Interior Backing** | `S01`, `S02`, `S15` | Clear float double-glazing (`IOR 1.50`, low transmission/subtle sky reflection) | Neutral dark-grey interior read (`no teal/cyan tint!`) | Upper sashes on ~40% of lab windows show pale cream/seafoam horizontal venetian blinds (`#C9D3C8`, `S01`, `S15`). |

---

## 7. Evidence-Led Construction Brief & Exterior-Only Rules (`AGENT_BRIEF.md` §1.6)

1. **Preserve Footprint & Fix Export Root:** Build strictly on the 12-vertex GIS polygon `V01–V12` (`X = [-30.998, +30.998] m, Y = [-17.804, +17.804] m`) inside `Asset_life_science_plant_and_soils_laboratory` with every object parented to `AssetRoot` at `(0,0,0)` identity transform.
2. **Eliminate Below-Grade Plinth Defect (`Z_min >= 0.00 m`):** Delete the first-pass below-grade slabs (`B = -3.66 m`, `SB = -7.30 m`) and basement seed-room box so `sp_render.py` places `SP_Ground` flush at `Z = 0.00 m`! Any surface basement light-well curb (`X = -25.2, -16.2 m` on S; `Y = -0.2 m` on W) must stay at `Z = 0.00..+0.12 m` with a dark matte horizontal grate plane at `Z = +0.02 m` (never cut below `Z = 0.00 m`).
3. **Carry Over Above-Grade Interior Objects & Align Slabs (`exterior_only` Rule):** Retain the existing first-pass R2 interior research equipment meshes (`15` sample dryers + `4` soil grinders/dust arresters from `LSPS_Interior`), repositioned cleanly onto the corrected **`F01` (`Z = 0.00 m`)** and **`F02` (`Z = +3.51 m`)** floor slabs (delete the obsolete 3rd/4th-story slabs!), add simple matte lab ceilings (`Z = +3.25 m` & `+7.35 m`) and central corridor/end-stairwell backing walls plus partial upper-sash venetian blinds so **zero black voids, light leaks, or slab-across-window intersections** appear through glazing.
4. **Model True 3D Facade & Roof Relief:** Extrude real `0.10–0.12 m` window/door reveals, `+0.025 m` projecting 4-sided limestone ribbons/surrounds, `+0.035 m` projecting `0.31 m` limestone parapet copings (flat on `M1`, sloped `+5.1°` on `M2`), recessed `0.055 m` white `1-over-1` sash frames + `0.045 m` meeting rails, the `W1` `F02` louvered grille, both `E3`/`W3` double exit doors + bronze clamshell lights, the 1-story dark-charcoal `M3` South Connector (`+3.95 m`), and all mapped rooftop curbs, bulkhead, 4 mushroom fans, and cylindrical silver exhaust stacks (`Section 3.4`).

---

## 8. Explicit Gap & Conflict Register

| Gap ID | Affected Face / Feature | Why Current Public Evidence Is Incomplete | Sources Tried | What Would Resolve It | Modeling Impact & Required Default |
|---|---|---|---|---|---|
| **`G-01`** | **`M1` North Elevation — East Half (`V06 -> V07`, `F01` & `F02`)** | Recessed inside the gated East service/parking court (`Lot 46`) in deep north shadow of LSPS (`S07`–`S10`), behind Lilly Hall (`S04`–`S06`, `S15`) and outside `S01`'s tight East door frame. | Purdue GIS/WebMap, IGIO `1998–2023` orthos, Esri `z20`, Purdue e-Archives (`50+` queries), ECN webcams, Wikimedia, Flickr, Lilly/Hansen/Smith repo audits. | Ground photo inside Lot 46 looking south at `V06–V07` or Purdue Facilities CAD elevation. | **Low-to-moderate:** `4.75 m` Scholer bay module, `S04`/`S15` North-West ribbon proof, and `D02` wet-lab plan tightly constrain `V06–V07` to a 5-bay continuous limestone ribbon (`N08–N12`, `20` sashes/floor) east of the `V06` utility bay (`or 6 bays on F02`). Label as `EST`. |
| **`G-02`** | **`M1` East Elevation Column `E2` (`V07 -> V08`, `Y = -7.33 m`, `F01`)** | Screened from east/overhead oblique views (`S07`, `S08`) by the post-1978 `3.7 m` tall fenced chiller/generator enclosure immediately outside `FID 917`; `S01` crops north of `E3` and `S03` crops south at `E1`. | `S01`, `S03`, `S07`, `S08`, `S13`, `S14`. | Close-up inside the gated chiller enclosure on the East apron. | **Minor:** `W1–W4` (`S15`) + `E3–E4` (`S01`) + `E1` (`S03`) lock the exact `2.58 m` 4-column grid; model `E2` `F02` as standard `1-over-1` limestone-framed window and `E2` `F01` as matching window (with blinds) or recessed limestone-framed panel. |
| **`G-03`** | **`M1` South Elevation — West Half (`V12 -> V01`, Bays `S01–S05` post-2018)** | Since `2018`, neighboring `AAPF` sits `~4.0 m` south of `V12–V01` behind a locked chain-link service gate (`S15`), blocking contemporary ground/oblique views into the narrow alley. | `S02`, `S03` (`ca. 1958`), `S07` (`2013`), `S08`/`S10` (`2018–2023`), `S15` (`2026`). | Photo inside the gated `4.0 m` service alley between LSPS and AAPF. | **Minor:** `S03` directly proves the original 5-bay `F01` + `F02` ribbon (`20 + 20` sashes), `S07`/`S08` confirm zero footprint change along `V12–V01` during 2018 AAPF construction, and `S02`/`S15` prove building-wide white `1-over-1` sash replacement. |
| **`G-04`** | **`M2` North Ramp Corridor — East Face Southern `F01` Bay (`RE1`, `Y = +5.65 m`)** | Screened at ground level by the 1-story green-roofed utility shed (`X = [+0.55,+3.1], Y = [+3.6,+10.1] m`) tucked in the NE re-entrant corner (`S07`, `S08`). | `S03` (resolves upper `V05–V06` stepped windows), `S07`, `S08`, `S11`. | Photo from NE parking stalls looking SW past the utility shed. | **Negligible:** Since the out-of-ring shed is excluded from the asset, modeling `RE2–RE4` as stepped `1-over-1` windows on `F01`/`F02` and `RE1` as `F02` window + solid brick `F01` (where the shed abuts) is physically consistent with all orthophotos. |
