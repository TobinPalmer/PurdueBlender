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
