# MSEE second pass (Rossen next30): handoff

- Building: Materials Science and Electrical Engineering (MSEE), id `materials_science_and_electrical_engineering_msee`, README second-pass rank 12. Mode **exterior_and_interior** (brief 1.5; reviewers get "Review mode: exterior and interior").
- Agent conversation: `6176010b-89b2-4773-ad59-77df84da53b4`; coordinator `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
- Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md` (authority). Scene name in the file is `Scene` (the launch prompt's `Building_...` scene name does not exist).
- Base asset (first pass R6, graded 8.2): SHA-256 `c43c7459528fc5858842823ca3d45ecc518413f1bf4acff0b197bb48586e8701`, 524,054 bytes, 1,203 objects, **no AssetRoot**; exact copy `cache/<id>/assets/r00_baseline_c43c7459528f.blend`.

## State (2026-12-07 ~10:30Z)

- Phase: **in_review r01** (primary review folder `review_r01/`). r01 renders complete: official 13 views in `r01/` (sp_render_grade --ground-z 0), 36 extra views in `r01/views/`, contact sheets, comparisons (`r01/comparisons/`, cache-only in `cache/<id>/r01_comparisons_cacheonly/`), `r01/render_meta.json`. While the review runs: r02 builder WIP only (test builds to the cache), never touch the asset or r01 renders.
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

1. Wait for the r01 primary review message; verify result.json (SHA, sums, fields), commit the folder, add it to status.json reviews.
2. r02 (self-found, from r01 comparisons): fanlight bars pale metal (M01/M04); glazing more reflective so troffers do not glare through windows (M04); brick and roof tile colour toward M01; atrium feature wall light blue-grey with raised metal lettering and pale stone stair balustrade (ECE2019_BROWN); corridors cream walls, wood doors with white frames and vision lites, framed posters, linear fixtures, glossy floor (ECN_HALL); Rice studio wide maroon band with lettering (ECE2019_RICE); lecture hall tiers; brighter interior light. Plus every supported reviewer finding.
3. Build r02 from the r00 cache copy, cache copy, fresh-open, official set + views (split runs, --timeout), compare_sheets r02 --prev r01, change_log, status, commit, new primary review.
4. Confirmation when a primary meets 1.1 items 1-2.

## Open questions / risks

- No public NE/SE/NW face photos found; those faces are estimated from LiDAR + aerial + M05 oblique (NW corner) + EE Street View 2025 (NE corner region and EE bridge) + GIS accessible entries (doors at NW centre, NE bay 8, SE centre).
- GIS MSEE5/MSEE6 points sit on the NW/SE walls on the bridge lines: bridge connections or 1F doors under the bridges is unresolved.
- Interior plans are not public (emergency plans have text only); layout is an estimate except the Max W. Brown atrium, Rice studio and 1F corridor (ECE 2019 photos, ECN hallway photo).
- Skybridges to EE (SE wall) and Physics (NW wall) are campus_site objects; only MSEE-side portals are modelled. Record junctions in TODO_handoff.md at finish.
