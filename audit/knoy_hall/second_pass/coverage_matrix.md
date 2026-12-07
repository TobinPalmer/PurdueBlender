# Knoy Hall: coverage matrix (second pass, updated Round 3, 2026-12-07)

Face ids follow the builder (`build_knoy_hall_geometry.py`). Ring vertices `v0..v28` are the verified GIS ring (clockwise). "Photo" means a public photo shows that face clearly enough to count openings; "partial" means oblique or partial coverage.

## Exterior faces x sources

| Face | Line | Faces toward | Storeys | Photos | Plan/ortho/LiDAR | Status of schedule |
| --- | --- | --- | --- | --- | --- | --- |
| `ENT` (cantilevered porch, 6-bay storefront, flared-serif letters, N strip) | v22-v23 | E | 1 | `flickr_3609465860`, `flickr_3608675023`, `featured`, `HIST152`, `p38`, `shorthand_1980s`, `1125` | `p24` vector, `Liu`, Esri, LiDAR | **evidence (measured)** |
| `SED` (15-16 pane strip + 2.85 m NE pier, corner wrap at v22) | v21-v22 | SE | 1 | `1125`, `flickr_3608675023`, `shorthand_1980s`, `HIST152` | `p24` vector, `Liu`, Esri, LiDAR | **evidence (measured)** |
| `CH_A` chamfer (L1 6 panes; L2-L4 8 panes wrapping v23) | v23-v24 | NE | 4 | `shorthand_1980s`, `flickr_3609465860`, `HIST152`, `p38`, `bldg75` | `p24` vector, LiDAR | **evidence (measured)** |
| `D` diagonal (stepped 10/19/28 panes wrapping v23) | PH_n-v23 | NE | 2-4 (+PH blank) | `shorthand_1980s`, `HIST152`, `p38`, `bldg75` | `p24` vector, LiDAR, Esri | **evidence (measured)** |
| `SB_E` (4 strips of 24 panes, 2.65 m S pier) | v24-v25 | E | 4 | `bldg75`, `1126`, `shorthand_1980s` | `p24` vector, LiDAR | **evidence (measured)** |
| `NE14` (4-storey end behind Stair 2S03) | v14-v15 | NE | 4 | `1125` (right edge), `bldg75` (partial) | `p24` vector (0 ticks), `Liu`, LiDAR | **evidence (solid blank brick)** |
| `NE16 / NE18 / NE20` (stepped terrace ends) | v16-v17 .. v20-v21 | NE | 3/2/1 | `K-SV25` (oblique), `bldg75` (partial), `1126` (partial) | `p24` vector (6 panes), `Liu` inset B, LiDAR | **plan-measured (6 panes)** |
| `J15 / J17 / J19` (SE jogs) | v15-v16 .. v19-v20 | SE | 4/3/2 | `1125`, `bldg75` (partial) | `p24` vector, `Liu` (L1 Stair A exit on `J15`) | **plan-measured** |
| Risers (`RS21`, `RS32`, `RS43`) | N1-B21-S1 .. | E/NE | above roofs | `bldg75`, `1125`, `shorthand_1980s` | LiDAR, Esri | **evidence (blank brick + pale metal coping on R1-R3)** |
| **`RS4S_e` (L4 SW setback riser)** | S4a-S4b | W | L4 above R3_strip | **`ecn_cam67_2020` (4K)**, `ecn_cam68_2020` | LiDAR, Esri | **evidence (6-pane + door + 22-pane L4 strip!)** |
| **`S` (south face)** | v25-v26 | S | 4 | **`ecn_cam67_2020` (4K)**, **`bsa_dudley_highbay_44` (`bsa_n248`/`n266`)** | `p24` vector (27 panes L1-L3, 19 panes L4, E L1 door), LiDAR | **evidence (measured)** |
| **`W3` (south-block west, 3 storeys)** | v26-v2 | W | 3 | **`ecn_cam67_2020` (4K)**, `ecn_cam68_2020` | `p24` vector, LiDAR (L3 28 panes, L2 blank, L1 6+door+14) | **evidence (measured)** |
| **`W_3_4` + south `W_4_Pw` (west core/restrooms/Stair 2S02)** | v3-v4 to y=+6.67 | W | 4 | **`ecn_cam67_2020` (4K)**, `ecn_cam67_2021` | `p24` vector (0 ticks), LiDAR | **evidence (100% solid blank brick)** |
| **North West-bar (`W_8_9` + north `W_4_Pw`, y +6.67..+24.83)** | y +6.67..v9 | W | 4 | **`ecn_cam67_2020` (4K)**, `ecn_cam67_2021`, **`flickr_69087768`** | `p24` vector (18 panes L2-L4; L1 recessed 4-leaf entrance) | **evidence (measured)** |
| **SW and W 1-storey GIS bumps** | v28-v0-v1, v4-v7 | W | (demolished 2020) | **`ecn_cam67_2019` (present) -> `2020` (scars) -> `2021` (repaired flush)** | `Liu` (MGL connectors), `rea_gateway_site_plan`, Esri, LiDAR | **evidence (resolved chronology)** |
| **`NW_9_10`** | v9-v10 | NW | 4 | **`flickr_69087768`**, `ecn_cam67_2020` (partial) | `p24` vector (4 panes L1-L4), LiDAR | **evidence (measured)** |
| **`NW_13_14`** | v13-v14 | NW | 4 | `KNOY 374/376` (interior window views) | `p24` vector (19 panes L2-L4, solid at Stair 2S03), `Liu` (L1 door + 15 panes), LiDAR | **plan-measured + interior photo** |
| **NW Tower (`TW_*`, Freight Elevator `2E02`)** | v10-v13, T | NW/SW | 5 | **`ecn_cam67_2020` (4K)**, `ecn_cam67_2021`, `bldg75` | `p24` vector (`2E02`), LiDAR | **evidence (blank brick + L5 roof door, dark cap)** |
| **Penthouse (`PH`)** | PH | all | 5 | **`ecn_cam67_2020` (4K)**, `bldg75` | LiDAR, Esri | **evidence (blank brick + L5 roof door/louver, dark cap)** |
| Roof: membranes, parapets, PV (28) + solar thermal, ducts | all zones | - | - | `polytechnic_news_2017_pv`, **`ecn_cam67_2020` (4K)** | LiDAR, Esri, IndianaMap | **evidence (measured)** |
| Flagpole (US over Indiana) | tower roof | - | - | `p38`, **`ecn_cam67_2021_03_17`** | LiDAR | **evidence** |

## Interior spaces x sources

| Space | Level(s) | Sources | Status |
| --- | --- | --- | --- |
| Floor levels L1-L4 (`4.47 m` = 66 brick courses) & L5 | L1-L5 | `gateway2018_p24` (`14'-8"`), `flickr_69087768` (brick count), LiDAR | **evidence (measured)** |
| L1 layout (corridor loop, central labs, NE wing, exits) | L1 | `liu_dissertation_fig3_19d`, `cerias_2012_fig3_3` | **evidence (+/-0.8 m)** |
| L2-L4 typical layout (`201–299`) | L2-L4 | `gateway2018_p24_vector_cal` | **evidence (+/-0.22 m vector fit)** |
| Stair cores A (`2S03`), B (`2S02`), C (`2S01`) & Elevators `2E01` / `2E02` | L1-L5 | `gateway2018_p24_vector_cal`, `cam67`, IT KB 2428 | **evidence** |
| Entrance porch, 6-bay storefront, vestibule & lobby | L1 | `flickr_3609465860`, `flickr_3608675023`, `psd 4198` | **evidence (inner door depth ~4.5 m estimate)** |
| Above-grade teaching & research labs (`106, 114, 155, 206, 228, 238, 304, 346, 374, 376, 425`) | L1-L4 | `polytechnic_knoy_labs_2025` (11 lab photos) | **evidence** |
| Upper & Lower Basement (`B038` 2-storey Moss Construction high-bay = `pbuildings:4`, `B028`, `G001`, `G007`) | B1-B2 | `polytechnic_knoy_labs_2025`, `earchives_pbuildings_4`, `bep_2019` p. 4 | **evidence — below grade, excluded per brief 1.5** |

## Remaining minor uncertainties
- `NW_13_14` and `NE16/18/20` lack a close exterior frontal photo due to trees along Northwestern Ave; opening widths and 6-pane / 19-pane counts are measured directly from the vector-calibrated `gateway2018_p24` CAD plan (`+/-0.22 m`) and corroborated from inside (`KNOY 374/376`).
