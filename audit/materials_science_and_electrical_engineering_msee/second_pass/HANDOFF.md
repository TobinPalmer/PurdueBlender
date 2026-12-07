# MSEE second pass (Rossen next30): handoff

- Building: Materials Science and Electrical Engineering (MSEE), id `materials_science_and_electrical_engineering_msee`, README second-pass rank 12. Mode **exterior_and_interior** (brief 1.5; reviewers get "Review mode: exterior and interior").
- Agent conversation: `6176010b-89b2-4773-ad59-77df84da53b4`; coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
- Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (authority). Scene name in the file is `Scene` (the launch prompt's `Building_...` scene name does not exist).
- Base asset (first pass R6, graded 8.2): SHA-256 `c43c7459528fc5858842823ca3d45ecc518413f1bf4acff0b197bb48586e8701`, 524,054 bytes, 1,203 objects, **no AssetRoot**; exact copy `cache/<id>/assets/r00_baseline_c43c7459528f.blend`.

## Paused 2026-12-07T15:09Z (coordinator pause request: laptop restart)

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
