STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/krach_leadership_center/README.md: created construction-ready exterior research dossier covering identity/chronology, CW 16-edge CAD GIS footprint (`E00`–`E15`), 2018 3DEP LiDAR + GIS reconciled floor/roof/penthouse heights, per-face/per-floor opening schedules, architectural profile depths, multi-view material/color map, construction brief, and explicit gap register.
- research/second_pass/buildings/krach_leadership_center/coverage_matrix.md: created face-by-face and roof-by-source exterior coverage matrix across `E00`–`E15`, roof/penthouse, canopies, and glazing-visible interior backing.
- research/second_pass/buildings/krach_leadership_center/viewpoint_log.json: logged 13 distinct exterior/aerial camera viewpoints (`VP-01`–`VP-13`) with local/campus coordinates, headings, capture dates, visibility limits, and explicit duplicate/rendering exclusions.
- research/second_pass/buildings/krach_leadership_center/discrepancy_checklist.md: documented 9 ranked exterior discrepancies (`D01`–`D09`) against the current first-pass asset (`f6d4be372868...`, round-8 score `8.1/10`), including the `Z_min = -1.10 m` `sp_render.py` ground-drop bug, `3.98 m` height deficit, misplaced SW atrium curtainwall/stair, and unmodeled N/E/WNW facades.
- research/second_pass/buildings/krach_leadership_center/research_report.md: recorded verified evidence, remaining minor gaps, out-of-scope items, and modeling concerns.
- audit/krach_leadership_center/second_pass/reference_index.json: indexed 21 public primary sources (`S01`–`S21`) with URLs, providers, authors, licenses, capture/retrieval dates, viewpoint metadata, dimensions, byte sizes, and SHA-256 hashes.
- audit/krach_leadership_center/second_pass/sources/S01_indianamap_2023_ortho_tight.jpg: saved 2023 Indiana GIO 3-inch leaf-off orthophoto over Krach roof and South/East slivers.
- audit/krach_leadership_center/second_pass/sources/S01b_indianamap_2023_gis_edges_overlay.jpg: saved annotated CW edge-ID (`E00`–`E15`) overlay of Purdue GIS `FID 902` on the 2023 orthophoto.
- audit/krach_leadership_center/second_pass/sources/S02_indianamap_2023_ortho_context.jpg: saved 2023 precinct orthophoto showing Krach Lawn, Third Street Suites (Griffin North), Windsor Halls, and Co-Rec boundaries.
- audit/krach_leadership_center/second_pass/sources/S03_esri_z20_krach_mosaic.jpg: saved Esri World Imagery Z20 tile mosaic.
- audit/krach_leadership_center/second_pass/sources/S04_lidar_2018_heightmap_local.jpg: saved 2018 USGS 3DEP / Indiana QL2 LiDAR (`in2018_29951885_12`) elevation heightmap with GIS outline and 5 m local grid.
- audit/krach_leadership_center/second_pass/sources/S05_sasaki_sw_corner_oblique_2014.jpg: saved Sasaki / Scott Pease SW corner hero photograph (`E11, E10, E09, E08, E07, E04`).
- audit/krach_leadership_center/second_pass/sources/S06_sasaki_south_central_curtainwall_dusk_2014.jpg: saved Sasaki / Scott Pease frontal dusk elevation of `E07` 5-bay curtainwall, switchback stair, and Room 260 double-height window.
- audit/krach_leadership_center/second_pass/sources/S07_sasaki_se_windsor_oblique_2014.jpg: saved Sasaki / Scott Pease SE oblique from Windsor Halls showing `E04`, 7-bay 4F clerestory setback, `E03` canopy, and penthouse.
- audit/krach_leadership_center/second_pass/sources/S08_sasaki_ese_third_st_band_2014.jpg: saved Sasaki ESE view along Third Street showing `E03` 3-story corner curtainwall, `E02`, and `E01` East stair tower.
- audit/krach_leadership_center/second_pass/sources/S09_scholer_north_east_krach_lawn_2014.jpg: saved Scholer Corp unobstructed NE Krach Lawn hero photograph showing `E01, E00, E15, E14`, North service enclosure, and 2-tier metal penthouse.
- audit/krach_leadership_center/second_pass/sources/S10_commons_krach_lawn_north_elevated_2025.jpg: saved 2025 Wikimedia Commons elevated NNE view across Krach Lawn (Gage Skidmore, CC BY-SA 2.0).
- audit/krach_leadership_center/second_pass/sources/S11_commons_krach_lawn_north_wide_2025.jpg: saved 2025 Wikimedia Commons wide NE view across Krach Lawn (Gage Skidmore, CC BY-SA 2.0).
- audit/krach_leadership_center/second_pass/sources/S12_purdue_pmu_sw_oblique_2025.jpg: saved 2025 Purdue PMU Venues close SW corner oblique.
- audit/krach_leadership_center/second_pass/sources/S13_purdue_pmu_south_canopy_closeup_2026.jpg: saved Purdue PMU Venues frontal closeup of SW canopy signage, storefront mullions, and `1H03` doors.
- audit/krach_leadership_center/second_pass/sources/S14_purdue_dedication_sw_canopy_soffit_2014.jpg: saved Purdue Newsroom SW plaza closeup showing open aluminum louver soffit grille and steps.
- audit/krach_leadership_center/second_pass/sources/S15_frp_wsw_jischke_oblique.jpg: saved Fink Roberts & Petrie WSW view across Martin Jischke Drive (`E11, E10, E09`, W face of penthouse).
- audit/krach_leadership_center/second_pass/sources/S16_frp_south_promenade_oblique.jpg: saved Fink Roberts & Petrie SSW sunlit Third Street view.
- audit/krach_leadership_center/second_pass/sources/S17_sasaki_master_site_plan_2012.jpg: saved Sasaki master site and roof plan diagram.
- audit/krach_leadership_center/second_pass/sources/S18_purdue_ep_first_floor_exits_plan.jpg: saved Purdue Emergency Preparedness First Floor CAD exit plan (`KRCH-1658`, `16,185 sq ft`).
- audit/krach_leadership_center/second_pass/sources/S19_purdue_pmu_floor_plans_F1_F4_composite.jpg: saved 2x2 composite of Purdue PMU official CAD floor plans for Floors 1–4.
- audit/krach_leadership_center/second_pass/sources/S20_interior_glazing_views_composite.jpg: saved 2x2 composite of published interior views (`Purdue Stories` & `Scholer 03, 05, 22`) for through-glazing verification.

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\krach_measure.py` -> extracted 39,328 LiDAR points (`in2018_29951885_12.copc.laz`), verified `g_ref = 189.321 m` NAVD88 (`n=5,339` class-2 ground pts), 4F TPO deck `+19.01 m`, 4F parapet `+19.58 m`, 3F SE coping `+15.22 m`, 1F canopies `+4.70` to `+4.76 m`, main penthouse `+23.67/+23.90 m`, and SE bulkhead `+24.92/+25.10 m`.
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\krach_prep_sources.py` -> generated all 21 JPEG snapshots (`80 KB` to `1.03 MB`, all `<= 1800 px` and `< 2 MB`) with verified SHA-256 digests.
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building krach_leadership_center --status` -> verified clean scoping restricted exclusively to `krach_leadership_center` research and audit paths.

Unverified:
- Direct eye-level frontal street photograph looking due South into the `5.79 m` NW entrance pocket (`E12` `1H02` and lower `E13`) — no public street-level photo from that narrow Co-Rec angle was found; opening widths (`1.05 + 1.93 m`), `+0.305 m` limestone jambs, `+4.70 m` canopy, and `F2–F4` 2-lite box window are verified from CAD GIS (`S21`), official F1–F4 floor plans (`S18`, `S19`), and 2018 LiDAR (`S04`).
- Close louver/panel joint arrangement on the recessed south and west faces of the rooftop mechanical penthouse (`G2`) — obscured from street level by roof parapet foreshortening; overall dimensions and pale architectural metal cladding are verified by LiDAR (`S04`), ortho (`S01`), and NE/WSW views (`S09`, `S10`, `S15`).
- Exact calibrated sill/head heights and mullion profile depths — estimated from the GIS-verified `4.663 m` (`15.3 ft`) floor-to-floor module and high-resolution frontal elevations (`S06`, `S13`), not architectural construction section drawings.
- Current `.blend` live scene evaluation in Blender — `modular/buildings/krach_leadership_center.blend` is currently a 131-byte LFS pointer (`sha256: f6d4be37...`), and research agents do not start Blender; asset discrepancies (`D01`–`D09`) were verified from committed `manifest.json`, `krach_evidence.json`, `REVIEW_round8.md`, and `sasaki_facade_comparison_round8.png`.

Skipped (out of scope):
- Full interior room layout modeling brief (`interior_layout.md`) — skipped per `SESSION_2026-12-08.md` section C and `AGENT_BRIEF.md` section 1.6 (`mode: "exterior_only"`); interior CAD plans (`F1–F4`) and glazing-relevant photos were archived and summarized in `README.md` §1.4.
- Third Street Promenade cycle track, bollards, planters, and freestanding SW plaza red sculpture — outside building shell ownership (covered by `precinct_third_street_promenade`).
- Asset `.blend` / builder script edits and Blender renders — forbidden for research agents.

Concerns:
- Current saved asset (`f6d4be372868...`) has `local_bounds_m` Z minimum at `-1.10 m`, which drops `sp_render.py`'s `SP_Ground` by `1.10 m`; the builder must ensure every mesh vertex in `Asset_krach_leadership_center` satisfies `Z >= 0.000 m`.
- OpenStreetMap Overpass mirrors (`overpass-api.de`, `overpass.kumi.systems`) timed out or rate-limited during retrieval; authoritative Purdue CAD GIS `FID 902` (`136` vertices), 2023 3-inch Indiana GIO orthophotos, 2018 3DEP QL2 LiDAR, and official F1–F4 Purdue CAD floor plans provide strictly higher geometric precision than OSM.
