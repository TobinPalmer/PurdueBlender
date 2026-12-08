# Kappa Sigma (`massing_kappa_sigma_c1b36ec`) — Second-Pass Research Report

STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_kappa_sigma_c1b36ec/README.md: created construction-ready exterior dossier covering 1920s/1956/2000-2001 phase history, current vs fraternal signage reconciliation, `(u, v, z)` coordinate/footprint specification, 2018 QL2 LiDAR roof/massing table, per-face/per-floor opening schedules, signature Tudor details, calibrated multi-view material map, interior evidence inventory, and explicit gap register.
- research/second_pass/buildings/massing_kappa_sigma_c1b36ec/coverage_matrix.md: created face-by-face and feature-by-feature exterior source coverage matrix.
- research/second_pass/buildings/massing_kappa_sigma_c1b36ec/viewpoint_log.json: logged 16 distinct ground, elevated, courtyard-deck, and multi-angle leaf-off aerial viewpoints with camera/sensor geometry and visibility limits.
- research/second_pass/buildings/massing_kappa_sigma_c1b36ec/discrepancy_checklist.md: documented `D1`–`D11` against the saved first-pass asset (`6b153f748658ff...`, `kappa_sigma_preview.png`).
- research/second_pass/buildings/massing_kappa_sigma_c1b36ec/research_report.md: recorded verified proofs, unverified rear/alley sub-items, skipped items, and modeling concerns.
- audit/massing_kappa_sigma_c1b36ec/second_pass/reference_index.json: indexed all 16 primary/archive/ortho/Sanborn/LiDAR/GIS reference packages with URLs, providers, dates, SHA-256 hashes, faces, and viewpoints.
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/308north_exterior_01_south_frontal.jpg: downscaled `1800x1197` frontal South elevation snapshot (`EXT-01`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/308north_exterior_02_south_elevated.jpg: downscaled `1800x1197` elevated South full-width view from Grant St Garage (`EXT-02`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/308north_exterior_03_southwest_oblique.jpg: downscaled `1800x1197` SW oblique showing West Gable, West side-entry awning porch, and Connector (`EXT-03`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/308north_exterior_04_southeast_halftimber.jpg: downscaled `1800x1197` SE oblique showing East Half-Timbered Gable and 3 East projecting window hoods (`EXT-04`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/308north_exterior_05_portal_terrace_closeup.jpg: downscaled `1800x1197` (`46.08 px/m` native) frontal close-up of Center-West Gable, Central Tudor Hall, twin 3-ribbed chimneys, 3 dormers, Roman-arched portal, and Front Terrace (`EXT-05`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/308north_exterior_06_north_courtyard_deck.jpg: `1086x1448` photograph on the `z = 4.45 m` 2nd-floor North Courtyard Timber Deck under `z = 7.15 m` 3rd-floor deck joists (`EXT-06`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/chiks_snow_elevated_south_leaf_off.jpg: `844x400` winter leaf-off elevated view resolving tree-hidden West Connector (`2xF2 + 2xF1`) and East Gable (`F2 paired + F1 5-part arch`) openings plus central jerkinhead gablet (`CHIKS-SNOW`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/chiks_2003_garage_elevated_south.jpg: `298x198` spring 2003 leaf-off elevated view proving West Gable `2x3` grid (`CHIKS-2003-ELEV`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/chiks_2003_winter_southwest_oblique.jpg: `344x157` winter 2003 leaf-off oblique confirming West Gable `2x3` grid (`CHIKS-2003-SW`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/chiks_2001_dedication_arch_portal.jpg: `800x572` Oct 2001 dedication close-up of 3-order Roman-arched brick portal, limestone imposts/keystone, and fanlight (`CHIKS-2001-ARCH`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/chiks_2019_front_brick_crest_detail.jpg: downscaled `1600x1593` (`3009x2996` native) close-up of Tudor brick bond (`67 mm` course pitch), lintels/sills, copper chimney flashing, and fraternal insignia (`CHIKS-2019-BRICK`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/indiana_gio_2013_ortho_3in_east_lean.jpg: `1600x1200` EPSG:3857 registered 3-inch IGIO leaf-off ortho exposing West wall, 3 West dormers, and 4 North dormers (`ORTHO-2013`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/indiana_gio_2018_ortho_6in_nadir.jpg: `1600x1200` EPSG:3857 registered 6-inch IGIO true-nadir ortho (`ORTHO-2018`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/indiana_gio_2023_ortho_3in_south_lean.jpg: `1600x1200` EPSG:3857 registered 3-inch IGIO 2023-02-11 leaf-off ortho (`ORTHO-2023`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/indiana_gio_2005_ortho_6in_west_lean.jpg: `1600x1200` EPSG:3857 registered 6-inch IGIO west-lean ortho exposing sunlit East wall and 3 East window hoods (`ORTHO-2005`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/loc_sanborn_1951_sheet64_308_north.jpg: `1500x1067` Library of Congress 1951 Sanborn Map Sheet 64 crop (`SANBORN-1951`).
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/evidence_lidar_2018_and_footprint_zones.jpg: `1500x950` 2018 QL2 LiDAR height map + FID 804 66-vertex ring diagram.
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/evidence_ortho_4way_and_dormer_ruler.jpg: `1600x1120` 4-way registered ortho comparison with 2 m `(u, v)` grid, FID 804, and LiDAR 410022 overlays.
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/evidence_material_swatches_calibrated.jpg: `1600x960` multi-view sRGB swatch verification sheet.
- audit/massing_kappa_sigma_c1b36ec/second_pass/sources/lidar_2018_ql2_metrics.json: structured 2018 QL2 LiDAR (`in2018_30001885_12`, 11,652 pts) ground and roof elevation metrics.

Verified:
- Direct visual inspection via `read_file` of `kappa_sigma_preview.png`, all 6 `308northstreet.com` exterior images, `chikappasigma` archive/newsletter images, `SANBORN-1951` Sheet 64, and 1:1/annotated diagnostic sheets (`verify_south_west_1to1.jpg`, `verify_south_east_1to1.jpg`, `evidence_ortho_4way_and_dormer_ruler.jpg`, `evidence_lidar_2018_and_footprint_zones.jpg`, `evidence_material_swatches_calibrated.jpg`).
- `python ...\quant_lidar_and_detail_sheets.py` & `zoom_and_verify_all_faces.py` -> live Purdue GIS `FID 730` matches cached `FID 804` (`66` vertices) with `max vertex diff = 0.000000 m`; `in2018_30001885_12.copc.laz` COPC clip (`11,652` pts, `Z_ref = 187.90 m NAVD88`) establishes Central Jerkinhead ridge `15.73 m`, West Wing ridge `13.38 m`, Connector ridge `13.44 m`, East Half-Timber ridge `12.64 m`, CW South ridge `12.05 m`, CW North ridge `11.85 m`, West/East chimney tops `13.89 m / 13.77 m`, 2-tier North Courtyard Deck `4.45 m / 7.15 m`, and Front Terrace `0.82 m / 1.80 m`.
- `python ...\calibrate_facade_dimensions_and_sanborn.py` -> verified pixel-box sRGB statistics across sun/shade/nadir (`M1`–`M12`) and `21.43 px/course` (`~67 mm` brick course pitch) on `CHIKS-2019-BRICK`.

Unverified:
- `[G1]` Outer North (rear) vertical brick walls (`v = 19.46, 19.33, 14.57 m`, F1–F2 window counts beneath the 4 measured North dormers) — unphotographed from the private rear parking lot across all public web/archive sources and in self-shadow in leaf-off orthophotos.
- `[G2]` Ground-level (`z = 0..4.45 m`) courtyard enclosure/doors underneath the `z = 4.45 m` 2nd-floor North Courtyard Timber Deck — occluded overhead in aerials/LiDAR and below camera height in `EXT-06`.
- `[G3]` Fine sash muntin divisions on northern West-alley F1/F2 bays (`u = 0.41 m, v > 5 m`) and East F1 brick base (`u = 41.72 m`) — seen only in 3-in/6-in aerial obliques and steep raking `EXT-03/04`.

Skipped (out of scope):
- Asset `.blend` editing, builder creation/editing, and Blender renders (research-only assignment, addendum section C).
- Detailed interior layout modeling/research (`exterior_only` mode, brief 1.6; 30 public interior gallery photos noted in `README.md` Section 7.1).

Concerns:
- **Footprint interpretation (`D2` / `G4`):** Blindly extruding all 66 vertices of `Purdue GIS FID 804` creates saw-tooth wall fins out of roof dormers/window hoods and cuts a `4.8 m` shadow-clip notch (`v60..v03`) into the steep north roof slope of the Central Hall. Building straight wing walls (`including Central/NE north wall at v = 14.57 m`) while placing dormers/hoods at their upper levels stays 100% within `FID 804` outer world XY bounds (`[353.574..396.106] x [-153.698..-131.247]`) and satisfies `no_footprint_regression`.
- **Signage era (`D8`):** Current `2024–2025` photos (`EXT-01..05`, `308 North Street`) have the raised `KΣ` letters and Star-and-Crescent wall badge removed while keeping the 2 permanent limestone plaques and SE monument frame; dossier specifies modeling the current physical state without removable `KΣ` wall letters.
