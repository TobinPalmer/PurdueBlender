# Mechanical Engineering second pass (Rossen batch): handoff

Updated: 2026-12-07 23:28Z (agent 39cc46f6-be52-46b7-8f55-e8f13170cd6d)

## State

- Mode: exterior_and_interior. Split research mode since 17:37Z: research lead `c72e1e2a-8577-4580-a4d6-243c757a51f3`
  owns `research/second_pass/buildings/mechanical_engineering/`, `second_pass/sources/` and `reference_index.json`.
  Requests REQ 1-8 answered; REQ 9 (gw_low skylight), REQ 10 (portal radii, pavilion bays, pilasters, crest height,
  FID108 annex) and REQ 11 (locations of photos I28, I31, I32, I35, I38, I40) open. Next request number: 12.
- **r03 built and rendered:** asset sha `fc9eb2ff2530a6fd20f86a7f8ec2473e27c595d138d48c4e99661156985e3dab`
  (cache copy `cache/mechanical_engineering/assets/r03_fc9eb2ff2530.blend`), job log
  `.git/next30/logs/blender_mechanical_engineering_20261207_172613_30044.log`, outputs in `r03/` (see change_log.md).
- **r03 primary review:** committed r03 in ddf9e49f; reviewer `9989e49d-ac8a-4f12-97f3-1ca865c99fd8` spawned
  2026-12-07 23:30Z (folder `review_r03/`). If it was stopped by a restart, send_message it to resume. Do not change
  the asset or `r03/` until it returns.
- **r04 (not built officially yet):** parts in `tools/r04_parts/` (PARTS.txt), assembled with
  `python audit/mechanical_engineering/second_pass/tools/assemble_r03.py --rev r04 --no-current` into
  `modular/buildings/build_mechanical_engineering_second_pass_r04.py` (committed c9a621c4). Contents: I22 level
  corrections (bar F3 11.85, attic 15.45, Gatewood F3 12.9), rebuilt 1932 portal (arch rings, carved name band),
  ramps, crest, full Heavilon clock, portal-hall open well with glass guards and rails, bar corridor finishes per
  I28 (vinyl with dark bands, 2x2 ceiling, LED slots, oak doors with vision lites, storefronts), 1942 NE hall.
- **r04 test job** (cache only, never the official asset): copies the base to
  `cache/mechanical_engineering/study_x/r04_test/me_r04_test.blend`, runs the r04 builder on it, renders 8 quick views
  to `study_x/r04_test/v1/`. Queued in the main lane at ~22:56Z (position 28). Check its Blender log for errors.

## Next steps

1. When review_r03 returns: check result.json (SHA, sums), commit `review_r03/`, update status.json reviews.
2. Fold every supportable r03 finding into `tools/r04_parts/`, re-assemble (exit 0), commit.
3. Full r04: `python audit/mechanical_engineering/second_pass/tools/build_rev.py --rev r04 --base
   e8439df6be091ad681ee535df571e692758734c0f6e50d8cfba9bda6ba569bc9 --before-test
   <WC>\audit\mechanical_engineering\second_pass\r03\interior --after-test
   <WC>\audit\mechanical_engineering\second_pass\r04\interior --before-label "before: r03 fc9eb2ff2530" --job --sp
   --views 0.45 10` (restores the base onto the official asset at once, so only after review_r03 is finished).
4. change_log r04 entry, status, commit, primary review r04; confirmation review when a primary passes (brief 1.1).

## Blockers

- None.
