# Alpha Tau Omega (`massing_house_301840870_c45a5f4`) — Research Report

```
STATUS: DONE

Changed:
- research/second_pass/buildings/massing_house_301840870_c45a5f4/README.md: created construction-ready second-pass exterior dossier (Sections 1-9: 1920/1940s/1963 chronology & 2009-2023 vs Revive-314 era reconciliation, 17-vertex GIS FID 785 campus world-metre plan with +1.39 deg CCW street bearing, 2018 QL2 3DEP LiDAR RANSAC plane/deck/tower/chimney elevation table, per-face/per-floor opening schedules across all 4 elevations and 1940s kitchen wing, 3D stonework/dormer/oriel profiles, overcast sRGB/linear material calibration, exterior-only interior inventory & slab-height fix, gate checklist, and explicit gaps)
- research/second_pass/buildings/massing_house_301840870_c45a5f4/discrepancy_checklist.md: documented and resolved discrepancies D1-D9 against the first-pass 126-object asset (`SHA 99c798326ed74f49bc635308eeac1a962906bdfd74d71e240b4c9a8b895a78b4`), builder (`build_massing_house_301840870_c45a5f4.py`), and baseline renders
- research/second_pass/buildings/massing_house_301840870_c45a5f4/coverage_matrix.md: tabulated exterior evidence coverage across all 4 elevations, 1940s kitchen wing, roofs, dormers, chimneys, and materials
- research/second_pass/buildings/massing_house_301840870_c45a5f4/viewpoint_log.json: logged 11 distinct ground, close-up, historical, and orthophoto camera viewpoints plus 5 detail close-up targets in Purdue campus world metres
- research/second_pass/buildings/massing_house_301840870_c45a5f4/research_report.md: recorded final verification report, proof commands, minor unverified rear-alley details, and out-of-scope items
- audit/massing_house_301840870_c45a5f4/second_pass/reference_index.json: indexed all 16 source snapshots with URLs, providers, authors, licenses, capture/retrieval dates, SHA-256 hashes, face coverage, and campus-world camera poses
- audit/massing_house_301840870_c45a5f4/second_pass/sources/COMMONS-2009_west_frontal_color_1600.jpg: downscaled 1600x1200 snapshot from 2816x2112 Public Domain overcast frontal West elevation (User:Nyttend, 2009-11-06)
- audit/massing_house_301840870_c45a5f4/second_pass/sources/COMMONS-2009_tower_and_bay_zooms_1600.jpg: 4-panel 1:1 crop sheet of Bays 1-4, Gothic Entry Tower, Bay 6 + Bays 7-9, and Roofline/Dormers
- audit/massing_house_301840870_c45a5f4/second_pass/sources/BIL-2023_front_walk_and_reuse_context.jpg: 2022-2023 low-angle axial walkway photo + KJG 'Revive 314' comparison establishing pre-redevelopment FID 785 target
- audit/massing_house_301840870_c45a5f4/second_pass/sources/NPS-2000-P03_sw_full_facade_1535.jpg: native 1535x942 National Register Photo #3 SW oblique of all 9 West bays, 1963 wing, and South parking screen wall
- audit/massing_house_301840870_c45a5f4/second_pass/sources/NPS-2000-P04-P05_tower_arch_and_parapet_1560.jpg: native JPX close-ups of Gothic pointed limestone arch, oak ATO door, label lintel, 5-boss floral stringcourse, and 3-merlon parapet (Photos #4 & #5)
- audit/massing_house_301840870_c45a5f4/second_pass/sources/NPS-2000-P01-P02-P10_west_and_nw_views_1560.jpg: native scans of c. 1930s pre-1963 frontal elevation (Photo #1), 2000 NW 4th/Russell corner oblique (Photo #2), and close SW oblique (Photo #10)
- audit/massing_house_301840870_c45a5f4/second_pass/sources/NPS-2000-P11_north_elevation_4th_st_1480.jpg: native 767x542 scan + zoom of North (4th St) elevation (CH-1 exterior chimney, F2 half-timbered overhang, divided shed dormer, 1940s kitchen drum)
- audit/massing_house_301840870_c45a5f4/second_pass/sources/NPS-2000-P12_east_rear_and_south_elevations_1535.jpg: native 1535x1074 scan of East rear & SE corner (1963 3-story brick rear wall dormer SD-E3, 1920 shed dormers SD-E1/SD-E2, NE fire escape, 1940s kitchen door, blind South wall)
- audit/massing_house_301840870_c45a5f4/second_pass/sources/DEBRIS-1949-1954_historic_maltese_manor_1560.jpg: 1949, 1952, and 1954 Purdue Debris archival exterior views of Maltese Manor
- audit/massing_house_301840870_c45a5f4/second_pass/sources/WL-HPC-2022_historic_district_map.jpg: May 2022 West Lafayette Ordinance 14-22 Historic District parcel map (Parcel 79-07-19-127-023.000-026)
- audit/massing_house_301840870_c45a5f4/second_pass/sources/IND-ORT-2012_and_2023_roof_comparison_1560.jpg: 3-inch 2011-2013 & 2023 IndianaMap leaf-off orthophoto comparison
- audit/massing_house_301840870_c45a5f4/second_pass/sources/IND-ORT-2005_and_2018_comparison_1520.jpg: 2005 & 2018 IndianaMap leaf-off orthophoto comparison documenting c. 2005-2008 re-roofing
- audit/massing_house_301840870_c45a5f4/second_pass/sources/SITE-CTX_and_FID785_ortho_overlay_1560.jpg: 2023 block context + registered 17-vertex GIS FID 785 overlay
- audit/massing_house_301840870_c45a5f4/second_pass/sources/GIS-FID785_campus_plan_and_wings.jpg: measured campus world-metre architectural plan, wing chronology, dormers, flat decks, and chimneys diagram
- audit/massing_house_301840870_c45a5f4/second_pass/sources/LIDAR-2018_heightmap_and_sections.jpg: 2018 QL2 3DEP LiDAR elevation map + N-S and W-E cross-sections
- audit/massing_house_301840870_c45a5f4/second_pass/sources/BASELINE-R0_renders_and_defects_1560.jpg: first-pass baseline renders and GIS IoU 0.942 overlay documenting D1-D9

Verified:
- Footprint & orientation (`D1`): `purdue_gis_fid785_2026-10-26.json` (`17` unique vertices `V00..V16`, `566.911 m2`, `az = 358.61 deg`) overlaid on `IND-ORT-2023` (`SITE-FID785-OVERLAY`) matches all walls, the `1.80 m` Bay 6 setback, `V02-V04` NW step, `45 deg` tower chamfers, and 1940s East kitchen wing within `< 0.15 m`
- 2018 QL2 3DEP LiDAR 3D RANSAC segmentation (`in2018_29951885_12.copc.laz`, `1,361` inside-ring points above `z0 = 624.210 ftUS = 190.260 m NAVD88`): measured 1920 flat upper deck (`z = 13.13 m`, `RMS 0.042 m`), 1963 flat upper deck (`z = 11.95 m`, `RMS 0.042 m`), `50.3 deg` / `48.8 deg` / `54.0 deg` hip slopes (`RMS 0.048-0.087 m`), eaves (`6.70-7.05 m`), Tower parapet rim (`9.81 m`, `RMS 0.039 m`) & sunken roof well (`7.75 m`, `RMS 0.057 m`), 1940s kitchen flat deck (`4.13 m`, `RMS 0.023 m`), West platform terrace (`1.12 m` deck, `1.72 m` cap), wall dormers `D-W1` (`10.76 m`), `D-W2` (`10.74 m`), `D-W5` (`10.96 m`), and chimneys `CH-1` (`15.00 m`), `CH-2` (`14.11 m`), `CH-3` (`13.01 m`)
- Direct 4-elevation photographic schedules (`COMMONS-2009`, `NPS-2000-P01..P12`, `NRHP-02000197` §7): verified all 9 West bays, Gothic tower stonework/bosses/door, North `CH-1` chimney + F2 half-timbered overhang + divided shed dormer, East rear 1963 3-story brick wall dormer `SD-E3` + 1920 shed dormers `SD-E1/SD-E2` + NE fire escape, and windowless South brick wall `F-S`
- JSON & snapshot validation (`validate_dossier.py`): verified all 16 JPEGs in `audit/massing_house_301840870_c45a5f4/second_pass/sources/` are `126-426 KB` (`<= 2-3 MB`), all SHA-256 hashes match `reference_index.json`, and `json.load()` succeeds on `reference_index.json` and `viewpoint_log.json`

Unverified:
- Narrow East alley wall (`V07-V08`, `7.59 m`) of the 1-story 1940s kitchen wing below its `z = 4.33 m` parapet (seen only at grazing angle in `NPS-2000-P11` and `NPS-2000-P12`; unofficial Street View endpoints prohibited)
- Exact ground-floor sill elevations along central `F-E1` (`Y = 64..74 m`) where parked SUVs/trucks screen the lowest `~1.4 m` in `NPS-2000-P12` (window widths, lintel heads, and living-room interior view `Photo #13` constrain sills within `+/-0.15 m`)
- Post-2023 'Revive 314' apartment construction geometry (intentionally excluded because `FID 785`, `OSM way/301840870`, `IND-ORT-2023`, `LIDAR-2018`, and `buildings.json` represent the historic 1920-2023 Alpha Tau Omega chapter house)

Skipped (out of scope):
- Interior layout modeling (`mode: exterior_only`, `AGENT_BRIEF.md` §1.6; first-pass `partial` 38-object schematic interior and NRHP Photos #6-#9, #13-#16 documented in `README.md` §7 solely for project inventory and glazing-slab alignment)
- Editing `.blend` assets, builder scripts, or shared files, and launching Blender (`SESSION_2026-12-08.md` §C)

Concerns:
- Root object & footprint boundary gates (`README.md` §8, `discrepancy_checklist.md` `D1, D8, D9`): first-pass asset uses `House_301840870` without an `AssetRoot` parent and includes a protruding exterior `FONT` label at `Y = 45.6 m` plus floor slabs (`z = 3.45 m`) that cut across F1 transoms (`z = 3.05..3.65 m`). The modeler should parent all objects under `AssetRoot` at `(0,0,0)` in campus world space, shift slabs to `z = 1.05, 4.25, 7.15 m`, omit the outside-`FID 785` South basement bulkhead (`Y < 46.10 m`), and keep West terrace/steps within `X >= -438.64 m` and `z >= 0.00 m`.
```
