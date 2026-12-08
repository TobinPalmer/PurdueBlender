# Kappa Kappa Gamma (`massing_house_301840871_5d1bc06`) — Second-Pass Research Report

STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_house_301840871_5d1bc06/README.md: created construction-ready exterior dossier covering 1936/1958/1991/2009-2014 architectural chronology, `(u, v, z)` coordinate/footprint specification, 2018 QL2 LiDAR massing and mansard profile table, per-face/per-floor opening schedules, signature French Provincial details, calibrated multi-view material map, interior status/evidence inventory, and explicit gap register.
- research/second_pass/buildings/massing_house_301840871_5d1bc06/coverage_matrix.md: created face-by-face and feature-by-feature exterior source coverage matrix across 11 facade and roof zones.
- research/second_pass/buildings/massing_house_301840871_5d1bc06/viewpoint_log.json: logged 12 distinct ground, elevated, close-up, archival leaf-off, and multi-angle 3-in/6-in aerial viewpoints with camera/sensor geometry and occlusion limits.
- research/second_pass/buildings/massing_house_301840871_5d1bc06/discrepancy_checklist.md: documented `D1`–`D10` against the saved first-pass asset (`2f43bc1890e1...`, `audit/kappa_kappa_gamma_fid782/`).
- research/second_pass/buildings/massing_house_301840871_5d1bc06/research_report.md: recorded verified proofs, unverified north-wall/muntin items, skipped items, and modeling concerns.
- audit/massing_house_301840871_5d1bc06/second_pass/reference_index.json: indexed all 17 photographic, archival, Sanborn, orthophoto, LiDAR, GIS, and calibrated material reference packages with URLs, providers, dates, SHA-256 hashes, faces, and viewpoints.
- audit/massing_house_301840871_5d1bc06/second_pass/sources/purdue_flickr_2017_courtyard_east.jpg: `1024x683` frontal East courtyard photograph (`FLICKR-2017`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/kappapedia_southeast_full_courtyard.jpg: `515x359` SE oblique resolving the 1991 North Wing East bowed bay window, 3 F2 bays, 2 East dormers, South bay/dormer, and SW corner turret (`KP-SE-OBLIQUE`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/kappapedia_2020_elevated_courtyard.jpg: `828x608` elevated 2020 courtyard view confirming the South Wing East bay window, North return, and 5 Central Spine bays (`KP-2020-ELEV`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/kappapedia_2020_sunlit_windows_closeup.jpg: `828x546` sunlit close-up proving 8-light (`2x4`) paired F1 casement/sash windows behind summer shrubs (`KP-2020-WALL`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/kappapedia_2021_portal_and_nw_loggia.jpg: `1080x1527` close-up proving the carved blue-grey portal pilasters, 4-light transom, 6-panel oak door, segmental-arched tympanum + lantern, Greek `K K Gamma` letters, scroll railings, dentil cornice, copper downspouts, and open F1 NW recessed loggia (`KP-2021-ENTRY`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/kappapedia_2021_rostone_ashlar_detail.jpg: `1080x1499` close-up of `305 mm` (`12-in`) Rostone ashlar running-bond block coursing, sills, and 2-tier louvered shutters (`KP-2021-ASHLAR`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/the_key_1937_feb_p08_rostone_account.jpg: downscaled `1185x1700` February 1937 *The Key* p. 8 Rostone architectural account (`KEY-1937-P08`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/the_key_1959_spring_p07_south_addition.jpg: downscaled `1171x1700` Spring 1959 *The Key* p. 7 winter leaf-off view of the 1958 South Wing East street facade and dining bay window (`KEY-1959-P07`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/the_key_2014_summer_p11_azure_oasis.jpg: `1147x1480` Summer 2014 *The Key* p. 11 `"Azure Oasis"` courtyard oblique (`KEY-2014-P11`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/loc_sanborn_1951_sheet61_325_waldron.jpg: `1600x1539` Library of Congress 1951 Sanborn Map Sheet 61 crop of `325 Waldron St` (`SANBORN-1951`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/indiana_gio_2013_ortho_3in_west_wall.jpg: `1600x1600` EPSG:3857 registered 3-inch IGIO leaf-off ortho exposing the West alley wall and all roof dormers (`ORTHO-2013`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/indiana_gio_2023_ortho_3in_south_wall.jpg: `1600x1600` EPSG:3857 registered 3-inch IGIO 2023-02-11 leaf-off ortho exposing the sunlit South parking-lot wall (`ORTHO-2023`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/indiana_gio_2018_ortho_6in_nadir.jpg: `1600x1600` EPSG:3857 registered 6-inch IGIO near-nadir ortho (`ORTHO-2018`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/indiana_gio_2005_ortho_6in_east_lean.jpg: `1600x1600` EPSG:3857 registered 6-inch IGIO west-offset ortho exposing sunlit East elevations (`ORTHO-2005`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/evidence_ortho_ruler_and_fid782.jpg: `1528x1076` side-by-side `2 m` `(u, v)` ruler & `FID 782` vertex overlay on `ORTHO-2013` and `ORTHO-2023`.
- audit/massing_house_301840871_5d1bc06/second_pass/sources/evidence_lidar_2018_profile_and_zones.jpg: `1400x960` 2018 QL2 LiDAR elevation raster + measured Central Spine E–W mansard cross-section (`z = 6.75 -> 11.07 m`).
- audit/massing_house_301840871_5d1bc06/second_pass/sources/evidence_material_swatches_calibrated.jpg: `1500x880` 14-swatch multi-view sRGB comparison sheet.
- audit/massing_house_301840871_5d1bc06/second_pass/sources/lidar_2018_ql2_metrics.json: structured 2018 QL2 LiDAR (`in2018_29951885_12`, `26,441` pts) ground and roof metrics.

Verified:
- Direct visual inspection via `read_file` of all 5 first-pass renders (`exterior_preview.png`, `exterior_courtyard.png`, `entrance_detail.png`, `top_preview.png`, `interior_cutaway.png`), `FLICKR-2017`, KappaPedia photos (`KP-SE-OBLIQUE`, `KP-2020-ELEV`, `KP-2020-WALL`, `KP-2021-ENTRY`, `KP-2021-ASHLAR`), *The Key* rendered issues (`1937`, `1959`, `2014`), `SANBORN-1951` Sheet 61, all 4 IGIO orthophotos, and `1 m` `(u, v)` diagnostic zoom sheets (`zoom_south_wall_2023_1m_grid.jpg`, `zoom_west_wall_2013_1m_grid.jpg`, `zoom_north_wing_2013_2023_1m_grid.jpg`, `evidence_lidar_2018_profile_and_zones.jpg`, `evidence_material_swatches_calibrated.jpg`).
- `python ...\quant_kkg_all.py` -> live Purdue GIS `FID 685` matches cached `FID 782` (`12` vertices) to `0.00000000 m`; `in2018_29951885_12.copc.laz` COPC clip (`26,441` pts, `Z_ref = 190.50 m NAVD88`) proves `6.65 m` gutter, `6.75 m` mansard lower break, `46.5 deg` (`12.6:12`) mansard slope, `9.20 m` dormer caps, `9.26 m` SW 3-story flat parapet roof (`6.80 m` outer west step), `9.85 m` North Wing SW sub-mansard, `11.07 +- 0.03 m` flat upper mansard deck, `11.95 m` South chimney, and `12.07 m` North chimney.
- `python ...\fix_swatches.py` -> verified median sRGB swatches (`M1`–`M14`) and SHA-256 hashes across all 18 files in `audit/massing_house_301840871_5d1bc06/second_pass/sources/` (`all <= 468 KB`).

Unverified:
- `[G1]` North vertical Rostone wall (`v = 39.12 m, u = 1.40..24.08 m`) F1–F2 window counts beneath the measured `11.20 m` North continuous shed dormer and `u = 22.0 m` NE dormer — shaded across all leaf-off orthophotos and facing a private walled pergola patio with no public ground-level photo.
- `[G2]` Fine sash muntin bar counts on the West alley (`u = 1.40 m`, `7` measured bay columns) and South parking-lot (`v = 0.00 m`, `3` measured wall bays + `4` shed-dormer bays) elevations — bay centers are measured in `3-inch` (`0.076 m/px`) aerial obliques, while `2x4` / `2x3` muntin divisions are inferred from building-wide uniformity.
- `[G3]` Ground-level utility doorway/window detail on the narrow SW stepped service strip (`u = 0.00..3.60 m, v = 0.00..11.10 m`) beneath its measured `z = 9.26 m` / `6.80 m` flat roofs.

Skipped (out of scope):
- Asset `.blend` editing, builder creation/editing, and Blender renders (research-only assignment, addendum section C).
- Interior layout research/modeling (`exterior_only` mode, brief 1.6; first-pass interior clipping defects and *The Key* 1937/1959/2014 interior evidence documented in `README.md` Section 7.1).

Concerns:
- **Severe first-pass exterior clipping & below-grade defects (`D1`, `D2`):** Current `House_301840871` places a `z = -2.80 m` basement slab, 16 wooden courtyard benches, concave fan triangles, a `z = 3.8..6.9 m` partition wall, and a floating bronze pipe outside the building envelope, which also drops `sp_render.py`'s ground plane by `2.80 m`. Modeler must clip/remove all below-grade (`z < 0.00 m`) and out-of-footprint geometry while preserving valid in-bounds above-grade interior objects (`brief 1.6`).
- **East 1st-floor bay window projection (`D5`):** Main structural walls follow `FID 782` (`u = 24.08 m` & `19.06 m`), while the two proven 1st-floor stone bay windows project `+0.85 m` (`North Wing`, `X ≈ -378.90 m`) and `+0.75 m` (`South Wing`, `X ≈ -383.97 m`). Keep structural walls strictly on `FID 782` and note the `+0.46 m` `X_max` bay projection in `change_log.md` for `no_footprint_regression`.
