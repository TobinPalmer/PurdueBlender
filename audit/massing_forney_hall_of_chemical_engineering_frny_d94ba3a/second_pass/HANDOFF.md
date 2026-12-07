# HANDOFF: Forney Hall second pass (Rossen batch)

- **Building:** `massing_forney_hall_of_chemical_engineering_frny_d94ba3a`, rank 14, mode exterior and interior.
- **Agent:** `84b45220-dcde-41a1-b050-857cb5494761`. Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
- **Brief:** `audit/second_pass_rossen_next30/AGENT_BRIEF.md`. It is the authority; reread it after any restart.

## State

- **r01 is built.** SHA `d801bd3b394179c42bb2bf9d4d9089e8016094c3388b505f5c098acad33de32e`; exact copy `cache/<id>/assets/r01_d801bd3b3941.blend`.
  - Reopen record: `r01/fresh_open_check.json`.
  - Build record: `r01/build_info.json`.
  - Changes: `change_log.md`.
- **r01 renders:** official set, extra views, comparisons and before/after sheets in `audit/<id>/second_pass/r01/`. Full-size PNGs stay in `cache/<id>/renders/r01/`.
- **Next:** primary review r01, in the folder `audit/<id>/second_pass/review_r01/`.

## How to rebuild or render

Run from the working copy:

```
python audit/<id>/second_pass/tools/pipeline.py build --rev rNN
python audit/<id>/second_pass/tools/pipeline.py qc --tag <tag> --views a,b
python audit/<id>/second_pass/tools/pipeline.py full --rev rNN --prev <rNN-1|baseline>
```

- `build` runs the builder on the exact first-pass base (`cache/<id>/assets/base_24d28f56.blend`).
  - It saves the official asset, keeps `assets/<rev>_<sha12>.blend` and runs `fresh_open_check`.
- To restore a revision, copy its cache `.blend` back to the asset path. Don't re-run the builder.

## Open items queued for r02 (plus every reviewer finding)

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


## Paused 2026-12-07T15:09Z (coordinator pause request: laptop restart)

- State: r01 is the asset on disk (sha d801bd3b3941..., reviewed 8.55 / 8.75, review_r01 committed in c7f0e04). No Blender job, no reviewer, no timer running. Nothing partial on disk except the builder WIP below.
- Builder WIP (committed with this pause): r02 materials done in `build_<id>_second_pass.py` (new `_math`/`_mix`, flashed + mottled `mat_brick` with darker mortar, basket-weave `mat_basket` for `brick_diaper`, `brick_frame`, `mat_terrazzo`, `mat_ceiling_light` (dimmed through glass), `vct_dark`, `membrane_lt`, lighter `glass_sky`) and new helpers (`band_chain(..., gaps=)`, `fprism`, `ellipse`, `seg_box`, `hcyl`, `dome`). NOT yet built (the r02a WIP blend predates these edits).
- Next edits (see change plan in the conversation summary / status): ROWS_OLD heights, sill=False for G/F3, `spandrel()` frame helper, pilasters to 10.90, new courses (base 0-1.0, strips 10.90-11.00/11.25-11.35, brick course 11.00-11.25, F3 sill course 12.05-12.25, remove belt 11.15-11.55), band gaps at SE door and SW portal, SE entrance rebuild, NW void wall, OLD_RECTS x0 0.50, ADD_RECTS fix, remove S-corner downspout, coping z-offsets, roof plant from D07, interior items (I03, G014, auditorium, atrium stair, wainscot sides, corridor strips, furniture).
- Note from F02 entrance crop: the wall lantern sits right of the right pilaster at about door-head level, ABOVE the stone water table; recheck water-table height relative to the door before placing the lantern (do not put it on the band).
- First thing to re-run after resume: finish the builder edits, then `python audit/<id>/second_pass/tools/pipeline.py wip` + `qc --tag r02b`.
- Reviewer to resume: none (r01 reviewer 4a9e0a69-cc2e-43eb-8824-33289a0ab2d9 is finished; r02 needs a fresh one).
