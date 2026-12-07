STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/README.md: replaced provisional dossier with full second-pass exterior brief, resolved chronology (1973 garage, 1985-86 VIC, 2014 PGSC), FID526-vs-LiDAR alignment, 54-course vertical schedule, per-face opening schedule, and material/gap tables
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/coverage_matrix.md: added faces and features x sources coverage matrix plus exterior-only interior presence table
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/viewpoint_log.json: logged 8 inspected reference viewpoints with local XY coordinates, headings, heights, dates, and limitations
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/discrepancy_checklist.md: ranked 6 concrete asset discrepancies against SHA f3133fc447a1... with measured target geometry
- research/second_pass/buildings/massing_purdue_graduate_student_center_af9c5c7/research_report.md: recorded verified commands, unverified surfaces, skipped items, and boundary concerns
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/reference_index.json: indexed 16 public visual, LiDAR, ortho, GIS, and archival sources with provenance and SHA-256 hashes
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/sources/ref01_purdue_ogsps_pgsc_main_wide.jpg: downscaled 1600x900 snapshot of official 1920x1080 wide front photo (Purdue OGSPS)
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/sources/ref02_purdue_ogsps_pgsc_close_oblique.jpg: 900x523 close oblique snapshot of storefront, soffit, sign, and SE arcade piers (Purdue OGSPS)
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/sources/ref03_pgsg_pgsc_colonnade_wide_crop.jpg: 560x324 wider right-side crop showing full 6-pier colonnade and SE garage ramp (PGSG)
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/sources/ref04_purdue_earchives_2007_oblique_aerial.jpg: 1560x900 crop of 2007 Purdue e-Archives oblique aerial showing 1-story roof, 3-bay SE arcade, and S brick face
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/sources/ref05_wikimedia_hawkins_elevated_south_view.jpg: 1600x473 crop of Wikimedia Commons elevated view from Hawkins Hall showing host garage upper deck and stair tower
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/sources/ref06_indianamap_leafoff_ortho_closeup.jpg: 1600x1600 IndianaMap ~0.08m/px leaf-off orthophoto showing collinear roof coping and SE arcade pier shadows
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/sources/ref07_indianamap_osm_local_xy_overlay.jpg: 1100x1100 local-XY metric grid overlay with OpenStreetMap way/1103303762
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/sources/ref08_esri_world_imagery_z20_mosaic.jpg: 1536x1024 Esri World Imagery zoom-20 tile mosaic
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/sources/ref09_usgs_3dep_indiana_2017_lidar_section.jpg: 1500x750 plan and SW-to-NE cross-section from 74,562 USGS 3DEP / Indiana 2017 QL2 LiDAR points
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/sources/ref10_purdue_official_campus_map_2026_h5.jpg: 1085x1169 crop of 2026 Purdue Campus Map grid H5 showing PGSC/PGNW boundary split
- audit/massing_purdue_graduate_student_center_af9c5c7/second_pass/sources/ref11_pgsc_brick_course_and_window_detail.jpg: 740x1048 4x detail crop from REF-01 verifying 54 brick courses, 4-brick pier width, and soldier-course spandrels

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_purdue_graduate_student_center_af9c5c7\refs\lead_geo\local_courses_and_ept_lidar.py` -> `Saved 74562 LiDAR points for IN_Statewide_Opt2_B2_2017! Z min/max: 187.67 219.76`
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_purdue_graduate_student_center_af9c5c7\refs\lead_geo\analyze_lidar_cloud.py` -> `SW_sidewalk_front_of_PGSC_cls2 median: 190.18 m`, `PGSC_1story_projecting_roof_all median: 194.19 m (+4.01 m)`, `PGSC_SW_parapet_coping_edge p75: 194.50 m (+4.32 m)`, `SE_freestanding_arcade_beam_top p75: 194.50 m (+4.32 m)`
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_purdue_graduate_student_center_af9c5c7\refs\lead_geo\build_audit_sources.py` -> `Wrote reference_index.json with 16 sources.`
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building massing_purdue_graduate_student_center_af9c5c7 --status` -> verified only research write-set paths are modified

Unverified:
- Close-up ground-level opening details on the 21.14 m South face (`v2-v1`) - occluded by courtyard trees in aerials (`REF-04`, `REF-06`) and zero ground-level public photos exist across Purdue, e-Archives, Commons, Flickr, or KartaView
- Interior-of-garage partition walls (`v1-v0`, `v0-v8`, `v8-v7`, `v7-v6`) and exact NW inner transition (`v_NE = -10.2 .. -6.8 m`) - enclosed inside host `PGNW` ground parking deck with no public interior garage photos; internal Purdue GIS floorplan path (`G:\GIS\web_pages\html_pages\VIC.html`) and Archives `UA62` PDFs (HTTP 403) are not publicly accessible
- Original 1973/1985/2014 architect and contractor names - not published in public Purdue Board of Trustees, Physical Facilities, or firm portfolio pages (only CE Solutions 2007 garage structural repair documented)

Skipped (out of scope):
- Interior layout modeling and room dimensions (`exterior_only` mode per `AGENT_BRIEF.md` §1.6)
- Asset `.blend` inspection in Blender, builder edits, and `status.json`/`HANDOFF.md` updates (owned by Opus modeler partner per `AGENT_BRIEF.md` §1.7)

Concerns:
- The 3-bay freestanding brick arcade (`Piers 4-6`, `Bays 3-5`) continues dead-straight SE from `v2` (`Pier 3`) for `20.5-21.4 m` to local `(7.3, -29.2)` in reality (`REF-02`, `REF-06`, `REF-07`, `REF-09`), but lies outside both `FID 526` (`PGSC`) and `FID 550` (`PGNW`) and `14.4 m` south of `buildings.json` `local_bounds_m` (`ymin = -14.799 m`); default chosen in the dossier is to terminate `Asset_massing_purdue_graduate_student_center_af9c5c7` cleanly at `Pier 3` (`v2`) so `no_footprint_regression` passes, and flag the unassigned plaza screen wall for master integration.
