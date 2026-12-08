# MSEE second pass (Rossen next30): handoff

- Building: Materials Science and Electrical Engineering (MSEE), id `materials_science_and_electrical_engineering_msee`, README second-pass rank 12. Mode **exterior_and_interior** (brief 1.5; reviewers get "Review mode: exterior and interior").
- Agent conversation: `6176010b-89b2-4773-ad59-77df84da53b4`; coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
- Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (authority). Scene name in the file is `Scene` (the launch prompt's `Building_...` scene name does not exist).
- Base asset (first pass R6, graded 8.2): SHA-256 `c43c7459528fc5858842823ca3d45ecc518413f1bf4acff0b197bb48586e8701`, 524,054 bytes, 1,203 objects, **no AssetRoot**; exact copy `cache/<id>/assets/r00_baseline_c43c7459528f.blend`.

## PAUSED 2026-12-08T03:19Z (user paused all agents; coordinator request 03:17Z)

- **Installed files: r03.** The asset is SHA 647e434b and the builder is SHA 517c85f9; both are unchanged and committed.
- **r03 primary review:** reviewer `9dbd51e5-fc32-4d6c-aec7-308915689325` (folder `review_r03`) was told to pause at 03:17Z. Its Blender job was already rendering in slot_3 (since 02:33Z) and was allowed to finish. Its partial files (`reopen_check.json`, `viewpoint_coverage.json`, `comparisons/`) are left uncommitted until result.json exists.
  - On resume: send it a resume message. It keeps its context and must re-run any Blender job that was killed.
- **r04 official job (chain2): killed while queued** (position 24 of 30, before it started). Ticket and wrapper are gone; nothing was built or rendered, and SP/r04 does not exist yet.
  - **Re-queue first on resume:** `python <cache>/r04/chain2.py` as a background command. It reads `r04/official_cfg.json` and builder_r04.py (SHA ea0fa09f, patches A-D) at job start.
- **RESEARCH REQUEST 10:** first sent ~02:30Z, resent 03:15Z, and RR-PENDING sent to the coordinator both times. Still no answer.
  - On resume: if there is still no answer, that counts as the second miss. Tell the coordinator, and keep the column (3.71, -5.92) and the guard at 1.11..1.33 as documented estimates.
- **Timers:** none left; the 45-min research check (task-3407) was cancelled.

## State (2026-12-08 ~02:55Z, r03 under review; r04 official job queued, built to the cache)

- r04 cache test1 (builder e816dca6 = r03 + patches A/B, RA9) finished at 02:33Z with rc 0: 36,741 faces, z_min -0.02, warnings []; 10 views are in `cache/<id>/r04/test1/views`. It showed two problems:
  - dark stripes on the Brown wall, caused by the core cross-wall end faces being coplanar with its blue-grey face. Patch C starts those walls at X'' 7.37.
  - the 1S04 guard sat at |X''| 1.33..1.55. Patch D moves it to 1.11..1.33 per RA9, and also makes the passage SE-end face cream.
  - The builder after C/D is `cache/<id>/r04/work/builder_r04.py`, SHA ea0fa09f. Mock run OK.
- r04 OFFICIAL job queued at 02:43Z: `python cache/<id>/r04/chain2.py` (wrapper pid 39200; log `cache/<id>/r04/chain2.log`). It is ONE main-lane job:
  1. `r04/work/official_job.py` reads `r04/official_cfg.json` AT JOB START. Builder patches made while the ticket waits are therefore included. Patch a copy, test it, then replace builder_r04.py in one step.
  2. It snapshots the builder to `r04/official/builder_used.py` (SHA in `r04/official/provenance.json`) and builds from the r00 base to `cache/<id>/assets/r04_official.blend`.
  3. The stock sp_render renders that file into SP/r04, then msee_views renders the cfg views into SP/r04/views.
  4. After the job: SHA checks, a cache copy `r04_<sha12>.blend`, and a fresh-open check on that copy (express lane).
  - **The installed builder and asset are not touched.** Install them by hand only after the r03 review result is in: copy `builder_used.py` to the installed builder (shutil.copyfile) and the cache asset to `modular/buildings/<id>.blend`, check the SHA, then re-run fresh_open on the installed path.
  - inspection.json from this job will show the cache path, with the same SHA.
- r02 -> r03 before/after pairs are in `r03/comparisons/` (i_brown, i_cafe, eye_north end-wall crop). The change_log r03 "Before/after proof" section is filled in.
- RESEARCH REQUEST 10 (sent 02:30Z) is pending: the RA9 camera vs the SW spine column (3.71, -5.92) and the guard end. RR-PENDING was sent to the coordinator. 45-min check at ~03:15Z.
- If interrupted: re-run `python cache/<id>/r04/chain2.py`; re-send the resume note to the r03 reviewer (9dbd51e5) if result.json is missing.

## State (2026-12-08 ~02:30Z, r03 under review; r04 cache test running)

- The ~02:15Z server restart killed the r03 chain1 job after the full official set (13/13) and 7 msee_views (i_brown, m_ECE2019_BROWN with the old camera, i_brown_r03, i_starbucks, i_recess, i_passage, i_cafe); committed in b2323d46. The other r03 views are not rendered (low priority; the r04 test views replace them). Cache copy `cache/<id>/assets/r03_647e434bb1de.blend` made by hand (SHA checked).
- r03 primary review: reviewer conversation `9dbd51e5-fc32-4d6c-aec7-308915689325`, folder `review_r03` (prompt `cache/<id>/r03/review_prompts/review_r03_primary.md`). It was stopped by the restart and resumed by message at 02:18Z. Do not change the installed asset or builder until its result.json is written.
- RESEARCH ANSWER 9 arrived (research commit 4ecddcc9): Brown wall wainscot 0-1.00, band 4.85-5.30, 5.30 spine ceiling across the crossing / atrium spine, 3.79 soffit SW of Y' -10.2, NE passage lay-in at 4.85, lettering cap 0.354 / baseline 3.78 / run 4.29, calibrated ECE2019_BROWN camera, round tube rail on the 1S04 guard. msee_views.py m_ECE2019_BROWN now uses that camera.
- r04 work copy `cache/<id>/r04/work/builder_r04.py` = r03 + `patch_r04a.py` + `patch_r04b.py` (RA9; see R04_LOG in the builder). Mock dry run: 36,741 faces, z_min -0.02, no undefined materials, warnings [].
- r04 cache test (does not touch the installed files): `cache/<id>/r04/chain_r04t.py test1 <views>` = one main-lane job (cache_build.py opens the r00 base and builds to `cache/<id>/assets/r04_test1.blend`, then msee_views 700 px into `cache/<id>/r04/test1/views`). Log `cache/<id>/r04/test1/chain.log`. Matched-view tool: `cache/<id>/r04/work/pair.py`.
- If interrupted: re-run the test with the same command; re-send the resume note to the r03 reviewer if result.json is missing.

## State (2026-12-08 ~01:50Z, r03 built; primary review next)

- r03 built at 01:31Z in slot 4 (job task-2938, wrapper ticket 7568): SHA-256 `647e434bb1de4d32979ff3855f3205c49acc62e0d0743999ec196cd712f92a05`, 1,794,296 bytes. The builder log `out_sha256` matches the file; z_min -0.02, warnings [], 36,422 faces, 690 objects, 88 core-stair risers.
- Fresh-open check passed on that SHA (express lane, 01:38Z): `r03/fresh_open_check.json`.
- The same job renders the stock sp_render official set (`r03/*.png`), then msee_views in the priority ORDER into `r03/views/` (1000 px, 12/16 samples). After it ends, chain1 makes the cache copy `cache/<id>/assets/r03_647e434bb1de.blend` and contact sheets; its fresh-open step is skipped because the check is newer than the builder log.
- Primary review of r03: folder `review_r03`; the filled prompt is made by `cache/<id>/r03/work/mkprompt.py` from `review_prompt_template.md`.
- RESEARCH REQUEST 9 (Brown wall heights) is still open. The r03 build started before an answer, so any change goes into r04.
- If interrupted: re-run `cache/<id>/r03/chain1.py` (reuses the r03 build, skips finished views).

## State (2026-12-08 ~01:15Z, r03 queued)

- The 00:53Z server restart killed chain4 after 21 of the r02 views. The r02 build is complete: 22ac1274, committed in dc06a978, with the official set and the fresh-open check. The extra views (`r02/views/`) are committed as they stand.
- r02 is not being reviewed. r03 (research answers RA4-RA8) replaced it before a review slot was free. The r02 renders stay as the "before" set for before/after pairs.
- `cache/<id>/r03/chain1.py` installed the r03 builder at 00:59Z (SHA-256 `517c85f9d168d2f85fe8d446557422d855396a59816cb35f0ad37cb032366ffc`).
  - Work copy: `cache/<id>/r03/work/builder_r03.py`, made by the patch scripts `patch_a.py` / `patch_b.py`.
  - Mock dry run (`mock_r03.json`): faces 36422, z_min -0.02, warnings [].
- Queued as task-2938: one main-lane job, timeout 18000 s.
  - Inside Blender: ensure build from the r00 base -> stock sp_render official set -> msee_views in the priority ORDER, plus `r03/views/extra_views.txt`.
  - Afterwards: cache copy, fresh-open check (express lane), contact sheets.
  - Log: `cache/<id>/r03/chain1.log`.
- msee_views.py changes:
  - New r03 views: i_brown_r03, i_starbucks, i_recess, i_passage, i_core_2F, i_jog_3F, c_core_stair.
  - m_ECE2019_BROWN refit (estimate; `cache/<id>/r03/work/solve_brown_cam.py`).
  - `extra_views.txt` lets a queued job pick up views added later.
- RESEARCH REQUEST 9 sent 01:10Z, with a 45-minute timer. Topic: Brown wall ceiling and band height. The camera fit implies about 4.6-4.8 m to the band top; the model has 3.60.
- If interrupted: re-run `chain1.py`. It re-installs the builder only if the SHA differs, ensure reuses a valid r03 build, and views already done are skipped.

## State (2026-12-07 ~22:50Z, r02c builder installed, r02 queued)

- Installed builder = r02c (SHA-256 `723990109D37110BC6A9589A61C04C3B7C65B8CCEAA0BF1A116C84DBB321AD3C`, 130,357 bytes, LastWriteTime 22:44:58Z): r02b + Rice studio beam ceiling, cone pendants, perimeter downlights, square column, rolling boards, NW-wall displays, ring_light 2.5 (change_log "r02c additions"). Work copy `cache/<id>/r02/work/builder_r02c.py`, patch `patch_r02c.py`.
- Queue tickets: chain1 = wrapper ticket 30060 (task-2493), chain4 = ticket 16984 (task-2499). Both run the builder installed when their slot starts, so they build r02c. Do not edit the installed builder until chain1/chain4 have built and verified; r03 work goes to `cache/<id>/r03/work/`.
- RESEARCH REQUEST 6 (1F SE of atrium, alcoves/bridge doors, chandeliers, Starbucks, Rice ceiling) sent ~22:33Z; no answer yet.

## State (2026-12-07 ~22:35Z, r02 re-queued after the 22:10Z server restart)

- The 19:51Z cancel and the 22:10Z restart stopped chain1/chain4 before they got a slot; nothing of r02 was built or rendered. The coordinator committed my WIP (0bfbb252). No per-building branch any more: the coordinator pushes committed work to master (brief 3).
- Research answers RA1-RA3 (research commit 0fd6271a) are applied in the builder installed at 22:30Z (change_log "Additions after research answers RA1-RA3"): brick NE portal with stone copings and a 4-facet bow; NE 1F wing pattern; 8-bay end walls with bridge door pairs and central alcoves; corridors end at the alcoves; crimson ribbed penthouses with white stacks; three atrium ring chandeliers. Work copy and mock harness: `cache/<id>/r02/work/` (`builder_r02b.py`, `mock_build.py`, `mock_r02c.json`; `fit_cam.py` for the WANG cameras).
- Queued (main lane, 2 tickets, no guard jobs; brief 4):
  1. task-2493 `cache/<id>/r02/chain1.py`: build (via `tools/msee_ensure_build.py`, lock `cache/<id>/build.lock`) + 21 inspection views (ONLY_A, 1000 px, 16/24 samples) to `r02/views/`, then cache copy, fresh-open (express) and `cache/<id>/r02/contact_A.jpg`. Log `cache/<id>/r02/chain1.log`.
  2. task-2499 `cache/<id>/r02/chain4.py`: ensure build (reuses chain1's valid build) -> stock `sp_render.py` official set to `r02/` (1100 px, 24 samples) -> all remaining views (skips views already rendered for this SHA). Log `cache/<id>/r02/chain4.log`.
- If chain1's views show a defect: kill chain4 if it has not started, fix the builder (any builder edit forces a rebuild), re-queue.
- Deferred to r03: 1F layout SE of the atrium (E1 stair block with the Brown lettering, Starbucks on the NE side, NE passage, column at 7.7/5.4); Rice studio details (radial black beams with LED strips, white cone pendants).
- Finish note (brief 11 step 4, accepted only): `finished_buildings/<id>/` gallery copied byte-for-byte from the final SHA's review renders; interior images must be PNG renders of that SHA.

## State (2026-12-07 ~18:15Z, r02 build running)

- Resumed 15:41Z after the laptop restart. Since 17:16Z brief 1.8 applies (think-like-claude proof rules; `final_report.md` in skill section 10 format before the final commit). Since 17:37Z brief 1.7 **Split research mode**: research lead `f09f9720-cbd0-4b52-9ea3-d41359eaf0cb` (Gemini Pro) owns `research/second_pass/buildings/<id>/`, `second_pass/sources/` and `second_pass/reference_index.json`. I do not edit those, do no primary web research, and commit with `git_sync --paths` only. Handover sent (E1-E6, RQ1-4); lead replied RESEARCH READY dd18738a (8 gaps; top gap = NE facade/portal photo coverage). No RESEARCH ANSWER yet.
- r02 builder (commit 19478c68) = the Paused entry below + C1/C2 + roof equipment (1d575703) + 1F plan (E1) items: NE convex centre glazing `ne_bow()` (no centre doors), 4 corner vestibules (NE inner door line Y' 14.1, SW -13.6), stair 1S04 guard and a closed well at grade (DN-only stair; below grade not modelled), 4 spine columns r 0.45 at (+-3.71, 5.37 / -5.92), atrium up-stair removed, gallery balustrade along -CY, plinth from GRADE-0.02 (test build 4 had z_min -0.15 from the plinth), Brown lettering centre Y' -10.0.
- Running (task-2125, queued 18:09Z): `cache/<id>/r02/chain1.py`: one main-queue slot for build + inspection views A through `tools/msee_build_views.py` (builder, then msee_views on the saved file; exits 3 before rendering on below-grade geometry), then cache copy `assets/r02_<sha12>.blend`, fresh-open (express lane) to `r02/fresh_open_check.json`, contact sheet `cache/<id>/r02/contact_A.jpg`. Log: `cache/<id>/r02/chain1.log` (UTF-8).
- Also queued (main lane, FIFO behind chain1): task-2152 `cache/<id>/r02/chain2.py` (official stock `scripts/second_pass/sp_render.py` set to `r02/`, `--res 1100 --samples 24 --collection Asset_<id>`, behind the file-only guard `tools/msee_wait_build.py`); ~18:25Z task-2233 / task-2243 `cache/<id>/r02/chain3.py main B1|B2 <views>` (views B: 14 matched/elevation/close-up views and 12 cutaway/plan/interior views, same guard, logs `cache/<id>/r02/chain3_B1.log` / `chain3_B2.log`). If views A show a defect that needs a rebuild: kill B1/B2 if they have not started, fix, re-run chain1, and re-render the official set and views B for the new SHA (discard stale PNG/JPG).
- `tools/r02_records.py ["blocker" ...]` writes `r02/render_meta.json` (run records parsed from the chain logs), `status.json` (phase in_review, r02) and `pending_shell.md`; it refuses to run if the asset SHA differs from the builder log.
- ~18:27Z RESEARCH REQUEST 5 to the research lead: update `interior_layout.md` to the r02 builder (NE bow, vestibules 1H04-1H07, stair 1S04 guard, columns, up-stair removed, cafe conflict with the E1 egress stair). 45-min timer set.
- Next: verify (builder_log z_min/warnings/stats, fresh-open, views A), then the official stock sp_render set + views B, compare_sheets r02 --prev r01, change_log r02, status, commit, primary reviewer `review_r02`.
- If interrupted: the asset on disk is r01 (SHA 3dbb22bf...) or a new r02 build; compare `r02/builder_log.json` `out_sha256` with the file. Re-running chain1 is safe (it rebuilds from the r00 cache copy).

## Paused 2026-12-07T15:09Z (resolved; resumed 15:41Z)

- Where I stopped: r02 builder WIP. Committed with this pause (after 82d9b5d): builder edit A, the **below-grade removal** per brief 1.5 (2ef0d01). It removes the SB/B slabs, walls, ceilings, switchbacks and build_sb, adds `GRADE = 0.0`, makes the 1F floor a 20 mm plate out to the wall faces (expected asset z_min -0.02), clamps the stair stringers and flights to GRADE, starts the elevator shaft divider at 1F, and logs `z_min` + `lowest_objects` + a warning in main(). Also builder edit B: constants LOBBY_CEIL / CAFE_SF / CAFE_Y / CAFE_XS / CAFE_XP; 1F cafe moved to SW 7.42-14.84 and lobby NE -7.42..7.42; 2F NE svc/office1/svc; 'svc' zone branch; lobby side walls reach LOBBY_CEIL; cafe storefront uses CAFE_SF.
- Not yet written:
  - C1: special_zone 'rice' (plum band, brushed-metal title-case lettering size 0.46 centred X'' 22.26 with the wood double door to its NW/left, 6x4 tables, tablet chairs) and 'cafe' (SW: CAFE_Y partition + passage wall at CAFE_XP, glass front at CAFE_XS, counters, pendants via MB.cyl, conference room).
  - C2: 'lobby' (full-width glazed vestibule at IN_Y-2.4 with offset door pairs, transom to LOBBY_CEIL, stone wainscot); build_ceilings (lobby ceiling at LOBBY_CEIL + bulkhead at Y'=CW, Rice downlights instead of troffers); build_atrium SE wall (one-storey blue-grey feature box to 3.30 under a stone_beige band 3.30-3.75, cafe alcove opening Y' -5.525..-1.4, lettering 'Max W. Brown Atrium' 0.55).
  - msee_views.py: drop p_SB/p_B/i_sb/i_lecture_*/c_cross_lecture; add i_brown, i_lobby_axis; move i_cafe/i_lobby/x_ne_entrance.
- Partial outputs: none. No Blender job and no reviewer were running. The asset on disk is still **r01** (SHA 3dbb22bf..., old below-grade levels); r02 is not built.
- Re-run first after resume: write C1/C2 and the view edits, then the quick test build from `cache/<id>/assets/r00_baseline_c43c7459528f.blend` -> `cache/<id>/test_r02/r02_test4.blend` (log4.json); check z_min >= -0.021; low-res views; and the official `scripts/second_pass/sp_render.py` on the test copy (absolute out dir) to confirm there is no plinth. Then docs (interior_layout "Below grade (not modelled: sp_render ground constraint)") and the official r02 build, renders and review.
- Reviewer to resume: none (the r01 reviewer 32a5913e is finished and committed).

## State (2026-12-07 ~12:16Z)

- Commits: ... b462dcd r01 asset+builder+docs; d9f4fc3 r01 renders/comparisons/status; d6a0657 r02 builder WIP; next commit = review_r01 + status + r02 builder WIP 2.
- **r01 primary review DONE** (conversation `32a5913e-257f-457d-80fe-015287fda84a`, crashed once with an internal 500 and was resumed): exterior **8.70** (2.45/2.30/1.85/1.20/0.90), interior **8.90** (2.90/2.75/1.60/1.65), not accepted; gate **reference_coverage FAIL** (no photos of the NE face and the SE/NW end walls), all other gates pass. Phase **fixing** toward r02.
- r01 findings to fix in r02: NE/end-wall photo evidence (gate); brick warmer/darker red-brown; roof tile muted red-brown; PH1 trim to Y' -3.0..+6.5; more NW roof units; SW 1F lintels re-check; Rice lettering (title case, brushed metal, 0.3-0.4 m caps, centred on band facing table rows, wood double door to its left) + plum band + grey/blue chairs + maroon tablet chairs + downlights; Brown atrium lettering (title case 0.4 m caps, brushed metal, one-storey light blue-grey wall under a beige stone band/soffit at ~3.3-3.8 m) with the cafe glass storefront adjoining its left/NE end; corridors (glossy VCT, linear fixtures, wood doors with narrow vision panels in steel frames, brighter); B012 tiers to the rear wall; SB clear height ~4.5-5 m.
- Test build 2 (`cache/<id>/test_r02/`, task started 11:34Z): build OK (1021 objects, 54 materials); views x_arch_detail, x_sw_upper_glazing, i_rice_band, i_lobby -> `test_r02/views2/contact_test2.jpg` (checks emit_strength dimming through glass and the screen_dir/screen_slide materials).
- Helper: `tools/grep_src.py <file> <terms...>` prints numbered matching lines (use instead of reading the whole builder).
- r02 WIP in the builder (cache test build `cache/<id>/test_r02/` pending): near-mirror glazing (refl 0.16-0.85), deeper brick/tile colours, white fanlight bars, corridor troffers at bay lines, white door frames + honey-wood leaves (every other bay closed, vision lite), framed posters, atrium wall blue-grey + lettering 0.42, Rice raspberry band with lettering, lobby directory/lounges/cafe table, SB footprint X'' -14.2..22.26, and the **B012 lecture hall rebuilt from the registrar seating chart** (96 fixed tablet-arm seats, rows A-J, 6+5 blocks with middle aisle, 9 left-handed aisle seats A6-G6/H5/I5, 10 tiers of 0.15 m, pit 1.35 m below the corridor, rear corridor door, front entry stair 8 risers, support/AV room behind partition at Y' -11.975, 7.32 m whiteboard + 6.7 m screen, lectern). Evidence: `REGISTRAR_B012` entry in `tools/reference_index_additions.py` (chart PNG cache-only: `cache/<id>/sources/registrar/room_msee_b012_img0.png`). New views `i_lecture_B`, `i_lecture_front` in `tools/msee_views.py`.
- Docs NOT yet updated for r02 (update at the r02 build): interior_layout.md (SB extent, lecture hall per B012, corridor doors/posters, lobby, atrium colour, Rice band, troffer 2.0, known-gap #2 now verified), change_log r02, coverage/discrepancy.
- r01 renders complete: official 13 views in `r01/` (sp_render_grade --ground-z 0), 36 extra views in `r01/views/`, contact sheets, comparisons (`r01/comparisons/`, cache-only in `cache/<id>/r01_comparisons_cacheonly/`), `r01/render_meta.json`. The r01 review is finished, so r02 may now be built to the official asset path (keep the r01 cache copy).
- r01 asset: SHA-256 `3dbb22bfffbe5df20a0d5fa910c4665de3c7eacad38e7b19ec80e8cfb33c4aa6`, 1,462,969 bytes, 917 objects, 48 materials, 31,613 faces, 889 furniture instances of 12 library meshes; cache copy `cache/<id>/assets/r01_3dbb22bfffbe.blend`; fresh-open PASS (`r01/fresh_open_check.json`), builder log `r01/builder_log.json`. Bounds x[-38.27, 38.271], y[-41.247, 41.248], z[-12.0, 19.68].
- Builder: `modular/buildings/build_materials_science_and_electrical_engineering_msee_second_pass.py` (+ `_r01.py` copy). It opens the r00 asset, deletes every first-pass object except the hidden GIS shell, **creates** `AssetRoot` at identity (the baseline had none), parents the GIS shell and all new objects to it, and rebuilds exterior + roof + full interior (levels SB/B/1F/2F/3F) procedurally in sub-collections MSEE2_Exterior / MSEE2_Roof / MSEE2_Interior / MSEE2_Furniture. Run it from the r00 cache copy.
- Render tools (my copies, not shared files):
  - `tools/sp_render_grade.py`: exact copy of `scripts/second_pass/sp_render.py` + `--ground-z` (ground and camera framing clamp only; true bounds kept in inspection.json). Needed because the B/SB basements put mn.z at -12.0 m and the stock harness would put its ground there.
  - `tools/msee_views.py`: 36 extra views (matched M01/M04/M05/DD19, ortho elevations, close-ups, shader cutaways, plans, interiors). Args `--only a,b --res --samples --int-samples`.
  - `tools/compare_sheets.py`: committed sheets (M01/DD19 + before/after) and cache-only sheets (M04, M05, ECE2019, ECN hall, EE_SV2025). Not yet run.
  - `tools/reference_index_additions.py`: adds GIS_ACCESSIBLE_ENTRIES, GIS_BUILDINGSHAPES_2026_12_07, EE_SV2025, PHYS_P2_2022, CAMPUS_MAP_PHOTO, ARCHIVE_RECORD, EE_MSEE_STUDY_2014, ROOF_SPEC to `reference_index.json` (idempotent). Not yet run.
- Research docs written (uncommitted until r01 commit): dossier "Second pass" section, `interior_layout.md`, `coverage_matrix.md`, `viewpoint_log.json`, `discrepancy_checklist.md` (all in `research/second_pass/buildings/<id>/`); `change_log.md` (r00, r01); `review_prompt_template.md`.
- Commits: 5788cd6 baseline; be66492 research; 7e997e8 tools+roof_spec; 5fefeff builder chunk; 1f9d140 builder WIP. Everything after 1f9d140 is uncommitted until the r01 commit.

## Frame (F'')

- X'' along the long axis (+ = SE, bay 1 at the NW end), Y' across (+ = NE). a=(0.63204,-0.77481), b=(0.77237,0.63501); local = O + x''a + y'b, O~(0.0004,0.0008). Bay k centre X'' = (k-9.5)*3.71; walls at X'' +-37.5, Y' +-17.335.
- Face bearings: SW (Mall face) 230.6 deg, NE (Northwestern Ave) 50.6, SE (toward EE) 140.8, NW (toward Physics) 320.8.

## Next steps

1. (done) r01 review verified and recorded.
2. Gate evidence: check neighbour dossiers (EE Street View screenshots + .txt in `research/second_pass/buildings/electrical_engineering/sources/` on origin/master, Physics photos) and new searches for NE / SE / NW face photos; record hits in reference_index + viewpoint_log + coverage_matrix; if none, add a `blockers` entry and keep improving.
3. r02 (self-found, from r01 comparisons): fanlight bars pale metal (M01/M04); glazing more reflective so troffers do not glare through windows (M04); brick and roof tile colour toward M01; atrium feature wall light blue-grey with raised metal lettering and pale stone stair balustrade (ECE2019_BROWN); corridors cream walls, wood doors with white frames and vision lites, framed posters, linear fixtures, glossy floor (ECN_HALL); Rice studio wide maroon band with lettering (ECE2019_RICE); lecture hall tiers; brighter interior light. Plus every supported reviewer finding.
4. Build r02 from the r00 cache copy, cache copy, fresh-open, official set + views (split runs, --timeout), compare_sheets r02 --prev r01, change_log, status, commit, new primary review (folder `review_r02`).
5. Confirmation when a primary meets 1.1 items 1-2.

## Open questions / risks

- No public NE/SE/NW face photos found; those faces are estimated from LiDAR + aerial + M05 oblique (NW corner) + EE Street View 2025 (NE corner region and EE bridge) + GIS accessible entries (doors at NW centre, NE bay 8, SE centre).
- GIS MSEE5/MSEE6 points sit on the NW/SE walls on the bridge lines: bridge connections or 1F doors under the bridges is unresolved.
- Interior plans are not public (emergency plans have text only); layout is an estimate except the Max W. Brown atrium, Rice studio and 1F corridor (ECE 2019 photos, ECN hallway photo).
- Skybridges to EE (SE wall) and Physics (NW wall) are campus_site objects; only MSEE-side portals are modelled. Record junctions in TODO_handoff.md at finish.
