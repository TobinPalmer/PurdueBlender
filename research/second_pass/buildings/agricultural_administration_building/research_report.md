STATUS: DONE_WITH_CONCERNS

Changed:
- audit/agricultural_administration_building/second_pass/reference_index.json: added S13 negative-search provenance log covering 1,092 Wikimedia Commons campus files, Flickr aerials, ag.purdue.edu department pages, Tippecanoe GIS, and Purdue BOT records
- research/second_pass/buildings/agricultural_administration_building/README.md: refined East accessible portal (`AGAD3`) vertical datum via 3D wireframe calibration (`Z_real = -1.41..+4.22 m`, modeled above `Z = 0.0` as `0.00..4.22 m` 4-row grid below `5.94..11.22 m` stair window)
- research/second_pass/buildings/agricultural_administration_building/discrepancy_checklist.md: updated Rank 6 East portal height/lintel/spandrel specification to `Z = 0.00..4.22 m`
- research/second_pass/buildings/agricultural_administration_building/viewpoint_log.json: added fitted Blender pinhole camera parameters (`location_xyz_m`, `rotation_euler_xyz_deg`, `focal_length_mm` on 36 mm sensor, `shift_x`, `shift_y`, and RMSE) for V03, V07, V08, and V09
- research/second_pass/buildings/agricultural_administration_building/research_report.md: updated worker report for camera calibration and East portal datum update

Verified:
- `python "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\agricultural_administration_building\refs\solve_all_cameras.py"` -> fitted Blender cameras (`V03 rmse=10.7px`, `V07 rmse=9.4px`, `V08 rmse=18.3px`, `V09 rmse=26.7px`) and visually verified 3D wireframe overlay in `camera_fits_refined.jpg`
- `python -c "import json; json.load(open('research/second_pass/buildings/agricultural_administration_building/viewpoint_log.json'))"` -> JSON valid after edit

Unverified:
- Contemporary post-2000 ground-level close-up photos of the South courtyard walls (`Edges E12, E13-E17, E18`) and West facade (`Edge E00`) - verified absent across 1,092 Wikimedia Commons Purdue files, Flickr aerials, Purdue news/college websites, and e-Archives (`S13`); constrained by 1909-1978 archival photos/aerials (`S10, S12`), 2023 3-inch ortho (`S01`), 2018 LiDAR (`S02`), and OSM entrances (`S11`)
- Exact construction year of the post-1978 3-bay southward extension of the East wing - bounded between 1978-11-04 and 2012/2013 (`bot/46010`, `S09`)

Skipped (out of scope):
- Interior layout research and floor-plan modeling (exterior-only mode per brief 1.6)
- `camera_fits_refined.jpg` kept in local cache (includes panels of ARR Flickr sources `S08` and `S09`)

Concerns:
- `sp_render.py` places `SP_Ground` at `min_z`; 3D camera fit on `S07` proved the real `5.63 m` East storefront starts at `Z_real = -1.41 m` in the sunken walk and tops out at `Z = +4.22 m` (`0.87 m` above the `3.35 m` F1 window sill), so above `Z = 0.0` it must be modeled as `0.00..4.22 m` (not `0.00..5.66 m`) to avoid colliding with the `5.94..11.22 m` stair window above it.
