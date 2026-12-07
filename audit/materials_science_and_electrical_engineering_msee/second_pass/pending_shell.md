# MSEE: pending shell work (shell paused by coordinator notice 06:40Z)

Working copy: `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30` (written `WC` below).
Cache: `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee` (written `CACHE` below).

## Uncommitted files (as of the pause)

- `audit/materials_science_and_electrical_engineering_msee/second_pass/tools/lidar_roof_spec.py`
- `audit/materials_science_and_electrical_engineering_msee/second_pass/tools/gis_query.py`
- `audit/materials_science_and_electrical_engineering_msee/second_pass/tools/ref_sheet.py`
- `research/second_pass/buildings/materials_science_and_electrical_engineering_msee/data/lidar/roof_spec.json`
- `audit/materials_science_and_electrical_engineering_msee/second_pass/pending_shell.md` (this file)
- Files written during the pause are listed in the "Written during the pause" section below.

## Written during the pause (no shell)

(updated as work proceeds)

## Commands to run when the coordinator says SHELL RESUMED (in order)

All from `WC` (`cd WC;` first in every PowerShell call).

1. Sync and commit the research checkpoint:
   `python audit/second_pass_rossen_next30/tools/git_sync.py --building materials_science_and_electrical_engineering_msee -m "materials_science_and_electrical_engineering_msee research: registered roof spec, GIS floors and accessible entries, dossier second-pass section, interior layout, coverage docs, r01 builder source"`
2. Copy the cached LiDAR bridge script into tools:
   `Copy-Item CACHE\scratch\lidar_bridge.py audit\materials_science_and_electrical_engineering_msee\second_pass\tools\lidar_bridge.py`
3. Add the new reference-index entries:
   `python audit/materials_science_and_electrical_engineering_msee/second_pass/tools/reference_index_additions.py`
4. Build r01 (base = exact r00 cache copy, SHA c43c7459...8701):
   `python audit/second_pass_rossen_next30/tools/run_blender.py --building materials_science_and_electrical_engineering_msee -- CACHE\assets\r00_baseline_c43c7459528f.blend --python modular/buildings/build_materials_science_and_electrical_engineering_msee_second_pass.py -- --out WC\modular\buildings\materials_science_and_electrical_engineering_msee.blend --log WC\audit\materials_science_and_electrical_engineering_msee\second_pass\r01\builder_log.json --rev r01`
5. Fresh-open check:
   `python audit/second_pass_rossen_next30/tools/run_blender.py --building materials_science_and_electrical_engineering_msee -- WC\modular\buildings\materials_science_and_electrical_engineering_msee.blend --python audit/second_pass_rossen_next30/tools/fresh_open_check.py -- Asset_materials_science_and_electrical_engineering_msee Scene AssetRoot WC\audit\materials_science_and_electrical_engineering_msee\second_pass\r01\fresh_open_check.json materials_science_and_electrical_engineering_msee_official_GIS_shell`
6. SHA + exact cache copy: `Get-FileHash` the asset, then `Copy-Item` it to `CACHE\assets\r01_<sha12>.blend`; copy the builder to `modular/buildings/build_materials_science_and_electrical_engineering_msee_second_pass_r01.py`.
7. Quick check render (few views, low res) with the grade-aware copy of the harness:
   `python audit/second_pass_rossen_next30/tools/run_blender.py --building materials_science_and_electrical_engineering_msee -- --python audit/materials_science_and_electrical_engineering_msee/second_pass/tools/sp_render_grade.py -- WC\modular\buildings\materials_science_and_electrical_engineering_msee.blend WC\audit\materials_science_and_electrical_engineering_msee\second_pass\r01\quick --views southwest,eye_south,roof --res 700 --samples 8 --collection Asset_materials_science_and_electrical_engineering_msee --ground-z 0`
8. Full 13-view official set (same script, default res/samples, `--ground-z 0`) into `WC\audit\materials_science_and_electrical_engineering_msee\second_pass\r01`.
9. Close-ups, interiors and matched views: `tools/msee_views.py` (see its header), then comparison sheets with `tools/compare_sheets.py`.
10. change_log.md, status.json, HANDOFF.md, then commit through git_sync.
