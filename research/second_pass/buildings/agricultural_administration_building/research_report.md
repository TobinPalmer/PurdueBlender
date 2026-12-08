STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/agricultural_administration_building/README.md: resolved RESEARCH REQUEST 2(a)-(d) via multi-photo orthographic/brick-course calibration (`S03` 21.18 px/m, `S09` 42.38 px/m): moved global architrave to `12.48..12.90 m` (= GIS `F03 = 40.95 ft`), brick frieze to `12.90..13.78 m` (13 courses), modillion cornice to `13.78..14.66 m` (`0.30 m` W blocks at `0.60 m` o.c.), F1 windows to `3.36..6.68 m`, F2 windows to `8.50..11.50 m` (keystones touching `12.48 m`), and updated North `E05` continuous `5.90 m` stone surround, `7-riser` stair to `1.67 m` landing, `2.47x3.31 m` door, `c+-1.53 m` columns, `0.50 m` sidelights, `4.60x4.30 m` `3x4` arched window, and corner scroll console pendants
- research/second_pass/buildings/agricultural_administration_building/discrepancy_checklist.md: updated Ranks 2, 5, and 9 with locked `12.48 / 12.90 / 13.78 / 14.66 m` entablature datums, `0.30 m @ 0.60 m` modillions, and `E05` continuous frame geometry
- research/second_pass/buildings/agricultural_administration_building/viewpoint_log.json: refitted `V03_NORTH_FRONTAL` (`RMSE = 10.38 px`) and zero-offset `V09_NORTH_PORTAL_TELE_2013` (`RMSE = 5.08 px`, `dx_mean = -0.05 px`, fixing the +16 px diagnostic-crop margin offset) using the `12.48 / 12.90 m` architrave datum and verified `15.85 m` pediment wing blocks
- research/second_pass/buildings/agricultural_administration_building/research_report.md: updated worker report for RESEARCH REQUEST 2 resolution

Verified:
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\agricultural_administration_building\refs\polish_cams_1248.py"` -> `V09_NORTH_PORTAL_TELE_2013: RMSE=5.20px` (down from `26.7px`, eliminating the 13-18px vertical conflict between water-table, architrave, and cornice) and `V03_NORTH_FRONTAL: RMSE=10.38px`
- `python -c "import json; json.load(open('research/second_pass/buildings/agricultural_administration_building/viewpoint_log.json', encoding='utf-8'))"` -> JSON valid after edit

Unverified:
- Contemporary post-2000 ground-level close-up photos of the South courtyard walls (`Edges E12, E13-E17, E18`) and West facade (`Edge E00`) - verified absent across 1,092 Wikimedia Commons Purdue files, Flickr aerials, Purdue websites, and e-Archives (`S13`); constrained by 1909-1978 archival photos/aerials (`S10, S12`), 2023 3-inch ortho (`S01`), 2018 LiDAR (`S02`), and OSM entrances (`S11`)
- Exact construction year of the post-1978 3-bay southward extension of the East wing - bounded between 1978-11-04 and 2012/2013

Skipped (out of scope):
- Interior layout research and floor-plan modeling (exterior-only mode per brief 1.6)

Concerns:
- `sp_render.py` places `SP_Ground` at `min_z`; keep `min_z >= 0.00 m` across `Asset_agricultural_administration_building`.
