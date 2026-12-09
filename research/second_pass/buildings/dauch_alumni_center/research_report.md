STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/dauch_alumni_center/README.md: exterior dossier with 6-zone sub-volume LiDAR heights, per-face/per-floor opening schedules, profile/depth specs, multi-view material/color map, exterior_only interior/glazing rules, and gap register
- research/second_pass/buildings/dauch_alumni_center/coverage_matrix.md: per-zone exterior coverage matrix across 10 facade/roof zones plus exterior_only interior presence summary
- research/second_pass/buildings/dauch_alumni_center/viewpoint_log.json: 13 distinct camera/aerial/LiDAR viewpoints (VP01-VP13) in local coordinates with visibility limits
- research/second_pass/buildings/dauch_alumni_center/discrepancy_checklist.md: baseline gate checks (AssetRoot parenting warning) and 11 ranked exterior discrepancies against first-pass asset de1e3735f6b9
- research/second_pass/buildings/dauch_alumni_center/research_report.md: verification and gap report in section 1.8 format
- audit/dauch_alumni_center/second_pass/reference_index.json: provenance, URLs, dates, viewpoints, dimensions, sizes, and SHA-256 hashes for S01-S14 and D01-D04
- audit/dauch_alumni_center/second_pass/sources/s01_pfl_77949_ne_elevated_aerial.jpg: elevated NE oblique resolving flat roofs, 4 rooftop fans, 19x2 East clerestory, 7 NE drum bays, and 6 Grant St bays
- audit/dauch_alumni_center/second_pass/sources/s02_earchives_pb1106_2004_ne_saplings.jpg: 2004-07-13 archival NE street view exposing all 8 Floor-1 round arches on W Wood St prior to tree growth
- audit/dauch_alumni_center/second_pass/sources/s03_pfl_355459_north_arch_and_atrium.jpg: close NNE view of segmental brick arch portal, inner canopy on round stone columns, 6x6 atrium curtainwall, wall inscription, and medallion slot
- audit/dauch_alumni_center/second_pass/sources/s04_pfl_237311_north_wood_st_oblique.jpg: W Wood St oblique resolving 26 front bays + 1 West return bay of the pewter-fin curtainwall box
- audit/dauch_alumni_center/second_pass/sources/s05_homeofpurdue_ne_curve_and_sign.jpg: frontal NE plaza view resolving diagonal brick/limestone sign wall, 3 flagpoles, 7 drum bays, and SE pavilion louver edge
- audit/dauch_alumni_center/second_pass/sources/s06_purdue_campus_map_dauc.jpg: wide NE intersection context photograph
- audit/dauch_alumni_center/second_pass/sources/s07_esri_2023_ortho_clean.jpg: unaltered 2023-02-11 IGIO/Esri 3-inch leaf-off orthophoto of roofs, plazas, and site approaches
- audit/dauch_alumni_center/second_pass/sources/s08_igio_2023_tight_roof_and_courtyard.jpg: tight 2023 orthophoto resolving South courtyard 4x3 patio grid, 8 fence piers, 3 iron arbors, 2 wall canopies, DAUC2 walk, and SE chiller screen wall
- audit/dauch_alumni_center/second_pass/sources/s09_igio_multi_epoch_2005_2013_2018_2023.jpg: 4-epoch orthophoto sheet (2005, 2013, 2018, 2023) resolving West elevation bays W1-W8 via off-nadir west lean
- audit/dauch_alumni_center/second_pass/sources/s10_gis_footprint_and_lidar_2018_dsm.jpg: Purdue GIS FID 71 overlay and 2018 USGS 3DEP QL2 LiDAR DSM + E-W/N-S cross-sections
- audit/dauch_alumni_center/second_pass/sources/s11_pfl_355732_spurgeon_hall_interior.jpg: Spurgeon Hall interior view documenting West round-arched plaster wall and mezzanine visible through North curtainwall
- audit/dauch_alumni_center/second_pass/sources/s12_earchives_pb2815_2004_dedication_atrium.jpg: 2004-10-15 dedication photograph inside 3-story Spurgeon Hall atrium
- audit/dauch_alumni_center/second_pass/sources/s13_flickr_6489612723_3rd_floor_view.jpg: 3rd-floor Spurgeon Hall gallery detail confirming interior cylindrical white column and clerestory mullion alignment
- audit/dauch_alumni_center/second_pass/sources/s14_pfl_70650_ne_golden_hour_se_pavilion.jpg: wide golden-hour NE view resolving uncropped 4.40 m SE 2-story brick corner pavilion (v025-v026), upper louver, F1 opening, and 1.52 m recessed 2-story bay (v024-v025)

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\dauch_alumni_center\verify_dossier.py` -> `OK: 6 dossier/index files, 14 sources (max 470124 B), 13 viewpoints, 0 hash/size errors`
- Pixel-level monotonic bay verification on S01, S02, S04, and S14 (`cw_monotonic_check.jpg`, `exact_numbered_bays.jpg`, `verify_cw_and_se.jpg` in cache) confirmed 26 front curtainwall bays (24 under 12 cornice blocks + 2 cantilevered NW bays) + 1 West return bay, 8 Floor-1 North arches, 19x2 East Spurgeon Hall clerestory panes, 7 NE drum bays, and 6 Grant St arches + 1 recessed 2-story bay + SE corner louver/opening
- 2018 USGS 3DEP QL2 LiDAR (`in2018_30001880_12.copc.laz`, n=23,105 pts, Z0=185.054 m NAVD88) and Purdue GIS (`FID 71` / `campus_buildings` `FID 90` / `BldgAccessibleEntry_view` `DAUC1` & `DAUC2`) reconciled `NUM_LEVELS=4` (`Full Basement B=-16 ft` + 3 above-grade stories `F01=0, F02=+4.66 m, F03=+8.93 m`, `69,154 GSF`) and all 5 stepped roof elevations (`+4.76 m`, `+4.99 m`, `+9.63/+9.85 m`, `+13.93/+14.94 m`, `+14.91 m`)

Unverified:
- Fine window muntin sub-bars on the South Courtyard facade (`Zone D2`, Gap `G-01`) and West 3-story elevation (`Zone A3`, Gap `G-02`) - no public non-gated eye-level ground photography exists inside the fenced South patio or private West parking drive; bay counts, doorway canopies, and pier positions are observed in 3-inch/off-nadir orthophotos (`S08`, `S09`) and GIS CAD ticks (`v038`-`v076`), while muntin bars are estimated from CSO Architects' North/East facade vocabulary
- Exact 2nd-floor window count vs blank mechanical wall on the SE South elevation (`Zone C3`, Gap `G-03`) above the observed `+3.4 m` brick chiller screen enclosure - grazing north-leaning aerial views do not resolve vertical south sash
- Print floorplan in Purdue Archives `UA 137` Box 1 (Gap `G-04`) - physical archival item not digitized online

Skipped (out of scope):
- Interior room layout modeling and `interior_layout.md` (`mode: exterior_only` per `AGENT_BRIEF.md` section 1.6 and `SESSION_2026-12-08.md` section C; existing asset interior presence and through-glazing backdrop evidence are documented in `README.md` section 7 and `coverage_matrix.md` section 2)
- Asset, builder, and Blender edits (forbidden for research-only pass)

Concerns:
- Baseline asset `de1e3735f6b9...` has inverted cardinal orientation (entrance/curtainwall/sign/flagpoles placed on SE instead of N/NE), uniform 4-story extrusion with a fictional parabolic roof, and `10` `DAUC_site_sign_*` objects unparented (`parent = None`) outside `AssetRoot` in `Asset_dauch_alumni_center`; the modeler must rebuild the stepped 1-/2-/3-story exterior on the exact 109-vertex GIS `FID 71` perimeter, preserve the `69` interior objects inside the corrected roofs, and parent 100% of objects to `AssetRoot`.
