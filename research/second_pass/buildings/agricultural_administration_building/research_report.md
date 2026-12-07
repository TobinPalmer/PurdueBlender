STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/agricultural_administration_building/README.md: replaced provisional 2-photo stub with full exterior dossier (1908 Daggett + post-1978 East-wing extension chronology, 24-edge GIS geometry, merged 2-tile 3DEP LiDAR vertical/roof plane measurements, per-face/per-floor opening schedules, trim profiles, materials, SP_Ground constraint, and interior presence note)
- research/second_pass/buildings/agricultural_administration_building/coverage_matrix.md: mapped 17 exterior faces/features against sources S01-S12
- research/second_pass/buildings/agricultural_administration_building/viewpoint_log.json: logged 14 camera/aerial/LiDAR viewpoints with approximate local coordinates, bearings, and limitations
- research/second_pass/buildings/agricultural_administration_building/discrepancy_checklist.md: ranked 12 exterior discrepancies between first-pass 6-object asset and real building
- research/second_pass/buildings/agricultural_administration_building/research_report.md: worker report in think-like-claude section 10 format
- audit/agricultural_administration_building/second_pass/reference_index.json: provenance, URLs, authors, licenses, capture/retrieval dates, faces, viewpoints, local paths, and SHA-256 hashes for S01-S12
- audit/agricultural_administration_building/second_pass/sources/aerial_esri_2023_clean.jpg: stitched 2023-02-11 Indiana GIO 3-inch orthophoto via Esri Z20 tiles (1470x1190)
- audit/agricultural_administration_building/second_pass/sources/aerial_esri_2023_gis_overlay.jpg: Esri Z20 orthophoto with numbered GIS FID 267 edges 0-23
- audit/agricultural_administration_building/second_pass/sources/aerial_esri_2023_local_grid.jpg: Esri Z20 orthophoto with 5 m local asset XY coordinate grid
- audit/agricultural_administration_building/second_pass/sources/lidar_3dep_2018_elevation_sections.jpg: merged Indiana 3DEP QL2 LiDAR elevation map and 3 orthographic cross-sections (1500x1050)
- audit/agricultural_administration_building/second_pass/sources/photo_purdue_ag_north_elevation.jpg: downscaled Purdue Agriculture full North front elevation (1600x1050)
- audit/agricultural_administration_building/second_pass/sources/photo_purdue_oap_north_nw_oblique.jpg: downscaled Purdue OAP North oblique showing stair, portal, and West pavilion (1600x1050)
- audit/agricultural_administration_building/second_pass/sources/photo_purdue_agcomm_north_ne_banner.jpg: downscaled Purdue AgComm North oblique banner (1600x578)
- audit/agricultural_administration_building/second_pass/sources/photo_purdue_news_2017_north_lawn.jpg: downscaled 2017 overcast leaf-off North facade photo (1600x1199)
- audit/agricultural_administration_building/second_pass/sources/photo_purdue_stories_2023_east_entry.jpg: 2023 East accessible entrance AGAD3 close-up (660x825)
- audit/agricultural_administration_building/second_pass/sources/archival_pbuildings_120_north_full.jpg: Purdue e-Archives c.1909 full 11-bay North facade (639x432)
- audit/agricultural_administration_building/second_pass/sources/archival_pbuildings_121_ne_oblique.jpg: Purdue e-Archives c.1909 NE oblique showing North and East facades (638x498)
- audit/agricultural_administration_building/second_pass/sources/archival_pbuildings_1313_1918_nw_oblique.jpg: Purdue e-Archives 1918 NW oblique showing North and West facades (639x458)
- audit/agricultural_administration_building/second_pass/sources/archival_pbuildings_2862_nw_west_face.jpg: Purdue e-Archives c.1909 NW postcard exposing full 5-bay West facade (639x436)
- audit/agricultural_administration_building/second_pass/sources/archival_pbuildings_3054_ne_debris_uncropped.jpg: Purdue e-Archives uncropped Debris NE photograph matching first-pass A2 (1200x869)
- audit/agricultural_administration_building/second_pass/sources/archival_pbuildings_2046_south_aerial_1925.jpg: Purdue e-Archives c.1923-25 SSE low-altitude aerial resolving 7-bay South courtyard, 4-bay West wing south wall, and 3-bay 1-story flat terrace (592x510)
- audit/agricultural_administration_building/second_pass/sources/archival_pbuildings_2018_south_aerial_1929.jpg: Purdue e-Archives 1929 South campus aerial (638x424)
- audit/agricultural_administration_building/second_pass/sources/archival_pbuildings_2088_south_aerial_1978.jpg: Purdue e-Archives 1978-11-04 South campus aerial proving East wing 3-bay south extension is post-1978 (606x510)

Verified:
- `python complete_lidar_and_photogrammetry.py` -> merged 92,264 returns across `in2018_29951880_12` and `in2018_29951885_12`, fitted all 12 roof planes (`rmse 0.058-0.137 m`, primary pitch `38.1 deg`, main ridge `21.28 m`, eave `14.66 m`, N pediment `21.4 deg` to `16.72 m`, W terrace `3.43 m`)
- `python -c "import json..."` -> `JSON OK: audit/agricultural_administration_building/second_pass/reference_index.json 12` and `JSON OK: research/second_pass/buildings/agricultural_administration_building/viewpoint_log.json 14`, all 17 staged JPEGs <= 737 KB and <= 1600 px
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building agricultural_administration_building --status` -> confirmed only owned research/source paths modified or untracked

Unverified:
- Contemporary post-2000 ground-level close-up photos of the South courtyard walls (`Edges E12, E13-E17, E18`) and West facade (`Edge E00`) - no public non-Street-View ground photos found in Purdue sites, Wikimedia Commons, Flickr, or e-Archives; layouts are constrained by 1909-1978 archival photos/aerials (`S10, S12`), 2023 3-inch ortho sunlit lintels (`S01`), 2018 LiDAR (`S02`), and OSM entrances (`S11`)
- Exact construction year of the post-1978 3-bay southward extension of the East wing - bounded between 1978-11-04 (`S12 pb 2088`) and 2013 (`S09`), present built form verified in 2024 photo `S08`

Skipped (out of scope):
- Interior layout research and floor-plan modeling (exterior-only mode per brief 1.6; BEP floor plans require Purdue login)
- Two `All Rights Reserved` Flickr photos (`S08 courthouselover/53919953823` and `S09 jacistarkey/9403214551`) retained in local cache (`cache/agricultural_administration_building/refs/helper2_external/`) and indexed in `reference_index.json`, not copied into git-tracked `sources/`

Concerns:
- `sp_render.py` places `SP_Ground` at `min_z` of `Asset_agricultural_administration_building`; although the real East accessible entrance (`AGAD3`) sits in a `-1.13 m` sunken walk between retaining walls, modeling below `Z = 0.0` would float the entire building above `SP_Ground`, so dossier instructs keeping `min_z >= 0.0 m`.
