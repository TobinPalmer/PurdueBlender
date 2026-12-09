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

## State 2026-12-07T23:40Z (supersedes the 22:31Z entry)

- task-1975 (r09 build + final_pass) built the asset: SHA-256 98cdcb520153ca09ddbf7d3d1cf1ac5848e89022a260a666ef736f4ff2b7c543,
  1,294,885 bytes; `r09/fresh_open_r09.json` written; at 23:30Z the interior set had 9/13 views, then plans, matched,
  views. Backup copy: `cache/neil_armstrong_hall/assets/r09_98cdcb520153.blend`.
- `*_r09.py` builder copies (from 3b29271e, INTERIOR_MODULE -> `_r09`) exist in the working copy, not committed yet.
- The working builders now hold r10 WIP (ARMS 1010 rebuilt as the 150-seat tiered hall; all dimensions estimates).
  Do NOT commit them as r09.
- r10 job queued at 23:37Z as task-2196 (position 29 of 29). It builds on the cache copy
  `cache/neil_armstrong_hall/assets/r10_cand.blend` (copied from the r09 asset), never on the asset, and runs
  `modular/buildings/build_neil_armstrong_hall_second_pass_r10.py` + `..._interior_r10.py`. These are frozen copies made
  by `cache/neil_armstrong_hall/scratch/mk_release.py r10 <tag>` (atomic replace; the interior copy prints
  "ARMS_INT release <tag>" in the Blender log). Blender reads them when the job starts, so they can be refreshed until
  then. Release r10 a = working interior sha12 5d389fc5a5be (23:37Z). Cameras: `r10/cams_*.json`, `r10/wip/cams_check.json`
  (new arms1010 camera on the cross aisle, new arms1010_stage view).
- If task-2196 is lost: re-run the same run_blender command on a fresh Copy-Item of the r09 asset to r10_cand.blend.

## State 2026-12-07T23:50Z (r09 bounds defect; release r10 b)
- r09 interior set done (13 views, 2813 s); plans/matched/views still running in task-1975.
- Found (express inspects on the r09 cache copy, scratch `inspect_rawbounds.py`, `inspect_strays.py`): the hidden r8 strays
  `ARMS_Apollo_Service_Module` / `ARMS_Apollo_Engine_Nozzle` are viewport-disabled, so they are not in the depsgraph and
  their matrix_world reads (0,0,0) after a fresh open, although matrix_basis is (-35.5,-5.8,8.35)/(…,6.65). sp_render
  world_bounds therefore sees the service module mesh at the origin down to z -1.40 and puts SP_Ground at -1.42: the
  r09 official views show the building ~1.3 m above the harness ground. Also `ARMS_SP_Int_Lobby_whitepanel` (NW lobby
  feature-stair stringer foot) reached z -0.25.
- Fix in the working interior module (r10 WIP): `bake_pose()` bakes the strays' pose into their meshes after the
  capsule placement (undo-able via `sp_baked`, identity transform left); straight_stair's first-flight stringer foot
  stops at z0 - 0.05. Expected r10 bounds min z -0.10 (SW wing plinth) -> ground -0.12. Verify in r10 fresh_open and
  views/inspection.json.
- Release refreshed: `RELEASE = "r10 b src 0b976b45c978 2026-12-07T18:47:51-0500"`, interior_r10 sha256 175fed54…,
  104,614 bytes; exterior_r10 unchanged (c8ffcbdd…). task-2196 still queued (position 27 of 27).

## 2026-12-08 00:06Z - r10 release "c"
- Released the NW doors-bay edit (2 door pairs + Sea Wolf pier, canopy u 3.0-9.4; an estimate from 2016_01 / purdue_bep_2026_arms_nw) into the r10 copies: `mk_release.py r10 c`.
  - ext_src f314664280c8 -> `build_neil_armstrong_hall_second_pass_r10.py` sha256 69b7030b1f1e...
  - int_src 0b976b45c978 -> `build_neil_armstrong_hall_interior_r10.py` sha256 513ac07d1908... (RELEASE "r10 c ...")
- Static checks: py_compile OK, undef_check 0 problems on both builders; facade harness 0 conflicts on all 9 faces (same opening counts as r09).
- task-1975 (r09) is in the plans stage; task-2196 (r10) is queued at position 27 of 28.

## 2026-12-08 01:35Z - r09 superseded; r10 release "d" (RESEARCH ANSWER 8)
- r09 is closed as an incomplete, unreviewed revision: asset 98cdcb52...c543 (committed 7515f36b) with fresh_open, the
  interior set (13), plans (4) and a partial matched set (11 views); the views set never ran because the 00:53Z server
  restart killed task-1975. Not re-run: r10 supersedes it.
- r10 job = task-2566 (queued 01:02Z; position 2 of 13 at 01:31Z). It builds on `cache/.../assets/r10_cand.blend` with the
  `_r10.py` copies, then `final_pass.py` sets check,fresh,interior,plans,matched,views into `audit/.../second_pass/r10`.
- Release `mk_release.py r10 d` at 01:31Z: ext_src bf05c9e20c35 -> `_second_pass_r10.py` sha256 29bda9b3...,
  int_src c694b4bf1af3 -> `_interior_r10.py` sha256 e89631b1... (RELEASE "r10 d ...").
- r10 d adds RESEARCH ANSWER 8 (east end + roof; estimates): SE face = 7 window bays (pitch 3.214) + blank brick +
  limestone strip to a 2.2 m door bay (2 glass doors, canopy, CW above, pier) at u 26.55; full-height curtain wall from
  there to the east point, wrapping 6.2 m onto the NE face (no caps on the panes at the point); NE east doors removed;
  east tower (SE face u > 26.55, south of the bar line) open to the east lobby inside, tower floors L2 (se_L2), L3
  (tw_L3), ceiling deck_tw; main-bar top: long low penthouse (x -56.2..43.35, top 21.53) with 5 louvre banks in its
  north wall, 2 units; open roof court east of x 43.35 down to the 16.7 roof, with a plant skid, 2 fans, a cabinet
  and 7 white trusses; r09 placeholder roof unit removed. Interior: SW-side corridor v 5.5-7.25, SE-face rooms cut at
  7.3/12.86/19.29/22.5/26.4, SE corner room wall removed.
- Patch scripts: `cache/.../scratch/patch_a8a.py`, `patch_a8b.py` (pre-patch copy `build_ext_pre_a8.py`).
- Static checks (01:30Z): py_compile OK and undef_check 0 problems on both builders; facade harness 0 conflicts on all 9
  faces (se_se 17 openings = 14 windows + door + 2 CW; ne 9 = CW + 8 windows); stub run of build_inner_roof z
  16.70..21.58 (< 21.6), build_wing x max 83.114; penthouse NW corner sits where the band top is 20.65 (< lid 21.38).
- After task-2566: check EXIT/SHA/size, `ARMS_INT release r10 d`, no ARMS_INT_ERROR / ARMS_EXT_SOFT_ERROR, window
  check, min z (expect -0.10), object count, bounds; look at the east end, roof court and tower interior renders; copy the
  asset to `modular/buildings/neil_armstrong_hall.blend`; commit; start the primary review (review_r03).

## 2026-12-08 02:45Z - r10 built; renders re-queued after the 02:16Z restart
- task-2566 built r10 before the restart killed it: `cache/neil_armstrong_hall/assets/r10_cand.blend`, SHA-256
  796b4dce86dae5cf57ca5f3d4c3d8aa920c7833e6a00f801c5acd2a6f576453f, 1,393,556 bytes. Its Blender log
  (`.git/next30/logs/blender_neil_armstrong_hall_20261207_200210_38700.log`) shows `ARMS_INT release r10 d src c694b4bf1af3`,
  window check 0 slab/ceiling crossings, `ARMS_SP_DONE 1802`, and no ARMS_INT_ERROR / ARMS_EXT_SOFT_ERROR lines.
- Finished in that job: check set (6 views, `r10/wip/check/`, settings record complete) and fresh-open
  (`r10/fresh_open_r10.json`: 1802 objects, root identity, no libraries/external images/unassigned materials; world
  z -0.10..22.911, so the stray-bake fix holds). The interior set got 5/16 views and no settings record, so it is re-run whole.
- `interior_render.py` now rewrites `interior_render_settings.json` after every camera (`run_complete` false until the end),
  and `final_pass.py` passes `--ionly/--monly/--ponly` to the interior/matched/plans sets, so a killed job can resume.
- Re-queued 02:40Z (queue position 24 of 24): task-2819 = final_pass plans,interior; task-2820 = final_pass matched,views
  (both on r10_cand.blend, --res 1000 --samples 24). If they are lost: re-run the same commands; use --ionly/--monly with the
  views that are missing from the settings record.
- Footprint note for the review/handoff: the west wing's north end lies about 11-14 m west of the ortho/LiDAR outline because
  of the user's r5 widening (change_log r6), and the SE wing west junction is at x 40.5 versus about 31.5 on the ortho
  (dossier README, south brick run). Both are user decisions; they stay as they are and go into TODO_handoff as human-review items.

## Paused 2026-12-08T03:20Z (coordinator pause; user paused all agents)
- Stopped while the two r10 render jobs were still queued (task-2819 at position 19 of 30, task-2820 at 20 of 30). Both were
  killed before they got a slot, so nothing rendered and no output is partial. No Blender process of this building is running.
- State: r10 built and saved in the cache only (`cache/neil_armstrong_hall/assets/r10_cand.blend`, SHA-256
  796b4dce86dae5cf57ca5f3d4c3d8aa920c7833e6a00f801c5acd2a6f576453f, 1,393,556 bytes). Done for r10: check set
  (`r10/wip/check/`, 6 views) and fresh-open (`r10/fresh_open_r10.json`). The 5 old interior PNGs in `r10/interior/` have
  no settings record, so the interior set is re-run whole. `modular/buildings/neil_armstrong_hall.blend` still holds r09.
- Re-queue first (run from the working copy; `$C` = the r10_cand.blend path above, `$R` = absolute path of
  `audit/neil_armstrong_hall/second_pass/r10`, `$F` = absolute path of `audit/neil_armstrong_hall/second_pass/tools/final_pass.py`):
  1. `python audit/second_pass_rossen_next30/tools/run_blender.py --building neil_armstrong_hall --timeout 28800 --wait 54000 --tail 120 -- "$C" --python "$F" -- "$C" "$R" --sets plans,interior --res 1000 --samples 24`
  2. the same command with `--sets matched,views`
  Afterwards check that the SHA of r10_cand.blend is still 796b4dce...
- Then: review the renders (east end, SE door bay, roof court, tower_lobby, se_wing_lab, sections); build the comparison
  sheets (`tools/sheets.py r10/sheet_pairs.json r10/comparisons`); make the r10 plan_L1 footprint overlays
  (`cache/.../scratch/overlay_ortho.py`, `overlay_ndhm.py`); Copy-Item the candidate to the asset path and verify its SHA;
  update change_log, status and HANDOFF; commit; start the primary review. The prompt is ready:
  `cache/.../scratch/reviewer_prompt_r10.md` (review folder **review_r10**, per brief section 7; confirmation folder review_r10_confirm).
- No reviewer subagent is running, no research request is pending (the next request number is 9), and no timers are set.

## Placement audit finding (coordinator, 2026-12-08) - fix in the next revision
Read-only placement audit (cache\_placement_audit\report.md, overlay cache\_placement_audit\overlays\r018_neil_armstrong_hall.jpg) rated this asset **misplaced** (centroid 8.86 m, rot 1.57 deg, IoU 0.722 vs Purdue GIS FID 399 ARMS). The marker is correct: do NOT move it (placement is Tobin-only anyway).
The problem is asset geometry in build_neil_armstrong_hall_second_pass.py: the curved SW wing and NW red roof point overshoot ~12.8 m west (X_min -202.81 m vs GIS -189.97 m) across the Stadium Mall promenade (check W_W = W_W0 - U_DIAG * 10.9 and SW_SAG = 4.0). Also below-grade geometry reaches z_min -1.40 m; raise it. Verify the footprint against the GIS polygon after fixing.


## State 2026-12-09 (supersedes all sections above; second-pass builder turn 1)

- **r11 is built, fully rendered and committed** as `modular/buildings/neil_armstrong_hall.blend`, SHA-256
  `3a6e87d65e17930275d440a61fa9d1482efd01fd4bb5ddb350dfb8717f9033fc` (1,410,093 bytes, Blender 5.2.3 LTS).
  The previous asset (r09) was also saved by 5.2.3, so no 5.3 asset was overwritten. Cache copy:
  `cache/neil_armstrong_hall/assets/r11_3a6e87d65e17.blend`.
- Release "r11 b": `build_neil_armstrong_hall_second_pass_r11.py` + `build_neil_armstrong_hall_interior_r11.py`.
  The working builders (no suffix) match it except for the release tag.
- Renders: `r11/` (interior 16, plans 4, matched 17, views 13, comparisons 39, `render_meta.json`,
  `fresh_open_r11.json`). `r11/wip/check` is WIP and is not committed.
- r10 is closed (built in the cache, never fully rendered or reviewed). Its partial interior PNGs were moved to
  `cache/neil_armstrong_hall/r10_partial_interior/`.
- Next review folder: **review_r11**. The 3-review cap applies: review_r09 (Tobin's independent review) was the first
  review of this run, so review_r11 is the second.
- **USER-CONFIRMED FACT (2026-12-09):** the red sloped band surfaces are flat and smooth, with no ridges, seams or
  tile/brick courses. Evidence: the Esri World Imagery aerial plus the user's confirmation. r11 removed the brick-joint
  texture. Never add panel seams back.
- **Footprint (TODO_handoff, human-review item):** the main asset keeps the user's r3-r8 west wing (45-degree west
  wall, curved top floor with a 4 m bow), as agreed with the coordinator. The placement audit gap against GIS FID 399
  (IoU about 0.72, centroid offset about 8.9 m) is therefore a known, deliberate deviation for the user to decide on.
- **GIS variant (comparison only, not reviewed):** `variants/r11_gis_west_wall/`. It has the variant blend, the
  generated builder and patch, a fresh-open check, matched renders, footprint metrics and an overlay against
  GIS/ortho, side-by-side sheets, and a README with promotion steps. It was committed separately. Do not promote it
  without a coordinator or user decision.
- Open items for r12: the rear entrance's angled vestibule (review_r09); a possible stray thin white post beside the
  SW entrance pier (`r11/matched/close_SW_wing_curve.png`); anything review_r11 finds.
