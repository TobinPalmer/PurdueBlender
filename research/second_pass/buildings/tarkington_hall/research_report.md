STATUS: DONE

Changed:
- audit/tarkington_hall/second_pass/sources/src_01_purdue_housing_tarkington_hero.jpg: saved official 1920x1080 Purdue Residences daylight hero photo showing 'TARKINGTON HALL' corner letters, brick/limestone base, North 7-bay Loggia with coral-vermilion spandrels, and rooftop AC screen
- audit/tarkington_hall/second_pass/sources/src_02_earchives_1380_north_full_elevation.jpg: saved Purdue e-Archives pbuildings:1380 frontal North elevation resolving full 7-bay Loggia and symmetric NE/NW 3-bay glazed Breezeway entrances
- audit/tarkington_hall/second_pass/sources/src_03_earchives_1377_nne_oblique_wing_and_loggia.jpg: saved Purdue e-Archives pbuildings:1377 NNE oblique resolving West Wing inner courtyard bay sequence, +1.05 m central restroom projection, and rooftop penthouse
- audit/tarkington_hall/second_pass/sources/src_04_earchives_1381_nw_stadium_jischke_oblique.jpg: saved Purdue e-Archives pbuildings:1381 NW oblique resolving 1 centered window column on both North End Walls, West Stairwell S3W, and 0.91 m end-pavilion step
- audit/tarkington_hall/second_pass/sources/src_04b_earchives_1381_tarkington_crop.jpg: saved zoom crop derived from src_04 for direct bay-count verification
- audit/tarkington_hall/second_pass/sources/src_05_earchives_1382_loggia_fins_and_wing_detail.jpg: saved Purdue e-Archives pbuildings:1382 close-up of 7-bay limestone Loggia fin projection and 4-tier awning window module
- audit/tarkington_hall/second_pass/sources/src_06_earchives_1383_breezeway_entrance_detail.jpg: saved Purdue e-Archives pbuildings:1383 close-up of 6-step Breezeway entrance curtain wall, planter cheek wall, and Central Commons side return windows
- audit/tarkington_hall/second_pass/sources/src_07_earchives_1384_scholer_1956_rendering.jpg: saved Walter Scholer & Associates June 4, 1956 presentation drawing (pbuildings:1384, Comm. #5508)
- audit/tarkington_hall/second_pass/sources/src_08_earchives_puhistphot_218_1965_north_lawn.jpg: saved 1965 Homecoming photo (puhistphot:218) captioned 'Tarkington Hall (H-2)' looking south across North Lawn
- audit/tarkington_hall/second_pass/sources/src_09_wikimedia_2021_ross_ade_aerial_crop.jpg: saved Wikimedia Commons CC BY-SA 4.0 drone oblique crop confirming light-gray EPDM flat roofs across Owen, Tarkington, and Wiley Halls
- audit/tarkington_hall/second_pass/sources/src_10_indianamap_2023_ortho_tarkington.jpg: saved Spring 2023 IndianaMap 6-inch leaf-off orthophoto resolving roof equipment, 2 open courtyards, South loading dock, and SW Wiley link
- audit/tarkington_hall/second_pass/sources/src_11_indianamap_2018_ortho_tarkington.jpg: saved Spring 2018 IndianaMap true-nadir leaf-off orthophoto confirming zero-parallax roof and entrance stair geometry
- audit/tarkington_hall/second_pass/sources/src_12_esri_world_imagery_z19_tarkington.jpg: saved Esri World Imagery z19 mosaic via tools/tiles.py
- audit/tarkington_hall/second_pass/sources/src_13_gis_fid662_osm_courtyard_overlay.jpg: saved Purdue GIS FID 662 + OSM relation 12647702 inner courtyards (ways 936823973/936823974) + 9 entrance nodes overlay on 2023 orthophoto
- audit/tarkington_hall/second_pass/sources/src_14_lidar_2018_3dep_hag_analysis.jpg: saved 2018 USGS 3DEP LiDAR point-cloud segmentation map and measured HAG table (61,482 points)
- audit/tarkington_hall/second_pass/reference_index.json: indexed all 16 sources with URLs, providers, licenses, dates, viewpoints, and SHA-256 hashes
- research/second_pass/buildings/tarkington_hall/README.md: wrote construction-ready exterior dossier with H-1/H-2/H-3 reconciliation, GIS+OSM plan decomposition, 3DEP LiDAR heights, 14-face opening schedules, architectural profiles, material calibration, sp_render Z_min=0 constraint, interior preservation notes, and gap register
- research/second_pass/buildings/tarkington_hall/coverage_matrix.md: mapped every exterior elevation, roof zone, and interior evidence note against S01-S16
- research/second_pass/buildings/tarkington_hall/viewpoint_log.json: logged 11 distinct camera positions (V01-V11) and separated derived crops / sibling-foreground archive items
- research/second_pass/buildings/tarkington_hall/discrepancy_checklist.md: documented 9 prioritized discrepancies (D01-D09) against baseline R4 asset sha256 b844a77e35ad...
- research/second_pass/buildings/tarkington_hall/research_report.md: recorded verification report in think-like-claude format

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\tarkington_hall\scratch_lidar_gis.py` -> segmented `N = 61,482` points from `USGS_LPC_IN_Indiana_Statewide_LiDAR_2017_B17_in2018_29951885_12.laz` (`EPSG:2966`, perimeter Class 2 ground median `189.888 m` NAVD88) and measured exact roof heights: West/East wings `10.14-10.17 m` med, 6 stairwell parapets `10.48-10.53 m`, wing brick penthouses `12.34 / 12.36 m`, Central Commons `5.69 m` (+ `6.73-7.62 m` North AC screen & chillers), 4 breezeways `4.76-4.78 m`, SW Tarkington-Wiley pavilion `5.56 m`
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\tarkington_hall\scratch_decode_geometry.py` -> extracted OSM `relation 12647702` inner courtyard polygons (`way 936823973` & `way 936823974`) and `9` surveyed `entrance=yes` nodes missing from single-ring GIS `FID 662`, and verified `< 0.05 m` party-line alignment at `Y_local = -54.35 m` (`Campus Y = 293.65 m`) with `wiley_hall` (`293.70 m`, `Z = 5.53 m`)
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\tarkington_hall\build_tarkington_sources.py` -> generated 15 JPEG source snapshots (`36.7 KB` to `855.8 KB`, all `<= 1920 px` and `< 0.9 MB`) and verified SHA-256 hashes

Unverified:
- Close ground-level eye-level photography inside the South Parking Court (`Y = -13.90..-17.89 m` Central Commons loading dock) - absent from public archives/Commons/Flickr and unofficial Street View endpoints are prohibited (plan steps and roof heights are measured in S10/S13/S14; under-canopy door widths are estimated from S10 + BEP room C144 + sibling H-1/H-3 docks)
- Close ground-level photograph of the East Wing South End Wall (`Y = -43.39 m`) - `2` symmetric 4-tier window columns are estimated from S10 south-oblique ortho + Tarkington's verified West Wing South End (`2` columns) + sibling Wiley Hall
- Inner Courtyard Ground/1F Central Commons & SW/SE Link window spacing - estimated from S10/S11 plan + sibling H-1/H-3 courtyard window module (no public interior-courtyard ground photos exist)

Skipped (out of scope):
- Interior layout dossier (`interior_layout.md`), Blender asset inspection/rendering, and builder/asset edits - mode is `exterior_only`, and research agent rules forbid starting Blender or modifying assets/builders

Concerns:
- Baseline R4 asset (`exterior_r4.png`, `sha256 b844a77e...`) extruded the 1-story Central Commons, 4 breezeways, and SW Wiley link to `15.90 m` (`4` stories), filled the 2 open courtyards, and placed a fictional Neo-Classical portico on the South loading dock; the modeler must rebuild exterior shells to the 3DEP LiDAR heights while clamping `Z_min == 0.000 m` for `sp_render.py` and relocating `Tark_Lobby_*` interior objects (`currently at Y = -20.5..-17.5 m`) inside `Y > -13.5 m` so they do not protrude outside the true `Y = -13.90 m` South Commons wall.
