STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/agricultural_administration_building/viewpoint_log.json: refitted `V07_EAST_PORTAL_2023` onto the sunken East walk axis (`[55.156, 3.936, -0.119]`, `f = 53.87 mm`, `RMSE = 1.26 px` across 27 `E10` control points) and refitted `V03_NORTH_FRONTAL` across 21 full-facade control points (`[-5.616, 75.242, 1.444]`, `f = 30.65 mm`, `RMSE = 9.86 px` overall / `2.1 px` on `E05`), preserving `shift_convention: "overlay"`
- research/second_pass/buildings/agricultural_administration_building/README.md: resolved RESEARCH REQUEST 3(a)/(a+)/(b)/(c)/(d) - verified `WIN_PAIR = 2.72-2.75 m` rough opening (`0.36 m` center weight-box mullion, `0.11 m` outer stiles), rescaled `BSMT_ARCH_WIDE = 2.42 m` and `WIN_SINGLE = 1.38 m` while keeping directly measured `BSMT_ARCH_NARROW = 0.95 m` and `BASE_BRICK_PANEL = 1.94x1.06 m`, locked `E10` tangential bay/arch/panel offsets & `Z = +4.44 m` portal head / `6.26 m` stair sill, widened North hyphen bays (`E07`: `X = +5.58, +9.98 m` around `+7.78 m`; `E03`: `X = -14.21, -9.71 m` around `-11.96 m`), and documented painted zinc/sheet-metal cornice color/sheen (`sRGB #9C9FA6`, `metallic ~0.20, roughness ~0.42`)
- research/second_pass/buildings/agricultural_administration_building/discrepancy_checklist.md: updated Ranks 6-9 with walk-axis `E10` datums, opening/mullion widths, hyphen spacing, and sheet-metal cornice material spec
- research/second_pass/buildings/agricultural_administration_building/research_report.md: updated worker report for RESEARCH REQUEST 3 resolution

Verified:
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\agricultural_administration_building\refs\polish_v07.py"` -> `POLISHED V07 (27 pts): RMSE = 1.26 px (max = 3.59 px)` + visual check of `v07_walk_axis_verified.jpg`
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\agricultural_administration_building\refs\solve_v03_final.py"` & `verify_v03_and_rgb.py` -> `REFITTED V03 (21 pts): RMSE = 9.86 px` + visual check of `v03_refit_verified.jpg` and overcast `S06` RGB comparison (`cornice 88,95,110` vs `limestone architrave 150,142,143`)

Unverified:
- Contemporary post-2000 ground-level close-up photos of the South courtyard walls (`Edges E12, E13-E17, E18`) and West facade (`Edge E00`) - verified absent across 1,092 Wikimedia Commons Purdue files, Flickr aerials, Purdue websites, and e-Archives (`S13`); constrained by 1909-1978 archival photos/aerials (`S10, S12`), 2023 3-inch ortho (`S01`), 2018 LiDAR (`S02`), and OSM entrances (`S11`)
- Exact construction year of the post-1978 3-bay southward extension of the East wing - bounded between 1978-11-04 and 2012/2013

Skipped (out of scope):
- Interior layout research and floor-plan modeling (exterior-only mode per brief 1.6)

Concerns:
- `sp_render.py` places `SP_Ground` at `min_z`; keep `min_z >= 0.00 m` across `Asset_agricultural_administration_building`.
