STATUS: DONE

Changed:
- research/second_pass/buildings/biochemistry_building/README.md: authored construction-ready exterior dossier (4-phase history, 34-edge GIS/6-wing decomposition, per-face/per-floor opening schedules, architectural profiles, 2018 3DEP LiDAR elevation constraints, material/color calibration, exterior-only interior note, and gap register)
- research/second_pass/buildings/biochemistry_building/coverage_matrix.md: tabulated per-wing, per-edge, and per-floor exterior coverage (OBS / MEAS / BIM-EST / EST / UNSEEN) plus provisional interior status note
- research/second_pass/buildings/biochemistry_building/viewpoint_log.json: logged 15 distinct viewpoints across contemporary ground close-ups, archival elevations/obliques, campus aerials, multi-epoch orthophotos, 3DEP LiDAR, and labeled architectural BIM context
- research/second_pass/buildings/biochemistry_building/discrepancy_checklist.md: documented 2 baseline gate failures (missing AssetRoot, stray brush/image paths) and 12 ranked architectural discrepancies against baseline SHA dec85d7132a4
- research/second_pass/buildings/biochemistry_building/research_report.md: recorded verified findings, commands, unverified gaps, out-of-scope items, and concerns per AGENT_BRIEF.md section 1.8
- audit/biochemistry_building/second_pass/reference_index.json: indexed all 17 saved JPEG source snapshots (S01-S17 with SHA-256 hashes, dimensions, viewpoints, licenses) and 4 vector/text records (D01-D04)
- audit/biochemistry_building/second_pass/sources/s01_purdue_events_east_entrance_color.jpg: saved contemporary color close-up of East 175 S University St entrance (BIOCHEMISTRY lintel, 4 pilasters, reliefs, fluted stone light pylons)
- audit/biochemistry_building/second_pass/sources/s02_purdue_campus_map_south_portico_color.jpg: saved contemporary color close-up of South Portico entrance (hanging hex lanterns, triple-fluted lintel, dark-bronze sash)
- audit/biochemistry_building/second_pass/sources/s03_esri_2023_ortho_clean.jpg: saved stitched 2023-02-11 IGIO 3-inch leaf-off Esri z20 orthophoto mosaic
- audit/biochemistry_building/second_pass/sources/s04_esri_2023_gis_edge_overlay.jpg: saved 2023 3-inch orthophoto overlaid with Purdue GIS FID 238/549 edges E00-E33
- audit/biochemistry_building/second_pass/sources/s05_indiana_2023_tight_roof_ortho.jpg: saved tight 2023 IGIO roof orthophoto resolving all 17 dormers, cupola, penthouse, and exhaust stacks
- audit/biochemistry_building/second_pass/sources/s06_multi_epoch_orthos_2005_2023.jpg: saved 4-panel multi-epoch IndianaMap orthophoto comparison (2005, 2013, 2018, 2023)
- audit/biochemistry_building/second_pass/sources/s07_lidar_2018_dsm_and_sections.jpg: saved 2018 USGS 3DEP QL2 LiDAR DSM plan and E-W / N-S elevation cross-sections
- audit/biochemistry_building/second_pass/sources/s08_earchives_pb114_east_elevation.jpg: saved Purdue e-Archives pbuildings:114 full 19-bay East elevation and cupola view
- audit/biochemistry_building/second_pass/sources/s09_earchives_pb113_1956_east_ne_oblique.jpg: saved Purdue e-Archives pbuildings:113 dated 1956-09-14 East oblique
- audit/biochemistry_building/second_pass/sources/s10_earchives_pb115_se_corner_oblique.jpg: saved Purdue e-Archives pbuildings:115 leaf-off SE corner two-point oblique
- audit/biochemistry_building/second_pass/sources/s11_earchives_pb112_sw_south_east_oblique.jpg: saved Purdue e-Archives pbuildings:112 wide SSE oblique covering all 11 South bays and 19 East bays
- audit/biochemistry_building/second_pass/sources/s12_debris_1945_south_portico_closeup.jpg: saved 1945 Debris high-res plate proving AGRICULTURAL CHEMISTRY entablature frieze and reliefs
- audit/biochemistry_building/second_pass/sources/s13_debris_1942_1938_building_south_oblique.jpg: saved 1942 Debris pre-ivy view of original 1938 South Wing and basement plinth windows
- audit/biochemistry_building/second_pass/sources/s14_debris_1957_color_south_facade.jpg: saved 1957 Debris color view confirming red clay-tile roof and green-copper barrel dormers
- audit/biochemistry_building/second_pass/sources/s15_earchives_aerial_obliques_1978_2003.jpg: saved multi-angle e-Archives campus aerial crops (pb:2117 N/courtyard view, pb:2782 cupola skyline)
- audit/biochemistry_building/second_pass/sources/s16_earchives_pb2088_1978_south_aerial_zoom.jpg: saved pbuildings:2088 1978 South-to-North Ag Campus aerial crop
- audit/biochemistry_building/second_pass/sources/s17_synthesis_oisc_bim_study_context.jpg: saved labeled non-photographic Synthesis Inc. OISC renovation BIM context study for 1981 Annex

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\biochemistry_building\step2_lidar_osm.py` -> `Total LiDAR points saved: 50016 from tiles ['in2018_29951880_12.copc.laz']` (Z0_east = 188.989 m NAVD88; 1938/52 flat deck +15.54 m; cupola finial +24.66 m; 1981 roof +12.54 m; penthouse +18.39 m; W stair tower +15.35 m; hyphen +11.93 m; inner corner +5.50 m; NW annex +4.39 m)
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\biochemistry_building\step4_export_sources.py` -> exported 17 JPEG snapshots (24.2 KB to 526.7 KB, all <= 1600 px long edge) with verified SHA-256 checksums
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building biochemistry_building --status` -> verified clean scoping restricted to `research/second_pass/buildings/biochemistry_building/` and `audit/biochemistry_building/second_pass/`

Unverified:
- Close street-level photographic window counts on the 1981 Southwest Annex (`Wing F`, edges `E17-E24`) - occluded from public streets and absent from Wikimedia/e-Archives/KartaView; massing is LiDAR/ortho-measured while wall fenestration relies on Synthesis Inc.'s OISC renovation BIM model (`S17`, labeled `BIM-EST`)
- Exact ground-floor utility door/louver arrangement inside the shaded NW service courtyard (`Wing C` `E28-E29`, `Wing D` `E00-E01`, and lower `E27`) - concealed in winter orthophoto shadow and distant aerial resolution
- Current 2020s bay-by-bay distribution of window room-AC units on unphotographed flanks (`E04`, `E08`, `E09`, `E13`) - contemporary close-ups (`S01`, `S02`) cover the central East and South porticos only

Skipped (out of scope):
- Interior layout modeling and `interior_layout.md` - building is `mode: exterior_only` (brief section 1.6 / addendum section C; existing interior evidence recorded as a short note in `coverage_matrix.md`)
- Blender asset or builder edits and baseline renders - forbidden for second-pass research agents (addendum section C)
- Unmapped pitched-glass greenhouse (`X=[-15,-6], Y=[16,28.5]`) outside Purdue GIS `FID 238/549` - excluded from structural wall shell to prevent `no_footprint_regression` gate failure

Concerns:
- Baseline asset `modular/buildings/biochemistry_building.blend` (`dec85d7132a4...`) currently fails both the `collection` gate (no `AssetRoot` empty object) and the `portability` gate (`prepared_scan` found a linked Blender 4.5 brush library and an external preview PNG path), in addition to modeling 5 uniform flat-topped stories instead of 3 stories + dormered clay-tile hip roof + cupola; the modeler should rebuild cleanly with `sp_kit.py`'s `Asset` helper while carrying over or re-creating the ground-floor lab props behind real window cutouts.
