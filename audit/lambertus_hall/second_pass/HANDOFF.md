# Lambertus Hall second pass: HANDOFF

Agent: Rossen second-pass agent, conversation `e9bf3e13-ed08-4201-9f6f-d093ae6d7127`. Coordinator: `caedf53d-cd98-484b-9f9e-864ecb70a98c`.
Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md`. Re-read it after any restart. Mode: exterior_and_interior.

## Current 2026-12-07 ~17:45Z (resumed after the laptop restart)

- **Split research mode (brief 1.7) since 17:37Z.**
  - Research lead: Gemini Pro, conversation `6a6d8bec-1dfa-48ad-89c6-3ddfca945152`. It owns `research/second_pass/buildings/lambertus_hall/`, `second_pass/sources/` and `reference_index.json`; this agent (the modeler) no longer edits them.
  - All commits use `git_sync.py --paths`. The modeler does no primary web research.
  - Sent RESEARCH REQUEST 1–7 at ~17:42Z:
    1. N/E elevation photos
    2. floor and parapet heights
    3. interior photo attribution
    4. roof equipment
    5. L1 north core
    6. interior_layout "Modelled as" rows after r02 (draft in `cache/lambertus_hall/drafts/r02_doc_draft.md`)
    7. L3/L5 interior evidence
  - At finish: send `lambertus_hall FINISHED` to the research lead along with DONE.
- **r01 pipeline** re-run since 15:32Z (`run_rev.ps1 -Rev r01 -SkipBuild`). Done so far:
  - fresh-open: exit 0
  - brush scan: clean
  - official renders: 13 views, `r01/renders/contact_r01.jpg`, committed in 26d66397

  Still to come: extra renders, comparisons and before/after. Then the r01 primary reviewer (`tools/prompts/review_r01_prompt.md`, which includes the brief 1.8 rule-1 line).
- **r02 test build** (background, cache only): `cache/lambertus_hall/assets/test_r02.blend`, plus L1–L4 plan cutaways in `cache/lambertus_hall/test_r02/`.
  - It writes `second_pass/r02/interior_rooms.json` as a side effect.
  - The official r02 build will overwrite that file, so don't commit it before then.
- **r02 WIP** is in `modular/buildings/build_lambertus_hall_second_pass.py` (REVISION r02): door-aware furniture placement (`spot()`), plan-B L1 rooms (east strip, benching, collaboration rooms, east band), plan-C L2 strip, L3 cores and lounge, L4 room kinds. r01 is reproduced by `build_lambertus_hall_second_pass_r01.py`. Do not build r02 to the official path before the r01 review returns.
- Draft r02 documentation (change log, interior_layout rows): `cache/lambertus_hall/drafts/r02_doc_draft.md`. `interior_layout.md` now belongs to the research lead; its rows go through RESEARCH REQUEST 6.

## Paused 2026-12-07 15:09Z (coordinator pause for the laptop restart; superseded by Current)

- **Built:** r01 at 15:01Z (exit 0). Asset `modular/buildings/lambertus_hall.blend` is r01.
  - SHA-256 `8719cf4c06ec82a7d6bd3be170029f0f9612c34824651df882a7cdfea4ac3820`, 586,868 bytes.
  - Build log: objects 506, mesh_objects 505, rooms 143, libraries 0, brushes 0, scenes [Building_lambertus_hall], bounds (−4.371, −34.197, 0) .. (24.6, 35.736, 23.5).
  - Cache copy: `cache/lambertus_hall/assets/r01_8719cf4c06ec.blend`.
  - Builder copy: `modular/buildings/build_lambertus_hall_second_pass_r01.py`.
- **Not done (killed while it waited for a Blender slot):** fresh-open check, brush scan, official renders, extra renders, comparisons. No r01 render output exists yet.
- **Re-run first:** `powershell -NoProfile -ExecutionPolicy Bypass -File audit\lambertus_hall\second_pass\tools\run_rev.ps1 -Rev r01 -SkipBuild`. It skips the build and re-checks the SHA on disk (it must still be 8719cf4c…).
- **Then:**
  - fill the `@...@` placeholders in `change_log.md`;
  - update status.json (phase in_review) and commit;
  - spawn the primary reviewer (`tools/make_reviewer_prompt.py r01 <sha> primary review_r01`).
- No reviewer has been spawned yet, so there is no reviewer conversation to resume.

## State

- **Phase: building (r01 built, renders pending).** Research is done and written up:
  - dossier second-pass section in `research/second_pass/buildings/lambertus_hall/README.md`
  - `interior_layout.md` (now with the "Below grade (not modelled: sp_render ground constraint)" section), `coverage_matrix.md`, `viewpoint_log.json` and `discrepancy_checklist.md` in the same folder
  - `audit/lambertus_hall/second_pass/reference_index.json` and `sources/` (made by `tools/make_sources.py`)
- **Baseline:** `baseline_next30/`. Base asset SHA `2dfe8e5e...7b4` (first pass, graded 8.0). It has no AssetRoot and a stray gp_draw brush-library link.
- **Pipeline tools:**
  - `tools/run_rev.ps1`: build, fresh-open, brush scan, sp_render, render_extra, tojpg, sheets, comparisons.
  - `tools/make_reviewer_prompt.py`: fills the template and pastes rules 1–13 verbatim from the brief.

## Key facts (details in the dossier)

- **Footprint:** GIS ring FID 433 (39 vertices). The south side is a party wall with the Dudley hinge (FID 432 strip).
- **Levels:** L1 0, L2 4.4, L3 8.4, L4 12.4, L5 16.2, roof 20.3, parapet 21.5. All estimates.
- **West face:** three brick segments.
  - Each has a tall bay of 7/7/8 lites with fins and an L5 ribbon.
  - The notches are glazed slots.
  - "LAMBERTUS HALL" letters on the S pier.
- **North and east faces:** plan-derived; no photos exist.
- **Roof:** duct, fan cluster, RTU and penthouse, positioned from the aerial.

## Notes and gotchas

- **sp_render output path.** `sp_render.py` with a relative output dir writes to `C:\audit\...` (the drive root). Always pass an absolute output dir.
- **Brush-library check.** `inspect_blend.py` does not list the brush library, because Blender drops it on load. Verify with `python <cache>/scripts/scan_blend_strings.py <asset> "Program Files" essentials_brushes-gp_draw`.
- **Plan crops.** Use `cache/lambertus_hall/scripts/plan_strip.py` (copy in `tools/`).
- **Downloaded photos:** `cache/lambertus_hall/img/`, listed in `cache/lambertus_hall/img_manifest.json`.
