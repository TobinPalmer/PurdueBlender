# potter_engineering: pending work after the permission gate (written ~06:57Z, 2026-12-07)

Last commit: cba2d29 (research checkpoint). Gate hit at ~06:56Z on an edit of `discrepancy_checklist.md`; reported to the coordinator.

## Uncommitted edits since cba2d29
- `reference_index.json`: room 141 (not 160) for the library; new `smart_lab_facilities` entry.
- `coverage_matrix.md`: NE canopy top ~3.5-4 m; levels row cites study p. 57; mezzanine row (-1.72, p. 57/p. 61).
- `discrepancy_checklist.md`: item 14 now says hand-traced (+/-0.5 m); new items 17 (harness ground plane / basement plinth) and 18 (mezzanine level).
  - **FIX NEEDED:** the item 16 row (tower slots) was dropped by mistake. Re-insert it before item 17:
    `| 16 | Tower slots | Photos show narrow vertical slots on the curved faces (SE tower: 2-3 visible); the NE tower is blank toward the north in sv_north_entry. | Slots on the SE tower's south/southeast curve and on the NE tower's east curve only. | slot count on hidden sides |`

## To do once SHELL RESUMED (in order)
1. Re-insert item 16 (above).
2. `Remove-Item audit/potter_engineering/second_pass/tools/extract_partitions.py` (never run; the layout is hand-traced).
3. Rewrite `research/second_pass/buildings/potter_engineering/interior_layout.md` from the hand-traced data (mezzanine -1.72; no partitions.json).
4. Append the "Second pass (2026-12-07)" section to the dossier README; update `status.json` (phase building) and `HANDOFF.md`.
5. Commit: `python audit/second_pass_rossen_next30/tools/git_sync.py --building potter_engineering -m "potter_engineering: research fixes (room 141, mezzanine level, harness note, interior layout)"`
6. Copy the base asset to `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\potter_engineering\assets\base_db9c22c8cd12.blend` and verify the SHA.
7. Write `modular/buildings/build_potter_engineering_second_pass.py` (+ `_r01.py` copy) and `audit/potter_engineering/second_pass/tools/sp_render_grade.py` (copy of the harness with the ground at z = 0).
8. Build: `python audit/second_pass_rossen_next30/tools/run_blender.py --building potter_engineering --timeout 2400 -- C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\potter_engineering\assets\base_db9c22c8cd12.blend --python modular/buildings/build_potter_engineering_second_pass.py -- C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30\modular\buildings\potter_engineering.blend`
9. Fresh-open check, cache copy `r01_<sha12>.blend`, renders (absolute paths), comparisons, change log, commit, primary review r01.
