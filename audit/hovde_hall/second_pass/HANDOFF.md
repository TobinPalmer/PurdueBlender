# Hovde Hall second pass: handoff (modeler, conversation 1f9e9364-78d5-48ad-881c-9193dc53cfe6)

Updated 2026-12-08 ~02:21Z.

## State

- Mode exterior_and_interior. Split research mode: research lead `c47a1bba-7981-4c74-b5d5-28ae019f02ef` owns `research/second_pass/buildings/hovde_hall/`, `audit/hovde_hall/second_pass/sources/` and `reference_index.json`. Research requests 1-8 answered (research commits d902de48, 3a00b95b, adfcf14c); none pending.
- **r01** asset SHA-256 `bd1d8ae7864f3c2e22ae9de406fd8e94232be912cb3aef00a75acbb949a5b1fb` (cache copy `cache/hovde_hall/assets/r01_bd1d8ae7864f.blend`). The repo asset still equals r01.
- r01 primary review (reviewer `1d0df683-a79e-4f09-85d3-24cf38eedfd4`, `review_r01/`, committed): exterior 6.80, interior 8.30, failed gate `no_unresolved_material_discrepancy`. Not accepted.

## r02 work in progress (code committed, not yet built as the official r02)

- r02 code commits: dfd62181, 7d509dc7, 031caf9f, 82e6c906, df7c1b59, a3b46768, c899b17c, 5b06bb39, 5cfb31e0, 33f4db9a, a6ed53b4, 52a802f7. Together they address every r01 review deduction (exterior W1-W7, S1-S6, P1, M1-M4; interior I1, L1-L5, T, P, Lobby, Corridor, IM1-IM3). This is a code-level claim only, not yet shown in renders.
- Test chain r02t2 (task-2503) failed in the build step: a loop variable `f` in `wing()` shadowed the fittings mesh builder. Fixed in 52a802f7. An offline smoke run with stubbed bpy/bmesh/mathutils (scratch `smoke_int.py`) now runs the full exterior and interior build with no Python errors, valid face indices, all material names defined and no z < 0.
- 52a802f7 also refits the Street View cameras m_rear2019, m_se2017 and m_nw2009 from point correspondences (scratch `fitcam.py`, rms 5.2 / 2.9 / 4.2 px). It adds the interior views i_recep_photo, i_end_bay, i_foyer_elev, i_restroom, i_bridge_door and i_g_side_stair, and makes `make_sheets.py` write 50/50 overlay sheets for matched views of the same aspect ratio.

## Queued

- Test chain `cache/hovde_hall/tests/chain_r02t3.json` (task-2786 queued ~02:03Z was killed by the 02:19Z server restart before it started; re-queued as task-2832 at ~02:20Z, main lane, timeout 6000 s). It builds to `cache/hovde_hall/tests/r02t3.blend`, runs inspect_bounds and fresh_open_check, then renders 11 interior views (scale 0.5, 16 samples) and 5 exterior views (scale 0.6, 24 samples) into `cache/hovde_hall/tests/r02t3_views/`.

## Next

1. Check r02t3: build and bounds, reception against the photo, end bays, foyer, restrooms, bridge door, side stairs, lighting, and the SV overlays. Fix what is wrong, then commit.
2. Official r02:
   1. Copy the builder to `build_hovde_hall_second_pass_r02.py`.
   2. Run one chain: build, inspect_bounds, fresh_open_check, sp_render (1200 px, 32 samples) and a lean render_views set.
   3. Run `post_rev`, then update the change log, discrepancy checklist and viewpoint log.
   4. Start a fresh primary reviewer in `review_r02/`.

## Re-run first after an interruption

1. `python audit/second_pass_rossen_next30/tools/git_sync.py --building hovde_hall --sync-only`
2. If `cache/hovde_hall/tests/chain_r02t3.json.log.json` is missing or incomplete, re-queue it:
   - Spec: generate it with scratch `gen_chain_r02t3.py`, or reuse the existing json.
   - Source blend: `cache/hovde_hall/assets/r00_05de95256e9a.blend`.
   - Command: `run_blender.py --building hovde_hall --timeout 6000 -- <r00.blend> --python <wc>/audit/hovde_hall/second_pass/tools/chain.py -- <spec>`
