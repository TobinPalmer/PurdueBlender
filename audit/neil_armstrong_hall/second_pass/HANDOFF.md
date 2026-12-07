# HANDOFF: neil_armstrong_hall (Rossen next30 batch, rank 18)

Agent conversation: 3aa93f82-3c80-43b6-87fb-0f8776d06b37. Coordinator: caedf53d-cd98-484b-9f9e-864ecb70a98c.
Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (authority; re-read after any compaction). Mode: exterior_and_interior.

## State (2026-12-07, ~11:40Z)

- Committed asset = **r8**, SHA `e899a2878020ad556822b073aa34902907cd50c9bc0220ac58f439887e950915`, 1,560,717 bytes. Cache copy: `cache/neil_armstrong_hall/assets/r08_e899a2878020.blend`.
- r09 source is committed (b58f8c2): exterior builder `modular/buildings/build_neil_armstrong_hall_second_pass.py` (storey lines L1 0.05 / L2 5.95 / L3 11.95, W2 8.25; transmissive glass; `SE_STAIR_HOLE` x 54.0-60.28) and the interior module `modular/buildings/build_neil_armstrong_hall_interior.py` (stages Floors, Bar, Atrium, Lobby, Wing, HighBay, SE, Finish; window check; raises if any stage fails so nothing is saved).
- The r09 build runs the builder on the saved asset in place: `run_blender.py --building neil_armstrong_hall --tail 60 -- modular/buildings/neil_armstrong_hall.blend --python modular/buildings/build_neil_armstrong_hall_second_pass.py`. Success prints `ARMS_SP_DONE <n>`; `ARMS_INT ...` lines give place counts and the window check.
- Interior renders: `audit/neil_armstrong_hall/second_pass/tools/interior_render.py` (Cycles CPU; plan cutaways via ortho camera clip + a downward area light under the cut; cams JSON). Plan cams: `r09/cams_plan.json`.
- Layout doc (evidence vs estimate): `research/second_pass/buildings/neil_armstrong_hall/interior_layout.md`.
- First-pass interior source: `cache/neil_armstrong_hall/base_assets/first_pass_54ec1d8_R12.9.blend` (446 objects). Every first-pass interior group is re-placed from its stored r8 world matrix (`sp_r8_world`).
- Next revision **r09**; next review folder **review_r03**.

## User decisions (r3-r8, authoritative; never revert silently)

West wing = plain rectangle with straight 45-degree west wall, only the glass top floor curved (4 m sag); red roof band 6.5 m wide, 0.42 m eave, flat top, NW point tilts up 4 m, triangular soffit hole with strut at 58%; 9.6 m glazed doors bay (six 1.6 m panes), square inward entrance corner; SE wedge flush, no notch; loading dock x 16-21 south, windowless ground level; rear entrance doors at base of the sunshade curtain wall; no roof windows. See `change_log.md` r3-r8.

## Next steps

1. Finish the r09 build (fix any `ARMS_INT_ERROR`), check window check = 0, asset < 25 MB, fresh-open check.
2. Per-revision builder copies (`*_r09.py`), cache copy `cache/.../assets/r09_<sha12>.blend` (Blender save step only).
3. Renders into `audit/neil_armstrong_hall/second_pass/r09/` (absolute paths): sp_render 13 views, plan cutaways L1/L2/W2/L3, interior views (atrium, NW lobby, ARMS 1010, high bay, corridor/office, SE wing, W3), 2 glazing close-ups, before/after vs baseline, render_meta.json.
4. change_log r09, reference_index / coverage / viewpoint / discrepancy docs, status.json (in_review), commit, primary review_r03.

## Open findings / notes

- review_r02 (r2-era, 6.95) findings mostly addressed by r3-r8; remaining: brick tone, window details, curtain-wall grid to ground, north wide gridded bay on west wing.
- Always pass ABSOLUTE output paths to sp_render.py and Blender save/render calls.
- Permission gates: GATED protocol v3 (brief section 2).


## Paused 2026-12-07T15:12Z (coordinator pause for a laptop restart)

- Stopped at: r09 interior check renders (`r09/cams_int.json`, 13 views, `interior_render.py`, 1200 px, 32 samples).
  Only `atrium_sw` and `atrium_balcony` finished (`r09/wip/int1/`, WIP, not committed); the job was killed at about
  9 min per view. The other 11 views are missing.
- Asset on disk: the r09 candidate build, SHA-256 `890f8ea007f558503e267bf530641daedf6a8e8f1fbf51a5a0f3d2dba5f610ef`
  (1,819,204 bytes, uncommitted; it is rebuilt before the r09 commit anyway).
- Re-run first: the int1 render with `--only nw_lobby,arms1010,high_bay,classroom_e,corridor_l2,w3_office,east_lobby,north_glass_ext,south_cw_ext,section_N_w,section_N_e`
  (same command as before, absolute paths). Consider `--res 1000 --samples 24` to save slot time.
- Then: inspect views, fix defects, rebuild, per-revision copies, cache copy, fresh-open check, final r09 renders,
  docs, commit, primary review r03. No reviewer subagent is running.
- interior_layout.md now has the brief section 1.5 "Below grade (not modelled: sp_render ground constraint)" section.

## State 2026-12-07T17:55Z (supersedes "State" and "Paused" above)

- **Split research mode** (brief 1.7, joined 17:38Z). Research lead: Gemini Pro `2c73419b-d280-43c9-b352-95015faa4590`.
  Research files handed over at commit 260e9875: `research/second_pass/buildings/neil_armstrong_hall/*`, `sources/`,
  `reference_index.json`, and (they live in audit/ here) `coverage_matrix.md` + `discrepancy_checklist.md`. The modeler
  no longer edits them. RESEARCH REQUESTs 1-6 sent 17:50Z (east end/SE wing photo, bar opening schedules, storey heights,
  interior signature spaces, floor plans, materials). Send `neil_armstrong_hall FINISHED` to it with the DONE.
- Interior module edits since int2 (committed 260e9875, build pending): capsule darker/less metallic + smooth shading with
  sharp edges > 40 deg; "UNITED STATES" text and flag placed on the capsule shell by BVH ray cast (int2 marks were
  probably inside the bulging shell; the log line `capsule marks: ... chord point r X vs shell r Y` tests that);
  `reshape_fp()` rebuilds the first-pass box chairs/sofas/screens in place (names, materials, bbox kept).
- Running (queued 17:50Z, ~23 deep): ONE run_blender job = r09 build, then `tools/final_pass.py` with
  `--sets check,fresh,interior,plans,matched,views --res 1000 --samples 24` (timeout 8 h). `check` = 12 quick views
  (`r09/wip/cams_check.json` -> `r09/wip/check/`, WIP, never commit) to look at first; kill the job early if they show
  a defect. Asset on disk = int2 WIP build 148cd86c... (uncommitted; replaced by that build).
- New tools: `tools/final_pass.py` (one Blender session on the saved asset: fresh-open check, matched, interior, plans,
  13 official views; never saves) and `tools/sheets.py` (reference | before | after sheets from a pairs JSON).
- Next: check the build log (ARMS_INT_ERROR, window check 0, capsule/reshape lines) and the check PNGs; if a defect
  shows, kill, fix, and re-queue build + final_pass; else let it finish; r09 builder copies + cache copy; sheets;
  change_log r9 Interior subsection + final SHA; commit; primary review_r03 (include brief 10 rule 1 skill line).

## State 2026-12-07T19:45Z (supersedes the 17:55Z entry)

- Exterior r09 detail pass committed in 7b13c5a8 and 3b29271e (builder + interior + change_log). RESEARCH ANSWER 7
  (fdc62b65) applied: north brick run = 32 L3 windows on 33.09 modules with the 1.5-module n/W bay grid and three entry
  blades (k = 14.5, 16, 17.5); south brick run = 15 columns re-phased one module east (margins as the answer, in metres),
  1.5 m Sea Wolf pier at the curtain wall, the two columns over the dock share one grey-framed 2-bay assembly; south
  curtain-wall blades now cover ~6.25 of 7.25 bays. Interior north cuts/kinds follow (`NORTH_CUTS_W/E`, `NORTH_KINDS_E`,
  east stair wall 50.2 -> 51.0), north lobby x -4.41..4.90 with a lounge set per storey.
- `tools/facade_harness.py` (no Blender): 0 window/partition conflicts on all 9 faces (harness run ~19:35Z).
- `r09/sheet_pairs.json` fixed (dbwm_1/2, Kawneer hero, 2016_04, annotated 32/15-column research images); all
  reference paths exist (the r09/ render paths fill in when the job finishes).
- Job task-1613 (build + final_pass, all sets) still queued: position 4 of 28 at 19:40Z. It reads both builders at start.
  No builder edits until it has started and finished (or been killed for a defect).
- Deferred to r10 (Concerns): rear entrance has 4 door pairs (r2 reading of user photo 2) vs README row 185 "2-door-pair
  vestibule" -- check both user rear photos first; east-tip ENE curtain-wall wrap; inner roof penthouse; W3 terrace;
  sloped cap soffit.

## State 2026-12-07T22:31Z (supersedes the 19:45Z entry)

- task-1613 was cancelled at 19:51Z before it got a slot, and the server restarted at 22:10Z. The coordinator committed the
  uncommitted interior WIP as 8ff38059, including `neil_armstrong_hall.blend` (an unreviewed int2 build, not a revision)
  and `r09/wip/`.
- The same job was re-queued as task-1975 at 22:29Z and got a slot at once (Blender log
  `.git/next30/logs/blender_neil_armstrong_hall_20261207_172907_38520.log`). The builders equal 3b29271e (checked with
  git diff before the launch). It builds and saves the asset, then `final_pass.py` renders the sets
  check, fresh, interior, plans, matched and views (1000 px, 24 samples).
- If it is lost again, re-run the same command (see the task-1613 command in the 19:45Z entry's job; the sets and
  arguments are unchanged). Then: verify the log and check views, copy the builders to `*_r09.py` from 3b29271e, build
  the comparison sheets (`tools/sheets.py r09/sheet_pairs.json r09/comparisons`), update the docs, commit, and start the
  primary review_r03.
