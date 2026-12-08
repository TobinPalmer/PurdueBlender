STATUS: DONE_WITH_CONCERNS

Changed:
- audit/massing_the_moosehead_lounge_f81529e/second_pass/sources/s01_esri_z20_2023_ortho_clean.jpg: saved unaltered 2023-02-11 IGIO 3-inch leaf-off Z20 orthophoto mosaic over 434 N Grant St
- audit/massing_the_moosehead_lounge_f81529e/second_pass/sources/s01b_esri_z20_2023_south_gable_zoom.jpg: saved off-nadir South gable 2F window/trim detail and registered OSM/Assessor XY overlay
- audit/massing_the_moosehead_lounge_f81529e/second_pass/sources/s02_lidar_3dep_2018_elevation_sections.jpg: saved 4-panel 2018-04-20 3DEP QL2 LiDAR elevation map and W-E / S-N cross-sections with 8 fitted roof planes
- audit/massing_the_moosehead_lounge_f81529e/second_pass/sources/s03_indiana_current_imagery_footprint_conflict.jpg: saved downscaled JPEG of Indiana Current Imagery vs conflicting 2018 merged polygon 409924
- audit/massing_the_moosehead_lounge_f81529e/second_pass/sources/s04_wayback_multi_epoch_2014_2025.jpg: saved 2014-2025 Esri Wayback multi-epoch comparison proving c.2019-2020 gray-to-brown re-roofing
- audit/massing_the_moosehead_lounge_f81529e/second_pass/sources/s05_purdue_earchives_pb2613_2007_oblique.jpg: saved Purdue e-Archives pbuildings/2613 SW->NE oblique context and Grant/Lutz zoom
- audit/massing_the_moosehead_lounge_f81529e/second_pass/sources/s06_purdue_earchives_pb2618_2007_oblique.jpg: saved Purdue e-Archives pbuildings/2618 SE->NW oblique context and Grant/Lutz zoom
- audit/massing_the_moosehead_lounge_f81529e/second_pass/sources/s07_assessor_parcel_sketch_osm_plan.jpg: saved registered plan of Parcel 79-07-19-227-011.000-026, Assessor Sketch FEATID 131177-131180, SHAARD 157-333-13100, OSM Ways 910910470-910910486, and 5 entrances
- audit/massing_the_moosehead_lounge_f81529e/second_pass/sources/s08_weida_442_grant_context.jpg: saved adjacent N Grant & W Lutz streetscape context reference (442-454 N Grant St)
- audit/massing_the_moosehead_lounge_f81529e/second_pass/sources/ref01_indiana_current_ortho_site.jpg..ref07_ecn_cam67_occlusion_proof.jpg: preserved & integrated 2005/2013 IGIO leaf-off orthophotos (`S09`), RANSAC LiDAR/chimney fit (`S10`), and ECN `cam67` Knoy occlusion proof (`S11`)
- audit/massing_the_moosehead_lounge_f81529e/second_pass/reference_index.json: indexed S01-S11 with URLs, providers, licenses, dates, faces, viewpoints, local/cache paths, SHA-256 hashes, and checked negative/gated sources (and fixed JSON path escape)
- research/second_pass/buildings/massing_the_moosehead_lounge_f81529e/README.md: wrote full second-pass exterior dossier (identity, 1925/1980 CAMA phases, LiDAR roof/terrain constraints, per-face opening schedule, profiles, material map, construction brief, interior note, and gap register)
- research/second_pass/buildings/massing_the_moosehead_lounge_f81529e/coverage_matrix.md: wrote face-by-source exterior coverage matrix
- research/second_pass/buildings/massing_the_moosehead_lounge_f81529e/viewpoint_log.json: logged distinct camera/sensor positions, bearings, heights, and occlusion limits for V01-V08
- research/second_pass/buildings/massing_the_moosehead_lounge_f81529e/discrepancy_checklist.md: ranked 7 concrete exterior discrepancies against baseline r2 asset 3b9def9226cf...
- research/second_pass/buildings/massing_the_moosehead_lounge_f81529e/research_report.md: recorded verification report

Verified:
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_the_moosehead_lounge_f81529e\refs\step14_zoom_obliques_wayback2025_lidar_planes.py"` -> fitted 8 3D roof planes on 2018-04-20 3DEP QL2 LiDAR (`in2018_30001885_12.copc.laz`) to `0.019-0.044 m` RMSE (P1 W porch `25.30 deg` `Z=3.17..4.11 m`; P2/P3 N-S main gable `27.35 deg` `ridge X=302.18 m, Z=8.07 m`; P4/P5 W cross-gable `33.3 deg` `Z=7.87 m`; P6 E dormer `20.3 deg` `Z=7.23 m`; P7/P8 1-story E wing `10.76 deg` `Z=2.58..3.29 m`)
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_the_moosehead_lounge_f81529e\refs\step15_exact_obliques_and_details.py"` -> verified East rear dormer symmetric N/S slopes (`ridge Y=152.85 m, Z=7.23 m`) and North cellar bulkhead low roof (`Z_rel = +1.48..1.62 m`)
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_the_moosehead_lounge_f81529e\refs\step21_generate_sources_and_index.py"` -> generated and verified all 9 JPEG snapshots (`144.4-507.1 KB`, `<=1600 px` long edge) and SHA-256 hashes

Unverified:
- Exact Level-0 window counts/mullion patterns under the West porch roof (`E19-E21`), along the shaded South side yard (`E18, E16`), under the W Lutz Ave conifers (`E00-E14`), and on the West/East dormer faces - why: County Cyclical Photos (`RIMG0317-0322`) on `beacon.schneidercorp.com` return HTTP 403 Forbidden, SHAARD `157-333-13100` detail portal is login-gated, `udigs.com/listing/15955/` is expired, KartaView/Commons have 0 nearby street photos, and unofficial Street View endpoints are prohibited by Brief Section 6
- Exact height/brick-to-siding boundary of the Assessor-documented `2/6 Masonry` construction ratio (`Z ~ 1.35 m` Craftsman brick wainscot + porch piers estimated) - why: concealed from nadir/distant aerials
- Interior room layout - why: `exterior_only` mode; current asset has `none` (hollow shell) and no public floor plans exist for 434 N Grant St

Skipped (out of scope):
- `interior_layout.md` and interior modeling research (excluded for `exterior_only` buildings per Addendum Section C and Brief Section 1.6)
- Asset `.blend` inspection in Blender, builder edits, and baseline Cycles renders (forbidden for research-only agents per Addendum Section C)

Concerns:
- Adding the real covered West Front Porch (`OSM Way 910910471` / `Assessor FEATID 131178`, `X_min = 292.63 m`) extends world `X_min` `1.98 m` west of the `Way 910910470` main wall line (`294.62 m`); the modeler must document this porch overhang clearly for the `no_footprint_regression` gate.
