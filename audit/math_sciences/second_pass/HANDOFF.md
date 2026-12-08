# Math Sciences (math_sciences) — second-pass HANDOFF

Owner: Rossen second-pass agent (conversation 77675a53-9589-46d1-9714-53e7b87e4bd9). Coordinator:
caedf53d-cd98-484b-9f9e-864ecb70a98c. Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (authority).
Mode: **exterior-only** (brief 1.6). Interior kept as-is; record `interior_status` at the end (cutaways).

## State (update on every step)

- **PAUSED 03:20Z (12-08), coordinator PAUSE (03:17Z, user paused all agents).** status.json phase "paused".
  Where I stopped: the r02 builders are complete and committed (RA9 ground storey ec39a26e, dry run clean: 0 errors,
  54 objects, 8881 faces, same_normal 0, outside []). r02 is NOT built. The queued job (task-1825, position 11 of 30)
  was killed before Blender started (`<cache>\multi_r02_blender.log` absent). The wrapper reaps its leftover ticket
  `*_31996.json` (dead pid). Asset on disk is still r01 604fd8fde85f. No partial outputs (`r02/` is empty and untracked).
  No timers or subagents running. Jobs cancelled: 1.
  **Resume:** re-queue exactly this (one main-lane job):
  `python audit/math_sciences/second_pass/tools/make_revision.py r02 --prev r01 --build --coplanar <cache>\coplanar_r02.json > <cache>\make_rev_r02.log 2>&1`
  Then follow "Next steps" (check the log markers, coplanar_summary, inspect the renders, fill ASSET_LINE_R02, commit,
  fresh primary reviewer r02 from `reviewer_prompt_template.md`). Optional r03 ideas: two planters by P9 (EVENTS),
  soffit panel joints, roof hatch, W canopy lobe at x −7.55.

- **03:10Z (12-08): RESEARCH ANSWER 9 installed before Blender started.** RL answer 03:00Z (research commit 197de67e).
  Ground builder now: 12 columns x −2.45/5.88/14.21 by y −16.85/−10.74/−4.63/+1.46 (0.86 m); breezeway open to y 6.87
  (x < 9.80) / −2.45 (x > 9.80); solid north core y 6.87..13.35; E lobby wing x 9.80..13.30, y −2.45..6.87 with door
  sets y −1.95..−0.35 and 3.95..6.15 on the x 13.30 wall; no W lobby; NW vestibule S wall solid. Tested first in a
  cache copy (`<cache>\alt_ra9\`), copied in at 03:09Z with `multi_r02_blender.log` absent. Dry run of the installed
  builder: 0 errors, 54 objects, 8881 faces, same_normal 0, outside []. change_log r02 Ground storey, checklist rows
  19/23/26 and the evidence file updated. r02 job (task-1825, 02:22Z) still queued, position 11 of 30 at 03:09Z.
  RR9 is answered; next request number 10.

- **02:50Z (12-08): late r02 column edit committed before Blender started.** Breezeway columns moved onto the F3 grid
  (x −2.30/5.90/14.10 by y −16.85/−10.74/−4.63, 0.86 m; ESTIMATE, RESEARCH REQUEST 9 pending), dry run clean (0
  errors, 9026 faces, outside []). Evidence: `evidence/breezeway_columns_backprojection.md`; change_log r02 + checklist
  row 26. `tools/dry_run_builder.py` gained `DRY_ALT_DIR`. r02 job (02:22Z) still queued in the main lane (position 14
  of 24 at 02:38Z). Do NOT edit builders once `<cache>\multi_r02_blender.log` exists.

- **02:23Z (12-08): resumed after the 02:20Z UNPAUSE (and server restart).** Asset still r01 604fd8fde85f (hash
  checked), working tree clean. Re-queued `make_revision.py r02 --prev r01 --build --coplanar <cache>\coplanar_r02.json
  > <cache>\make_rev_r02.log` at 02:22Z (main lane; builds a5d1966b). Sent `math_sciences RESEARCH REQUEST 9`
  (breezeway column positions, item 1 below) to the research lead and `RR-PENDING math_sciences 9` to the
  coordinator. If the answer arrives before Blender starts (`<cache>\multi_r02_blender.log` absent), fold it into
  the ground builder + dry run; otherwise it goes into r03. Next request number: 10.

- **Paused 01:25Z (12-08), coordinator PAUSE request (01:21Z, halve running agents).** Where I stopped: r02 builders
  are committed (a5d1966b) but r02 is NOT built. The queued job (task-1672, queue position 13 of 26) was killed
  before Blender started (`<cache>\multi_r02_blender.log` absent). Asset on disk is still r01 604fd8fde85f. No
  partial outputs. Resume steps:
  1. Breezeway column check first. `tools/dry_match.py` (dry-run mesh drawn through the reviewer EVENTS camera,
     edges over the photo; `<cache>\preview_r02\m_events_overlay.jpg`) puts the strips, single windows, crown and
     lobby doors on the photo. But the big front columns in EVENTS stand at photo x about 470, 713 and 808, while
     the model's E columns (x 17.05 at y -19.90/-13.83/-7.74/-1.66/4.45) project to 380, 542, 680, 798 and 901.
     So the real E columns seem to stand between the pairs (and/or set back), not under them. Ground-plane
     back-projection is unreliable here (15.9 mm wide-angle lens; door tops do not back-project onto x 15.8), so
     this is unverified. Send it to the research lead as `math_sciences RESEARCH REQUEST 9` (column positions:
     plan BOT2022 / EVENTS / Alumnus 2019; also the W row), and fold the answer into r02 before re-queueing.
  2. Re-queue: `python audit/math_sciences/second_pass/tools/make_revision.py r02 --prev r01 --build --coplanar
     <cache>\coplanar_r02.json > <cache>\make_rev_r02.log 2>&1` (main lane), then the steps in the 01:06Z entry.
  - Reviewer: none running (r01 reviewer 2a86e00d finished; no r02 reviewer started yet).

- **01:25Z (12-08): r02 still queued (position 14 of 16 at 01:06Z, no Blender log yet).** New no-Blender check:
  `tools/dry_preview.py` draws z-buffer elevations and axonometric views of the dry-run mesh (run
  `dry_run_builder.py` with env `DRY_MESH_OUT=<mesh.json>`, then `dry_preview.py <mesh.json> <out_dir> [px/m]
  [crops]`). It is a geometry sanity check, not render evidence. On a5d1966b it showed the breezeway, lobby doors,
  central band and cap, S louvre spandrels, crown screen and drops where the builders put them. The squares in the W
  fascia are the GIS V-notches (by design). Drafted `TODO_handoff.md`.

- **01:06Z (12-08): the 00:53Z restart cancelled the queued r02 job before Blender started** (asset still r01
  604fd8fde85f, no r02 outputs). Re-queued the same `make_revision.py r02 --prev r01 --build --coplanar
  <cache>\coplanar_r02.json` at 01:05Z. It builds the committed builders a5d1966b (RA7 + RA8).

- **00:20Z (12-08): r02 builder moved onto the RA7 vertical datum** (RESEARCH ANSWER 7, research commit b62687f2;
  builder commit 2d33e1a9): 3.556 m storey grid from F02 = 4.600, RA7 window profile 0.60–2.51, base belt 4.35–4.73,
  side band 32.74–33.41 + curb to 33.62, central band 36.78–37.40, soffit/canopy underside 3.60, lobby recesses and
  doors per RA7, penthouse 6 bays, north roof boxes removed, precast/screen/soffit colours. Dry run after the edits:
  0 errors, 54 objects, 0 same-normal pairs, nothing outside the bounds. `make_revision.py r02 --prev r01 --build
  --coplanar <cache>\coplanar_r02.json` (background task, queued 22:44Z) had NOT started Blender at 00:10Z (queue
  position 19 of 28), so it builds 2d33e1a9. Its CHANGED_DURING_RUN warning is expected (see change_log Run note).
  Do not edit the builders until it finishes, or the edits land in r02 without being reviewed separately. If it dies,
  re-run the same command. Next: check the markers in `<cache>\make_rev_r02.log`, inspect the renders, commit, and
  start a fresh primary reviewer r02.
- **00:35Z: RESEARCH ANSWER 8 (research 7bbc528f) folded into r02 before Blender started** (queue position 15 of 26):
  F10 level 33.31, central fascia 36.58–37.24 + cap ledge 37.24–37.40, central drops to the cap with a mid-pier block,
  pale louvre spandrels above F09 on the central S face, NW header 3.05, E bench. Dry run: 0 errors, 55 objects,
  0 same-normal pairs, nothing outside. RESEARCH REQUEST 8 is answered; the next request number is 9.

- **22:50Z: resumed after the 22:10Z server restart** (coordinator committed my WIP as 1deb4d01). Review r01 is
  complete: **6.5, not accepted** (gate no_unresolved_material_discrepancy failed); `review_r01/result.json`, entry in
  status.json. r02 builder (not built yet): F03 library ceiling lamps (`MATH_Lib_Ceiling_*`, the hot spot through the
  west strip) and MATH 175 hidden; strip profile and crown screen/penthouse rework; S projection / SW block / north
  wing fixes; manifest-bound fixes (north wing north edge inset 0.12 m, SW gravel stop flush, stair stringers above
  z0) and storefront corner offsets, all found by the new plain-Python `tools/dry_run_builder.py` (0 errors, 0
  same-normal coincident pairs, nothing outside the bounds). make_revision `--build` now chains build -> fresh open ->
  renders in ONE job (multi_run aborts on a failed required step); SHA/cache copy/builder snapshot are taken after the
  run. New matched views `match_events_e`, `match_flickr_wnw` (closeups.py). Next: run
  `make_revision.py r02 --prev r01 --build --coplanar <abs json>`, inspect, fresh primary reviewer r02.

- **17:45Z: Split research mode (brief 1.7, joining in progress).** Gemini Pro research lead = conversation
  6875de2c-71d0-455b-9064-a95eafdaf15b. It owns `research/second_pass/buildings/math_sciences/`,
  `audit/math_sciences/second_pass/sources/` and `audit/math_sciences/second_pass/reference_index.json`; I no longer edit
  those, do no primary web research, always commit with `--paths`, and send `math_sciences FINISHED` with my DONE.
  RESEARCH REQUESTs 1–6 sent 17:45Z (north faces/vestibule photos; strip pane pattern; 35.5 m element + louvre band;
  east canopy depth; south single windows + projection units; RCAC east showcase window). Forward evidence-type
  reviewer findings as further requests (next n = 7).

- **17:25Z: resumed after the restart.** Reviewer r01 (2a86e00d-…) resumed at 15:30Z and is still working (review_r01/
  has evaluator.py and viewpoint_coverage.json so far). `tools/cutaways.py` was tested on the r01 cache copy
  (`cache/math_sciences/cutaway_test_r01/`, 4 views, 717 s, one slot) and the section lighting was then adjusted.
  Brief 1.8 (think-like-claude) applies from 17:20Z: proof rules for claims, `final_report.md` (skill section 10
  format) before the final commit, and the new rule-1 line is in `reviewer_prompt_template.md` for future reviewers.

- **Paused 15:09Z (coordinator pause request, laptop restart).** Asset on disk = r01 `604fd8fde85f…` (unchanged).
  Primary reviewer r01 (conversation 2a86e00d-b0ba-4fe3-af30-858f30e8aeb5) was told to pause; its `review_r01/` and
  cache folder are partial. On resume: send_message that reviewer to resume (it must re-run any killed Blender job; if it
  cannot, start a fresh independent reviewer on the same SHA). Uncommitted-then-committed WIP for r02: ground builder
  (SE end-bay -y face skipped, north-wing band bottoms staggered), new `tools/cutaways.py`, make_revision `--cutaways`.
  None of these has been built or run yet. No Blender job of mine was running.

- Baseline r00 `6b9b873d0f82…` (first pass, 8.1). Baseline renders: `baseline_next30/`.
- Research: `reference_index.json`, `coverage_matrix.md` (both in this folder), `research/evidence_notes.md`,
  `opening_schedule.md`, `discrepancy_checklist.md` (18 rows), `viewpoint_log.json`, dossier README second-pass section
  (`research/second_pass/buildings/math_sciences/`).
- **r01** built: SHA-256 `604fd8fde85ff247fceafd373f29cf74bb493bf40f1da2fca6e84abe5e292a77`, 580 objects, inside the
  manifest bounds, cache copy `cache/math_sciences/assets/r01_604fd8fde85f.blend`. Change log: `change_log.md`.
- r01 revision folder `r01/` complete (MAKE_REV_OK; 13 views, close-ups, comparisons, fresh-open); committed 5863df0.
  Coplanar audit `cache/math_sciences/coplanar_r01.json`: remaining visible-risk pairs = SE end-bay -y face vs
  Tower_Precast_White at y -27.05, north-wing band corner bottoms z 5.35 (fix in r02). Lecture hall 175 seen through
  the west storefront is bright (possible blow-out) - consider dimming in r02.
- Reviews: primary reviewer r01 started ~15:05Z (folder `review_r01/`, reviewer conversation
  2a86e00d-b0ba-4fe3-af30-858f30e8aeb5). Do NOT rebuild the asset until its result.json is written.

## How to rebuild / render

- Build (always from the r00 cache copy; verifies BASE_SHA): `python audit/second_pass_rossen_next30/tools/run_blender.py
  --building math_sciences -- --python modular/buildings/build_math_sciences_second_pass.py` (helpers: `_sp_lib`,
  `_sp_tower`, `_sp_ground`). Quick iteration: `tools/iter_build.py <tag> --views a,b` (4 slots; slow).
- Revision folder: `python audit/math_sciences/second_pass/tools/make_revision.py rNN --prev <prev folder>
  [--coplanar <abs json>]` → prints `MAKE_REV_OK`. Uses ONE run_blender slot (multi_run.py); `--no-multi` = old way.
- Coplanar check: `tools/coplanar_audit.py` (Blender) + `tools/coplanar_summary.py <json> [prefixes]`.
  Overlapping coplanar exposed faces render black in Cycles — keep new geometry off existing planes.

## Next steps

1. When make_revision r01 finishes: check fresh_open_r01.json, the contact sheets, close-ups (NW/NE corners, vestibule,
   neck canopy, storefront interiors) and the coplanar summary. Fix and rebuild if a defect remains.
2. Update status.json (phase in_review, r01, SHA), commit with git_sync.
3. Primary reviewer r01 (brief §10 verbatim rules; folder `review_r01/`). Wait for its message.
4. Loop per brief §7 steps 6–7; confirmation reviewer at ≥9.5; then §1.2 / §1.3; finish per §11 with cutaways in
   `interior_status/`, README.md + TODO_handoff.md, DONE line to the coordinator.

## Open findings / human-review items

North faces and NW vestibule have no photo; 35.5 m element nature; east canopy depth (clipped at x 18.55);
louvre band extent; pane pattern (STATS vs HIST824); single-window positions (±0.4 m); south projection unit sizes;
RCAC 2025–26 east showcase window position.
