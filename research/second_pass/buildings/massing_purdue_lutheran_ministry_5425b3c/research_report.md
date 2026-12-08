STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/massing_purdue_lutheran_ministry_5425b3c/README.md: extended provisional dossier into a construction-ready exterior specification (3-volume massing subdivision, 2018 QL2 LiDAR 3D roof plane fits & chimney/deck/stair elevations, IGIO 2013/2018/2023 3-inch/6-inch orthophoto registration, per-face/per-floor opening schedules, defining profiles/depths, multi-light material map, brief 1.6 interior note, and explicit gap register)
- research/second_pass/buildings/massing_purdue_lutheran_ministry_5425b3c/coverage_matrix.md: created face-and-feature x source coverage matrix across V1-V3, P1-P3, A1-A2, D1, and G1/G3
- research/second_pass/buildings/massing_purdue_lutheran_ministry_5425b3c/viewpoint_log.json: created structured camera/viewpoint log with local XY positions, headings, heights, capture dates, and visibility limits
- research/second_pass/buildings/massing_purdue_lutheran_ministry_5425b3c/discrepancy_checklist.md: created ranked 8-item rubric & gate discrepancy checklist against baseline asset SHA 7af28c9b8afe5f84a21506b5de2661d9c08e5f8079dee29364ff91ac6e26d6ec
- research/second_pass/buildings/massing_purdue_lutheran_ministry_5425b3c/research_report.md: created verification report in think-like-claude section 10 format (brief 1.8)
- audit/massing_purdue_lutheran_ministry_5425b3c/second_pass/reference_index.json: created provenance index with URLs, providers, licenses, capture/retrieval dates, viewpoints, local paths, and SHA-256 hashes
- audit/massing_purdue_lutheran_ministry_5425b3c/second_pass/sources/P1_plm_archived_south_closeup_2017.jpg: saved official PLM archived South close-up snapshot (1536x922, 309 KB)
- audit/massing_purdue_lutheran_ministry_5425b3c/second_pass/sources/P2_plm_live_front_steps_group_2025.jpg: saved live www.plm.org South steps, current sign, soffit, and window-corbel snapshot (800x480, 94 KB)
- audit/massing_purdue_lutheran_ministry_5425b3c/second_pass/sources/P3_plm_live_rebranded_logo_2025.jpg: saved live www.plm.org current sign emblem reference sheet on white and dark backings (1200x1080, 84 KB)
- audit/massing_purdue_lutheran_ministry_5425b3c/second_pass/sources/A1_igio_2013_3in_ortho_and_shadow_grid.jpg: saved public-domain IGIO 2013 3-inch lossless PNG raw + shadow-boosted 1m local-grid sheet (1450x975, 251 KB)
- audit/massing_purdue_lutheran_ministry_5425b3c/second_pass/sources/A2_igio_2018_2023_and_esri_z20_comparison.jpg: saved IGIO 2018 (6-inch), IGIO 2023 (3-inch), and Esri z20 multi-vintage orthophoto comparison (1460x665, 122 KB)
- audit/massing_purdue_lutheran_ministry_5425b3c/second_pass/sources/D1_lidar_2018_roof_planes_and_zones.jpg: saved 2018 USGS 3DEP QL2 LiDAR elevation scatter and N-S / E-W cross-section profiles (1560x980, 278 KB)
- audit/massing_purdue_lutheran_ministry_5425b3c/second_pass/sources/D2_baseline_vs_evidence_discrepancy_sheet.jpg: saved baseline asset render vs V1/V2 discrepancy comparison sheet (1560x1020, 271 KB)

Verified:
- `python ...\refs\analyze_lidar_and_media.py` & `fit_planes_and_sheets.py` -> extracted 6,424 points (321 building returns) from 2018 QL2 LiDAR tile `in2018_30001885_12.copc.laz` (EPSG:2968 / NAVD88 ftUS), establishing South patio datum `186.538 m NAVD88` (`Z=0.00 m`), 4-sided hipped 2-story roof (`eave Z=+6.35 m`, `34.04-34.80 deg` = `8.2:12` pitch, RMSE `0.028-0.082 m`, short N-S ridge `Z=+9.24..+9.35 m`), West dual-flue brick chimney (`Z=+9.91 m`), 1-story South hipped porch roof (`eave Z=+3.55 m -> tie-in +4.18 m`, `21.13 deg` = `4.6:12`, RMSE `0.016 m`), and 1-story North rear wing flat deck (`Z=+3.91 m`), perimeter guardrail (`Z=+4.97 m`), East sloped curb/skylight box (`Z=+4.67 m`), and W-to-E exterior staircase (`Z=+3.95 -> +0.53 m`)
- `python ...\refs\measure_pixels_exact.py` & `zoom_roof_rear_east.py` -> calibrated RGB edge profiles, `0.095-0.102 m` lap-siding course pitch (`16` courses in `P1`), South/West `1/1` double-hung window & shutter schedules, South projecting 4-pane white box window on corbels, West Lutheran Rose PLM sign, West porch 2-light window, and windowless South Porch East return & southern East 2-story wall
- `python ...\refs\inspect_web_and_more_igio.py` -> crawled live `www.plm.org` (`img_0624_1.jpg`, `plm_logo_horiz_color_1@2x.png`), `osluth.org`, Wayback CDX (disambiguating 2001-2004 `412Russell` photos from 330 W Fowler Ave), Wikimedia Commons, IGIO 2013/2018/2023 ImageServers, and Tippecanoe County GIS Layers 42, 58, 63, 68, 80 (`326 W Fowler Ave` ~0.85 m East; `400 Northwestern Ave` across West lot)
- `read_file` visual inspection of `P3_plm_live_rebranded_logo_2025.jpg`, `A1_igio_2013_3in_ortho_and_shadow_grid.jpg`, `D1_lidar_2018_roof_planes_and_zones.jpg`, and `D2_baseline_vs_evidence_discrepancy_sheet.jpg` -> verified visual legibility, coordinate grids, LiDAR plane fits, and baseline render comparisons
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building massing_purdue_lutheran_ministry_5425b3c --status` -> verified clean working-copy scoping restricted strictly to this building's research and audit paths

Unverified:
- East elevation north of `y = -2.50 m` (`x = +4.16 m`) - occluded inside a `~0.85 m` building-separation slot adjacent to `326 W Fowler Ave` across all public street and aerial imagery
- Ground-floor North rear wall openings (`y = +6.06 m` beneath the `Z = +3.91 m` deck and behind the W-to-E exterior staircase) and direct frontal view of the 2nd-floor North balcony egress door (`y = +3.65 m`) - private interior parking court with no public street-view station or archive photograph
- Original construction/alteration building permits and exact paint/siding manufacturer codes - Tippecanoe Beacon card portal is HTTP 403 bot-gated; photographic colors are multi-lighting visual estimates

Skipped (out of scope):
- Interior layout research and `interior_layout.md` (`exterior_only` mode per Addendum section C and AGENT_BRIEF.md section 1.6; noted presence of `img_4056_2.jpg` in cache and existing `PLM | illustrative interior` objects)
- Blender execution and edits to `.blend` assets, builders, `status.json`, or `HANDOFF.md` (prohibited for research agents per Addendum section C)
- Unofficial Google Street View endpoints and bot-gated portals (prohibited per AGENT_BRIEF.md section 6)

Concerns:
- Baseline asset `7af28c9b8afe` carries a stray Blender 5.2 brush library link (`essentials_brushes-gp_draw.blend`) and an external image datablock (`C:\Users\Tobin\...\review_preview.png`) in `buildings.json` `prepared_scan`; `sp_kit.py`'s `Asset.save()` does not purge `bpy.data.libraries` and calls `pack_all()`, so the modeler must explicitly remove both datablocks before saving to pass `fresh_open_check.py`.
- The real house's front entry stairs (`y` to `~ -8.9..-9.5 m`) and North rear stair (`y` to `~ +7.2 m`) extend slightly past baseline `local_bounds_m` `Y: [-8.419, +6.379] m`; the modeler should document these attached egress stairs in `change_log.md` (or keep stair toes tight) for `no_footprint_regression` gate review.
