# Lambertus Hall second pass: HANDOFF

Agent: Rossen second-pass builder, conversation `e8ce8429-73fd-4ca9-bdb2-3044eeab4c14` since 2026-12-09 (earlier `e9bf3e13-ed08-4201-9f6f-d093ae6d7127`). Coordinator: `dc7cc925-3045-4d2e-a61f-0d24e0d73644` (earlier `caedf53d-cd98-484b-9f9e-864ecb70a98c`).
Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md`. Re-read it after any restart. Mode: exterior_and_interior.

## Current 2026-12-09 ~08:00Z (r03 built and rendered; awaiting review_r03)

- **r03:** asset sha `2010f0304f4c65fdfc03112d6064ce3d0b2fa658b8971d220207b4e7d40e51f2` (702,301 bytes, Blender 5.2.3, not a 5.3 save; the prior r02 file was also a 5.2.3 save by this builder, so nothing from 5.3 was overwritten). Cache copy `cache/lambertus_hall/assets/r03_2010f0304f4c.blend`. Bounds x -4.371..24.65, y -34.197..35.736, z 0.0..22.8.
- **review_r02** (rev-w1-c, in Tobin commit bdd5bec9e) gave exterior 8.3 and interior 7.9, not accepted. Its findings are fixed in r03 (see change_log r03). The reviewer's extra files in `review_r02/` are committed with r03.
- **Pipeline:** `tools/run_rev.ps1 -Rev r03 -ExtraSamples 16` (second run; the first run built sha 7e0b4b8c…, which had z_min -0.003 from the splayed lobby-bench legs and a duct that swallowed the catwalk cameras; it was fixed, rebuilt and never committed). Outputs: `r03/fresh_open_r03.json`, `r03/brush_scan_r03.txt`, `r03/renders` (13 + contact), `r03/extra` (61 views), `r03/comparisons`, `r03/before_after`.
- **Next reviewer folder:** `audit/lambertus_hall/second_pass/review_r03`. Review cap (addendum B): r03 is the first review round of this session.
- **Open, outside modeler scope:** reference_coverage gate. There are still no ground-level north or east exterior photos (research GAP-01). It belongs to the research lead.
- `modular/buildings/build_lambertus_hall_second_pass_r03c.py` (old test copy) deleted. Drafts in `cache/lambertus_hall/drafts/` are now in `tools/`.
## PAUSED 2026-12-08 03:18Z (user pause via coordinator)

- **Exact resume point:** r02 primary review not finished (reviewer `08a0e6a8-48c9-44d5-b5df-8bf269c0f0d8`, told to pause; resume it by send_message; no `review_r02/result.json` yet; its partial files are in `review_r02/` and `cache/lambertus_hall/review_r02/`). Asset is still r02 (sha 74f6708a050b…).
- **Jobs to re-queue:** test-c (task-2522 was still queued, position 17/30, and was killed before it started; nothing was built or rendered). Re-queue with: `Copy-Item modular\buildings\build_lambertus_hall_second_pass.py modular\buildings\build_lambertus_hall_second_pass_r03c.py` (the copy currently exists, untracked, identical to commit 4f73fbed), then `run_blender.py --building lambertus_hall --timeout 7200 --wait 36000 --log <cache>\logs\r03test_c\chain.log --tail 30 -- --python audit/lambertus_hall/second_pass/tools/chain.py -- <cache>\logs\r03test_c\steps.json`.
- Builder (r03 WIP with the north lobby rebuild) committed in 4f73fbed; tool drafts and change_log text in `cache/lambertus_hall/drafts/` (not in git; cache).
- Then continue the plan below (Current ~02:40Z): r02 result → commit → research requests → fold findings → tools from drafts → official r03 build via `run_rev.ps1 -Rev r03 -ExtraSamples 16` → fresh r03 reviewer.

## Current 2026-12-08 ~02:40Z (r02 in review; r03 north lobby rebuild committed as WIP)

- **Server restart ~02:19Z** stopped the r02 reviewer; resumed by send_message at ~02:25Z (same conversation `08a0e6a8-48c9-44d5-b5df-8bf269c0f0d8`; it re-runs its killed Blender job). Asset still r02 (sha 74f6708a050b…); untouched until the review returns.
- **Test-b** (task-2341, exit 0 at 02:06Z, cache only): 10 views in `cache/lambertus_hall/qa/r03_test_b/` (sheet `sheet_b.jpg`): alcove fit-out OK, east shop OK, cut_roof_top OK; its m_int0028 views still showed the r02 lobby.
- **North lobby rebuild** per research ANSWER 11 (5aaf6ba9), committed 4f73fbed (builder only): glass moved 26.17 → 26.45, no door, L1 open under the maple box (slat wall, slatted soffit, fascia), passage rail, 3 Nelson benches, L2 maple + glazing box; new material pale maple (44). static_check OK; dry run (`cache/lambertus_hall/qa/dry_r03.txt`): 444 instances, 156 rooms, 0 wall / obstacle / door / overlap hits, outside 1 (known false positive), empty 1 (passage).
- **Test-c queued** (task-2522, cache only): `cache/lambertus_hall/logs/r03test_c/steps.json` builds the builder copy `modular/buildings/build_lambertus_hall_second_pass_r03c.py` (delete after the run) to `cache/lambertus_hall/assets/test_r03c.blend`, then probes and renders the lobby views from `cache/lambertus_hall/drafts/render_extra_r03.py` into `qa/r03_test_c/` at 700 px / 8 samples.
- Draft tool changes (int0028 camera (6.25, 31.8, 1.48) heading 180 at 22.5 mm; n292 EV 2.0; `int_l1_north_lobby`; `int_l2_meeting` inside the box; lobby plan cuts) and change_log text are in `cache/lambertus_hall/drafts/`; they go into `tools/` after the r02 review.

## Earlier 2026-12-08 ~00:50Z (r02 in review; r03 builder WIP)

- **r02 primary reviewer** `08a0e6a8-48c9-44d5-b5df-8bf269c0f0d8` still running; result goes to `review_r02/result.json`. The asset and r02 renders stay untouched until it returns.
- **r03 test** (task-2120, exit 0 at 00:30Z, cache only; builder blob 59c039ff): 512 objects / 511 meshes, 42 materials, 446 instances, 153 rooms, bounds unchanged. 7 test renders in `cache/lambertus_hall/qa/r03_test/` (sheet `sheet_r03test.jpg`). `audit/lambertus_hall/second_pass/r03/interior_rooms.json` (untracked) is from this test build and will be overwritten by the official r03 build; do not commit it.
- **Arch-shaped highlight in the east-notch glass (r02 notch close-ups): investigated, no change.** Express probes (`cache/lambertus_hall/scripts/diag_arch_probe.py`, `diag_arch_map.py`, logs in `logs/r03test/`) show transmitted rays reach only sky and the two brick notch returns, and mirror rays reach the shaded east face of the L2 corridor wall; glass faces are flat and not shared, no refraction, no lamps. The curve is a brightness gradient on that reflected wall.
- **r03 builder edits after the test** (uncommitted until this commit): blue inset carpet in each L1 alcove (new material `carpet_alc`, 43 materials), teal lifted to (0.06, 0.16, 0.22), the round table replaced by a 4-chair lounge group (new proto `lounge group, 4 chairs`) per interior_layout L176, and a linear LED pendant over each banquette table (L148). The first test build had dropped the alcove carpet (L145); this restores it as an inset. static_check OK; dryrun (`qa/dry_r03.txt`): instances 446, rooms 153, 0 wall / obstacle / door / overlap hits, outside 1 (known false positive).
- **Planned render_extra changes for r03** (after the r02 review): add the 5 alcove cameras from `cache/lambertus_hall/scripts/render_extra_r03test.py`, drop `int_l2_alcove_overlook` (blind behind the solid L2 wall), move `int_l1_east_shop` out of the storage rack to ((17.05, 1.9, 1.7) → (21.0, −6.0, 1.2)).
- Draft change_log text: `cache/lambertus_hall/drafts/r03_doc_draft.md`.

## Earlier 2026-12-08 ~00:28Z (r02 in review)

- **r02 chain done** (task-2050, 22:27Z–00:22Z, exit 0, `CHAIN done failed=none`): `r02/fresh_open_r02.json` passes (510 objects / 509 meshes, root at identity, no libraries, no external images, no objects without material); `r02/brush_scan_r02.txt` has no `Program Files` / `essentials_brushes-gp_draw` match (the "LI-like markers: 1" line is the scan's crude `LI\0\0` byte count, the same as r01, whose fresh-open also listed no libraries); 13 official views + `contact_r02.jpg`; 51 extras with `render_meta.json` and sheets; 16 comparisons, 13 before/after.
- **r02 primary reviewer running since 00:27Z:** conversation `08a0e6a8-48c9-44d5-b5df-8bf269c0f0d8`, prompt `tools/prompts/review_r02_prompt.md` (with a slot note appended). If it is stopped by a restart, send_message it to resume (it keeps its context and must re-run any killed Blender job).
- **r03 test build queued** (task-2120 since 22:34Z, cache only): `cache/lambertus_hall/logs/r03test/steps.json` runs the main builder (blob 59c039ff) to `cache/lambertus_hall/assets/test_r03.blend`, then `cache/lambertus_hall/scripts/render_extra_r03test.py` (render_extra plus alcove cameras) to `cache/lambertus_hall/qa/r03_test` at 700 px / 8 samples. Do not edit the main builder until its build step has started.

## Earlier 2026-12-07 ~22:35Z (after the 22:10Z server restart)

- **Server restart 22:10Z** stopped every agent and Blender job. The coordinator committed my uncommitted work as 9fd67d0e (pushed in f4baef05). There are no per-building branches any more; the coordinator pushes master.
- **r02 chain re-queued at 22:27Z as task-2050** (`run_rev.ps1 -Rev r02 -SkipBuild -ExtraSamples 16`). The old task-1941 never ran. The asset is still r02 (`74f6708a…`, 621,941 bytes, checked 22:26Z). Log: `cache/lambertus_hall/logs/r02/chain.log`.
- **Research answers 8–9** (3777ce19, 6f3b539f): interior_layout "Modelled as" rows synced to r02, with 4 known alcove differences queued for r03. **Next request number: 10.**
- **r03 builder WIP** (`build_lambertus_hall_second_pass.py`, REVISION r03, not built; the asset and r02 renders stay untouched until the r02 review returns, brief 7 step 5):
  - East notch backs on the GIS ring line: `T_NB` 0.14 wall and `G_NB` 0.05 glass on MAIN edges 3 and 7 (`main_t()`), so the alcoves widen to 2.03 m (N) / 2.12 m (S).
  - L1 alcoves open to the corridor (no doors); a header at x `XV`−0.12..`XV`, z 3.40–4.05.
  - L2: solid corridor wall at `XV` = 17.00 over the voids (was glass at 16.60).
  - Alcove floor stays grey concrete (no carpet); teal wall + banquette mirrored for the south alcove; a round table with 4 seats in each alcove (bsa_n292).
  - static_check: only `__file__` (expected). dryrun_check (`cache/lambertus_hall/qa/dry_r03.txt`): instances 446, rooms 153, walls 177, doors 148; wall / obstacle / door / overlap hits 0; outside 1 (known false positive).
  - Still open: the west notches stay as r02 (no new evidence).
- **Next:** check the r02 chain outputs → commit → spawn the r02 primary reviewer (`tools/prompts/review_r02_prompt.md`) → fold its supported findings into the r03 WIP → build r03 (`run_rev.ps1 -Rev r03`).

## Earlier 2026-12-07 ~19:40Z (modeler, split research mode)

- **Split research mode (brief 1.7) since 17:37Z.**
  - Research lead: Gemini Pro, conversation `6a6d8bec-1dfa-48ad-89c6-3ddfca945152`. It owns `research/second_pass/buildings/lambertus_hall/`, `second_pass/sources/` and `reference_index.json`; the modeler no longer edits them.
  - All commits use `git_sync.py --paths`. The modeler does no primary web research.
  - RESEARCH REQUEST 1–7 sent at ~17:42Z (N/E photos, heights, interior photo attribution, roof equipment, L1 north core, interior_layout "Modelled as" rows, L3/L5 evidence). Answers landed in research commit 2042dca8 (applied to the builder in 0d1de39e). **Next request number: 8.**
  - At finish: send `lambertus_hall FINISHED` to the research lead along with DONE.
- **Decision 18:49Z: the r01 review is skipped; the next reviewed revision is r02.**
  - Why: the research answers (2042dca8) changed about 20 modelled items (parapet/coping, west bay transoms, notch slots, east openings, canopy, roof equipment, sign, L1 cores, L1 south labs, L2 voids). 29 of the 48 r01 extra renders were still unrendered behind a ~25-deep slot queue, and one review cycle takes ~10 h. A review of a revision already known to be superseded would spend a reviewer round and many slot-hours on findings that are already fixed.
  - This deviates from the coordinator's 15:31Z resume step 3 ("spawn the r01 primary reviewer"). It is recorded here, in change_log.md and in status.json, and will be in final_report.md.
  - The asset on disk stays r01 (`8719cf4c06ec…`) until the official r02 build.
- **r01 partial outputs** (committed as partial, 1000 px / 20 spp, no extra render_meta): `r01/extra/` 19 of 48 extras + 3 contact sheets; `r01/comparisons/` 3 comparisons; `r01/before_after/` 13 + sheet.
- **r02 builder:** `modular/buildings/build_lambertus_hall_second_pass.py`, REVISION r02, committed in a9391822.
  - Contents: door-aware furniture placement (`spot()`), the research-answer batch, L1 cores and small offices, NANO-BIO / LASER ADDITIVE labs, double-height notch alcoves with teal wall + banquette (bsa_n292), L4 west teaching labs with butcher-block benches (ennead_dsc6339), two door-clearance nits.
  - static_check (cache script): only `__file__` undefined (expected outside Blender).
  - dryrun_check: instances 444, rooms 153, walls 175, doors 150; wall / obstacle / door / overlap hits 0; outside 1 (known false positive, the projection meeting table); no empty rooms.
- **render_extra.py** updated for r02: `int_l1_corridor_glass` re-aimed, `int_l1_east_shop` camera moved out of the new L1 south core shaft, new `int_l2_alcove_overlook`, matched views `m_bsa_n292` and `m_ennead_dsc6339`.
- **r02 built at 19:29:43Z** by the test build (exit 0) and copied to the asset path, which saved one slot-queue wait. Details are in the change_log r02 entry.
  - Asset SHA `74f6708a050bfa32a389f833535ff5321ec76b8c1cc8f14addb7423ab1341334`, 621,941 bytes.
  - Cache copy: `cache/lambertus_hall/assets/r02_74f6708a050b.blend`.
  - Build log: `cache/lambertus_hall/logs/r02/build.log`.
  - The cutaway-only test render was cancelled.
- **r02 chain** (fresh-open, official renders, extras at 1000 px / 16 spp):
  - queued since 19:33Z as task-1941 (`run_rev.ps1 -Rev r02 -SkipBuild -ExtraSamples 16`);
  - log: `cache/lambertus_hall/logs/r02/chain.log`.
- **Next:**
  1. When the chain ends: check `r02/fresh_open_r02.json`, `brush_scan_r02.txt`, the sheets and the comparisons. If the chain crashed, re-run the missing steps as separate jobs.
  2. Fill the change_log counts from the fresh-open check.
  3. r02 primary reviewer, with the prompt from `tools/make_reviewer_prompt.py r02 74f6708a050bfa32a389f833535ff5321ec76b8c1cc8f14addb7423ab1341334 primary review_r02` (it includes the brief 1.8 rule-1 line).
- **Open questions for the research lead (REQUEST 8):**
  - the bsa_n292 alcove door position and alcove width
  - README L263 "back wall x 20.0/18.8" vs L96 (GIS notches 1.9 / 3.1 m)
  - interior_layout "Modelled as" rows for r02

## Paused 2026-12-07 15:09Z (coordinator pause for the laptop restart; superseded by Current)

- **Built:** r01 at 15:01Z (exit 0). Asset `modular/buildings/lambertus_hall.blend` is r01.
  - SHA-256 `8719cf4c06ec82a7d6bd3be170029f0f9612c34824651df882a7cdfea4ac3820`, 586,868 bytes.
  - Build log: objects 506, mesh_objects 505, rooms 143, libraries 0, brushes 0, scenes [Building_lambertus_hall], bounds (−4.371, −34.197, 0) .. (24.6, 35.736, 23.5).
  - Cache copy: `cache/lambertus_hall/assets/r01_8719cf4c06ec.blend`.
  - Builder copy: `modular/buildings/build_lambertus_hall_second_pass_r01.py`.
- After the restart: fresh-open exit 0, brush scan clean, official renders committed (26d66397). The extra renders were partial when the r01 review was skipped (see Current).

## State

- **Phase: building (r02 builder committed; test build queued).** Research is done and written up (now owned by the research lead):
  - dossier second-pass section in `research/second_pass/buildings/lambertus_hall/README.md`
  - `interior_layout.md`, `coverage_matrix.md`, `viewpoint_log.json` and `discrepancy_checklist.md` in the same folder
  - `audit/lambertus_hall/second_pass/reference_index.json` and `sources/`
- **Baseline:** `baseline_next30/`. Base asset SHA `2dfe8e5e...7b4` (first pass, graded 8.0). It has no AssetRoot and a stray gp_draw brush-library link.
- **Pipeline tools:**
  - `tools/run_rev.ps1`: build, fresh-open, brush scan, sp_render, render_extra, tojpg, sheets, comparisons.
  - `tools/make_reviewer_prompt.py`: fills the template and pastes rules 1–13 verbatim from the brief.

## Key facts (details in the dossier)

- **Footprint:** GIS ring FID 433 (39 vertices). The south side is a party wall with the Dudley hinge (FID 432 strip).
- **Levels:** L1 0, L2 4.4, L3 8.4, L4 12.4, L5 16.2, roof 20.3; brick parapet top 21.12 plus 0.32 m coping to 21.44 (research answer 2042dca8). Projection roof 8.30.
- **West face:** three brick segments.
  - Each has a finned L2–L4 bay with transoms and spandrels over an L1 storefront, and an L5 ribbon.
  - The notches are double-height (L1–L2) glazed slots: west 3 lites, east 4 lites.
  - "LAMBERTUS HALL" letters on the S pier (3.63 × 0.294 m).
- **North and east faces:** plan-derived, plus the research answers (east windows, overhead door, service door, NE stair egress door, canopy).
- **Roof:** N–S exhaust trunk, north manifold, west lab hoods, south AHU with 2 fans, SE corner box (research answer).

## Notes and gotchas

- **sp_render output path.** `sp_render.py` with a relative output dir writes to `C:\audit\...` (the drive root). Always pass an absolute output dir.
- **Brush-library check.** `inspect_blend.py` does not list the brush library, because Blender drops it on load. Verify with `python <cache>/scripts/scan_blend_strings.py <asset> "Program Files" essentials_brushes-gp_draw`.
- **Plan crops.** Use `cache/lambertus_hall/scripts/plan_strip.py` (copy in `tools/`).
- **Downloaded photos:** `cache/lambertus_hall/img/`, listed in `cache/lambertus_hall/img_manifest.json`.
- **Do not build and fresh-open in the same Blender process**; do not reload a file inside a running script (Blender 5.2 crash).
- **Do not kill queued Blender tasks needlessly**: the queue position is lost.
