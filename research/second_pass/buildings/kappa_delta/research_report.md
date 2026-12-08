STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/kappa_delta/README.md: preserved October 2026 dossier and appended 2026-12-08 construction-ready exterior specification (§1-§8) with compass registration, 3-story+basement proof, TBIRD vector CAD multi-wing coordinates, vertical datums, 4-face opening schedules, roof/HVAC well spec, and Solis Blend material table
- research/second_pass/buildings/kappa_delta/coverage_matrix.md: created face/zone/feature x source coverage matrix (S01-S14) with exterior-only interior presence note
- research/second_pass/buildings/kappa_delta/viewpoint_log.json: created 13-entry viewpoint log (V01-V13) with local XYZ, building UVZ, compass bearings, grouped curb panorama stations, and fitted pinhole camera parameters
- research/second_pass/buildings/kappa_delta/discrepancy_checklist.md: created ranked 12-item discrepancy checklist against current asset 46e35043eba6 (8.3 first-pass build) and its renders
- research/second_pass/buildings/kappa_delta/research_report.md: created structured research report and gap closure ledger
- audit/kappa_delta/second_pass/reference_index.json: created full provenance index (S01-S14) with URLs, providers, dates, faces, viewpoints, byte sizes, and SHA-256 hashes
- audit/kappa_delta/second_pass/sources/ww_photo_18_sw_oblique.jpg: downscaled Wells & Wells photo 18 of SW Northwestern Ave oblique (1800x1199)
- audit/kappa_delta/second_pass/sources/ww_photo_19_nw_fowler_facade.jpg: downscaled Wells & Wells photo 19 of NW Fowler Ave facade (1800x1199)
- audit/kappa_delta/second_pass/sources/ww_photo_20_nw_sw_corner.jpg: downscaled Wells & Wells photo 20 of West cornerstone & NW+SW junction (1800x1199)
- audit/kappa_delta/second_pass/sources/ww_photo_21_nw_walk_approach.jpg: downscaled Wells & Wells photo 21 of NW curved walk approach (1199x1800)
- audit/kappa_delta/second_pass/sources/ww_photo_22_sw_aerial_2022.jpg: Wells & Wells Dec 10, 2022 SW elevated drone view (1280x720)
- audit/kappa_delta/second_pass/sources/ww_interior_outward_window_proofs.jpg: 6-panel composite (photos 3, 4, 6, 9, 16, 17) proving outward fenestration & South Corner Loggia inner window (1600x1067)
- audit/kappa_delta/second_pass/sources/sv_2026_351nw_sw_se_wing.jpg: retained March 2026 curb view from 351 Northwestern Ave yaw 0 showing SW-3/SW-4, ADA ramp, and South Corner Loggia (900x600)
- audit/kappa_delta/second_pass/sources/sv_2026_351nw_se_parking_raking.jpg: retained March 2026 curb view from 351 Northwestern Ave yaw 90 showing SE parking-lot piers, bollards, and upper wall (900x600)
- audit/kappa_delta/second_pass/sources/sv_2026_372nw_fowler_east.jpg: retained March 2026 curb view from 372 Northwestern Ave yaw 90 showing NW-Left pergola gable & 4-UP context (900x600)
- audit/kappa_delta/second_pass/sources/sv_2026_372nw_nw_pavilion_frontal.jpg: retained March 2026 curb view from 372 Northwestern Ave yaw 180 calibrating vertical Z datums on NW-Right pavilion (900x600)
- audit/kappa_delta/second_pass/sources/lanz_ne_rear_alley_facade.jpg: Lanz Inc. ground-level photo of full 5-zone NE Rear Alley elevation (450x337)
- audit/kappa_delta/second_pass/sources/lanz_nw_overcast_monument_sign.jpg: Lanz Inc. overcast view of NW facade & K-Delta lawn monument sign (338x450)
- audit/kappa_delta/second_pass/sources/lanz_sw_main_entry_portal.jpg: Lanz Inc. close-up of SW-2 2-story white portal, stairs, and '358' address numbers (338x450)
- audit/kappa_delta/second_pass/sources/lanz_sw_entry_signage_detail.jpg: Lanz Inc. high-res detail crop of 'KAPPA DELTA' frieze, lanterns, and Solis brick coursing (1800x562)
- audit/kappa_delta/second_pass/sources/lanz_central_roof_well_hvac.jpg: Lanz Inc. rooftop photo inside central sunken TPO mechanical roof well showing Daikin VRV/condenser units & inward shingle slopes (450x337)
- audit/kappa_delta/second_pass/sources/ortho_indiana_2023_3in.jpg: IGIO 2023 3-inch (7.62 cm GSD, CC0) leaf-off orthophoto crop (1200x1200)
- audit/kappa_delta/second_pass/sources/ortho_indiana_2023_3in_uv_grid.jpg: 2-metre (u, v) coordinate grid overlaid on 2023 3-inch orthophoto (1200x1200)
- audit/kappa_delta/second_pass/sources/ortho_indiana_2025_6in.jpg: IGIO 2025 6-inch (15.24 cm GSD, CC0) leaf-on COG crop upscaled 3x exposing NE & SE facades (960x960)
- audit/kappa_delta/second_pass/sources/ortho_indiana_2025_6in_uv_grid.jpg: 2-metre (u, v) coordinate grid overlaid on 2025 6-inch orthophoto (960x960)
- audit/kappa_delta/second_pass/sources/aerial_esri_z20_context.jpg: stitched Esri World Imagery z20 12-tile context mosaic (768x1024)
- audit/kappa_delta/second_pass/sources/plan_tbird_l101_cad_uv_grid.jpg: 311,180-segment TBIRD vector CAD site plan rendered at 1.10 pt/ftUS on a 1-metre (u, v) grid with OSM way 860903232 overlay (1800x1500)
- audit/kappa_delta/second_pass/sources/plan_s4898_parcel_survey_2020.jpg: TBIRD S-4898 surveyed parcel boundary & street bearings sketch plan (1100x850)
- audit/kappa_delta/second_pass/sources/proof_se_parking_facade_composite.jpg: 3-panel SE parking-lot elevation proof combining 2026 raking curb view, 2025 sunlit ortho tuck-under bays, and 2022 aerial corner (1580x910)

Verified:
- `python -c "import json; json.load(open('audit/kappa_delta/second_pass/reference_index.json', encoding='utf-8')); json.load(open('research/second_pass/buildings/kappa_delta/viewpoint_log.json', encoding='utf-8')); print('JSON_OK')"` -> `JSON_OK`
- Compass registration: S04 (Photo 20 at West 'set 2022' cornerstone) + S10 (S-4898 survey bearings) + S07 (curb stations A & B) prove Photo 18 & Photo 22 are the SW Northwestern Ave facade, and Photo 19 is the NW Fowler Ave facade meeting SW at 90 degrees
- Multi-wing CAD plan: 311,180 vector segments extracted from TBIRD Sheet L101 (exact analytical scale 1.100000 PDF pt = 1.000000 ftUS) give an outer wall envelope of 34.91 x 22.445 m matching OSM way 860903232 (34.51-34.75 x 22.442 m) to +/-0.04 m on all 4 sides, while resolving all wing recesses, stairs, ADA ramp, NW patio, South Corner Loggia (2.94 x 5.93 m), and 3 covered first-floor tuck-under parking bays on SE (9.21 x 7.03 m)
- Floor count & height datums: Lanz MEP case study ('3 story sorority / Basement / Post tension construction with wood framed walls') reconciles Wells & Wells' '4 Story / 28,411 SF' description; 90-deg HFOV pinhole geometry on V07 (0.06038 m/px, verified to 0.03 m on 3.05 m door+transom) + brick-course counts prove the NW Corner Tower eave (+12.29 m above F1) is 0.85 m taller than the main eave (+11.44 m above F1)
- Previously unseen NE Rear Alley & central roof well: S06 (lanz_ne_rear_alley_facade.jpg & lanz_central_roof_well_hvac.jpg) + S08 (2023 3-inch CC0 ortho) + S09 (2025 6-inch CC0 ortho) directly document all 5 NE rear zones (Solis brick end wings, white horizontal lap-siding hyphens, 1-story brick kitchen bumpout with exhaust hood under 2-story white board-and-batten gable) and the ~18 x 8 m central sunken white TPO HVAC well
- Masonry specification: indexed Brick Works / Taylor Clay Products project credits identify the pale exterior masonry as custom 'Solis Blend' brick

Unverified:
- Exact horizontal spacing (+/-0.4 m) of the ~5-6 upper-floor (F2-F3) punched rectangular bedroom windows on the private SE parking-lot wall (constrained by raking curb view V06 yaw 90, 2025 sunlit oblique ortho S09, and ground pier/stall bays; no public ground photo from inside the private lot exists)
- As-built Cline Design architectural elevation sheets and post-2022 airborne LiDAR (USGS TNM confirms newest Tippecanoe County LiDAR is 2017/2018 pre-construction; vertical heights are photogrammetric/brick-course measurements to +/-0.12 m, not LiDAR measurements)

Skipped (out of scope):
- Interior layout research and interior modeling (`mode: exterior_only`, AGENT_BRIEF.md section 1.6; existing `Schematic_Interior_kappa_delta` collection noted for preservation)
- Blender asset edits, builder scripts, and renders (research-only assignment per Addendum section C)

Concerns:
- Current asset `modular/buildings/kappa_delta.blend` has `min_z = -1.50 m` (`buildings.json`), which will drop `sp_render.py`'s `SP_Ground` by 1.50 m unless the modeler clamps `min_z = 0.00 m` at sidewalk grade (flagged as Discrepancy #2).
- Current first-pass asset models a symmetric rectangular box (`eave = 10.72 m` everywhere, 7-arch brick rear, no central roof well, no SE tuck-under parking); achieving >=9.5/10 will require rebuilding the exterior shell from the TBIRD CAD multi-wing polygon (`S10`) while preserving `Schematic_Interior_kappa_delta` inside the recessed wings.
