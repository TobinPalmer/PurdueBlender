# Knoy Hall: coverage matrix (second pass, updated Round 4, 2026-12-09)

Face IDs follow `modular/buildings/build_knoy_hall_geometry.py`. Ring vertices `v0..v28` are the verified 29-vertex GIS ring (clockwise). All sources are indexed in `audit/knoy_hall/second_pass/reference_index.json` with local snapshots in `audit/knoy_hall/second_pass/sources/`.

## Exterior faces × sources

| Face | Line | Faces | Storeys | Ground / elevated photos | Off-nadir aerials / CAD / LiDAR / GIS | Schedule status |
| --- | --- | --- | --- | --- | --- | --- |
| `ENT` (cantilevered porch open to `v23`, 6-bay storefront, flared-serif letters, N 4–5-pane strip) | `v22–v23` | E | 1 | `flickr_3609465860`, `flickr_3608675023`, `flickr_3608643465`, `featured`, `HIST152`, `p38`, `shorthand_1980s`, `1125` | `p24` vector, `Liu`, `KNOY9` GIS entry, Esri, LiDAR | **measured (photo + projective + CAD)** |
| `SED` (15–16-pane recessed clerestory strip wrapping `v22` + `2.85 m` flush NE pier) | `v21–v22` | SE | 1 | `1125`, `flickr_3608675023`, `flickr_3608643465`, `shorthand_1980s`, `HIST152` | `p24` vector, `Liu`, Esri, LiDAR | **measured (photo + brick-course + CAD)** |
| `CH_A` chamfer (L1 centred 6 panes; L2–L4 8 panes wrapping `v23` from `D`) | `v23–v24` | NE | 4 | `shorthand_1980s`, `flickr_3609465860`, `HIST152`, `p38`, `bldg75`, `1126` | `p24` vector, LiDAR | **measured (photo + CAD)** |
| `D` diagonal (stepped 8 / 18 / 28 panes wrapping `v23`, incl. L4 under `PH`) | `PH_n–v23` | NE | 2–4 (+PH blank) | `shorthand_1980s`, `flickr_3608643465` (**proves L4 under `PH`**), `HIST152`, `p38`, `bldg75`, `1126` | `p24` vector, LiDAR risers (`x=+4.55, -1.95, -8.35`), Esri | **measured (photo + LiDAR + CAD)** |
| `SB_E` (4 ribbon strips × 24 panes, `2.65 m` S pier for Stair `2S01`) | `v24–v25` | E | 4 | `bldg75`, `shorthand_1980s`, `1126` | `p24` vector, LiDAR | **measured (photo + CAD)** |
| **`NE14` (4-storey end behind Stair `2S03`)** | `v14–v15` | NE | 4 | `1125` (right edge), `bldg75` (partial) | **`indiana_multiepoch_orthos` (`2023` sunlit SE flight line: 0 windows)**, `p24` vector (0 ticks), `Liu`, LiDAR | **verified (100% solid blank brick)** |
| **`NE16 / NE18 / NE20` (stepped 3-, 2-, 1-storey ends)** | `v16–v17` .. `v20–v21` | NE | 3 / 2 / 1 | `K-SV25` (oblique), `bldg75` (partial), `1126` (partial) | **`indiana_multiepoch_orthos` (`2023` sunlit SE flight line: 3x, 2x, 1x centered bands)**, `p24` vector (6 panes), `Liu`, LiDAR | **aerial-confirmed bands + CAD 6-pane count** |
| **`J15 / J17 / J19` (SE terrace jogs)** | `v15–v16` .. `v19–v20` | SE | 4 / 3 / 2 | `1125`, `bldg75` (partial) | **`indiana_multiepoch_orthos` (`2023`: concrete egress walk ONLY at `J15`)**, `p24` vector, `Liu` (Stair A exit on `J15`) | **verified (`J15` L1 door; `J17`/`J19` blank)** |
| Risers (`RS21`, `RS32`, `RS43`) | `N1–B21–S1` .. | E/NE | above roofs | `flickr_3608643465`, `bldg75`, `1125`, `shorthand_1980s` | `indiana_multiepoch_orthos`, LiDAR, Esri | **verified (blank brick; pale coping on `R1–R3` only)** |
| `RS4S_e` (L4 SW setback riser) & `RS4S_n` | `S4a–S4b–S4c` | W / N | L4 above `R3_strip` | `ecn_cam67_2020` (4K), `ecn_cam68_2020`, `earchives_pbuildings_2618` | `indiana_ortho_2013_2023`, LiDAR, Esri | **measured (`RS4S_e`: 6 panes + tan door + 22 panes; `RS4S_n`: blank)** |
| `S` (south face) | `v25–v26` | S | 4 | `ecn_cam67_2020` (4K), `bsa_dudley_highbay_44` (`bsa_n248`/`n266`), `earchives_pbuildings_2618` | `p24` vector (solid `0..6.91` + L1 door; 27 panes L1–L3; 19 panes L4), `indiana_ortho_2013_2023`, LiDAR | **measured (photo + CAD)** |
| `W3` (south-block west, 3 storeys) | `v26–v2` | W | 3 | `ecn_cam67_2020` (4K), `ecn_cam68_2020`, `earchives_pbuildings_2618` | `p24` vector, LiDAR (L3 28 panes, **L2 blank**, L1 6 + door + 14) | **measured (photo + CAD)** |
| `JOG_2_3`, `W_3_4`, `W_4_s1`, `W_STEP` (`v2..W_s2`, `y <= +4.85`) | `v2..W_s2` | W / N | 4 | `ecn_cam67_2020` (4K), `ecn_cam67_2021`, `ecn_cam68_2020` | `p24` vector (0 ticks), LiDAR (`y=4.85` step) | **verified (100% solid blank brick)** |
| `W_N` (north West-bar wall, `y = +4.85..+24.83`) | `W_s2–v9` | W | 4 | `ecn_cam67_2020` (4K), `ecn_cam67_2021`, `flickr_69087768` | **`indiana_multiepoch_orthos` (`2005`/`2013` 3 strips + bollards)**, `KNOY4` GIS entry `(-13.07,+14.98)`, `p24` vector (18 panes L2–L4; L1 4-leaf alcove) | **measured (photo + GIS + CAD)** |
| SW and W 1-storey GIS bumps | `v28–v1`, `v4–v7` | W | demolished 2020 | `ecn_cam67_2019` -> `2020` -> `2021` repaired flush | `Liu` (MGL connectors), `rea_gateway_site_plan`, `indiana_ortho_2023` | **verified chronology (demolished 2020)** |
| `NW_9_10` | `v9–v10` | NW | 4 | `flickr_69087768`, `ecn_cam67_2020` (partial) | `p24` vector (4 panes L1–L4), LiDAR | **measured (photo + CAD)** |
| **`NW_13_14`** | `v13–v14` | NW | 4 | `KNOY 374/376` (interior window views) | **`indiana_multiepoch_orthos` (`2013` NW flight line: L2–L4 bands stopping ~3.7 m SW of `v14`; `2023`: walk at `u≈1.0..2.8`)**, `p24` vector (19 panes L2–L4), `Liu` (L1 door + 15 panes) | **aerial-confirmed spans + CAD 19/15-pane count** |
| **NW Tower (`TW_*`, Freight Elevator `2E02`)** | `v10–v13`, `T` | NW / NE / SW | 5 | `ecn_cam67_2020` (4K), `ecn_cam68_2020` (4K), `ecn_cam34_2017`, `flickr_3608643465`, `bldg75` | **`indiana_multiepoch_orthos` (`2005`/`2013`/`2023`: outer faces solid brick + planted bed, 0 ground doors)**, `KNOY` GIS entries, `p24` (`2E02`) | **verified (outer faces blank, 0 ground doors; `TW_sw_10` L5 door; `TW_13_ne` caged ladder)** |
| Penthouse (`PH_N`, `PH_S`, W, `D`) | `PH` | all | 5 | `ecn_cam67_2020` (4K), `ecn_cam68_2020` (4K), `flickr_3608643465`, `bldg75` | `indiana_ortho_2013_2023`, LiDAR | **measured (`PH_N`/W/`D` blank; `PH_S` door, caged ladder & louver)** |
| Roofs (`R1..R5`): PV (28), solar-thermal (6+1), curbs, hoods, vents, pavers | all 8 zones | top | 1–5 | `polytechnic_news_2017_pv`, `ecn_cam67_2020` (4K), `earchives_pbuildings_2618` | **`indiana_ortho_2013_2023_full_roof_comparison`**, `knoy_roof_pv_lidar_ortho_calibrated`, LiDAR | **measured across all 8 roof zones** |
| Flagpole (US over Indiana) | `R5_T` SE | all | above L5 | `p38`, `ecn_cam67_2021`, `ecn_cam34_2017`, `flickr_3608643465` | `indiana_ortho_2013` (flag shadow + fly), LiDAR | **verified** |

## Interior spaces × sources

| Space | Level(s) | Sources | Status |
| --- | --- | --- | --- |
| Floor levels L1–L4 (`4.47 m` = 66 courses) & L5 (`18.33 m`), plus sub-grade datums | B2, B1, L1–L5 | `gateway2018_p24` (`14'-8"`), `flickr_69087768`, LiDAR, **`purdue_gis_zip4` (`FID 560`: `B=-22 ft`, `M=-10.4 ft`, `F01=0`, `F02=14.7`, `F03=29.4`, `F04=44.1`)** | **measured** |
| L1 layout (corridor loop, West core, NE concourse, NE zig-zag rooms, exits) | L1 | `liu_dissertation_fig3_19d` (`RMS 0.15 m` fit), `cerias_2012_fig3_3`, `purdue_roomsupport` (`145`, `178`) | **evidence (`±0.25 m` core, `±0.8 m` trace)** |
| L2–L4 typical layout (`201–299`), rooms `202`, `208`, `242`, `256` | L2–L4 | `gateway2018_p24_vector_cal` (`±0.22 m`), `cerias_2012_fig3_3`, `purdue_roomsupport` | **measured (`±0.22 m` vector CAD)** |
| Stair cores A (`2S03`), B (`2S02`), C (`2S01`) & Elevators `2E01` / `2E02` | L1–L5 | `gateway2018_p24_vector_cal`, `Liu` L1, `cam67`, IT KB 2428 | **measured (`2S02` L4->L5 continuation labelled estimate)** |
| East cantilevered porch, 6-bay storefront, inner vestibule (`x≈+5.30 m`) & lobby | L1 | `flickr_3609465860`, `flickr_3608675023`, `Liu` L1, `psd 4198` (warm tan terrazzo, cerulean lockers/rail, oak lounge tables) | **evidence** |
| 11 photographed above-grade Polytechnic labs (`106, 114, 155, 206, 228, 238, 304, 346, 374, 376, 425`) + directory labs (`208`, `242`) | L1–L4 | `polytechnic_knoy_labs_2025`, `p24_liu_cores_and_labs_calibrated`, `purdue_roomsupport` | **evidence (fit-outs documented)** |
| Upper (`M=-3.17 m`) & Lower (`B=-6.71 m`) Basements (`B038` 2-storey Moss Construction Lab, `B028`, `B019`, `B033`, `G001`, `G007`) | B1–B2 | `polytechnic_knoy_labs_2025`, `earchives_pbuildings_4`, **`earchives_pbuildings_2634`**, `bep_2019` p. 4, **`purdue_gis_zip4` (`FID 560`)** | **evidence — omitted from mesh per brief 1.5 `sp_render` ground constraint** |

## Remaining minor limitation
- Close eye-level street-front photographs of `NW_13_14` and `NE16/NE18/NE20` are obstructed by mature street trees along Northwestern Ave; however, **off-nadir 6-inch leaf-off State of Indiana orthophotos (`2005`/`2013` NW flight line + `2023` SE flight line)** now directly verify the solid vs ribbon-glazed wall spans and floor counts on every one of those faces, and individual mullion counts (`19`/`15` panes on `NW_13_14`; `6` panes on `NE16/18/20`) follow the universal `0.9144 m` (`3'-0"`) vector CAD module (`±0.22 m`) and interior window views (`KNOY 374/376`).
