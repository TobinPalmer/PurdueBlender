# HANDOFF: Forney Hall second pass (Rossen batch)

- **Building:** `massing_forney_hall_of_chemical_engineering_frny_d94ba3a`, rank 14, mode exterior and interior.
- **Agent:** `84b45220-dcde-41a1-b050-857cb5494761`. Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
- **Brief:** `audit/second_pass_rossen_next30/AGENT_BRIEF.md`. It is the authority; reread it after any restart.

## State (updated 2026-12-07T23:55Z)

- **r01:** SHA `d801bd3b3941...`, exact copy `cache/<id>/assets/r01_d801bd3b3941.blend`. Reviewed 8.55 ext / 8.75 int; gate `no_unresolved_material_discrepancy` failed (`review_r01/`, commit c7f0e04).
- **r02 (the asset on disk now):** SHA `0e37e9837da7...`, exact copy `cache/<id>/assets/r02_0e37e9837da7.blend`, built 23:31:54Z by task-1968. fresh_open ok (324 objects, 317 meshes). Trimmed QC render set only (12 extra views). **Not reviewed: superseded by r03** (change_log r02 entry).
- **r03 is in the live builder** (`build_<id>_second_pass.py`), not built yet. The dry run passed after the last edit (`tools/dryrun.py`: DRYRUN OK, 39 accumulators, 54,817 faces). Contents:
  - RESEARCH ANSWER 5: NE wall straight from (50.5, 16.74) to (50.28, 62.347) with the P03 vertical grammar and 4.04 m bays; curtain wall y' 17.80-25.95; single-storey vestibule (deck 3.68, coping ~4.10) and windowless limestone crescent drum (deck 3.70, coping ~4.27); overrun OV to 21.0; atrium opaque deck 12.95-13.07 with raised skylight wells and the soffit at 12.06-12.1; atrium-side addition wall (G-L2 glazed bays into the atrium, F3 above the deck).
  - RESEARCH ANSWER 6 (ab853059): L-shaped atrium roof, so the strip/notch line starts at y' 28.0 (was 28.8); overrun east face ~0.45 m proud with a corner pier from the vestibule deck and a coping to ~21.25; Penthouse C (x' 24-30, y' 49.5-52.5, roof 22.9, parapet 23.5); white 3-fan bank (x' 24-30.5, y' 52.5-60.5, 20.2-21.0); Penthouse B shoulder (x' 31-34, y' 36-40, modelled to 20.2 as the mean of 19.6-20.8, estimate). The old north units and stacks are removed.
  - Interior (step g): the addition interior now ends at the NE wall (x' <= 50.1); crescent and vestibule form one G foyer (terrazzo, ceilings, lights, benches); NE stair behind the curtain wall; stair landings; party wall to x' 50.1; the L3 strip removed under the deck; atrium balconies and bridges only at 3.65 and 7.75; auditorium side walls split; the notch light panel that floated in r02 removed.
- **Probes after ANSWER 6** (dry run, face centroids): nothing new east of x' 51.05 above 4.4 m (only the 1939 SE wing's north-face trim); in the strip x' 17.0-19.8, y' 28.05-50.6 above 13.1 only the deck, the small lantern, the notch parapet top (13.45), the A_atrR coping lip and the 1939 head-block gutter end; in the notch above 0.2 only 1939 head-block trim, the eave/gutter overhang and one A_notchE band.
- **Next:** commit; add a `match_P03` view (camera fit to P03) to `tools/render_extra.py`; queue `pipeline.py chain --rev r03 --prev r01` with the official sp_render set; then a fresh primary reviewer for r03 (`review_r03/`, prompt from brief section 10, rules 1-13 verbatim, incl. the rule 1 think-like-claude line and the rule 8 below-grade bullet).
- **Split research mode (brief 1.7):** research lead `6494d931-6f04-437f-84f7-c1854b6700cf` owns `research/second_pass/buildings/<id>/`, `second_pass/sources/` and `reference_index.json` (do not edit). REQUESTs 1-6 answered; the next request number is 7.
- **Below grade (brief 1.5 waiver):** B121, B137, B142 A-F are not modelled; documented in `interior_layout.md`.
- **Reviewers:** none running. Every round gets a fresh reviewer.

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

- Auditorium tiers continuing into the crescent (I08); I01 hexes 0.3-0.35 m; furnish the generic rooms (int_room_sw is nearly empty); SW corridor lighting; I02 pinboards and corridor dressing.
- Site lamp posts in front of the vestibule (ANSWER 6 e) are site furniture and are not modelled.
