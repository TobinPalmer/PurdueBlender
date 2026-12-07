# HANDOFF: Forney Hall second pass (Rossen batch)

- **Building:** `massing_forney_hall_of_chemical_engineering_frny_d94ba3a`, rank 14, mode exterior and interior.
- **Agent:** `84b45220-dcde-41a1-b050-857cb5494761`. Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
- **Brief:** `audit/second_pass_rossen_next30/AGENT_BRIEF.md`. It is the authority; reread it after any restart.

## State (updated 2026-12-07T22:45Z)

- **r01:** SHA `d801bd3b394179c42bb2bf9d4d9089e8016094c3388b505f5c098acad33de32e`, exact copy `cache/<id>/assets/r01_d801bd3b3941.blend`. Reviewed 8.55 ext / 8.75 int; gate `no_unresolved_material_discrepancy` failed (`review_r01/`, commit c7f0e04).
- **r02 builder is frozen:** `modular/buildings/second_pass/build_<id>_second_pass_r02.py` (sha256 a75f9c4b2058..., = commit d944511c: 2f9de49e + addition facade grammar P03/W01/W02 + LiDAR heights). `pipeline.py chain` copies the live builder to `_r02.py` when it is invoked, so editing the live builder for r03 while the job waits is safe.
  - The r02 chain job (build, reopen + fresh_open_check, official sp_render set, 25 extra views at 720 px / 8 samples) was first queued at 17:58Z (task-1660). The 22:10Z server restart killed it; it was re-queued at 22:29:57Z as background task-1968 (`--timeout 21600`). At 22:39Z the main Blender queue was 24 jobs deep, so expect a wait of several hours.
  - RESEARCH ANSWER 5 (85993d16, 19:46Z) arrived after the freeze, so its items go into r03 (list below).
  - Outputs: chain log `cache/<id>/logs/chain_r02.json.log.json`, raw PNGs `cache/<id>/renders/r02/` (+ `extra/`), committed copies `audit/<id>/second_pass/r02/` (`build_info.json`, `fresh_open_check.json`, JPEGs, comparisons).
  - If the chain dies before it finishes, re-run only what is missing: check `build_info.json` and the chain log. For post-processing alone, run `pipeline.py full --rev r02 --prev r01 --skip-sp --skip-extra`.
- **Split research mode (brief 1.7)** since 17:38Z. The research lead is `6494d931-6f04-437f-84f7-c1854b6700cf` (RESEARCH READY 62e1d094, 8 gaps). It owns `research/second_pass/buildings/<id>/`, `second_pass/sources/` and `reference_index.json`, so don't edit those. RESEARCH REQUESTs 1-5 and RESEARCH NOTE r02 have been sent; ANSWER 5 is in (85993d16).
- **Next:** once the chain finishes: verify SHA, counts, bounds and fresh_open; view the renders; write the change_log r02 entry and update status.json; commit; then a fresh primary reviewer, folder `review_r02/`, prompt built from brief section 10 (rules 1-13 verbatim, with the slow-slot note).
- **Reviewers:** none running. The r01 reviewer `4a9e0a69-...` is finished; every round gets a fresh reviewer.

## How to rebuild or render

Run from the working copy:

```
python audit/<id>/second_pass/tools/pipeline.py build --rev rNN
python audit/<id>/second_pass/tools/pipeline.py qc --tag <tag> --views a,b
python audit/<id>/second_pass/tools/pipeline.py full --rev rNN --prev <rNN-1|baseline>
```

- **Preferred, since slots are scarce:** `python audit/<id>/second_pass/tools/pipeline.py chain --rev rNN --prev rMM --timeout 21600 --xres 720 --xsamples 8 --views <priority list>`. It runs one run_blender slot (`tools/chain.py`) that freezes the builder as `_rNN.py`, builds, reopens the saved asset from disk and runs fresh_open_check, then the official sp_render set and render_extra. After that it writes the cache copy and `build_info.json` and does the `full` post-processing.
- `build` runs the builder on the exact first-pass base (`cache/<id>/assets/base_24d28f56.blend`).
  - It saves the official asset, keeps `assets/<rev>_<sha12>.blend` and runs `fresh_open_check`.
- To restore a revision, copy its cache `.blend` back to the asset path. Don't re-run the builder.

## Open items queued for r02 (all in the r02 builder except the eave check; still unverified until the r02 renders exist)

- **I01 wall:**
  - Make the cream wall horizontal panel strips about 0.47 m high.
  - Replace the hex cluster with about 9 sparse hexes about 0.3-0.35 m across, at z about 1.4-2.8 m (discrepancy I11).
- **I02:** add white pinboards above the purple wainscot in the corridors (discrepancy I12).
- **I03 display:**
  - Hex tiles about 0.4 m across.
  - Banners 0.45 m wide at a 0.75 m pitch, z 1.05-2.0 m; centre poster banner z 0.85-2.0 m.
  - Gold band at about 1.8 m.
- **Auditorium:** tame the two bright wall-washer spots, and raise the `int_auditorium` camera.
- **Views:** add a close I01 matched view (`int_i01_wall`) and pair I01 with it in `pipeline.py`.
- **Eaves:** check the eave overhang (about 0.96 m perpendicular) against F01 and P02; reduce it if the photos show a shallower eave.

## Queued for r03 (RESEARCH ANSWER 5, 85993d16; check each against the r02 builder first, unverified until built)

- **E vestibule coping:** 4.10 m (LiDAR outer-edge p90 4.05, p98 4.10), about 0.10 m below the adjacent crescent coping (4.15-4.30), not 5.0.
- **SE stair/elevator overrun:** red brick, top about 21.1-21.3 m, x' 46.5-50.8, y' 16.0-23.5, flush with the NE wall plane x' about 50.5, white membrane roof (P03 left edge, aerial_z20 shadow).
- **Atrium:** opaque flat deck 13.07 m with 4 raised skylights to 14.4-14.95 m; the soffit meets the 1939 wall at about 12.1 m, so only G/F1/F2 open into the atrium (1939 F3 openings along y' 17-50 infilled; I04).
- **1939 SE wing, courtyard wall** y' 16.74, x' 50.4-56.95: the 24-degree hip roof and 15.9 m copper eave continue onto this face, with 1-2 exposed 1939 window bays on F1/F2/F3 (cam03/W03).
- **P03 vertical grammar** (+/-0.15 m): F1 4.55-6.35 (transom 5.82), basket-weave spandrel 6.80-8.65, F2 sill 9.00-9.20, F2 9.20-11.00 (transom 10.42), belt 11.75-12.10, brick 12.10-13.76, F3 sill band 13.76-14.00, F3 14.00-15.75 (transom 15.20), head band 15.75-16.05, parapet 16.05-18.00, coping 18.00-18.45; bay pitch 4.04 m, window width about 1.95 m.
- Confirmed (no change expected): NE wall coplanar at x' 50.4-50.6; addition deck 17.65, NE/NW coping 18.45; N tip deck 5.06 / coping 5.65; crescent deck 3.70 / coping 4.15-4.30; NW face 60% blind brick with 3 tall recessed bays + 40% 4-lite curtain wall x' 21-31; windowless limestone crescent drum; windowless brick N tip with 3 recessed panels.

## Paused 2026-12-07T15:09Z (coordinator pause request: laptop restart)

- State: r01 is the asset on disk (sha d801bd3b3941..., reviewed 8.55 / 8.75, review_r01 committed in c7f0e04). No Blender job, no reviewer, no timer running. Nothing partial on disk except the builder WIP below.
- Builder WIP (committed with this pause): r02 materials done in `build_<id>_second_pass.py` (new `_math`/`_mix`, flashed + mottled `mat_brick` with darker mortar, basket-weave `mat_basket` for `brick_diaper`, `brick_frame`, `mat_terrazzo`, `mat_ceiling_light` (dimmed through glass), `vct_dark`, `membrane_lt`, lighter `glass_sky`) and new helpers (`band_chain(..., gaps=)`, `fprism`, `ellipse`, `seg_box`, `hcyl`, `dome`). NOT yet built (the r02a WIP blend predates these edits).
- Next edits (see change plan in the conversation summary / status): ROWS_OLD heights, sill=False for G/F3, `spandrel()` frame helper, pilasters to 10.90, new courses (base 0-1.0, strips 10.90-11.00/11.25-11.35, brick course 11.00-11.25, F3 sill course 12.05-12.25, remove belt 11.15-11.55), band gaps at SE door and SW portal, SE entrance rebuild, NW void wall, OLD_RECTS x0 0.50, ADD_RECTS fix, remove S-corner downspout, coping z-offsets, roof plant from D07, interior items (I03, G014, auditorium, atrium stair, wainscot sides, corridor strips, furniture).
- Note from F02 entrance crop: the wall lantern sits right of the right pilaster at about door-head level, ABOVE the stone water table; recheck water-table height relative to the door before placing the lantern (do not put it on the band).
- First thing to re-run after resume: finish the builder edits, then `python audit/<id>/second_pass/tools/pipeline.py wip` + `qc --tag r02b`.
- Reviewer to resume: none (r01 reviewer 4a9e0a69-cc2e-43eb-8824-33289a0ab2d9 is finished; r02 needs a fresh one).
