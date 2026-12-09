# Delta Chi (`delta_chi`) — Second-Pass Research Report

```
STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/delta_chi/README.md: created construction-ready second-pass exterior dossier (Sections 1-9: 1952 Alpha Delta Pi original build & Oct 4, 1986 $800k North Wing addition chronology, 1994/2024 Delta Chi occupancy reconciliation, GIS-IND-409891 / GIS-PURDUE-813 / OSM-301840867 footprint crosswalk, 2018 USGS 3DEP QL2 LiDAR RANSAC roof/monitor/chimney/portico table, per-face/per-floor opening schedules, 3D architectural profile specs, multi-light color calibration, exterior_only interior inventory & slab height constraints, construction brief, and explicit gap register G1-G3)
- research/second_pass/buildings/delta_chi/coverage_matrix.md: tabulated exterior evidence coverage across all wings, elevations, roof slopes, dormers, entrances, and materials against sources S01-S15 and GIS/LiDAR datasets
- research/second_pass/buildings/delta_chi/viewpoint_log.json: logged 9 distinct exterior camera/sensor positions in local asset metres with EXIF GPS/bearing derivations, focal lengths, capture dates, and visibility limits
- research/second_pass/buildings/delta_chi/discrepancy_checklist.md: documented ranked discrepancies D1-D6 against first-pass asset modular/buildings/delta_chi.blend (SHA 9b3df6a36a3de940b08f1319e6bbffd475b7c5083615e90e240160025f20e696) and builder modular/buildings/build_delta_chi.py
- research/second_pass/buildings/delta_chi/research_report.md: recorded Changed / Verified / Unverified / Skipped / Concerns summary for the research pass
- audit/delta_chi/second_pass/reference_index.json: indexed 15 saved visual reference/diagnostic snapshots (S01-S15) and 5 geospatial/baseline records with URLs, providers, capture/retrieval dates, local viewpoints, dimensions, byte sizes, and SHA-256 hashes
- audit/delta_chi/second_pass/sources/s01_501russell_2020_07_south_sunny.jpg: downscaled 1800x1350 JPEG snapshot of sunlit South Elevation, central pediment, and Dormer D-S4 (2020-07-23)
- audit/delta_chi/second_pass/sources/s02_501russell_2020_09_south_close_sunny.jpg: downscaled 1800x1350 JPEG snapshot of medium-close South Elevation oblique showing gas meter, sashes, portal, and SE box bay (2020-09-15)
- audit/delta_chi/second_pass/sources/s03_501russell_2021_08_south_overcast_wide.jpg: downscaled 1800x1350 JPEG snapshot of diffuse overcast South Elevation, stoop, sidewalk, and retaining wall (2021-08-06; also chapter hero image)
- audit/delta_chi/second_pass/sources/s04_501russell_2021_08_south_pediment_stoop.jpg: downscaled 1800x1350 JPEG snapshot from 2.2 m further south clearing foliage below pediment (2021-08-06)
- audit/delta_chi/second_pass/sources/s05_south_facade_1to1_detail_crops.jpg: 1800x1350 4-panel 1:1 detail crop sheet from 4032x3024 originals proving brick courses, 0.30 m wall step, 4-12-4 tripartites, 2x4 brick grille, and 5-section SE box bay
- audit/delta_chi/second_pass/sources/s06_debris_1953_p388_se_oblique.jpg: 1239x938 archival scan crop (1953 Debris p. 388) proving 1952 construction and complete East Gable End fenestration + chimney CH-E
- audit/delta_chi/second_pass/sources/s07_debris_1960_p455_full_south_9bay.jpg: 1182x1600 archival scan (1960 Debris p. 455) proving leaf-off West Bays S-1..S-3, all 6 South dormers, and West chimney CH-W
- audit/delta_chi/second_pass/sources/s08_debris_1988_p135_east_501_entrance.jpg: 1778x1051 archival scan crop (1988 Debris p. 135) proving frontal geometry of the Oct 1986 East '501' portico, cheek walls, and 3-handrail steps
- audit/delta_chi/second_pass/sources/s09_debris_1987_addition_and_2001_deltachi.jpg: 1800x1196 composite scan of 1987 Debris p. 131 (Oct 4, 1986 $800k addition dedication) and 2001 Debris p. 184 (Delta Chi at 501 Russell St)
- audit/delta_chi/second_pass/sources/s10_indianamap_2023_ortho_3in_clean.jpg: 1200x1200 unaltered 2023 leaf-off 3-inch IndianaMap orthophoto showing charcoal shingle roof and sunlit South bays
- audit/delta_chi/second_pass/sources/s11_indianamap_2013_ortho_3in_clean.jpg: 1200x1200 unaltered 2013 leaf-off 3-inch IndianaMap orthophoto proving stepped monitor, 6 East dormers, smooth 0-dormer West slope, 2-flue chimneys, and 5 West HVAC units
- audit/delta_chi/second_pass/sources/s12_esri_world_imagery_z20_context.jpg: 1280x1280 Esri World Imagery zoom-20 tile stitch confirming cross-gable massing and Russell St block context
- audit/delta_chi/second_pass/sources/s13_ortho_2013_calibrated_local_metre_grid.jpg: 1200x1200 calibrated 1-metre local coordinate grid over 2013 3-inch orthophoto
- audit/delta_chi/second_pass/sources/s14_lidar_2018_plan_and_sections.jpg: 1600x1100 2018 QL2 3DEP LiDAR plan-view height scatter and fitted E-W / N-S structural cross-sections
- audit/delta_chi/second_pass/sources/s15_501russell_se_living_room_window_crosscheck.jpg: 1600x1200 SE Living Room interior cross-check confirming East Gable 1F south window and South 5-section box bay glazing

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\delta_chi\scripts\verify_dossier.py` -> `VERIFY_OK: 15 sources (max 998863 bytes, all sha256 matched), 9 viewpoints, 5 dossier files`
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building delta_chi --status` -> `(clean)` after final git_sync commit

Unverified:
- Ground-level 1F/2F window counts and exact sash divisions on the 1986 North Stem flanking East bays, West basketball-court/alley wall, and North rear wall/vestibule (G1) - no public street-level photos exist in permitted repositories; Tippecanoe County Assessor Cyclical Photos (`R0021987-R0022009.JPG`) are gated behind HTTP 403 on `beacon.schneidercorp.com`
- Ground-level 1F/2F window placement on the 1952 South Wing West Gable End (`X = -13.15 m`) and short 6 m NW/NE courtyard return walls (G2) - occluded from public South/SE photo angles; chimney `CH-W` and dormers `D-SN-W/E` are measured from 2018 LiDAR and 3-inch orthophotos
- Post-2024 exterior Greek letter signage on the East portico or NE monument sign (G3) - `deltachipurdue.org` reuses the 2021-08-06 South photo (`S03`) showing no South Greek letters, and no post-2024 street-level East photo is publicly posted

Skipped (out of scope):
- Interior layout modeling and `interior_layout.md` (`mode: exterior_only` per `AGENT_BRIEF.md` §1.6 and `SESSION_2026-12-08.md` §C)
- Editing `modular/buildings/delta_chi.blend`, `modular/buildings/build_delta_chi.py`, or running Blender (forbidden for research agents per `SESSION_2026-12-08.md` §C)

Concerns:
- First-pass asset `delta_chi.blend` lacks `AssetRoot`, reverses the principal entrance onto the East Gable End, uses a truncated 9.25 m hipped pyramid instead of the 11.26 m cross-gable + stepped monitor roof, and places an attic slab at `z = 7.50 m` that bisects 3rd-floor/dormer windows; the second-pass builder must rebuild the exterior shell from the verified coordinates and adjust the carried-over schematic 3F slab to `z = +6.85 m`.
```
