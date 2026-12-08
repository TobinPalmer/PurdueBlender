STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_house_301840872_582df9d/README.md: created construction-ready second-pass exterior research dossier resolving 1951/1959/1990/1999 phasing, 14-edge GIS wall mapping, 2018 3DEP QL2 LiDAR roof/eave-step/dormer/chimney/patio plane fits, per-face/per-floor opening schedules, architectural profile depths, multi-view PBR material palette, interior-evidence note, and explicit gap register
- research/second_pass/buildings/massing_house_301840872_582df9d/coverage_matrix.md: created face-and-feature by source coverage matrix across all 14 GIS edges, roof elements, materials, and interior presence
- research/second_pass/buildings/massing_house_301840872_582df9d/viewpoint_log.json: logged 12 distinct real viewpoints (2 off-nadir 3-inch orthophotos, airborne LiDAR, 2020 elevated SE Purdue News hero photo, 5 ground-level East/West/detail camera positions, and 3 archival 1960–1993 exterior views) with campus XYZ coordinates and Blender camera estimates
- research/second_pass/buildings/massing_house_301840872_582df9d/discrepancy_checklist.md: ranked 12 concrete discrepancies between first-pass asset `3db02b872bef...` and real-building evidence
- research/second_pass/buildings/massing_house_301840872_582df9d/research_report.md: recorded structured verification, gaps, and modeling constraints
- audit/massing_house_301840872_582df9d/second_pass/reference_index.json: indexed 16 primary sources with URLs, providers, licenses, capture/retrieval dates, covered faces, camera viewpoints, local paths, byte sizes, and SHA-256 hashes
- audit/massing_house_301840872_582df9d/second_pass/sources/s01_igio_2013_2023_ortho_1m_rulers.jpg: staged 2013 & 2023-02-11 3-inch leaf-off orthophotos with FID 783 perimeter and 1 m campus-XY rulers
- audit/massing_house_301840872_582df9d/second_pass/sources/s02_igio_multiyear_2005_2023_context.jpg: staged 2005/2013/2018/2023 orthophoto roof-history comparison and 160 m 3rd & Waldron context
- audit/massing_house_301840872_582df9d/second_pass/sources/s03_lidar_3dep_2018_planes_and_sections.jpg: staged 2018 3DEP QL2 LiDAR plan height map, E-W & S-N cross-sections, and fitted plane metrics
- audit/massing_house_301840872_582df9d/second_pass/sources/s04_purdue_news_2020_elevated_se_hero.jpg: staged official 2020 Purdue News elevated SE oblique photograph from University St Parking Garage
- audit/massing_house_301840872_582df9d/second_pass/sources/s05_purdue_news_2020_south_east_detail.jpg: staged 1:1 native-pixel calibration crop & coordinate grid on South (`E00`) and East (`E04-E13`) elevations
- audit/massing_house_301840872_582df9d/second_pass/sources/s06_chapter_2018_east_pavilion_303_closeup.jpg: staged winter overcast neutral-daylight close-up of Neo-Georgian stucco pavilion, barrel dormer, `ΔΓ` letters, transoms, and `"303"` limestone plaque
- audit/massing_house_301840872_582df9d/second_pass/sources/s07_chapter_2018_east_full_frontal.jpg: staged full-width East frontal chapter photograph showing `E13`, `E06-E12`, and `E04` wings
- audit/massing_house_301840872_582df9d/second_pass/sources/s08_panhellenic_2026_entrance_and_porch.jpg: staged contemporary Purdue Panhellenic entrance door/transom/lantern and porch-wall composite
- audit/massing_house_301840872_582df9d/second_pass/sources/s09_chapter_2014_brick_window_shutter_detail.jpg: staged close-up of polychrome red/clinker brickwork, white mortar, `8-over-8` sash, white wood spandrel apron, rowlock sill, and shutters
- audit/massing_house_301840872_582df9d/second_pass/sources/s10_west_and_south_offnadir_and_bidc_view.jpg: staged native 3 cm/px off-nadir West (`2013`) & South (`2023`) facade strips plus Shive-Hattery `BIDC` dusk view of SW/West silhouette
- audit/massing_house_301840872_582df9d/second_pass/sources/s11_debris_1960_1977_original_ushaped_house.jpg: staged 1960 & 1977 *Purdue Debris* exterior views proving the Feb 1959 U-shaped Georgian brick house
- audit/massing_house_301840872_582df9d/second_pass/sources/s12_debris_1972_1990_1993_2000_evolution.jpg: staged 1972/1990/1993/2000 *Purdue Debris* proof sheet (brick quoins, 1989-90 West addition, 1993 East steps, and c. 1994-99 stucco courtyard infill)
- audit/massing_house_301840872_582df9d/second_pass/sources/s13_purdue_bot_2025_exhibit_a_map.jpg: staged Dec 12, 2025 Purdue Board of Trustees Exhibit A location map & `$8.3M` acquisition/leaseback summary
- audit/massing_house_301840872_582df9d/second_pass/sources/s14_interior_evidence_2018_overview.jpg: staged 2018 resident blog interior overview for brief 1.6 presence documentation and window-blind glazing reference

Verified:
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_house_301840872_582df9d\refs\step9_lidar_and_pnp_calibration.py"` -> `Z0 = 188.714 m NAVD88 (n=378)`; Central flat EPDM deck `Z = 10.751 m (RMSE 0.022 m, n=298)`; West 1990 hip `22.83 deg, eave 8.059 m (RMSE 0.020 m, n=176)`; East 1959 hip `18.37 deg, eave 8.724-8.80 m (RMSE 0.086 m, n=153)`; North hip `22.88 deg (RMSE 0.020 m, n=91)`; SW & NW cross-gables `10.930 m & 10.854 m`; NE & SE brick chimneys `12.412 m & 11.656 m`; East patio deck `+1.018 m (n=131)`
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_house_301840872_582df9d\refs\step11_calibration_and_stage_sources.py"` -> East barrel dormer crown `Z = 9.83 m` intersecting East hip plane at `X = -383.05 m (residual -0.003 m)`; 14 source JPEGs staged (`116-620 KB` each, all `<= 1600 px` long edge, SHA-256 verified)

Unverified:
- Ground-level photography of the North parking-lot elevation (`Edge E03`, `22.43 m`) - faces a private shadowed dead-end parking row with zero public street views; massing, `-0.75 m` eave step, and NW cross-gable (`10.85 m`) are measured from 3DEP LiDAR + 3-inch orthos, while window layout is constrained as a labeled symmetrical estimate mirroring `Edge E00`
- Close ground-level photography of the West rear alley lower-floor (`L1`) sills and service door behind the ADA ramp (`Edges E01-E02`, `29.49 m`) - `L2` 9-bay rhythm, canopy roof (`Z = 2.65-3.15 m`), and L-shaped ramp are measured from `IGIO 2013` 3-inch West-lean imagery and LiDAR
- Original 1958-1959 and c. 1994-1999 Architects of Record names (not published in chapter blogs, Purdue GIS, or 1958-2007 *Purdue Debris* volumes)

Skipped (out of scope):
- Asset modeling, builder scripts, Blender execution, and interior layout modeling (`exterior_only` research-only assignment per addendum section C and brief 1.6)

Concerns:
- First-pass asset `3db02b872bef...` has a severe rotated-axis roof bug (`+6.0 m` cantilevered mid-air gable on East), places its front porch on the wrong street (`South Edge E00` instead of `East Waldron St Edges E06-E12`), and lacks an `AssetRoot` empty.
- Real site grade slopes `+1.50 m` up from East Waldron St (`188.714 m`) to the West alley (`190.211 m`) and `+1.71 m` to the North lot (`190.426 m`); because `sp_render.py` places `SP_Ground` flat at `min_z`, the modeler must enforce `min_z = 0.000 m` across all geometry and extend brick walls cleanly to `Z = 0.000 m`.
