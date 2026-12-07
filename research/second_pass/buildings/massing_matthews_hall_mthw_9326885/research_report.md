STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_matthews_hall_mthw_9326885/README.md: rewrote exterior dossier to full research_standard.md with LiDAR/ortho/photo-measured wall inset (1.05 m inside FID 235 roof drip line), vertical datums, per-face/per-floor opening schedules, signature details, materials, interior scope note, and gap register
- research/second_pass/buildings/massing_matthews_hall_mthw_9326885/coverage_matrix.md: added face-by-source coverage matrix across all Main Block, North Wing, NE Projection, and roof zones
- research/second_pass/buildings/massing_matthews_hall_mthw_9326885/viewpoint_log.json: logged camera positions, headings, dates, and visibility limits for S01-S19 plus missing viewpoints
- research/second_pass/buildings/massing_matthews_hall_mthw_9326885/discrepancy_checklist.md: ranked 9 concrete exterior discrepancies between baseline asset ce113b68... and evidence
- research/second_pass/buildings/massing_matthews_hall_mthw_9326885/research_report.md: added think-like-claude section 10 verification report per brief 1.8
- audit/massing_matthews_hall_mthw_9326885/second_pass/reference_index.json: indexed S01-S20 with URLs, providers, authors, licenses, capture/retrieval dates, viewpoints, sizes, and SHA-256 hashes
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s01_purdue_hhs_south_frontal_2022.jpg: downscaled 2022 4032x3024 Purdue HHS frontal South facade reference (2048x1536)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s02_purdue_events_south_oblique.jpg: full original-res Purdue Events South oblique reference (1200x798)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s03_commons_tichnor_se_postcard.jpg: public-domain Wikimedia Commons Tichnor Bros. SE postcard (2048x1326)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s04_purdue_archives_msp43_se_1923.jpg: Purdue Archives MSP43 SE oblique showing South, 13-bay East, 2-story North Wing, and 1-story NE projection (1200x786)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s05_earchives_583_south_portico_hist.jpg: Purdue e-Archives pbuildings/583 historic South portico close-up (390x510)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s06_earchives_584_south_frontal_hist.jpg: Purdue e-Archives pbuildings/584 historic South frontal view (639x484)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s07_earchives_586_east_broadside_hist.jpg: Purdue e-Archives pbuildings/586 historic East 13-bay broadside (639x480)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s08_earchives_2506_se_snow_1923.jpg: Purdue e-Archives pbuildings/2506 c.1923 winter SE lantern slide (591x510)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s09_debris_1924_south_plate.jpg: Internet Archive 1924 Purdue Debris p.25 South plate & East portal sketch (1246x1800)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s10_flickr_4176959774_east_northwing_leafoff.jpg: leaf-off Founders Park photo showing East Bays 10-13, Bay 12 door, NE 1-bay north return, North Wing blind recesses, black junction penthouse, and NE projection (2048x1536)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s11_flickr_13189932723_east_center_arch.jpg: 2013 Founders Park photo confirming surviving East portico columns and keystone round-arch stair window (2048x1480)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s12_flickr_52960416347_east_ne_2023.jpg: 2023 Founders Park photo of East Bays 8-13, Bay 12 door, olive-taupe 2x3 sash, and clay-tile hip roof (2047x1365)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s13_flickr_3608655909_east_hip_roof.jpg: 2008 CC BY-NC-ND photo of East upper stories and full hip roof (2048x1536)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s14_flickr_3146707011_ne_corner_context.jpg: 2008 CC BY-NC-SA context photo showing MTHW NE corner relative to Beering Hall (1023x687)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s15_indiana_2023_leafoff_ortho_mthw.jpg: Indiana GIO 2023 leaf-off orthophoto of MTHW roof, North Wing, NE projection, South portico, and West steps/ramp (1600x2000)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s16_indiana_2023_leafoff_ortho_context.jpg: Indiana GIO 2023 leaf-off campus context orthophoto (1800x1550)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s17_esri_z20_gis_fid235_overlay.jpg: Esri World Imagery zoom-20 mosaic with GIS FID 235 14-vertex overlay (659x1059)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s18_usgs_3dep_2017_lidar_sections.jpg: USGS 3DEP 2017 native EPSG:2968/6360 LiDAR height DSM and N-S / E-W cross-sections (1500x1100)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s19_earchives_2176_nw_aerial_1961.jpg: Purdue e-Archives pbuildings/2176 1961-62 distant NW aerial past Duhme Hall (598x510)
- audit/massing_matthews_hall_mthw_9326885/second_pass/sources/s21_cso_marriott_09_west_facade_close.jpg: CSO Architects Marriott Hall cafe window photo looking East across S. Russell St at MTHW West facade Bays 1-2, SW corner pier, soldier tablets, and downspout (1920x1080)

Verified:
- `python step3_native_lidar.py` & `python step4_lidar_rasters_and_arcgis.py` -> clipped 39,103 native USGS 3DEP points (`USGS_LPC_IN_Indiana_Statewide_LiDAR_2017_B17_in2018_29951885_12.laz`); measured perimeter ground `190.25 m NAVD88` (`624.18 ft`), Main flat deck `17.91 m` (`n=1,827`), 4 hip slopes `28.52-29.14 deg` (`H=14.15-14.47 m` at FID 235 drip), central skylight/penthouse `19.02-19.35 m`, junction penthouse `13.24 m`, North Wing roof `10.09 m` / parapet `10.28 m`, North belt ledge `5.50 m`, and NE projection `6.48 m`
- `python step13_exact_eave_overhang_proof.py` & `python step13b_wall_lidar_hist.py` -> confirmed FID 235 matches Main Block roof drip line (`p01/p05` within `0.07 m` on W/E) and North Wing parapet line, while Main Block brick walls are inset `1.05 m +- 0.08 m` (`23.70 x 56.33 m` brick plan; verified independently by 3D perspective projection on S01, orthographic profile on S10, sub-eave LiDAR wall/belt returns, and 47,404 gross sq ft check)
- `python step16_exact_15bays.py`, `python step17_joint_east_west_fit.py`, & `python step18_homography_s07_s10_s21.py` -> verified `6 South + Pavilion P + 8 North = 15-bay` East schedule (`s = 3.35 m`, `w_win = 1.68 m`, `w_pier = 1.67 m`, `cs = 3.32 m`, `d = 5.09 m`, `cn = 2.63 m`, `P` at `Y_local = 25.16 m` / `campus Y = -306.21 m`, 4 downspouts at `S1-S2`, `S5-S6`, `N1-N2`, `N5-N6`), cross-confirmed by LiDAR central stair skylight (`Y = -311.99..-303.11 m`), `S15` West landing (`Y = -304.5..-308.0 m`, center `-306.25 m`), and `S21` dimensionless `w_win/s = 0.50-0.54` & `cs_W/s = 1.13`
- `python step20_request2_subpixel.py` -> subpixel 4.2x-5x ruler verification on `S07`, `S04`, `S11`, `S10`, and `S12`: measured East portal pier outer width `7.12 m` (`74.5/106.5 * 10.18 m`), cornice cap width `7.50 m` (`78.5 px`), E-W projection `1.05-1.20 m`, round column dia `0.45 m`, outer piers `0.57 m`, 3 doors `~1.56 m` w/ transoms `Z=2.85..3.79 m`, arch stair window springline `10.68 m` / glazed crown `12.13 m` / brick intrados `12.22 m` / keystone `12.22..12.72 m` (`~0.09 m` below `3F` heads `12.81 m`), and `N7` 2023 centered single-line `[Gold P] Matthews Hall` transom lettering
- `python step12d_finalize_sources_list.py` & `python step15_save_s21.py` -> verified all 20 JPEG snapshots (`s01`-`s19`, `s21`) in `audit/massing_matthews_hall_mthw_9326885/second_pass/sources/` are `<= 2048 px`, `< 1.25 MB`, visually inspected via `read_file`, with recorded SHA-256 digests

Unverified:
- Direct modern street-level window counts for West Main Block Bays 3-15 (`W_S1-W_S2` trim, soldier tablets, and `w_win/s` ratio are verified by `S21`, and West entry landing at `Y = -306.25 m` is verified by `S15`, while wide-angle café-glass distortion limits absolute `px/m` in `S21`) and North Wing West/North walls (`V02->V03`, `V03->V04`)
- Lower step/ramp apron of East central Bay 7 entrance (`MTHW6`) and lower walls of NE 1-story projection (`V05-V08`): screened by Founders Park foliage, shrubs, and Loeb Fountain spray in available photos (`S10`-`S13`)

Skipped (out of scope):
- Interior layout research and modeling beyond documenting non-public floor plan status and window-backing slab levels (exterior-only mode, brief 1.6)
- Blender inspection, rendering, or editing of `.blend` / builder files (owned exclusively by Opus modeler partner per brief 1.7)

Concerns:
- Purdue Exponent (`purdueexponent.org`) returned HTTP 429 rate limits during street-photo queries; if rate limits clear, a targeted follow-up check for S. Russell St or W. Third St campus event photos could further verify West/North ground-level bays.
- Real West sidewalk grade along S. Russell St is `-0.75 m` below the South/East `190.25 m NAVD88` datum (`S18`), but per brief 1.5/1.6 (`sp_render.py` `SP_Ground` minimum-Z rule), the modeler must keep all West wall and landing/ramp geometry at `Z >= 0.0` to prevent dropping campus ground in official renders.
