# Hovde Hall second pass: handoff (modeler, conversation 1f9e9364-78d5-48ad-881c-9193dc53cfe6)

Updated 2026-12-07 ~18:55Z.

## State

- Mode exterior_and_interior. Split research mode: research lead `c47a1bba-7981-4c74-b5d5-28ae019f02ef` owns `research/second_pass/buildings/hovde_hall/`, `audit/hovde_hall/second_pass/sources/` and `reference_index.json`.
- **r01** asset SHA-256 `bd1d8ae7864f3c2e22ae9de406fd8e94232be912cb3aef00a75acbb949a5b1fb`, built from r00 by `modular/buildings/build_hovde_hall_second_pass_r01.py` with the `second_pass/build_hovde_hall_sp_*.py` modules at commit 5470f78c. Cache copy `cache/hovde_hall/assets/r01_bd1d8ae7864f.blend`.
- r01 outputs: 13 sp_render PNGs, build_summary / inspect_bounds / fresh_open_check, the 9 matched views in `r01/views/`. The interior, cutaway, glazing, plan and section views were not rendered (render slot timeout at 9000 s under queue contention; no `render_meta.json`). See `change_log.md`.
- r01 primary review: folder `review_r01/`; the reviewer conversation id is recorded in `status.json` once spawned.
- Research requests 1-6 answered (research commit d902de48). Request 7 (rear pediment / cross-gable termination, bump zones, end-face door and lantern sizes, NW rear pavilion G centre bay) pending.

## r02 work in progress (not built yet)

- `second_pass/build_hovde_hall_sp_ext_a.py`: six-bay end faces (new constants BE, PIL_E, E_FR, ZE1, ZE2; `architrave`, `f01_hood` kind "F", `apron`, `lantern`), NE front pavilion G = three windows. Rear flanks/bump/pediment changes wait for request 7.
- Main builder `build_hovde_hall_second_pass.py`: `--out-asset` / `--out-dir` arguments for cache test builds (defaults unchanged).
- Planned: rear projection (brick flanks, brick bump fields, narrow pediment with oval oculus), Trustees' Room single centred double door + three pendants, F02 presidents' portraits, render_views camera fixes (Herzog lens shift, se2017/nw2009), plus the r01 review findings.

## Re-run first after an interruption

1. `python audit/second_pass_rossen_next30/tools/git_sync.py --building hovde_hall --sync-only`
2. If the r01 review has no `review_r01/result.json`: message the reviewer (id in `status.json`) to resume, or start a fresh primary reviewer on the r01 SHA.
3. r02: cache test build from r00 with `--out-asset`/`--out-dir` pointing into `cache/hovde_hall/tests/`, quick renders of the end faces, front pavilion and rear.
