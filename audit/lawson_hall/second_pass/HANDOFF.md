# lawson_hall second pass: HANDOFF

- **Agent:** Rossen second-pass agent, conversation `fb59ef2e-8bc2-491e-aef0-28f4f892c1a6`; coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
- **Brief:** `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (exterior-only mode, section 1.6). Rank 26.
- **Split research mode (brief 1.7, joined 17:39Z):**
  - research lead (Gemini Pro) `2c681fc3-bdbb-4c65-9d2b-57bbc6b138dc` owns `research/second_pass/buildings/lawson_hall/`, `sources/` and `reference_index.json`; the modeler no longer edits them;
  - RESEARCH REQUEST 1-7 sent 17:45Z: west face, north face, south entrance, Commons curtain wall, colours, roof, floor heights/site;
  - always commit with `--paths`; send `lawson_hall FINISHED` to the research lead along with DONE.
- **Worker mindset (brief 1.8):** the think-like-claude proof rules apply; write `final_report.md` (skill section 10 format) before the final commit.
- **Asset:** `modular/buildings/lawson_hall.blend`, collection `Asset_lawson_hall`, scene `Building_lawson_hall`, root `AssetRoot_lawson_hall`.
  - **r01 is saved** (built 14:57Z):
    - SHA `d403c2ca0d69d88a21b8f9228255b28947a4f2c899e916310119d6557a25e23e`, 973,142 bytes, 584 objects (582 meshes);
    - no libraries and no external images; root at identity;
    - fresh-open record: `r01/fresh_open_r01.json`;
    - exact cache copy: `cache/lawson_hall/assets/r01_d403c2ca0d69.blend`.
  - Base SHA `7a190341cef8c612672c6460850abddfd0f4b1b45165ef9dcbd4e41b1e5cc0eb`. The builder starts from the cache copy `cache/lawson_hall/assets/base_7a190341cef8.blend`.

## Paused 2026-12-08 03:20Z (coordinator pause, user paused all agents)

- **Where I stopped:** the r03 chain (task-1419) started at about 02:55Z and was already rendering when the pause arrived, so it was left to finish (no other jobs of mine were queued; jobs_cancelled=0).
  - Build: `cache/lawson_hall/assets/r03_0d4a9669455b.blend` (1,013,809 bytes, saved 02:59:49Z) and the identical `r03_build.blend`; `r03/build_report.json` written.
  - All 13 official views are in `r03/renders/` (02:59-03:13Z). Matched views: 3 of 11 done at 03:17Z (`m_lawson_ext_2006`, `m_flickr_tim1522`, `m_w23_commons`); the rest were still rendering.
  - Committed at pause: build_report, fresh-open record (if written), inspection/render_settings JSONs and the 13 official PNGs. Not yet verified.
- **Re-run first on resume:**
  1. Check `cache/lawson_hall/scratch/r03_chain.log` tail: did the matched views finish? If any of the 11 are missing, re-render only the missing ones from the saved asset: `build_render.py "$sp\r03\renders" --asset "$c\assets\r03_0d4a9669455b.blend" --match --mscale 0.8 --only <names>` (check the args in `tools/build_render.py`; main lane, no build).
  2. Verify `r03/build_report.json` (slab_cuts 3 entries with non_manifold_edges_after 0, viewport_unhidden, removed_scene_lights, 5 crickets, empty below-grade list) and `r03/fresh_open_r03.json` (SHA 0d4a9669455b..., z min 0).
  3. Express probes `lwsn_probe_lowz.py` and `lwsn_probe_rays.py` on the r03 cache file; then `post_r.py r03`, `snapshot.py r03`, the change_log r03 entry, a commit, the promotion to the official path and a new primary reviewer.
- **Official asset:** still r01 (`d403c2ca0d69...`). No reviewer is running.

## State 2026-12-08 02:45Z (resumed after the 02:20Z unpause) [superseded by the 03:20Z pause]

- **r01 primary review: finished** (reviewer `11ecfda2-…`, 02:33Z). `review_r01/result.json`: 7.60, valid, not accepted. Failed gates: reference_coverage and no_unresolved_material_discrepancy. Do not reuse that reviewer.
- **r03 builders:** committed in e998f566 and e4e19771. e4e19771 adds the removal of the 2 scene lights outside the asset (LWSN_Sun, LWSN_Sky_Fill; review_r01 finding 12) and a 5th cricket on the south bay (research answer 8, research commit 6886cedd).
- **r03 chain:** queued at 02:20:52Z as one main-lane job (the command is below under "Re-run first"); it was first in the queue at 02:41Z with 5 slots busy. Log: `cache/lawson_hall/scratch/r03_chain.log`.
- **Research answer 8 received (6886cedd):** 3 CC BY 2.0 Flickr oblique aerials of the west and SW faces (2015), the north street-level exhaustion register, 5 crickets, the SE paver fan photo and the Commons L2 void edge (x +1.25, Y -0.80..-16.8). The next request number is 9.
- **Next:** check the r03 outputs (build report, fresh open, probes), run post_r/snapshot, write the change_log entry, promote r03 to the official path and start a new primary reviewer.

## Paused 2026-12-08 01:24Z (coordinator pause, user request to halve running agents) [resolved 02:20Z]

- **Where I stopped:**
  - The r03 builder edits are committed (e998f566):
    - bmesh cuts on `LWSN_R8_Floor_2/3_GIS_Outline_Slab`. They remove the north overhang (the "grey plates" at y 42.27) and the Floor_3 slab over the SE terrace, which z-fought with the paving and made the terrace look black;
    - a viewport-unhide pass, the fix for the fresh-open z -0.345 (viewport-hidden objects reopen with an identity world matrix; hiding now uses hide_render only);
    - the tower terrace door with sidelights and a 6-light transom;
    - Commons transoms at the research rows (6 rows);
    - an overrun with a coping and a membrane;
    - 4 crickets;
    - a paver fan with radius 18, clipped.
  - `py_compile` passed and the express diag passed (`cache/lawson_hall/scratch/diag_r03.json`: 29 objects, no below-grade objects, no zero-area faces).
  - **The r03 build has NOT run.** It was queued at 00:39Z (lost to the 00:53Z restart), then re-queued at 01:05Z and dequeued at 01:22Z for this pause before it started. No r03 outputs exist.
- **Re-run first:** the r03 chain, as one main-lane job:
  `Set-Location <wc>; $env:LWSN_REV='r03'; $env:LWSN_OUT="$c\assets\r03_build.blend"; $env:LWSN_REPORT="$sp\r03\build_report.json"; python audit/second_pass_rossen_next30/tools/run_blender.py --building lawson_hall --no-quick --timeout 10800 --log "$c\scratch\r03_chain.log" -- --python "$sp\tools\build_render.py" -- "$sp\r03\renders" --build --fresh "$sp\r03\fresh_open_r03.json" --keep r03 --res 1100 --samples 24 --match --mscale 0.8`
- **Then:**
  1. Check `r03/build_report.json`: `slab_cuts` (3 entries, side_quads ≥ 1, non_manifold_edges_after 0), `viewport_unhidden`, and an empty below-grade list.
  2. Run `tools/lwsn_probe_lowz.py` and `tools/lwsn_probe_rays.py` (express lane) on `cache/lawson_hall/assets/r03_<sha12>.blend`. Expect no z < 0, no Floor_3 hits on the terrace and no Floor_2 hit at y 42.27.
  3. Run `post_r.py r03 <r02 renders>` and `snapshot.py r03`, write the change_log entry, then commit.
- **Official asset:** still r01 (`d403c2ca0d69…`). r02 (`cache/lawson_hall/assets/r02_2bdcb617ee5e.blend`) was never reviewed, and r03 supersedes it.
- **r01 review:**
  - Reviewer `11ecfda2-0ddb-477c-95cf-460027ad825c`. `review_r01/result.json` (22:51Z): 7.65, valid, not accepted. Failed gates: reference_coverage and no_unresolved_material_discrepancy.
  - That `result.json` is the reviewer's test run (interior PENDING). Its notes in `review_r01/WIP_reviewer_notes.md` plan a final 7.60 with the same failed gates. 16 of its 18 extra views finished before the 00:53Z restart; it will not re-queue the 2 optional views. It paused at 01:23Z on my message.
  - **On resume:** message it to finish from its notes and send its finish message. Keep the official asset unchanged until it reports.
- **Research:** RESEARCH REQUEST 8 (west/north photos, obliques, crickets, the Commons void edge, or an explicit "exhausted" statement) went to `2c681fc3-…` at ~00:37Z and has no reply yet. The next request number is 9.
- **After r03:** once the r01 reviewer has finished, copy r03 byte-for-byte to the official path, run `fill_prompt.py r03 <sha> primary review_r03`, and spawn a new reviewer.

## State (2026-12-07 22:40Z, after the 22:10Z server restart)

- **Git:** no per-building branches any more; the coordinator pushes committed work to master (brief section 3). Commit through `git_sync --paths` at least hourly.
- **r01 primary review:** reviewer `11ecfda2-0ddb-477c-95cf-460027ad825c` was stopped by the restart before writing `result.json`. Resumed by message at 22:35Z. Its partial `review_r01/` files were snapshotted by the coordinator in 4b09e4e5. If it cannot resume, start a fresh independent reviewer on the same SHA with `tools/review_prompt_review_r01.md`.
- **r02 builders:** committed ed8a508f. Heights and bays follow `facade_schedule.md` at research commit 0337e88c: water table 0-1.43, belt 4.07-4.88, L2 frame 6.43-8.07, L3 frame 11.11-12.75, 19 west bays, east L1 storefront bays, south L2 6 windows and 2 storefronts. Also: Commons 10 bays with no parapet, a precast penthouse with louvers and flues, the rebuilt SE storefront, steps, planters and rails, the bow bay, and site paving/lawn.
- **Diagnostic:** `tools/lwsn_diag_r02.py` (express lane, no render, no save) ran P1/P2/P3 and the letters without exceptions: 29 objects, bounds [-26,-55,0]..[22,52,19.25], no below-grade builder objects, no zero-area faces (`cache/lawson_hall/scratch/diag_r02.json`).
- **Official r02 chain queued 22:37Z:**
  - LWSN_REV=r02; it builds to `cache/lawson_hall/assets/r02_build.blend`, then runs the fresh-open check (`r02/fresh_open_r02.json`), keeps `r02_<sha12>.blend`, renders 13 views to `r02/renders/` and the matched views (mscale 0.8);
  - log: `cache/lawson_hall/scratch/r02_chain.log`.
  - The official asset stays r01 until the r01 reviewer reports (its rule 11 re-checks the SHA). Afterwards, copy the r02 cache file byte-for-byte to `modular/buildings/lawson_hall.blend` and verify the SHA before any r02 review.
- **Next:** post_r r02, snapshot r02, change_log r02, then a review once the r01 findings are folded in.

## State (2026-12-07 16:43Z) [superseded]

- r01 is complete:
  - the official set (13 views) is in `r01/renders/`;
  - the matched and close-up JPEGs plus sheets (`matched_pairs.jpg`, `closeups_sheet.jpg`, `official_views_sheet.jpg`, `before_after.jpg`) are in `r01/comparisons/`;
  - also `r01/render_meta.json`, `r01/matched_meta.json`, `change_log.md` and the frozen `*_r01.py` builders.
- r01 committed as bc77025d (29 files, including the frozen `*_r01.py` builders and the filled review prompt).
- **Primary review r01 is running:** reviewer conversation `11ecfda2-0ddb-477c-95cf-460027ad825c` (spawned 16:42Z), folder `review_r01/`. If it was interrupted, send_message it to resume (it must re-run any killed Blender job); if it cannot resume, start a fresh independent reviewer on the same SHA with `tools/review_prompt_review_r01.md`.
- While it runs, r02 builder edits are WIP in the live builder files only (the asset and r01 outputs stay untouched); commit WIP with `git_sync --paths` limited to builder/HANDOFF/status paths, never `review_r01/`.
- **r02 WIP so far (not yet reviewed or built officially):**
  - storefront: dark frame/mullions/transom band, white door leaves only below the door head (wip02 test render in `cache/lawson_hall/scratch/wip02/`);
  - darker glass and curtain-wall glass; warmer brick; beige ashlar/cast stone/precast; darker concrete apron;
  - below-grade check in the main builder: the r01 and wip02 `inspection.json` both give min z -0.345, but no visible mesh measured with `o.bound_box` is below 0.0 and the four audit-hidden items sit at z >= 0.9, so the culprit is still **unidentified**. The builder now measures exactly as sp_render does (evaluated depsgraph, MESH/CURVE/FONT, hidden included), raises kept interior objects (logged as `raised_below_grade`) and reports builder objects (`below_grade_after`, `LWSN_WARNING`). Verify with the next build's report and inspection.json.
  - `LWSN_REPORT` env var overrides the report path (used for cache-only wip builds).
- Ideas for r02 noted by the modeler (still to be checked against the review findings):
  - limit the white storefront stiles to the door zone, with a darker transom band;
  - darker curtain-wall and window glass;
  - slightly warmer, more saturated brick and a beige (less white) ashlar;
  - find the object reaching z = -0.345.

## Paused 2026-12-07 15:11Z (laptop restart, coordinator request) [resolved 16:31Z]

- **Commits:** 5238267 (builder parts and tools), then ca949eb (the r01 asset, `r01/build_report.json`, `r01/fresh_open_r01.json`, 12 official renders).
- The 14:51Z chain did run (build 14:57Z, renders until 15:09Z) and was killed at 15:10Z while rendering `eye_west`.
- **Partial outputs:**
  - the official set in `r01/renders/` has 12 of 13 views (`eye_west` is missing);
  - the matched and close-up views were not rendered;
  - `post_r.py` was not run.
- **No reviewer subagent exists yet.**
- **Re-run first** (no rebuild; the asset is r01): render eye_west plus the matched views from the saved asset, then post-process:

```
$wc='C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30'; Set-Location $wc; $sp="$wc\audit\lawson_hall\second_pass"
python audit/second_pass_rossen_next30/tools/run_blender.py --building lawson_hall --timeout 4800 -- --python "$sp\tools\build_render.py" -- "$sp\r01\renders" --views eye_west --res 1100 --samples 24 --match --mscale 1.0
python "$sp\tools\post_r.py" r01
```

- First check that the asset SHA is still `d403c2ca0d69...`.

## Then (r01 finish steps)

1. Check the outputs:
   - `r01/build_report.json` audit summary;
   - world bounds z min −0.345: find which object goes below grade;
   - the comparison sheets in `r01/comparisons/`.
2. Run `python audit/lawson_hall/second_pass/tools/snapshot.py r01` to freeze the `_r01.py` builder copies.
3. Write `change_log.md`. Include:
   - the base SHA;
   - deleted first-pass shell objects;
   - interior whole-group z-shifts and audit moves/hides (both from build_report);
   - `scene.render.filepath` reset from `c:\Users\Tobin\...\lwsn_topdown_footprint.png` to `//`;
   - the evidence used and the remaining uncertainties.
4. Set status.json to phase in_review, r01 and its SHA.
5. Commit with git_sync.
6. Run `python audit/lawson_hall/second_pass/tools/fill_prompt.py r01 <sha> primary review_r01`, then spawn the primary reviewer (`self`, Model inherit, Role "Lawson Hall Independent Reviewer r01") with the contents of `tools/review_prompt_review_r01.md`.

## What r01 contains (builder: `modular/buildings/build_lawson_hall_second_pass.py` + `second_pass/build_lawson_hall_lib.py`, `_p1_walls`, `_p2_se`, `_p3_misc`)

- **Kept:** every first-pass interior object, with whole-group z-shifts so slabs clear the photographed window rows. An audit moves objects that clip the facade, and hides only small items that sit outside the ring.
- **Rebuilt exterior:**
  - GIS ring walls with brick, cast-stone base and belt; punched windows per the facade schedule;
  - the SE ashlar pavilion, with a white-aluminium storefront (two double doors), a 2nd-floor band window under a segmental arch, and Tolopka Terrace;
  - the curved canopy with "LAWSON COMPUTER SCIENCE BUILDING" lettering; entrance steps and rails; the stone tower;
  - the south L3 bow bay; the east Commons curtain wall;
  - the rooftop precast block and overrun with lightning rods;
  - the west porch, SW and north vestibules, north landing and south ramp;
  - the concrete apron, and a red/grey grid paver fan at the SE entrance.

## Key evidence notes

- South face (2023 Commons photo): 3 storeys of red-brown brick on a light precast base, with a stone belt above the ground floor and a projecting curved glazed bow bay on the 3rd floor (8 panels x 3 rows).
- SE entrance (Purdue Science 2024 photo): curved pale fascia lettering, a white aluminium storefront with two pairs of doors with wide stiles and vertical pulls, a dark transom band, broad steps with pipe rails, and a ramp.
- East face: tall 3-storey curved dark glass curtain wall (Commons), plus the long brick office wing.
- Roof: LiDAR p50 14.83 m, p95 18.58 m. Footprint GIS FID 59; do not regress it.
