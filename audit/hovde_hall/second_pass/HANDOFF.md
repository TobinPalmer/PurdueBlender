# Hovde Hall second pass: HANDOFF (Rossen agent 1f9e9364)

Updated 2026-12-07 02:40 EST.

## State

- Phase: research complete; building r01 next. Mode: exterior_and_interior.
- Asset on disk: r00 (first pass) sha 05de95256e9a..., cache copy `cache/hovde_hall/assets/r00_05de95256e9a.blend`.
- Commits: 96e439a (baseline), fa7ce18 (findings), f6b179b (reference index), then the research-docs commit.
- Baseline renders: `audit/hovde_hall/second_pass/baseline_next30/`.

## Research files

- `research/second_pass/buildings/hovde_hall/second_pass_findings.md`: all measured numbers (frame, footprint uv, LiDAR, wing/pavilion/end/portico/stair elevations, later calibration updates).
- `research/second_pass/buildings/hovde_hall/interior_layout.md`: levels and the estimated interior plan.
- `audit/hovde_hall/second_pass/reference_index.json` (built by `tools/make_refindex.py`), `coverage_matrix.md`, `viewpoint_log.json`, `discrepancy_checklist.md`.

## Next steps

1. Write `modular/buildings/second_pass/build_hovde_hall_second_pass.py` (+ `_r01.py` copy): opens the r00 base (verify sha), deletes the first-pass shell, site items and below-grade geometry, keeps and re-places the first-pass furniture (boardroom -> Trustees' Room F02 NW wing; president's set -> F02 office above the lobby; portraits and chandeliers -> F01 lobby; seal -> lobby floor), builds the new exterior and interior in the building frame (u, v), saves compressed.
2. Fresh-open check, cache copy, quick renders, full 13-view set into `audit/hovde_hall/second_pass/r01/`, matched views + interior views via `audit/hovde_hall/second_pass/tools/render_r01.py`, comparison sheets.
3. change_log.md, status.json, commit, primary review r01.

## Key rules

- Git writes only via `python audit/second_pass_rossen_next30/tools/git_sync.py --building hovde_hall ...`; Blender only via `run_blender.py --building hovde_hall`; absolute output paths; Cycles CPU.
- Permission prompt timeout: no retry; message coordinator `hovde_hall GATED <time> <action>`; wait.
