STATUS: DONE

Changed:
- audit/brees_student_athletic_academic_center/second_pass/sources/S01_purdue_west_facade_sign_banner_ivy.jpg: saved official Purdue West facade exterior photo (956x620, 301 KB)
- audit/brees_student_athletic_academic_center/second_pass/sources/S02_west_facade_brick_and_fascia_calibration.jpg: created brick-course (67.7 mm/course) and 16-rib fascia photogrammetric calibration sheet (1600x960, 424 KB)
- audit/brees_student_athletic_academic_center/second_pass/sources/S03_indianamap_2023_ortho_tight_annotated.jpg: saved unaltered + FID 255 V00..V25 annotated 2023 Indiana GIO 3-inch leaf-off orthophoto (1800x860, 254 KB)
- audit/brees_student_athletic_academic_center/second_pass/sources/S04_esri_z20_and_context_ortho.jpg: saved 2023 IndianaMap athletic precinct context + stitched Esri World Imagery Z20 nadir mosaic (1800x840, 300 KB)
- audit/brees_student_athletic_academic_center/second_pass/sources/S05_lidar_2018_heightmap_and_sections.jpg: generated 118,446-point 2018 USGS/Indiana QL2 LiDAR heightmap and orthogonal E-W / N-S cross-sections (1800x960, 585 KB)
- audit/brees_student_athletic_academic_center/second_pass/sources/S06_aerial_obliques_nw_sw_sse_composite.jpg: compiled 4 verified real NW, SW, SSE, and SE/Weist Plaza exterior oblique views (1600x1080, 414 KB)
- audit/brees_student_athletic_academic_center/second_pass/sources/S07_bot_2018_first_floor_plan_calibrated.jpg: georegistered 2018 Purdue Board of Trustees Exhibit A 1F plan onto FID 255 at 24.20 px/m (1760x1380, 271 KB)
- audit/brees_student_athletic_academic_center/second_pass/sources/S08_int_garmong_vanguard_and_open_study_1f.jpg: saved Garmong CMc 2019 interior photos of 1F Vanguard Study Hall and Open Study Area (1600x1180, 414 KB)
- audit/brees_student_athletic_academic_center/second_pass/sources/S09_int_garmong_group_study_corridor_1f.jpg: saved Garmong CMc 2019 interior photos of 1F Group Study corridor and rooms (1560x560, 213 KB)
- audit/brees_student_athletic_academic_center/second_pass/sources/S10_int_dividable_classroom_1f_and_brees_lounge_2f.jpg: saved Purdue Athletics 1F Dividable Classroom (2000x1312 source) and 2F Drew Brees #15 Lounge photos (1650x620, 207 KB)
- audit/brees_student_athletic_academic_center/second_pass/sources/S11_int_holloway_gymnasium_belin_court.jpg: saved Purdue Athletics interior photo of Holloway Gymnasium / Belin Court (675x449, 159 KB)
- audit/brees_student_athletic_academic_center/second_pass/reference_index.json: indexed S01-S11 with URLs, licenses, capture/retrieval dates, SHA-256 hashes, viewpoints, and quarantined sources
- research/second_pass/buildings/brees_student_athletic_academic_center/README.md: wrote construction-ready second-pass exterior dossier (identity, +2.735 deg UV frame, 3-tier LiDAR massing, per-face opening schedules, profiles, materials, brief, and gaps G1-G4)
- research/second_pass/buildings/brees_student_athletic_academic_center/interior_layout.md: wrote full interior evidence dossier (floor elevations, sp_render below-grade check, +/-0.15 m calibrated 1F room schedule, 2F & Holloway layouts, finishes/lighting, and glazing-visibility rules)
- research/second_pass/buildings/brees_student_athletic_academic_center/coverage_matrix.md: created exterior + interior coverage matrix across S01-S11, GIS, LiDAR, and Purdue records
- research/second_pass/buildings/brees_student_athletic_academic_center/viewpoint_log.json: logged VP-01 through VP-07 camera positions, headings, lighting, visible faces, and occlusions
- research/second_pass/buildings/brees_student_athletic_academic_center/discrepancy_checklist.md: documented 12 prioritized baseline discrepancies (D01-D12) against SHA 7e5f8b8c9539

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\brees_student_athletic_academic_center\decode_imgproxy_and_uv_plan.py` -> `FID 255` 26-vertex polygon orthogonal to `+/-0.004 m` at `THETA = +2.735 deg`; 2018 LiDAR (`118,446` pts, `Z0 = 193.673 m NAVD88`) establishes 3 roof tiers (`+4.62..4.68 m`, `+9.05/+9.49 m`, `+14.16/+14.67 m` + `+16.80 m` barrel penthouses)
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\brees_student_athletic_academic_center\verify_plan_scale_and_brick.py` -> `Exhibit A` (`1/17/2018` BoT 1F plan) registers onto `FID 255` `V00..V25` at `24.20 px/m` within `+/-0.15 m`
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\brees_student_athletic_academic_center\finish_sources_and_index.py` -> 11 JPEG files in `audit/brees_student_athletic_academic_center/second_pass/sources/` (`158.6 KB` to `585.2 KB` each, total `3.54 MB`, well within the ~12-image / 2-3 MB per image budget)
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building brees_student_athletic_academic_center --status` -> clean research write set verified after final commit

Unverified:
- Eye-level close-up mullion counts for Holloway's SE Weist Plaza main fan entrance (`V07->V08`) and East concourse service doors (`V06->V07`) - Street View endpoints are prohibited by Brief Section 6, and Purdue's linked `https://purduesports360.com/` virtual tour is offline (`inactive-tour` as of 2026-12-09; `Gap G1`)
- Exact tree-screened `F2` window count on North 2-story wall `V01->V02` (`2-3` narrow slit bays visible obliquely in `S06A`; `Gap G2`) and ground-level openings along South `V11->V12` behind Mackey's NW ticket wing (`Gap G3`)
- Exact internal `2F` stud-wall partition lines and unrenovated `1F` South locker-suite partitions (`V < -14.8 m`) - no public `2F` or south-apron CAD plan is posted (`Gap G4`)

Skipped (out of scope):
- Modifying `modular/buildings/brees_student_athletic_academic_center.blend` or `build_brees_student_athletic_academic_center*.py` and running Blender - strictly forbidden for second-pass research agents per session addendum Section C

Concerns:
- Baseline asset (`7e5f8b8c9539`) placed Brees's West facade signage, ivy, and banner on Holloway's East wall (`E06`) due to `longest_edge(ring)` and extruded the whole building to a flat `11.5 m` with 52 uniform slit windows; the modeler should rebuild the shell from the 3-tier `UV` massing table in `README.md` Section 3.1 (`D01-D06`) rather than patching individual baseline faces.
