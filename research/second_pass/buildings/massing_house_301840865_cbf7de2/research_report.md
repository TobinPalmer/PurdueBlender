# Kappa Alpha Theta (`massing_house_301840865_cbf7de2`) — Second-Pass Research Report

STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_house_301840865_cbf7de2/README.md: created construction-ready exterior dossier establishing 1957/1992/2015 architectural chronology, resolving the first-pass Nebraska `kappaalphatheta-rho.com` photo misattribution and 90-degree orientation error, defining exact local and `(u, v, z)` coordinate transforms on the 14-vertex `FID 786`/`693` perimeter, tabulating 2018 QL2 LiDAR roof/wing/chimney plane measurements, per-face/per-floor opening schedules, signature loggia/relief/parlor-window profiles, multi-view calibrated material sRGB ranges, interior status/evidence notes (`exterior_only` mode), and explicit gap register `G1`–`G3`.
- research/second_pass/buildings/massing_house_301840865_cbf7de2/coverage_matrix.md: created 11-zone exterior facade, courtyard, porch, and roof source coverage matrix distinguishing high-res photo, wide/archival photo, 3-in/6-in off-nadir orthophoto, LiDAR/GIS measured, and estimated (`[E]`) elements.
- research/second_pass/buildings/massing_house_301840865_cbf7de2/viewpoint_log.json: logged 13 distinct eye-level frontal, upward oblique, recessed-loggia close-up, archival, and opposing leaf-off aerial viewpoints (`VP-01`..`VP-13`) with campus/local XYZ estimates, bearings, and visibility limits.
- research/second_pass/buildings/massing_house_301840865_cbf7de2/discrepancy_checklist.md: documented `D1`–`D9` against baseline asset SHA `20dc22e31a3fa189e258b1d22084cbbc646dbdfdc4b643c30a9510f61652bdcd` (`build_kappa_alpha_theta.py` and `audit/kappa_alpha_theta/fresh_open_preview.png`).
- research/second_pass/buildings/massing_house_301840865_cbf7de2/research_report.md: recorded verified checks, unresolved visibility gaps, skipped out-of-scope items, and legacy ID/datum concerns.
- audit/massing_house_301840865_cbf7de2/second_pass/reference_index.json: indexed `S01`–`S14` with URLs, providers, capture/retrieval dates, pixel dimensions, byte sizes, SHA-256 hashes, faces covered, and viewpoints.
- audit/massing_house_301840865_cbf7de2/second_pass/sources/s01_igio_2013_2023_ortho_uv_rulers.jpg: saved 3-inch IGIO 2013 & 2023 leaf-off orthophoto pair with `FID 786` overlay and 2 m `(u, v)` coordinate rulers (`237,918` bytes).
- audit/massing_house_301840865_cbf7de2/second_pass/sources/s02_igio_4year_2005_2023_fid786.jpg: saved 4-epoch IGIO 2005/2013/2018/2023 leaf-off comparison with labeled `v0`..`v13` vertices (`436,733` bytes).
- audit/massing_house_301840865_cbf7de2/second_pass/sources/s03_esri_z20_site_and_osm_context.jpg: saved Esri World Imagery z20 context mosaic comparing `FID 786` (cyan) against `OSM way/301840865` (yellow, 525 N. Russell St.) (`164,768` bytes).
- audit/massing_house_301840865_cbf7de2/second_pass/sources/s04_lidar_2018_ql2_plan_and_sections.jpg: saved 16,141-point 2018 Indiana 3DEP QL2 LiDAR elevation map and fitted E–W / N–S cross-sections (`368,137` bytes).
- audit/massing_house_301840865_cbf7de2/second_pass/sources/s05_east_russell_full_elevation.jpg: saved full East N. Russell St. street elevation showing both the 1957 SE ranch parlor wing and 1992 3-story classical wing (`73,328` bytes).
- audit/massing_house_301840865_cbf7de2/second_pass/sources/s06_east_loggia_frontal_bid_day.jpg: saved high-res frontal Bid Day elevation of the `KAPPA ALPHA THETA` entablature, Tuscan columns, spandrels, and `607` pier plaque (`556,357` bytes).
- audit/massing_house_301840865_cbf7de2/second_pass/sources/s07_east_oblique_north_bays.jpg: saved SE-to-NW upward oblique proving the two northern outer bays (`Bays 5 & 6`) beyond the loggia entablature (`557,782` bytes).
- audit/massing_house_301840865_cbf7de2/second_pass/sources/s08_east_spandrel_reliefs_and_columns.jpg: saved close-up detail pair of carved Theta spandrel relief plaques, Tuscan column capital, and Bay 5/6 arched F1 windows (`474,697` bytes).
- audit/massing_house_301840865_cbf7de2/second_pass/sources/s09_loggia_doors_terrace_and_plinth.jpg: saved 4-panel close-up of recessed main double entrance doors + 4-pane arched transom, loggia dado/soffit, NE downspout, and stone water-table plinth (`752,097` bytes).
- audit/massing_house_301840865_cbf7de2/second_pass/sources/s10_loggia_left_span_and_north_lot_views.jpg: saved left loggia span proof (`distyle-in-antis`) and outward porch/parking-lot context toward 600 N. Russell LCC & Tarkington Hall (`669,541` bytes).
- audit/massing_house_301840865_cbf7de2/second_pass/sources/s11_ortho_offnadir_wall_zooms.jpg: saved 4-panel off-nadir orthophoto wall zooms covering sunlit North Courtyard wall, South walls, West wall + 3-flue chimney, and East porch/North entry walk (`251,716` bytes).
- audit/massing_house_301840865_cbf7de2/second_pass/sources/s12_historic_1957_rendering_and_debris.jpg: saved 1957 architectural rendering and 1964/1965 *Purdue Debris* exterior/living-room photos proving the surviving SE ranch wing (`424,513` bytes).
- audit/massing_house_301840865_cbf7de2/second_pass/sources/s13_panhellenic_2026_loggia_and_courtyard.jpg: saved 2026 Purdue Panhellenic composite showing loggia brass carriage lantern and courtyard ivy-clad arched opening (`222,225` bytes).
- audit/massing_house_301840865_cbf7de2/second_pass/sources/s14_calibrated_material_color_swatches.jpg: saved 8-material multi-illumination sRGB comparison chart (`137,435` bytes).

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_house_301840865_cbf7de2\scripts\analyze_lidar_and_footprint.py` -> `FID 786 vs live FID 693 max vertex delta: 0.00000000 m (14 vertices)` and extracted `16,141` points from `in2018_29951885_12.copc.laz` (`Z0 = 189.59 m NAVD88`).
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_house_301840865_cbf7de2\scripts\refine_s04_s14.py` -> fitted single-side LiDAR roof slopes (`Mass A East = 24.33 deg`, `Mass A West = 15.42 deg`, `Mass B = 13.69-13.81 deg`, `Mass C = 13.82-14.08 deg`, `Mass D = 13.69-14.32 deg`) and verified `S04` & `S14` SHA-256 hashes.
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_house_301840865_cbf7de2\scripts\write_json_indexes.py` -> `Wrote reference_index.json with 14 entries` and `Wrote viewpoint_log.json with 13 viewpoints` (all source JPEGs `73 KB`–`752 KB`, `<= 1600 px` long edge).

Unverified:
- `Gap G1` (North parking-lot wall `v = 36.82..39.93 m` and West parking-drive wall `u = 0.00 m` exact window bay counts and sash divisions) - no public eye-level ground photography faces these two off-street parking elevations; footprints, eaves/ridges, the West 3-flue chimney (`v = 16.8..18.8 m`), and both North/West entry walks are measured from `IGIO 2013` and `2018 QL2 LiDAR`.
- `Gap G2` (Inner Courtyard East `u = 21.30 m`, West `u = 11.40 m`, and South `v = 13.20 m` exact window bay rhythms) - enclosed private quadrangle lacks ground-level perimeter photos aside from `S13` top-left (`arched opening`) and sunlit North Courtyard wall in `IGIO 2023` (`S11`).
- `Gap G3` (East `Bay 1` at `v = 12.30 m` lower F1 opening & `Mass C` SW `u = 0..4 m` south wall) - partially screened by mature street/lawn trees in `S05` and `S11`.

Skipped (out of scope):
- Blender asset inspection, rendering, builder edits, and interior room modeling (`exterior_only` research-agent scope per `SESSION_2026-12-08.md` Section C and `AGENT_BRIEF.md` Sections 1.6 & 1.7).

Concerns:
- First-pass `audit/kappa_alpha_theta/house_2019.jpg` and `house_2021.jpg` are proven to be Rho Chapter at the University of Nebraska–Lincoln (`kappaalphatheta-rho.com`) and caused the baseline asset to face 90 degrees wrong (`-Y` South instead of `+X` East) with a fictional gable; the second-pass builder must rebuild from scratch using `S01`–`S14` rather than patching the first-pass shell.
- `Purdue GIS FID 786` exhibits a `~0.6–0.75 m` westward horizontal datum offset relative to `IGIO 2013` and `2018 QL2 LiDAR`; keeping outer walls aligned to `FID 786` in local coordinates preserves `no_footprint_regression` against `manifest.json`.
