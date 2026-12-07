# HANDOFF: Union Club Hotel (massing_union_club_hotel_0d22460), Rossen second pass

Mode: exterior-only (brief 1.6). Rank 32. Agent conversation f249dab7-dc22-4cc3-a416-538fe7c9338c.

## State (2026-12-07 ~11:50Z)

- Phase: in_review. Current revision **r01**, asset SHA-256
  `38af9560ffef6ab9321268c17716687a01b5d3dffa2fa9e8ed5892b188e1e885` (exact copy
  `cache/massing_union_club_hotel_0d22460/assets/r01_38af9560ffef.blend`).
- Base: first pass `716e12ab4a93c0fb20659ef54577bd3fd5d25e1d380a6a35a6e27a78b975f313` (graded 8.1),
  copy `cache/.../assets/r00_baseline_716e12ab4a93.blend`.
- r01 evidence: `r01/` (13 views, inspection.json, render_settings.json, fresh_open_check.json),
  `r01/match/` (matched cameras), `r01/comparisons/` (reference sheets). Change log: `change_log.md`.
- Builder: `modular/buildings/build_massing_union_club_hotel_0d22460_second_pass.py` + parts in
  `modular/buildings/second_pass/`. Frozen r01 copy: `build_massing_union_club_hotel_0d22460_r01.py`
  (+ `second_pass/*_r01_*.py`). The non-frozen files already hold the first r02 edits
  (box lanterns on the beam face, `scrub_paths()` for the leftover path strings).
- Interior: none (exterior shells, opaque glass). Out of scope.

## Tools (audit/massing_union_club_hotel_0d22460/second_pass/tools/)

- `render_rev.py`: one Blender session runs sp_render (13 views) and `match_render.py`.
- `make_sheets.py rNN --prev rMM`: reference and before/after sheets.
- `snapshot_builder.py rNN`: frozen per-revision builder copies.
- `post_build_check.py rNN`: SHA, needle scan, cache copy.
- `blend_string_locator.py`: finds which datablock holds a raw string in a .blend.
- `lidar_probe.py`: LiDAR roof heights.

## Next steps

1. Primary review of r01 (fresh reviewer, folder `review_r01/`).
2. r02: narrow the porte-cochere to the GIS ring (6.63 m), re-fit lanterns, check D/F bay widths,
   C link per photos, apply review findings; refit matched cameras (marr02, marr01).
3. Build, fresh-open, post-build check, snapshot, render, sheets, commit, new primary review.


## Paused 2026-12-07T15:12Z (laptop restart, coordinator PAUSE REQUEST)

- Where I stopped: r01 (asset SHA 38af9560ffef..., commit 49373e7) is under primary review. r02 work in progress: builder sources were committed in b14cb67. This commit adds the main-builder bounds-report fix (it iterates mesh vertices because the stale bound_box gave misleading BOUNDS) and tools/cmp_overlay.py.
- Partial / untrusted outputs:
  - Reviewer folder `review_r01/` is untracked and partial, with no result.json. The reviewer saved notes in `review_r01/partial_notes_r01.md`. Resume reviewer conversation id `4a30fdfa-f1ef-4e6c-a229-9a2d5d573124`. If it cannot resume, start a fresh independent reviewer on SHA 38af9560....
  - The LiDAR D-bay probe (lidar_probe.py 19.5 24.5 6 15 0.35) printed only its header row with no grid rows. Re-run it with corrected x/y ranges before changing the D-bay width.
  - `cache/.../assets/wip_r02b.blend` is a complete scratch WIP build (not the asset). Its printed BOUNDS were a reporting artifact, now fixed.
- Re-run first: resume the r01 reviewer. Then apply the pending r02 edits (limp flags, lettering and lantern sizes, vestibule entrance, EPart windows, D-bay kneelers and dentils), rebuild to a cache wip, match_render, then build r02.
