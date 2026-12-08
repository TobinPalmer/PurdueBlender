# Sigma Pi (`massing_house_301836568_0fbca0e`) — Research Report

```
STATUS: DONE

Changed:
- research/second_pass/buildings/massing_house_301836568_0fbca0e/README.md: created construction-ready second-pass exterior dossier (Sections 1-9: cardinal orientation & 1912/1989 chronology resolution, campus world-metre V00-V35 table, 2018 QL2 LiDAR RANSAC roof/deck/terrace elevation table, per-face/per-floor opening schedules for F-W Zones W1-W5, F-N1, F-S1..F-S3, F-E1..F-E2, and F-N2, 3D architectural relief profiles, multi-view material/colour calibration, exterior-only interior evidence inventory, gate constraints, and explicit gaps register)
- research/second_pass/buildings/massing_house_301836568_0fbca0e/discrepancy_checklist.md: documented and resolved D1-D7 against the first-pass R5 asset (`massing_house_301836568_0fbca0e.blend`), builder (`build_massing_house_301836568_0fbca0e.py`), and render (`sigma_pi_preview_r5.png`)
- research/second_pass/buildings/massing_house_301836568_0fbca0e/coverage_matrix.md: tabulated exterior evidence strength across all faces, roofs, dormers, chimneys, and materials (100% of street-facing F-W & F-N1 facades and 100% of 3D roof planes/dormers/chimneys directly verified)
- research/second_pass/buildings/massing_house_301836568_0fbca0e/viewpoint_log.json: reconstructed 9 distinct ground/historic/orthophoto camera viewpoints and 4 detail close-up targets in Purdue campus world metres
- research/second_pass/buildings/massing_house_301836568_0fbca0e/research_report.md: recorded completion report, verification proof, explicit unverified rear/alley lower-wall items, and out-of-scope items
- audit/massing_house_301836568_0fbca0e/second_pass/reference_index.json: indexed 16 verified sources with URLs, providers, capture/retrieval dates, SHA-256 hashes, face coverage, and campus-world camera poses
- audit/massing_house_301836568_0fbca0e/second_pass/sources/BNW-2006_nw_leafoff_corner_oblique.jpg: leaf-off NW intersection oblique proving full F-N1 (3-bay loggia, 3 F2 casements+XX, SD-N shed dormer) and full F-W including leaf-off G-SW brick window grid
- audit/massing_house_301836568_0fbca0e/second_pass/sources/ETA-2004-P6_nw_daylight_facade.jpg: Nov 2004 Eta Data p. 6 / Sep 2004 web oblique of F-W & F-N1
- audit/massing_house_301836568_0fbca0e/second_pass/sources/B93-2006_west_frontal_gables_stair.jpg: near-frontal upward view of G-NW, 4 stepped stairwell windows, D-W1/D-W2, and G-WC
- audit/massing_house_301836568_0fbca0e/second_pass/sources/HC-2004-14_west_terrace_entry_hood_1600.jpg: downscaled 1600x1200 snapshot from 2048x1536 Oct 16, 2004 Homecoming photo of West brick terrace, Coat-of-Arms plaque, crimson door, gabled hood, and G-WC F1 4-light casement
- audit/massing_house_301836568_0fbca0e/second_pass/sources/HC-2004-FP_sw_catslide_arch_1600.jpg: downscaled 1600x1200 snapshot from 2048x1536 Oct 16, 2004 Homecoming photo of Zone W4 French doors & 4 stepped windows + G-SW brick arch & illuminated Sigma Pi cross
- audit/massing_house_301836568_0fbca0e/second_pass/sources/BANNER-2006_monument_plaque_details_1440.jpg: 4-panel detail sheet of NW monument sign, street approach, carved limestone Coat-of-Arms plaque, and night SW arch
- audit/massing_house_301836568_0fbca0e/second_pass/sources/DEBRIS-1960_p434_original_1912_house_1560.jpg: 1960 Purdue Debris p. 434 (debris:36986, 3540x4796 native) dead-frontal West elevation of original 1912 house prior to 1989 addition
- audit/massing_house_301836568_0fbca0e/second_pass/sources/DEBRIS-1932_p323_historic_illustration_1400.jpg: 1932 Purdue Debris p. 323 historical chapter page & house vignette
- audit/massing_house_301836568_0fbca0e/second_pass/sources/IND-ORT-2023_3in_leafoff_and_zooms_1560.jpg: 2023 3-in leaf-off orthophoto + South/North elevation zooms exposing G-SE half-timbered South gable, South Court, and D-S1/D-S2 dormers
- audit/massing_house_301836568_0fbca0e/second_pass/sources/IND-ORT-2012_leafoff_se_sun_1200.jpg: 2011-2013 leaf-off aerial proving T-shaped black EPDM flat upper deck, CH-1/CH-2 chimneys, G-NE/G-E1 gables, D-E1 dormer, 5 East vents, and outside-FID-776 NE 1-story annex
- audit/massing_house_301836568_0fbca0e/second_pass/sources/IND-ORT-2005_and_2018_comparison_1540.jpg: 2005 & 2018 IndianaMap leaf-off comparison proving 2005-2023 envelope continuity, South 'Sigma Pi' lawn, and SD-N shed dormer
- audit/massing_house_301836568_0fbca0e/second_pass/sources/SITE-CTX_and_FID776_ortho_overlay_1540.jpg: 2023 campus block context + registered GIS FID 776 V00..V35 campus-metre grid overlay
- audit/massing_house_301836568_0fbca0e/second_pass/sources/GIS-FID776_campus_plan_and_wings.jpg: measured campus world-metre architectural plan & wing chronology diagram
- audit/massing_house_301836568_0fbca0e/second_pass/sources/LIDAR-2018_heightmap_and_sections.jpg: 2018 Indiana QL2 3DEP LiDAR elevation map + E-W and N-S cross-sections
- audit/massing_house_301836568_0fbca0e/second_pass/sources/R5-BASELINE_preview_1200.jpg: downscaled R5 baseline preview documenting 180-deg East inversion and melted IDW roof

Verified:
- Cardinal street orientation (`D1`): `OSM-301836568`, `SITE-FID776-OVERLAY`, `BNW-2006`, `HC-2004-14`, and `IND-ORT-2023` prove 130 N. Russell St sits on the SE corner of N. Russell St & 2nd St with its principal Tudor street facade facing due WEST (`-X`, `V14..V35`), correcting R5's 180-deg East-facing inversion
- 36-vertex GIS FID 776 registration (`SITE-FID776-OVERLAY`): all 5 small `0.43-0.63 m` notches along `V14..V35` (`X = -439.16..-438.44 m`) match the exact bays between `G-NW`, `D-W1`, `D-W2`, `G-WC + D-W3`, `D-W4`, and `G-SW` within `< 0.15 m` on `IND-ORT-2023`
- 2018 QL2 3DEP LiDAR plane segmentation (`in2018_29951885_12`, `1,244` inside-ring points above `z0 = 622.83 ftUS = 189.84 m NAVD88`): measured West brick terrace (`0.92 m` deck, `1.48 m` coping), outside-FID-776 NE annex edge (`4.25 m`), `42.5-45.3 deg` pitched perimeter shingle slopes (`RMS 0.072-0.086 m`), T-shaped flat black EPDM upper deck (`z = 12.12-12.27 m`, `RMS 0.016 m`), `G-SW` catslide gable ridge (`12.85 m`), `G-SE` ridge (`12.31 m`), `G-WC` (`12.15 m`), `G-E1` (`12.10 m`), `G-NW/G-NE` (`12.04 m`), and chimneys `CH-1` (`12.65 m`) & `CH-2` (`12.61 m`)
- Complete street-elevation opening schedules (`BNW-2006`, `ETA-2004-P6`, `B93-2006`, `HC-2004-14`, `HC-2004-FP`, `DEBRIS-1960`): verified every window, `XX` spandrel, king-post truss, dormer, stepped stairwell (`two 4-window diagonal runs` in Zones W2 and W4), NW 3-bay open brick loggia, crimson door + gabled hood, carved limestone Coat-of-Arms plaque, and `G-SW` segmental brick arch + illuminated cross + 7 `2-light` windows
- Source snapshot & JSON validation: verified all 15 JPEGs in `audit/massing_house_301836568_0fbca0e/second_pass/sources/` are `41-575 KB` (`<= 2-3 MB` limit), all SHA-256 hashes match disk, and `json.load()` passes on `reference_index.json` and `viewpoint_log.json`

Unverified:
- Ground- and second-floor window counts along the private East rear alley/parking lot (`F-E1` `V00-V03`, `F-N2` `V03-V04`, and `F-E2` `V04-V09` below verified eaves, `G-NE`/`G-E1` cross-gables, `D-E1` dormer, `5` roof vents, and `CH-1`/`CH-2` chimneys): no public ground-level rear-alley photos exist (county 2014 cyclical image paths unexposed; unofficial Street View endpoints prohibited)
- Exact F1/F2 sash dimensions on the private South parking-lot wall (`F-S1`), South Courtyard door (`F-S2`), and lower wall of `G-SE` (`F-S3`) below the `IND-ORT-2023`-verified brick wall, `D-S1`/`D-S2` dormers, courtyard walk, and white half-timbered upper gables
- Post-2025 minor paint/trim maintenance changes after `2023-2025` IndianaMap imagery (structural/roof/dormer envelope verified unchanged `2005-2023`)

Skipped (out of scope):
- Interior layout modeling (`mode: exterior_only`, `AGENT_BRIEF.md` §1.6; baseline R5 interior `none` and cached 2004-2006 4-level chapter interior photos documented in `README.md` §7 solely for project inventory and exterior glazing-slab support)
- Editing `.blend` assets, builder scripts, or shared files, and launching Blender (`SESSION_2026-12-08.md` §C)

Concerns:
- Footprint gate vs. outside-FID-776 elements (`D7`): Purdue GIS `FID 776` omits the `~7.0 x 5.6 m` 1-story flat-roofed NE kitchen/service annex (`z = 4.25 m`) and places `V14..V35` along the West building eave/gable line rather than the outer `2.3 m` West fieldstone terrace wall (`X = -441.5 m`). Both are documented with exact coordinates in `README.md` §2-3 and `discrepancy_checklist.md` `D7`, instructing the modeler to keep geometry inside `FID 776` / `X >= -439.44 m` and `z >= 0.00 m` in campus world space so `no_footprint_regression` and `sp_render.py` ground-plane checks pass cleanly.
```
