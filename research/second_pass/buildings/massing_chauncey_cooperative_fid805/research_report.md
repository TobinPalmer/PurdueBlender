# Chauncey Cooperative (`massing_chauncey_cooperative_fid805`) — Second-Pass Research Report

```
STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_chauncey_cooperative_fid805/README.md: created construction-ready second-pass exterior dossier (Sections 1-9: 1894-95 Ellsworth Lot #16 construction, 1921-37 fraternity/club & 1937 Chauncey Cooperative chronology, 2004 window & Summer 2014 roof/chimney-removal reconciliation, Purdue GIS FID 805/732 vs Tippecanoe L37 + 2018 LiDAR 4-volume footprint crosswalk, RANSAC roof plane table, per-face/per-floor opening schedules, Victorian porch/oval-window/fire-escape 3D profiles, multi-light color calibration, exterior_only glazing constraints, construction brief, and explicit gap register G1-G2)
- research/second_pass/buildings/massing_chauncey_cooperative_fid805/coverage_matrix.md: tabulated exterior evidence coverage across all elevations, sub-volumes, roof slopes, porch elements, and materials against sources S01-S14 and GIS/LiDAR records
- research/second_pass/buildings/massing_chauncey_cooperative_fid805/viewpoint_log.json: logged 9 distinct exterior camera/sensor positions in local asset metres with perspective/sensor derivations, capture dates, and visibility limits
- research/second_pass/buildings/massing_chauncey_cooperative_fid805/discrepancy_checklist.md: documented ranked discrepancies D1-D6 against first-pass asset modular/buildings/massing_chauncey_cooperative_fid805.blend (SHA ce6fa6770e4fc76546f50f7a3889a84bdc0ed676e6ea10e1cb9c06d6757242ef) and builder modular/buildings/build_chauncey_cooperative_fid805.py
- research/second_pass/buildings/massing_chauncey_cooperative_fid805/research_report.md: recorded Changed / Verified / Unverified / Skipped / Concerns summary in required brief 1.8 format
- audit/massing_chauncey_cooperative_fid805/second_pass/reference_index.json: indexed 14 saved visual/diagnostic snapshots (S01-S14) and 3 geospatial/archival records with URLs, providers, capture/retrieval dates, local viewpoints, pixel dimensions, byte sizes, and SHA-256 hashes
- audit/massing_chauncey_cooperative_fid805/second_pass/sources/s01_pcc_2008_09_east_north_5mp_full.jpg: downscaled 1600x1200 JPEG from 2576x1932 Kodak Z730 original showing East Front Gable, Wraparound Porch, monument sign, and complete North elevation (2008-09-22)
- audit/massing_chauncey_cooperative_fid805/second_pass/sources/s02_east_north_5mp_1to1_detail_crops.jpg: 1600x1200 4-panel 1:1 native-pixel crop sheet proving 0.110 m clapboard courses, 'CHAUNCEY' pediment, spindle frieze, pierced block balustrade, '215' post, 1.22 m jog window, and North oval window
- audit/massing_chauncey_cooperative_fid805/second_pass/sources/s03_ics_2004_2007_multi_epoch_front_porch.jpg: 1500x620 multi-epoch sheet (2004 sunny, 2005 overcast, 2007 straight-on frontal porch proving solid South-of-door wall & wide 1F North-of-door cottage window)
- audit/massing_chauncey_cooperative_fid805/second_pass/sources/s04_ics_2014_04_north_2f_outward_park_view.jpg: downscaled 1600x1200 JPEG from North 2F window looking North over driveway bollards & Tommy Johnston Park (2014-04-10)
- audit/massing_chauncey_cooperative_fid805/second_pass/sources/s05_ics_2014_south_1f_and_east_2f_window_crosscheck.jpg: 1600x640 interior-outward glazing cross-check for South 1F chapter room windows and East 2F FRUP window (2014)
- audit/massing_chauncey_cooperative_fid805/second_pass/sources/s06_debris_1956_p466_south_cross_gable_and_porch.jpg: 1600x1150 archival scan crop (1956 Debris p. 466) proving South Cross-Gable 2x2 fenestration, 2F steel fire escape, and rock-faced block foundation
- audit/massing_chauncey_cooperative_fid805/second_pass/sources/s07_debris_1950_1968_east_se_porch_obliques.jpg: 1600x1120 archival scan composite (1950 & 1968 Debris) proving SE wraparound porch return & 1F South ell window
- audit/massing_chauncey_cooperative_fid805/second_pass/sources/s08_debris_1993_1994_1997_porch_and_entry_details.jpg: 1600x1060 archival scan composite (1993, 1994 & 1997 Debris) proving East steps, '215' post, 1F North cottage window, and SE block balustrade coping
- audit/massing_chauncey_cooperative_fid805/second_pass/sources/s09_indianamap_2023_ortho_3in_clean.jpg: unaltered 1200x1200 2023 leaf-off 3-inch IndianaMap orthophoto proving post-2014 medium-grey shingle roof, chimney removal, and extant South fire escape
- audit/massing_chauncey_cooperative_fid805/second_pass/sources/s10_indianamap_2013_ortho_3in_clean.jpg: unaltered 1200x1200 2013 leaf-off 3-inch IndianaMap orthophoto exposing East front gable & pre-2014 chimney shadow
- audit/massing_chauncey_cooperative_fid805/second_pass/sources/s11_block_context_2023_and_esri_imagery.jpg: 1600x840 neighborhood context (2023 IndianaMap +/-85m & Esri World Imagery +/-90m)
- audit/massing_chauncey_cooperative_fid805/second_pass/sources/s12_ortho_2023_calibrated_footprint_reconciliation.jpg: 1200x1200 calibrated 1-metre local grid over 2023 orthophoto reconciling Purdue GIS FID 805/732 with Tippecanoe L37 structural sub-polygons
- audit/massing_chauncey_cooperative_fid805/second_pass/sources/s13_lidar_2018_plan_and_sections.jpg: 1600x1050 2018 USGS 3DEP QL2 LiDAR plan height scatter and RANSAC-fitted E-W / N-S structural cross-sections
- audit/massing_chauncey_cooperative_fid805/second_pass/sources/s14_first_pass_180deg_reversal_comparison.jpg: 1600x620 baseline audit comparison visually proving the first-pass 180-degree East-West reversal

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_chauncey_cooperative_fid805\scripts\verify_dossier.py` -> `VERIFY_OK: 14 sources (max 710458 bytes, all sha256 matched), 9 distinct exterior viewpoints, 5 dossier files`
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building massing_chauncey_cooperative_fid805 --status` -> `(clean)` after final git_sync commit

Unverified:
- Ground-level door and window positions on the 1-story West rear shed addition (`X = -11.95..-8.06 m`), 1-story SW rear mudroom (`X = -9.03..-6.56 m`), and West/SW 2F rear walls facing the private parking lot (`G1`) - wall planes, eaves, and roof slopes (`4.27:12`, `2.31:12`, `15.5:12`) are measured in 2018 QL2 LiDAR (`S13`) and 2023 3-inch orthophoto (`S09`), while Tippecanoe County Assessor Cyclical Photos (`RIMG0224-0227.JPG`) return HTTP `403` on `beacon.schneidercorp.com`
- Post-2014 restoration status of the left black shutter on the East attic louver (`G2`) - both shutters are present in `2004-2005` (`S03A-B`), the left shutter was missing in `2008-09-22` (`S01`), and unofficial Google Street View endpoints are prohibited (`AGENT_BRIEF.md` §6)

Skipped (out of scope):
- Interior layout modeling and `interior_layout.md` (`mode: exterior_only` per `AGENT_BRIEF.md` §1.6 and `SESSION_2026-12-08.md` §C)
- Editing `modular/buildings/massing_chauncey_cooperative_fid805.blend`, `modular/buildings/build_chauncey_cooperative_fid805.py`, or running Blender (forbidden for research agents per `SESSION_2026-12-08.md` §C)

Concerns:
- First-pass `massing_chauncey_cooperative_fid805.blend` lacks `AssetRoot`, builds the entire house **180 degrees backwards** (front gable, porch, steps, and sign on the West `-X` parking side instead of East `+X` S. Chauncey Ave), extrudes a 2-story wall across the North gravel driveway (`FID 805` `V04..V08` shadow artifact), and uses a floating `13.3 m` barn gable instead of the `12.50 m` 4-way cross-gable/cross-hip roof; the modeler must rebuild the exterior shell in the verified East-facing orientation while preserving `placement_origin_xy_m = [476.038305, -651.340747]` and trimming/aligning carried-over interior slabs so none intersect the `z = +3.02..+3.88 m` North oval stairwell window.
```
