STATUS: DONE_WITH_CONCERNS

Changed:
- `audit/math_sciences/second_pass/sources/indiana_gio_2013_ortho_3in_east_lean.jpg`: saved 1120x1380 State of Indiana IGIO 2013 3-inch East-lean leaf-off orthophoto exposing sunlit Penthouse East brick wall, 6-bay penthouse plant, 3 elevated roof duct bridges, and North Wing 5-bay East brick pilasters + intake grate
- `audit/math_sciences/second_pass/sources/indiana_gio_2005_ortho_6in_west_lean.jpg`: saved 1120x1380 IGIO 2005 6-inch West-lean leaf-off orthophoto proving SW West Dock West wall (`x = -18.82 m`) faces a landscaped shrub bed while the yellow-striped loading apron sits on the South side (`y = -28.40 m`)
- `audit/math_sciences/second_pass/sources/indiana_gio_2018_ortho_6in_nadir.jpg`: saved 1120x1380 IGIO 2018 near-true-nadir 6-inch leaf-off orthophoto matching the 2018-04-20 LiDAR epoch
- `audit/math_sciences/second_pass/sources/earchives_2616_2007_se_aerial_crop.jpg`: saved 1040x760 1:1 crop from Purdue eArchives `pbuildings/2616` (2007-10-30 SSE aerial) resolving exact `3.0 x 2.6 m` north roof hatch (`x = +4.6..+7.6, y = +8.8..+11.4 m`), 6-bay steel penthouse frame, and East/South elevations
- `audit/math_sciences/second_pass/sources/purdue_oep_2025_founders_park_math_south_crop.jpg`: saved 560x800 crop from Dec 2025 Purdue OEP aerial showing South Projection West-bay south double service door + louver (`y = -33.80 m`) and 7.60 m cooling-screen enclosure + 2025 east utility cabinets
- `audit/math_sciences/second_pass/sources/wikimedia_hawkins_hall_2019_nw_crop.jpg`: saved 1000x550 1:1 crop from Wikimedia Commons `File:Purdue University from Hawkins Hall.jpg` (CC BY-SA 4.0, 2019-08-14) verifying distant SE skyline occlusion
- `audit/math_sciences/second_pass/reference_index.json`: reconciled legacy height/breezeway notes to RA7/RA8/RA9 and indexed 10 new sources (total 32 sources with URLs, licenses, viewpoints, byte counts, and SHA-256 hashes)
- `research/second_pass/buildings/math_sciences/source_register.json`: registered byte counts and SHA-256 hashes for all 10 new 2026-12-09 sources
- `research/second_pass/buildings/math_sciences/viewpoint_log.json`: expanded calibrated/estimated camera and ortho log from 8 to 19 distinct viewpoints
- `research/second_pass/buildings/math_sciences/coverage_matrix.md`: updated face x source matrix closing Penthouse East wall, North Wing N/W walls, NW Vestibule W/S walls, Recessed East Lobby West wall (`x = +9.80 m`), and South Projection West-bay south wall
- `research/second_pass/buildings/math_sciences/discrepancy_checklist.md`: unified D1-D13 against saved `r01` (`6.50/10`) and staged `r02` builders (`ec39a26ee`) on the `3.556 m` LiDAR/photo datum, plus added D14-D17 refinements for `r02/r03`
- `research/second_pass/buildings/math_sciences/README.md`: preserved prior pass logs and appended Consolidated Construction-Ready Exterior Specification (2026-12-09) with unified datums, per-face/per-floor opening schedules, material/colour map, interior evidence inventory, and explicit gaps
- `research/second_pass/buildings/math_sciences/research_report.md`: updated report for the 2026-12-09 research pass

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\math_sciences\refs\pass2_check\save_new_sources.py` -> saved 6 JPEG snapshots (`110,293 B` to `205,239 B`, all `<= 1380 px` long edge), verified SHA-256 hashes for 6 snapshots + 2 cross-repo Haas references + 2 cached BEP PDFs, and confirmed `in2018_29951885_12.math_sciences_clip.laz` (`26,461` points, `cls1 = 14,461`, `cls2 = 11,978`, `ground_median = 190.061 m` NAVD88).
- `python -c "import json; [json.load(open(p, encoding='utf-8')) for p in ['audit/math_sciences/second_pass/reference_index.json', 'research/second_pass/buildings/math_sciences/source_register.json', 'research/second_pass/buildings/math_sciences/viewpoint_log.json']]; print('ALL_JSON_OK')"` -> `ALL_JSON_OK`.
- Visual inspection of `IGIO_ORTHO_2013_3IN` (`igio2013_penthouse_east_2x.jpg`, `igio2013_northwing_2x.jpg`), `HAAS_SV_APR2026_SW` (`haas_apr2026_ground_northwing_3x.jpg`), `PURDUE_OEP_FOUNDERS_2025` (`founders_park_west_dock_3x.jpg`), `EARCH_2616_SE` (`earch_2616_math_se_2x.jpg`), and `IGIO_ORTHO_2005_6IN` (`igio2005_sw_dock_3x.jpg`) -> closed 5 previously unseen/estimated features (Penthouse East brick wall + 6-bay plant, North Wing slanted N `y = +33.80 m` & W brick walls + 5-bay pilaster count, Recessed East Lobby solid precast West wall at `x = +9.80 m`, South Projection West-bay south double door + louver, and `3.0 x 2.6 m` north roof hatch).
- Prior verified scripts retained from 2026-12-07/08 passes in `cache/math_sciences/refs/` (`prove_3x4_grid.py`, `verify_final_lobby_and_columns.py`, `solve_request8.py`, `exact_z_audit.py`, `final_measurements_and_crops.py`, `parse_and_calibrate_all.py`).

Unverified:
- Ground-level loading door width/height on the shadowed South wall (`y = -28.40 m, x ≈ -14.8..-7.6 m`) of `MATH 199 (West Dock)` remains occluded in shadow behind Beering Hall's north parapet (`IGIO_ORTHO_2005_6IN` proves the `x = -18.82 m` West wall faces shrubs with no driveway).
- Exact mullion count on the West ground storefront (`x = -2.64 m, y = +14.75..+18.08 m`) of the North Neck is partially blocked by tree trunks in `HAAS_SV_APR2026_SW` (mirrored from photographed East Neck storefront).
- Exact positions/heights of thin rooftop cellular whip antennae mentioned in `OEP_MATH` / `MATH_BEP_2013` are below 3-inch/6-inch orthophoto resolution.

Skipped (out of scope):
- Interior floor layouts and cutaway renders (`exterior_only` mode, `AGENT_BRIEF.md` 1.6; existing interior evidence is inventoried in `README.md` section 4).
- Editing or building `modular/buildings/math_sciences.blend`, `build_math_sciences_*.py`, `status.json`, or `HANDOFF.md` (`SESSION_2026-12-08.md` section C research write set).

Concerns:
- East canopy true outer lobes project to `x ≈ +19.35 m` (`BOT2022_EXB` + `LIDAR2018` `19.20..19.64 m`), exceeding `modular/manifest.json` `local_bounds_m` `xmax = 18.58 m`. Keeping East canopy outer lobes clipped at `x = +18.55 m` (`XI = +17.85 m`) in `r02+` is required to pass `no_footprint_regression` (`±0.05 m`) until Tobin updates `manifest.json`.
- Asset on disk (`math_sciences.blend`, SHA `604fd8fde85f…`) is still `r01` (`6.50/10` in `review_r01`) because `r02` builders (`commit ec39a26ee`) were paused before Blender ran (`HANDOFF.md`). When the modeler resumes, building `r02` (and optionally folding D14-D17 into `r03` after `review_r02`) will apply all resolved discrepancies.

---

# Gap Closure Ledger (Cumulative through 2026-12-09)

| Feature / Prior Gap | Status | Primary Proof |
| --- | --- | --- |
| **Penthouse East wall (`x = +8.10 m, z = 37.10..40.50 m`) & interior plant** | **Closed (2026-12-09)** | `IGIO_ORTHO_2013_3IN` (`0.0762 m/px` East-lean) + `EARCH_2616_SE`: solid 6-bay pilastered red-brown brick wall + silver metal cap + open N/S steel frames; `1x6` white fan row + elongated unit + grey cabinet + 3 elevated `0.9 m` duct bridges + `3.0x2.6 m` north hatch (`x = +4.6..+7.6, y = +8.8..+11.4`). |
| **North Wing slanted North end (`y = +33.80 m`), West wall, & pilaster pitch** | **Closed (2026-12-09)** | `HAAS_SV_APR2026_SW` (Apr 2026 leaf-off ground view) + `IGIO_ORTHO_2013_3IN`: windowless red-brown brick + pale precast trim/brick frieze/coping on all faces; 4 intermediate pilasters (`5` bays) on `13.8 m` W/E walls + E intake grate (`y ≈ 19.8..21.8 m`). |
| **Recessed East Lobby West wall (`x = +9.80 m`) & NW Vestibule W/S walls** | **Closed (2026-12-09)** | `HAAS_SV_APR2026_SW` + `PURDUE_ALUMNUS_2019`: confirms solid warm-buff precast West wall at `x = +9.80 m` (`y = -2.45..+6.87`) behind the open West breezeway, solid precast NW Vestibule South wall (`y = +9.01`), and glazed NW Vestibule West entrance doors (`x = -10.75`). |
| **South Projection West-bay south wall (`y = -33.80 m`) & East cooling screen** | **Closed (2026-12-09)** | `PURDUE_OEP_FOUNDERS_2025` + `LIDAR2018` + `PURDUE_EVENTS_EAST`: reveals recessed dark double service door + overhead louver (`x ≈ -1.8..-0.2 m`) on the `4.45 m` West-bay south wall; confirms `7.60 m` white precast cooling screen + 2 white 2-cell cooling units + W/E steel stairs (+ 2025 E utility cabinets). |
| **SW West Dock (`MATH 199`) West vs South loading orientation** | **Narrowed (2026-12-09)** | `IGIO_ORTHO_2005_6IN` proves `x = -18.82 m` West wall faces shrubs (solid windowless precast, no driveway) and places the yellow-striped paved loading apron on South `y = -28.40 m`; only the shadowed ground-level South door opening (`x ≈ -14.8..-7.6 m`) remains occluded. |
| **Open E–W Breezeway, `3×4` cantilevered column grid, & East Lobby doors** | **Closed (2026-12-08)** | `BOT2022_EXB` (600-DPI) + `RCAC2024_NEWS` + `PURDUE_EVENTS_EAST` + `PURDUE_ALUMNUS_2019`: 12 freestanding `0.86 m` sq. precast columns at `x = [-2.45, +5.88, +14.21]`, `y = [-16.85, -10.74, -4.63, +1.46]`; East doors on `x = +13.30` at `y = -1.95..-0.35` & `+3.95..+6.15`. |
| **Tower `3.556 m` vertical datum, `1.91 m` frame profile, `35.55 m` screen, & `36.58..37.40 m` central crown** | **Closed (2026-12-07/08)** | `LIDAR2018` + 1:1 `FLICKR_4062109632` + `PURDUE_EVENTS_EAST` + `BOT2022_EXB`. |
| **2025–26 RCAC Data Center showcase window** | **Closed (interior-only)** | `RCAC2024` + `RCAC2024_NEWS` (`G` CAD plan) + `RCAC2026`: interior underground hallway `GH03` partition only; zero exterior change. |
