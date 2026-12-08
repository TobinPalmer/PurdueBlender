STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/agricultural_administration_building/README.md: resolved RESEARCH REQUEST 4(1)/(2)/(3) - confirmed steeper/taller North pediment (`23.9-24.0 deg` slope, rake tips `14.61 m`, corona apex `17.08 m`, `1.55 m` W brick pedestal `16.70..17.13 m` + stone cap `17.13..17.22 m`, flat `0.48-0.52 x 0.24 m` limestone lozenge at `Z = 15.96-15.98 m`) and documented LiDAR `(+0.75..+0.88, -0.62..-0.73) m` XY roof-edge shift; resolved `Edge E10` via 1D projective homography on `S08` + 1909 `pb 121` (**7 bays total `E1-E7`**, `5.00 m` module `E3=-0.98, E4=-5.98, E5=-10.98, E6=-15.98, E7=-20.98 m`, with **zero intermediate pilasters south of `Y = +1.73 m`** until the SE corner pilaster); and corrected `Bay E2` shifted stair window from `2x3` to **`2 columns x 6-7 horizontal glazing tiers`** (`5` tiers below `10.53 m` in `S07` + `1-2` top tiers in `S08`)
- research/second_pass/buildings/agricultural_administration_building/discrepancy_checklist.md: updated Ranks 5, 6, and 7 for `24.0 deg / 17.08 m` pediment, `6-7` tier stair window, and 7-bay pilaster-free south run on `E10`
- research/second_pass/buildings/agricultural_administration_building/coverage_matrix.md & viewpoint_log.json: updated `E10` bay count (`7` bays: `E1-E4` 1908 + `E5-E7` extension)
- research/second_pass/buildings/agricultural_administration_building/research_report.md: updated worker report for RESEARCH REQUEST 4 resolution

Verified:
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\agricultural_administration_building\refs\check_req4_math.py"` -> verified `S03` (`atan(54/122) = 23.88 deg`) & `S09` 3D pediment projections (`17.08 m` corona apex, `17.22 m` stone cap, `15.98 m` lozenge) and confirmed LiDAR roof-edge offset (`dx = +0.75 m, dy = -0.62 m`) explaining the earlier unshifted `16.72 m` gable bias
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\agricultural_administration_building\refs\zoom_e10_south.py"` -> visual inspection of `req4_e10_south_Y_ruler.jpg`, `req4_pb121_east_zoom.jpg`, and `req4_stair_win_s07.jpg` confirming 7 bays on `E10`, zero pilasters between `Y = +1.73 m` and SE corner, and 6-7 glazing tiers on `E2` stair window

Unverified:
- Contemporary post-2000 ground-level close-up photos of the South courtyard walls (`Edges E12, E13-E17, E18`) and West facade (`Edge E00`) - verified absent across 1,092 Wikimedia Commons Purdue files, Flickr aerials, Purdue websites, and e-Archives (`S13`); constrained by 1909-1978 archival photos/aerials (`S10, S12`), 2023 3-inch ortho (`S01`), 2018 LiDAR (`S02`), and OSM entrances (`S11`)
- Exact construction year of the post-1978 3-bay southward extension of the East wing - bounded between 1978-11-04 and 2012/2013

Skipped (out of scope):
- Interior layout research and floor-plan modeling (exterior-only mode per brief 1.6)

Concerns:
- `sp_render.py` places `SP_Ground` at `min_z`; keep `min_z >= 0.00 m` across `Asset_agricultural_administration_building`.
