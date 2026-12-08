# Hicks Library (hicks_library) second pass: handoff

Agent: Rossen second-pass modeler, conversation d8b4514a-82ae-4a9d-92ce-05257cd3e087. Mode: **exterior-only (brief 1.6)**.
Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md`. Registry: `audit/second_pass_rossen_next30/buildings.json`.

## PAUSED 2026-12-08 03:18Z (coordinator: user paused all agents)

- Resume point: primary review `review_r03` of r03 (SHA-256 `4baa83081fa4...`, commit `78c1f599`) is unfinished. Reviewer subagent conversation `c6be197b-b70e-42fa-9d36-e86fd21a2b49` was told to pause (kill its queued Blender job, save `review_r03/PARTIAL_NOTES.md`). On resume: send_message it to resume and re-queue its own killed Blender job; if it cannot resume, start a fresh primary reviewer on the same SHA in `review_r03b`. The untracked `review_r03/` folder is the reviewer's partial output; it is committed only when the review finishes.
- Jobs to re-queue: `tools/jobs/job_r04.json` (killed in the queue at 03:17Z before it started; nothing was built). Command: `python audit/second_pass_rossen_next30/tools/run_blender.py --building hicks_library --timeout 7200 -- --python <WC>/audit/hicks_library/second_pass/tools/pipeline.py -- <WC>/audit/hicks_library/second_pass/tools/jobs/job_r04.json`. It builds and renders r04 in the cache only (`cache/hicks_library/iter/r04/`, builder staged in `iter/r04/builder/`), so it can run while `review_r03` is open.
- After `review_r03` reports: record it in `status.json`, commit the review folder, merge its findings into the r04 builder (rebuild if needed), copy the asset and builder trio into `modular/buildings/`, run the modeler's post-processing (writes `r04/`), commit, start a fresh primary reviewer.

## Split research mode (since 2026-12-07 17:39Z)

- Research lead: Gemini Pro agent, conversation 4dc2605b-1115-485e-872e-c3c9b9a65824. It owns `research/second_pass/buildings/hicks_library/`, `audit/hicks_library/second_pass/sources/` and `audit/hicks_library/second_pass/reference_index.json`; the modeler does not edit them.
- Evidence questions go to it as "hicks_library RESEARCH REQUEST <n>". Requests 1-9 are answered (research commits `8d242eb1`, `a44abeb2`); the next number is 10.

## State (2026-12-07, r03)

- Reviewed so far: r01 (commit `d738235`, SHA-256 `c8fefc15785e...`). Primary review `review_r01`: 7.15 / 10 (143/20), failed gate `no_unresolved_material_discrepancy`, findings F1-F13 (`review_r01/result.json`).
- r02: built 19:04Z by the 18:52 builder (SHA-256 `a4dfdee3d31f...`, 347 objects, fresh-open pass). Its render job was cancelled at 19:51Z after the PHYS23 matched render, and the 22:10Z server restart stopped the rest. It was never reviewed and is superseded by r03. The coordinator committed it in `25403cda` ("hicks WIP"); outputs: `r02/build_log.json`, `r02/fresh_open.json`, `r02/comparisons/phys23.jpg`. The r02 builder is the one at commit `25403cda`.
- r03 is built and committed. Asset SHA-256 `4baa83081fa4...`, 347 objects, fresh-open pass on that SHA. The r03 renders are a reduced set (see `r03/render_meta.json`). Primary review `review_r03` is next.
- Current revision, asset SHA-256 and the review list: `status.json`. Changes per revision: `change_log.md`.
- Interior: **partial**, unchanged since r01 (summary in `status.json` `interior_status`). Not reviewed (exterior-only rule of 2026-12-07).

## What the real building is (summary; values, sources and labels in `change_log.md` and the dossier)

- A brick box about 26.2 x 13.9 m, parapet top 4.80 m, flat membrane roof without skylights (LiDAR 2018, orthophoto 2023-02-11).
- A recessed notch at the middle of each side, dark bronze storefronts under the brick overhang:
  - E: door pair at the S end, fixed bays to the N (hi-res WILCOX15_NE / PHYS23).
  - W: wide-leaf door pair at the S end with the name sign on the S leaf, then 4 bays on a brick knee wall (research A3, 9e).
  - S: door pair in the middle between 2 + 2 bays (A2).
  - N: no door; 3 | 4 | 3 bays between two full-depth brick piers, on a knee wall (A4).
- Slot windows over the berms: E y -6.02..-3.56, W y -5.81..-3.03, S x -11.19..-5.84 and 5.56..11.11; head 2.48 under a soldier course; glass about 0.42 m deep (A2, 9c).
- Four hipped corner berms of variegated buff to orange-brown pavers, running bond along the fall line; crest z 1.75 (photo fit; answer 9a reads 1.85 +- 0.10); hip bands, toe band, limestone hip caps.
- Light grey sheet-metal gravel stop, face z 4.74-4.80 (A5). Vertical control joints (A7, 9c).
- Site: lawns, no N walk (A4); S walk with a stadium-shaped planting island (9b); sunken court S of y -22.5 (A8, outside the asset).

## Key files

- `change_log.md`, `status.json`, `TODO_handoff.md`, `review_r01/`.
- `rNN/`: `build_log.json`, `fresh_open.json`, `render_meta.json`, `comparisons/` (PHYS23 matched view, `cmp_phys23.jpg`, `hp/` hi-res pairs, `before_after*/`), `closeups/`, `renders_grade/`, `interior_cuts/`.
- Camera fit: `research/cam_fit_phys23_v2.json` (camera `Cam_HIKS_08_PHYS23_NE_Match`). LiDAR: `research/lidar/`.
- Builder: `modular/buildings/build_hicks_library_second_pass.py` with `build_hicks_library_sp_geo.py` and `build_hicks_library_sp_mats.py`. Frozen copies `*_r01.py` (the frozen main builder imports the frozen modules); also `*_r03.py`.
- Tools in `tools/`: match_render.py, compare.py, hires_pairs.py, photo_stats.py, plan_compare.py, before_after.py, sheet_dir.py, pipeline.py, px2plane.py, ruler_overlay.py, metric_profile.py, door_zoom.py, cam_fit.py, LiDAR scripts; jobs in `tools/jobs/`.

## Harness notes

- sp_render frames the whole Asset collection, including the 10 m soil plinth around the underground floor, so its default cameras sit low. The grade set uses `--collection HIKS_SP_Exterior` (`rNN/renders_grade/`).
- match_render adds a temporary ground plane at z -0.02. It never saves the .blend.
- Blender: 5 main slots machine-wide and a long queue (brief section 4, current load). Measured under load: the PHYS23 view at 3x / 32 samples took 40 min (r02). r03 therefore renders PHYS23 at 2x / 10 samples, 8 close-ups at 900 px / 8 samples, 4 grade elevations at 10 samples and the cuts at 8 samples, all chained in one pipeline.py job. At most 2 queued main-lane jobs per building.
- Commits: git_sync with `--paths` (own files only). No per-building branch: the coordinator pushes committed work to master.

## Next steps

1. Primary review `review_r03` of the committed r03 SHA by a fresh reviewer (not told earlier scores).
2. Fix its findings in the next revision; repeat until 9.5 or higher with all gates passing, then a confirmation review on the same SHA. Otherwise apply the plateau rule (brief section 9).
3. Finish: interior cutaways of the final revision, `README.md`, `TODO_handoff.md`, status done, `final_report.md`, DONE message.
