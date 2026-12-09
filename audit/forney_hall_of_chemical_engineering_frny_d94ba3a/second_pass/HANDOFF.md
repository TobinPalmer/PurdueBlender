# HANDOFF: Forney Hall second pass (Rossen batch)

- **Building:** `massing_forney_hall_of_chemical_engineering_frny_d94ba3a`, rank 14, mode exterior and interior.
- **Agent:** `84b45220-dcde-41a1-b050-857cb5494761`. Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
- **Brief:** `audit/second_pass_rossen_next30/AGENT_BRIEF.md`. It is the authority; reread it after any restart.

## PAUSED 2026-12-08T03:20Z (coordinator: the user paused all agents)

- **Where I stopped:** r03 is built, rendered and committed (64cd1898; asset SHA `0d0d7fcd447e...`, verified with Get-FileHash). The r03 primary review is in progress. r04 WIP (CMU window-reveal returns) is committed in the live builder only (0dacf882), not built. Nothing of mine is uncommitted.
- **My Blender jobs:** none queued or running. I cancelled my 2-hour reviewer check-in timer (task-2991).
- **Reviewer `d3d4b564-17ae-4dbf-866e-73e8c1f7ebc5`:** told to pause at 03:18Z (kill queued-not-rendering Blender jobs, let a rendering job finish, save notes as `review_r03/PAUSED_notes.md`, end its turn). At the pause it had its asset copy, `fresh_open_check_review.json`, and a render spec (`spec.json`, `rev_views.py`) in `cache/<id>/review_r03/`. `review_r03/` exists but was still empty.
- **Resume first:** message the reviewer `RESUME: continue your r03 review from your PAUSED_notes.md; re-queue your killed render job if any` (same reviewer, same review, same SHA). Re-check the asset SHA first: it must still be `0d0d7fcd447e02a2...2b26`. Then wait for its `result.json`, verify it, record it in `status.json` and plan r04 from its deductions (add to the WIP already in the live builder).
- **Jobs to re-queue:** none of mine. The reviewer's own render job, if it killed one.

## State (updated 2026-12-08T03:11Z)

- **r01:** SHA `d801bd3b3941...`, exact copy `cache/<id>/assets/r01_d801bd3b3941.blend`. Reviewed 8.55 ext / 8.75 int; gate `no_unresolved_material_discrepancy` failed (`review_r01/`, commit c7f0e04).
- **r02:** SHA `0e37e9837da7...`, exact copy `cache/<id>/assets/r02_0e37e9837da7.blend`, built 23:31:54Z by task-1968. fresh_open ok (324 objects, 317 meshes). Trimmed QC render set only (12 extra views). **Not reviewed: superseded by r03** (change_log r02 entry).
- **r03 (the asset on disk now):** SHA `0d0d7fcd447e...` (2,423,651 bytes), exact copy `cache/<id>/assets/r03_0d0d7fcd447e.blend`, built 02:16:55Z by the chain task-2871 (2542 s: build ok, fresh_open ok with 576 objects / 569 meshes and nothing below z = 0, official 13 views, 44 extra views, comparisons incl. the new I06 / I08 pairs; `r03/build_info.json`, `r03/fresh_open_check.json`). The earlier queue entry task-2822 was killed by the ~02:15Z server restart before it started. Frozen builder `build_<id>_second_pass_r03.py` = live builder, SHA256 `ddcaa2a3...c799` (commits f621f411 + eca00ccf), same on both freezes. Dry run: DRYRUN OK, 39 accumulators, 68,047 faces. render_extra at 9f7dfee8. If the chain dies, see "How to rebuild" below. Contents:
  - RESEARCH ANSWER 5: NE wall straight from (50.5, 16.74) to (50.28, 62.347) with the P03 vertical grammar and 4.04 m bays; curtain wall y' 17.80-25.95; single-storey vestibule (deck 3.68, coping ~4.10) and windowless limestone crescent drum (deck 3.70, coping ~4.27); overrun OV to 21.0; atrium opaque deck 12.95-13.07 with raised skylight wells and the soffit at 12.06-12.1; atrium-side addition wall (G-L2 glazed bays into the atrium, F3 above the deck).
  - RESEARCH ANSWER 6 (ab853059): L-shaped atrium roof, so the strip/notch line starts at y' 28.0 (was 28.8); overrun east face ~0.45 m proud with a corner pier from the vestibule deck and a coping to ~21.25; Penthouse C (x' 24-30, y' 49.5-52.5, roof 22.9, parapet 23.5); white 3-fan bank (x' 24-30.5, y' 52.5-60.5, 20.2-21.0); Penthouse B shoulder (x' 31-34, y' 36-40, modelled to 20.2 as the mean of 19.6-20.8, estimate). The old north units and stacks are removed.
  - Interior (step g): the addition interior now ends at the NE wall (x' <= 50.1); crescent and vestibule form one G foyer (terrazzo, ceilings, lights, benches); NE stair behind the curtain wall; stair landings; party wall to x' 50.1; the L3 strip removed under the deck; atrium balconies and bridges only at 3.65 and 7.75; auditorium side walls split; the notch light panel that floated in r02 removed.
  - RESEARCH ANSWER 7 (8d898833): NE wall curtain wall y' 17.85-25.35, wide bay 25.55-28.70 (centre 27.125, 3.15 m), pilaster 1|2 at 29.23-30.07, bays on centres 31.99 + 3.966k (1.94 m openings); vestibule storefront 2.41-11.01 (SZ1 2.58), lintel 2.58-3.08, coping 3.90-4.10; crescent coping to 4.22. Atrium-side windows follow the 3.966 m rhythm (estimate).
  - RESEARCH ANSWER 8 (d3d98d88) + photos: **G140** (I08) flat front table row + 9 curved carpeted tiers concentric with the crescent arc (centre x' 23.1, y' 43.6), stage at G, rake to the 3.65 cross-aisle inside x' 32.9-50.2 (brief 1.5 datum); white desks with modesty panels, 200 charcoal swivel chairs (0.75 m pitch), cream side walls, light wood panels on the rear wall between the F1 windows, tile ceiling with 9 converging strips, cans and side bulkheads. **G014** (I06/I07): cream CMU linings to the deck, no suspended ceiling (cream deck, 9 wide-flange joists, 5 suspended strips), grey epoxy floor with yellow lanes, straight grey stair on the W window wall to a crossover and a two-sided catwalk spine on cream portal frames, mesh-infill guards, black strut cages with 7 glass/stainless columns, white bench decks with variacs, black computer tables, powder-blue boards. All layout values are estimates.
- **QC r03a (task-2686, done 01:18Z, rc 0, 1157 s)** rendered 8 views of the r03 WIP build at 640 px into `cache/<id>/qc/r03a/`. G140 (I08), match_P03, close_vestibule, plan_G and cut_y45 read as intended. G014 was dark, the W notch wall showed plaster instead of CMU (p51), and the I06 camera stood 6.3 m south of the stair foot. QC polish (eca00ccf, 9f7dfee8): CMU lining on the W notch wall, clear of its 3 G and 3 F1 openings; an upward emissive face on each strip housing (open strips also light the deck); the W-aisle blue board moved to the cage's E face; the I06 camera moved to (21.8, 50.2, 1.5) -> (21.4, 60.5, 2.6), lens 19, square frame, fitted by hand pinhole projection (estimate); exposure +0.7 stop on the G014 views and +0.5 on the G140 and int_room_sw views (photo-like exposure, no geometry change). A second QC (r03b) was cancelled because the queue was 13 deep, so these changes are first seen in the r03 chain renders.
- **Probes after ANSWER 6** (dry run, face centroids): nothing new east of x' 51.05 above 4.4 m (only the 1939 SE wing's north-face trim); in the strip x' 17.0-19.8, y' 28.05-50.6 above 13.1 only the deck, the small lantern, the notch parapet top (13.45), the A_atrR coping lip and the 1939 head-block gutter end; in the notch above 0.2 only 1939 head-block trim, the eave/gutter overhang and one A_notchE band.
- **Self-check of the r03 renders (modeler, by eye; not a review):** all official and extra views rendered. P03, close_addition_nw (the r01 NW-face void is gone), the plans, cutaways and glazing read as intended. I06 is much closer than r03a (CMU wall, stair, cages, lit deck). Open points are listed under the r04 candidates below.
- **Next:** a fresh primary reviewer for r03 (`review_r03/`, prompt from brief section 10 with rules 1-13 verbatim, incl. the rule 1 think-like-claude line and the rule 8 below-grade bullet). Then plan r04 from its deductions.
- **Split research mode (brief 1.7):** research lead `6494d931-6f04-437f-84f7-c1854b6700cf` owns `research/second_pass/buildings/<id>/`, `second_pass/sources/` and `reference_index.json` (do not edit). REQUESTs 1-8 answered; the next request number is 9.
- **Below grade (brief 1.5 waiver):** B121, B137, B142 A-F are not modelled; documented in `interior_layout.md`.
- **Reviewers:** r03 primary reviewer `d3d4b564-17ae-4dbf-866e-73e8c1f7ebc5` launched 2026-12-08T03:10Z (prompt `scratch/reviewer_prompt_r03.md` in the modeler's brain folder, rules 1-13 verbatim incl. the rule 1 skill line and the rule 8 below-grade bullet; output `review_r03/`). If it stops on a harness error, resume it by message (same reviewer, same review). Every round gets a fresh reviewer.

## How to rebuild or render

Run from the working copy:

```
python audit/<id>/second_pass/tools/pipeline.py build --rev rNN
python audit/<id>/second_pass/tools/pipeline.py qc --tag <tag> --views a,b
python audit/<id>/second_pass/tools/pipeline.py full --rev rNN --prev <rNN-1|baseline>
python audit/<id>/second_pass/tools/dryrun.py [builder.py] [--probe x0 x1 y0 y1 z0 z1] [--bounds PREFIX ...]
```

- **Preferred, since slots are scarce:** `python audit/<id>/second_pass/tools/pipeline.py chain --rev rNN --prev rMM --timeout 21600 --xres 720 --xsamples 8 --views <priority list>`. It runs one run_blender slot (`tools/chain.py`) that freezes the builder as `_rNN.py`, builds, reopens the saved asset from disk and runs fresh_open_check, then the official sp_render set and render_extra. After that it writes the cache copy and `build_info.json` and does the `full` post-processing. Editing the live builder while the job waits is safe (the freeze happens when the chain is invoked).
- `build` runs the builder on the exact first-pass base (`cache/<id>/assets/base_24d28f56.blend`). It saves the official asset, keeps `assets/<rev>_<sha12>.blend` and runs `fresh_open_check`.
- To restore a revision, copy its cache `.blend` back to the asset path. Don't re-run the builder.
- If a chain dies part-way, re-run only what is missing: check `build_info.json` and `cache/<id>/logs/chain_<rev>.json.log.json`. For post-processing alone: `pipeline.py full --rev rNN --prev rMM --skip-sp --skip-extra`.

## Candidates for r04 (not started)

- **r04 WIP in the live builder (not built, not rendered; the r03 asset under review is untouched):** cream CMU returns in the 6 G014 notch-wall window reveals (x' 20.16-20.325, I07 shows painted reveals). DRYRUN OK, 39 accumulators, 68,191 faces.
- From the r03 self-check (wait for the review before acting): G140 reads greyer and cooler than I08's warm cream walls; the G014 W-wall window reveals read brick-red rather than painted CMU, and the stair has a guard on its E side only; the crescent foyer is sparse (benches only); the atrium NE view is dim.
- Done in r02/r03 (kept for history): I01 hexes 0.35 m, furnished int_room_sw, SW corridor lighting, I02 pinboards. (The r02 idea of auditorium tiers continuing into the crescent is dropped: ANSWER 8 b confirms the tiers stay inside x' 32.9-50.2.)
- Site lamp posts in front of the vestibule (ANSWER 6 e) are site furniture and are not modelled.
