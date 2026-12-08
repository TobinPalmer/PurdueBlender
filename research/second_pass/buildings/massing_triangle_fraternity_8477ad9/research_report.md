STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_triangle_fraternity_8477ad9/README.md: extended provisional 2026-10-30 notes into a construction-ready second-pass exterior dossier (resolved SE corner registration, 1963/1968/1990s/2023 phasing, 20-edge sub-volume map, 2018 3DEP LiDAR roof/terrace/garage/HVAC plane fits, sub-pixel E13 8-bay & E10 4-strip schedules, E09 Delta sign & E16 TRIANGLE letters, NW 1-story garage & E03 West wall details, post-2023 PBR palette, interior presence note, and explicit rear-face gap register)
- research/second_pass/buildings/massing_triangle_fraternity_8477ad9/coverage_matrix.md: created face-by-source coverage matrix across all 20 GIS edges, roof tiers, materials, and interior status
- research/second_pass/buildings/massing_triangle_fraternity_8477ad9/viewpoint_log.json: logged 12 distinct real viewpoints (orthophoto, airborne LiDAR, 7 ground camera positions on SE/E/courtyard/NW-west sides, 2 oblique aerials, and archival 1969/1972 views) with campus XYZ coordinates and Blender camera parameters
- research/second_pass/buildings/massing_triangle_fraternity_8477ad9/discrepancy_checklist.md: ranked 12 concrete discrepancies between first-pass asset `04ea9d4626d5...` and real-building evidence
- research/second_pass/buildings/massing_triangle_fraternity_8477ad9/research_report.md: wrote structured research report
- audit/massing_triangle_fraternity_8477ad9/second_pass/reference_index.json: indexed 16 primary sources with URLs, providers, dates, faces, viewpoints, local paths, and SHA-256 hashes
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/aerial_esri_2023_gis_edges.jpg: staged 2023-02-11 3-inch leaf-off Esri Z20 orthophoto + FID 777 / 2018 LiDAR / campus-XY comparison
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/lidar_3dep_2018_elevation_sections.jpg: staged 2018 3DEP QL2 LiDAR plan height map and 3 orthographic cross-sections
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/photo_se_corner_post2023_homepage.jpg: staged post-2023 overcast neutral-daylight SE corner photograph
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/photo_east_frontal_university_st_dusk.jpg: staged frontal East elevation from N. University St showing windowless E09, Delta crest, stairs, ADA ramp, and E13
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/photo_se_corner_dusk_no_banner.jpg: staged banner-free dusk view confirming all 8 bays of E13
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/photo_se_lawn_oblique_post2023.jpg: staged closer SE courtyard lawn oblique showing E16 TRIANGLE letters, sunken pit wall, terrace, and E10 strips 1-4
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/photo_se_courtyard_sunken_walkout_pre2023.jpg: staged pre-2023 high-clarity courtyard view showing sunken basement walkout French doors and 2x2 sash divisions
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/photo_reentrant_entry_closeup_pre2023.jpg: staged close-up of re-entrant hyphen 2F window, A-frame collar-tie truss, and brick coursing
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/photo_nw_garage_and_west_wall_closeup.jpg: staged close-up of NW 1-story garage (E04-E06) and unpainted buff-pilaster West wall (E03)
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/aerial_flickr_2015_nw_west_oblique.jpg: staged CC-BY 2015 NW airborne oblique showing E08, E07, NW garage, and E03/E19
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/aerial_bcr_2024_east_context.jpg: staged 2024 drone context view confirming SE street corner and monument sign
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/aerial_indiana_multiyear_2005_2023.jpg: staged 2005/2013/2018/2023 orthophoto roof-history comparison
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/archival_debris_1969_perspective.jpg: staged 1969 Purdue Debris p. 356 perspective proving 1963 vs 1968 wing phasing
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/archival_debris_1972_courtyard.jpg: staged 1972 Purdue Debris p. 410 close-up of E13 pilasters and sills
- audit/massing_triangle_fraternity_8477ad9/second_pass/sources/interior_south_wing_west_windows.jpg: staged 2026 lounge interior verifying blank E16 South wall and paired West windows on E03

Verified:
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_triangle_fraternity_8477ad9\refs\analyze_lidar_and_geometry.py"` -> `Z0 = 188.784 m NAVD88 (n=7,231)`; North Wing roof `10.55 m (RMSE 0.026 m, n=1,295)`; SW Wing roof `8.67 m (RMSE 0.045 m, n=1,191)`; NW garage shed roof `3.85 m (12.46 deg, RMSE 0.10 m, n=46)`; West pad `E00-E02` `+0.03 m`; SE terrace `+1.20 m`; SE sunken patio `-2.27 m`
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_triangle_fraternity_8477ad9\refs\compute_exact_schedules_and_stage_sources.py"` -> E13 8-bay 1D homography `RMSE = 0.69 px` (pitch `1.663 m`, bay `1.114 m`, pilaster `0.535 m`, vertical photogrammetric sunken floor `-2.27 m` matching LiDAR `-2.27 m` to `0.00 m`); E10 4-strip 1D homography `RMSE = 0.80 px` (pitch `4.170 m`, strip `1.36 m`); all 15 JPEG sources staged (`80-591 KB` each, all `<= 1600 px`)

Unverified:
- Close ground-level photography of the North parking-lot elevation (`Edge E08`, `28.83 m`) - constrained by 2015 NW oblique aerial `S10` and the `4.17 m` `E10` residential room module (`6` vertical 3-story window channels estimated; rear ground-level exit door and 2023 rear spandrel paint color unverified)
- Close ground-level photography of the stepped-back SW South wall (`Edge E18`, `8.27 m`) and southern ground-floor bays of the West parking-lot wall (`Edge E03/E19`) due to street-tree and parked-car occlusion (`S09` verifies northern bay of `E03` + NW garage `E05`; `S10` shows 4 upper window bays along `E03/E19`)
- Original 1963/1968 Architect of Record name (not published in chapter history, GIS, or 1964-1975 Purdue Debris archives)

Skipped (out of scope):
- Asset modeling, builder edits, Blender execution, and interior layout modeling (`exterior_only` research-only assignment per addendum section C and brief 1.6)

Concerns:
- `sp_render.py` places `SP_Ground` at `min_z` of `Asset_massing_triangle_fraternity_8477ad9`: the modeler must keep `min_z >= 0.00 m` and not excavate the `-2.27 m` SE sunken basement walkout patio below `Z = 0.00 m`.
- First-pass asset `04ea9d4626d5...` lacks an `AssetRoot` object and placed a false portico on `Edge E01` extending `3.83 m` west of `FID 777` (`X = -305.39 m`); adding `AssetRoot` at `(0, 0, 0)` and removing the false West portico will pass both `collection` and `no_footprint_regression` gates.
