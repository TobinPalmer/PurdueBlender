STATUS: DONE

Changed:
- research/second_pass/buildings/massing_house_301841249_f827941/README.md: preserved 2026-10-30 Part I dossier and appended Part II construction-ready exterior specification (calibrated (u,v,z) coordinate frame, 8-vertex main/1F-East-wing decomposition, single/last-return 2018 3DEP LiDAR roof/dormer/chimney heights, complete S/E/N/W opening schedules, 2024 portico & dormer profiles, multi-view material/color table, exterior_only interior note, and residual gaps)
- research/second_pass/buildings/massing_house_301841249_f827941/coverage_matrix.md: created facade-and-feature by source coverage matrix across 14 sources / 9 distinct viewpoints
- research/second_pass/buildings/massing_house_301841249_f827941/viewpoint_log.json: created structured viewpoint log of 9 distinct camera/sensor positions with campus XY, headings, distances, dates, and visibility limits
- research/second_pass/buildings/massing_house_301841249_f827941/discrepancy_checklist.md: created ranked exterior discrepancy checklist against baseline asset SHA d0b2fa56be3b5db1352eddc202b83204012cf18c21b3ce3db9866e793e0e6319 (180-deg N/S facade inversion, 2-story gable vs 4-sided hip + 1F East sunroom, oversized 2F centered portico vs 1F off-center 2024 triangular-gable/barrel-soffit portico, missing S eyebrow/box dormers, N 15.8m shed dormer, W hipped dormer & steel fire escape, and dual brick chimneys w/ East Glenwood crest)
- research/second_pass/buildings/massing_house_301841249_f827941/research_report.md: recorded verified research report in required section 1.8 format
- audit/massing_house_301841249_f827941/second_pass/reference_index.json: indexed all 15 primary visual, aerial, LiDAR, GIS, and municipal permit sources with provenance, SHA-256 hashes, viewpoints, and local paths
- audit/massing_house_301841249_f827941/second_pass/sources/sv_2026_04_south_front.jpg: saved permitted 900x600 snapshot of Apr 2026 South facade (from repo dossier)
- audit/massing_house_301841249_f827941/second_pass/sources/sv_2023_07_south_front_prior_porch.jpg: saved permitted 900x600 snapshot of Jul 2023 South facade for lighting/chronology comparison
- audit/massing_house_301841249_f827941/second_pass/sources/sv_2026_04_ne_east_and_north.jpg: saved permitted 900x600 snapshot of Apr 2026 East sunroom, 2F East chimney/crest, and North rear elevation
- audit/massing_house_301841249_f827941/second_pass/sources/sv_2026_04_sw_west_alley.jpg: saved permitted 1200x780 snapshot of Apr 2026 SW corner, West dormer, and steel fire escape (from neighbor repo dossier audit/massing_house_301841248_fe939c7)
- audit/massing_house_301841249_f827941/second_pass/sources/sv_2026_04_nw_west_alley.jpg: saved permitted 1200x780 snapshot of Apr 2026 NW West wall 2F window, West dormer, and fire escape (from neighbor repo dossier)
- audit/massing_house_301841249_f827941/second_pass/sources/purdue_fscl_south_oblique.jpg: saved downscaled 1600x900 Purdue FSCL close South oblique confirming paired S2-1 sash and trim/eyebrow profiles
- audit/massing_house_301841249_f827941/second_pass/sources/purdue_ag_se_corner_and_sign.jpg: saved downscaled 1111x1468 Purdue Agriculture SE oblique showing monument sign, East sunroom south stoop/window, and 2F crest tip
- audit/massing_house_301841249_f827941/second_pass/sources/weebly_south_entry_and_east_wing.jpg: saved downscaled 1600x1200 official Glenwood Weebly photo showing South entry surround, basement hopper window, and full East sunroom south wall
- audit/massing_house_301841249_f827941/second_pass/sources/weebly_south_portico_closeup.jpg: saved downscaled 1600x1066 official Glenwood Weebly close-up of 9-lite door, sidelights, transoms, '503' numerals, and lap siding courses
- audit/massing_house_301841249_f827941/second_pass/sources/esri_world_imagery_z20_aerial.jpg: saved 768x512 Esri World Imagery zoom-20 leaf-off tile mosaic
- audit/massing_house_301841249_f827941/second_pass/sources/indiana_2023_ortho_3in_clean.jpg: saved 1400x1070 Indiana GIO Spring 2023 3-inch (0.0762 m/px) leaf-off orthophoto
- audit/massing_house_301841249_f827941/second_pass/sources/indiana_2023_ortho_footprint_overlay.jpg: saved registered Purdue GIS FID 794 (v0..v7) + OSM way 301841249 overlay on 2023 3-inch orthophoto
- audit/massing_house_301841249_f827941/second_pass/sources/indiana_2018_ortho_context.jpg: saved 1400x1400 2018 orthophoto block context
- audit/massing_house_301841249_f827941/second_pass/sources/lidar_2018_roof_and_sections.jpg: saved 1500x1080 2018 USGS 3DEP single/last-return LiDAR roof elevation map and E-W / S-N cross-sections

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_house_301841249_f827941\refs\prepare_sources.py` -> saved 14 JPEG snapshots (74 KB - 495 KB, all <= 1600 px and <= 2 MB) with verified SHA-256 hashes and computed unfiltered LiDAR dormer/roof extents
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_house_301841249_f827941\refs\calibrate_and_plot.py` -> horizontal wall scale 3.49 cm/px vs vertical wall scale 3.46 cm/px (0.991 agreement between GIS 25.910 m length and LiDAR 6.50 m eave height)
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building massing_house_301841249_f827941 --status` -> confirmed all modified/created files are strictly inside the building's allowed write set

Unverified:
- Lower/middle center of West alley wall (`u=0.00 m, v=1.5..6.0 m`, 1F/2F) - screened by ornamental flowering tree in `AXD-SV-SW26` and parked pickup truck / 39 m distance in `AXD-SV-NW26`
- Exact bay coordinates on westmost 5 m of North rear wall (`v=9.69 m, u=0.0..5.5 m`) - steep grazing foreshortening in `GLEN-SV-NE26` (~0.5 m positional uncertainty)
- Exact southward projection depth of the Aug 2024 front portico (`estimated 1.95-2.10 m, +-0.25 m`) - City of West Lafayette Permit #27013 log has no public architectural drawings and LiDAR/orthophotos predate Aug 2024
- As-built interior layout and construction year of the extant house - no public Purdue/cooperative floor plans, interior room photos, or historic building permit for original construction were found

Skipped (out of scope):
- Interior research and `interior_layout.md` - building mode is `exterior_only` (Addendum section C & Brief section 1.6)
- Asset/builder edits and Blender renders - research-only agent role (Addendum section C)

Concerns:
- Baseline asset `d0b2fa56be3b5db1352eddc202b83204012cf18c21b3ce3db9866e793e0e6319` has a single mesh `House_301841249` without an `AssetRoot` empty (`audit/glenwood_fid794/fresh_open_validation.json`), whereas `AGENT_BRIEF.md` section 5 / section 10 rule 9 requires `AssetRoot` at identity inside `Asset_massing_house_301841249_f827941`; noted in `README.md` Part II.1 so the modeler satisfies the collection gate while keeping campus world vertex coordinates intact.
