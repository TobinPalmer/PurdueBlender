# Hovde Hall second pass: handoff (modeler, conversation 1f9e9364-78d5-48ad-881c-9193dc53cfe6)

Updated 2026-12-07 ~22:35Z (after the 22:10Z server restart).

## State

- Mode exterior_and_interior. Split research mode: research lead `c47a1bba-7981-4c74-b5d5-28ae019f02ef` owns `research/second_pass/buildings/hovde_hall/`, `audit/hovde_hall/second_pass/sources/` and `reference_index.json`.
- **r01** asset SHA-256 `bd1d8ae7864f3c2e22ae9de406fd8e94232be912cb3aef00a75acbb949a5b1fb`, built from r00 by `modular/buildings/build_hovde_hall_second_pass_r01.py` with the `second_pass/build_hovde_hall_sp_*.py` modules at commit 5470f78c. Cache copy `cache/hovde_hall/assets/r01_bd1d8ae7864f.blend`. The repo asset still equals r01 (re-hashed 22:26Z); keep it that way until the r01 review returns.
- r01 outputs: 13 sp_render PNGs, build_summary / inspect_bounds / fresh_open_check, the 9 matched views plus `i_lobby_front` in `r01/views/` (render_meta.json reconciled, 10 records). The other interior, cutaway, glazing, plan and section views were not rendered (slot timeout at 9000 s). See `change_log.md`.
- r01 primary review: reviewer `1d0df683-a79e-4f09-85d3-24cf38eedfd4`, folder `review_r01/` (partial files committed by the coordinator in 0c9d8be0). It was stopped by the 22:10Z restart and re-messaged to resume at 22:30Z.
- Research requests 1-6 answered (research commit d902de48). Request 7 (rear pediment extent / cross-gable termination, bump zones, end-face door and lantern sizes, NW rear pavilion G centre bay) first sent ~18:50Z, re-sent 22:30Z; no answer yet.

## r02 work in progress (code committed, not yet visually verified)

- `second_pass/build_hovde_hall_sp_ext_a.py`: six-bay end faces (limestone frontispiece, pilasters, finials, hoods, aprons, G windows, twin doors, lantern); front pavilions get a limestone frontispiece between brick strips, a pedimented F01 hood in the centre bay, flat hoods and aprons in the outer bays, F02 architraves.
- `second_pass/build_hovde_hall_sp_ext_b.py`: rear pediment keeps the full r01 width and gains an oval oculus (size estimated from pbuildings 404).
- `second_pass/build_hovde_hall_sp_int.py`: Trustees' Room single centred double door in the SE end wall (pilasters, frieze, cornice), three pendants, portraits and photo rows; F02 corridor portraits; F01 Hovde plaque; NW anteroom workstation moved.
- `second_pass/build_hovde_hall_sp_place.py`: Trustees' screens moved to the NW end wall.
- `audit/hovde_hall/second_pass/tools/render_views.py`: per-view lens shift (Herzog views), new views `i_trustees_p196` and `i_f02_hall`.
- Main builder `build_hovde_hall_second_pass.py` (REV r02): `--out-asset` / `--out-dir` for cache test builds.
- Express build check (19:33Z, before the oculus edit): build, inspect and fresh-open all passed on the cache test asset.

## Queued

- Test chain `cache/hovde_hall/tests/chain_r02t.json` (task-1779, main lane, timeout 9000 s): build to `cache/hovde_hall/tests/r02t.blend`, inspect_bounds, fresh_open_check, 8 quick exterior views and 5 interior views into `cache/hovde_hall/tests/r02t_views/`.

## Re-run first after an interruption

1. `python audit/second_pass_rossen_next30/tools/git_sync.py --building hovde_hall --sync-only`
2. If `review_r01/result.json` is missing: message reviewer `1d0df683-a79e-4f09-85d3-24cf38eedfd4` to resume, or start a fresh primary reviewer on the r01 SHA.
3. If `cache/hovde_hall/tests/chain_r02t.json.log.json` is missing or incomplete: re-queue the r02t test chain (spec above) from `cache/hovde_hall/assets/r00_05de95256e9a.blend`.
