# Mechanical Engineering second pass (Rossen batch): handoff

Updated: 2026-12-09 06:50Z (builder f4efc76d-0fb6-44e7-946a-271d6e54eba7)

## r05 READY FOR REVIEW 2026-12-09

- review_r04 (independent, Tobin's run, commit bdd5bec9e): exterior 8.05, interior 8.70, not accepted (gates
  reference_coverage, no_unresolved_material_discrepancy). Recorded in status.json (session round 1 of 3 used).
- r05 sha `23c40401fa483cfd5065b3ee82f44c72f1d4231762b03a18ac74c3f25ffaeb13` on disk (Blender 5.2.3; the r04 asset
  it replaces was also 5.2.3, so nothing from a 5.3 save is lost). Builder `_r05.py` from `tools/r05_parts/`;
  current builder `build_mechanical_engineering_second_pass.py` = copy of `_r05.py`.
- Renders: `r05/` (13 official), `r05/interior/` (42), `r05/comparisons/` (79 sheets before r04); new-process
  fresh-open on the official path in `r05/fresh_open_r05.json`.
- Next review folder: `review_r05` (session round 2 of 3). Open items not fixed in r05 are listed at the end of
  change_log r05 (penthouses, atrium storefront, portal stair openness, 6 behind-glass hits, bar partitions).
- The base Tobin r02 asset was missing from cache/ (cache was empty); it was restored from the local git LFS
  object `e8439df6...` into `cache/mechanical_engineering/assets/base_tobin_r02_e8439df6be09.blend`.
- `review_r03/` (partial notes, not a review) and `_r04_try.py` (scratch) stay uncommitted.

## r04 READY FOR REVIEW 2026-12-08 06:35Z

- r04 sha `bd651d9006e5c55939c5a9f9fd7900458cea290ab17d12b271deafbfa9d9a608` on disk; renders complete in `r04/`
  (13 official, 42 me_views, 71 sheets, render_meta.json, new-process `fresh_open_r04.json` clean).
- Next review folder: `review_r04` (session round 1 of 3; the workflow spawns the reviewer). Do not change the asset
  or `r04/` until it returns. Then: check result.json (SHA, sums), commit the folder, record it in status.json,
  send evidence gaps to the research lead as REQUEST 13, fold findings into `tools/r05_parts/` (copy of r04_parts).

## RESUMED 2026-12-08 05:15Z (builder 1e8b242e, replacing ea965837)

- The staged r04 job (log `blender_mechanical_engineering_20261208_000935_22240.log`) built the stage file
  (sha `bd651d9006e5c55939c5a9f9fd7900458cea290ab17d12b271deafbfa9d9a608`, 296 objects / 287 meshes, fresh-open
  clean) and was killed after 5 official views. The stage file was byte-copied to the official asset (SHA checked)
  and to `cache/mechanical_engineering/assets/r04_bd651d9006e5.blend`; the current builder
  `build_mechanical_engineering_second_pass.py` is now a byte copy of `_r04.py` (sha256 CEBE2519...).
- Render job on the official asset (new process = fresh-open check): `rev_job.py --rev r04 --out <WC>\audit\...\r04
  --sp --views 0.45 10`. After it: `render_rev.py --rev r04 --steps sheets --before-test r03/interior --after-test
  r04/interior --before-label "before: r03 fc9eb2ff2530"`, change_log r04, commit, review folder `review_r04`.
- `review_r03/` (partial notes of the vanished reviewer) and `_r04_try.py` (scratch, identical to `_r04.py`) stay
  uncommitted.

## RESUMED 2026-12-08 05:10Z (session 2026-12-08 coordinator workflow, builder ea965837)

- New rules (SESSION_2026-12-08.md): 3-review cap; the coordinator workflow spawns reviewers, builders never do.
- The old review_r03 reviewer (9989e49d) is gone; `review_r03/` holds only its partial notes and stays
  uncommitted (not a review). r03 (fc9eb2ff2530) was never reviewed.
- Decision: build r04 (the committed REQ 12 builder) now and hand r04 to the first review of this session rather
  than spend a capped round on r03. Staged r04 job re-queued (rev_job --build --sp --views 0.45 10).

## PAUSED 2026-12-08 03:20Z (coordinator pause: the user paused all agents)

- Stopped at a clean point: r04 parts batches 1-4 committed (245089ce), `_r04.py` BUILDER_SHA 6D620C8F...,
  drycheck `dry_r04j` clean of new hits. Nothing of mine is uncommitted (the untracked
  `build_mechanical_engineering_second_pass_r04_try.py` is a scratch copy, never commit it).
- Killed: staged r04 job task-3036 (it was still waiting for a slot, queue position 2; nothing was built or
  rendered, no stale queue entry). **Re-queue it first on resume** with the command under State below.
- review_r03: reviewer `9989e49d-ac8a-4f12-97f3-1ca865c99fd8` was told to pause; its Blender job (started
  21:39:14 EST) was already rendering and may finish. On resume, send it a RESUME message: it checks its job
  outputs (re-runs the job if it was killed), writes result.json in `review_r03/` and reports back. `review_r03/`
  stays uncommitted until result.json exists.
- Draft r04 change_log entry: agent scratch `changelog_r04_draft.md` (fill in the checks after promotion).

## State

- Mode: exterior_and_interior. Split research mode since 17:37Z: research lead `c72e1e2a-8577-4580-a4d6-243c757a51f3`
  owns `research/second_pass/buildings/mechanical_engineering/`, `second_pass/sources/` and `reference_index.json`.
  REQ 1-12 answered (REQ 12 a-i in lead commit cb3aa35f; all folded into the r04 parts, commits 587f7a65, 194adf72,
  245089ce). Next request number: 13 (review_r03 evidence gaps). Leads do not wake from agent messages: after a
  request, also send the coordinator `RR-PENDING mechanical_engineering <n>`.
- **r03 built and rendered:** asset sha `fc9eb2ff2530a6fd20f86a7f8ec2473e27c595d138d48c4e99661156985e3dab`
  (cache copy `cache/mechanical_engineering/assets/r03_fc9eb2ff2530.blend`), outputs in `r03/` (see change_log.md).
- **r03 primary review:** reviewer `9989e49d-ac8a-4f12-97f3-1ca865c99fd8` (folder `review_r03/`), resumed after the
  00:55Z restart; its Blender job was queued at 20:03:55 EST. Do not change the official asset, `r03/` or the
  current builder (`build_mechanical_engineering_second_pass.py` = r03) until it returns.
- **r04 builder:** parts in `tools/r04_parts/` (PARTS.txt), assembled with
  `python audit/mechanical_engineering/second_pass/tools/assemble_r03.py --rev r04 --no-current` into
  `modular/buildings/build_mechanical_engineering_second_pass_r04.py`. Pre-build dry run without Blender:
  `python audit/mechanical_engineering/second_pass/tools/drycheck_builder.py <builder.py> --out <txt>` (fake bpy;
  checks exceptions, material keys, degenerate polys, lost doors/windows, interior faces right behind glass). It is a
  code check only, not proof of the Blender result.
- **r04 builder state:** batches 1-4 committed (245089ce), `_r04.py` BUILDER_SHA 6D620C8F...; drycheck
  `dry_r04j` shows only the 6 hits that predate r04 (Gatewood skirtings/board/chairs, 1929 SE stair wall sliver).
- **Staged r04 job** (background task-3036, queued 21:21 EST = 02:21Z, still waiting for a slot at 02:45Z; earlier
  task-2714 was killed by the 02:10Z restart): runs the r04 builder on
  `cache/mechanical_engineering/stage_r04/me_r04_stage.blend` (a byte copy of the base Tobin r02 asset), reopens it,
  writes `fresh_open_r04.json` / `diag_bounds_r04.json`, the 13 official views and the me_views set to
  `cache/mechanical_engineering/stage_r04/r04/`. rev_job reads the builder when the job starts, so keep `_r04.py`
  compiled. If the job is lost: rename an old `stage_r04/r04`, byte-copy `assets/base_tobin_r02_e8439df6be09.blend`
  to `stage_r04/me_r04_stage.blend`, then `python audit/second_pass_rossen_next30/tools/run_blender.py --building
  mechanical_engineering --no-quick --timeout 14400 --tail 60 -- <stage>\me_r04_stage.blend --python
  <WC>\audit\mechanical_engineering\second_pass\tools\rev_job.py -- --rev r04 --build --builder
  <WC>\modular\buildings\build_mechanical_engineering_second_pass_r04.py --asset <stage>\me_r04_stage.blend --out
  <stage>\r04 --sp --views 0.45 10` (absolute paths).

## Next steps

1. When review_r03 returns: check result.json (SHA, sums), commit `review_r03/`, update status.json reviews; send
   evidence gaps to the lead as REQUEST 13; fold supportable findings into `tools/r04_parts/` (r05 if the staged
   job has already started).
2. When the staged job ends: read its log, check fresh_open_r04.json and the renders.
3. Promote r04 (only after review_r03 is finished): byte-copy the stage file to
   `modular/buildings/mechanical_engineering.blend`, verify the SHA, copy `stage_r04/r04/*` to `second_pass/r04/`, run
   a new-process fresh-open on the official path, write build_record.json, cache copy `assets/r04_<sha12>.blend`, run
   `render_rev.py --rev r04 --steps sheets --before-test <r03/interior> --after-test <r04/interior>`, change_log r04
   entry, assemble without `--no-current`, commit, primary review r04.

## Blockers

- None.
