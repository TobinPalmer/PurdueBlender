# knoy_hall: work pending a shell (gate at 06:58Z, 2026-12-07)

A read-only `run_command` hit the harness permission prompt at 06:58Z and timed out.
Per coordinator rule (a), no retry; file-tool work only until "SHELL RESUMED".

## Uncommitted files (working copy, my write set)

- `audit/knoy_hall/second_pass/sources/psd4198_knoy_hallway_2009.jpg` (copied before the gate)
- research docs written with file tools during the gate (see the list at the bottom, kept current)

## Commands to run once the shell is back (in order; `$wc` = working copy)

```powershell
$wc = "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
Set-Location $wc
# 1. commit the research package
python audit/second_pass_rossen_next30/tools/git_sync.py --building knoy_hall -m "knoy_hall research: reference index, coverage, viewpoints, discrepancies, interior layout, dossier additions, psd4198 interior photo"
# 2. geometry self-test (pure Python) and zone dump
python modular/buildings/build_knoy_hall_geometry_r01.py --selftest --dump audit/knoy_hall/second_pass/lidar_zones.json
# 3. build r01 (base = first-pass asset copy in cache)
python audit/second_pass_rossen_next30/tools/run_blender.py --building knoy_hall -- --python "$wc\modular\buildings\build_knoy_hall_second_pass_r01.py" -- --base "C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\assets\r00_45e8c72b9620.blend" --out "$wc\modular\buildings\knoy_hall.blend"
# 4. fresh-open check
python audit/second_pass_rossen_next30/tools/run_blender.py --building knoy_hall -- "$wc\modular\buildings\knoy_hall.blend" --python "$wc\audit\second_pass_rossen_next30\tools\fresh_open_check.py" -- Asset_knoy_hall Building_knoy_hall AssetRoot_knoy_hall "$wc\audit\knoy_hall\second_pass\r01\fresh_open.json" KNOY_Footprint_Reference_Wire
# 5. exact cache copy: cache\knoy_hall\assets\r01_<sha12>.blend
# 6. fast iteration renders, then the full sp_render set (absolute out dir), extra views, sheets
# 7. change_log.md, status.json, HANDOFF.md; commit via git_sync; spawn the r01 primary reviewer
```

## Files written with file tools during the gate

(updated as work proceeds)
