# Hicks Library (hicks_library) second pass: handoff

Agent: Rossen second-pass agent, conversation d8b4514a-82ae-4a9d-92ce-05257cd3e087. Mode: **exterior-only (brief 1.6)**.
Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md`. Registry: `audit/second_pass_rossen_next30/buildings.json`.

## State (2026-12-07, r01)

- r01 is built and committed. Current revision, asset SHA-256 and the review list are in `status.json`. The change list is in `change_log.md`.
- Earlier commits: baseline 3f1ec43, LiDAR tools ead6f50, research b1663bf, camera fit 7d475f4, camera fit v2b 5e87658.
- Builder: `modular/buildings/build_hicks_library_second_pass.py` with `build_hicks_library_sp_geo.py` and `build_hicks_library_sp_mats.py`. Frozen copies are `*_r01.py`; the frozen main builder imports the frozen modules.
- Render settings, cameras and the role of each render set: `r01/render_meta.json`.
- One-session run (build, fresh-open check, matched views, close-ups, cuts, both sp_render sets): `tools/jobs/job_r01.json`, run through `tools/pipeline.py`.
- Interior: **partial**.
  - The first-pass underground study floor is kept: slabs, atrium, spiral stair, stacks, ~311 furniture objects.
  - r01 adds a shallow pavilion lobby behind the recess glazing: floor, ceiling with light panels, core volume, bulkheads.
  - Not reviewed (exterior-only rule).

## What the real building is (evidence)

- A plain brick box, 26.2 x 13.9 m, with its parapet top at 4.80 m. Flat white membrane roof, no skylights (LiDAR 2018, orthophoto 2023-02-11).
- A notch at the middle of each side, with recessed dark bronze storefronts under the brick overhang. At the head, a thin dark fascia sits over a light soffit at ~2.4 m (PHYS23 zoom).
- Four hipped corner berms of light salmon brick pavers, laid in running bond along the fall line, with:
  - hip bands
  - a toe band and curb
  - small stone caps at the hip toes (PHYS23 4x zoom, D13)
- Berm height at the box face: 1.75 m, from the photo fit (LiDAR gives 1.47-1.69; D17).
- Site: lawns and walks into all four notches, with D-shaped lawns beyond the corners (orthophoto; D12, D14, D16).
- There is only one usable exterior photo (PHYS23, N and E faces). The S and W faces follow the same family, the GIS ring and the LiDAR.

## Key files

- References: `reference_index.json`.
- Dossier: `research/second_pass/buildings/hicks_library/` (README section 9, coverage_matrix.md, viewpoint_log.json, discrepancy_checklist.md D1-D17).
- Camera fit: `research/cam_fit_phys23_v2.json` (camera `Cam_HIKS_08_PHYS23_NE_Match`). LiDAR: `research/lidar/`.
- Tools in `tools/`:
  - match_render.py: matched views, close-ups, plan view, cuts
  - compare.py: photo vs render
  - plan_compare.py: orthophoto vs plan
  - aerial_zoom.py
  - before_after.py
  - sheet_dir.py
  - pipeline.py
  - cam_fit.py
  - LiDAR scripts

## Harness notes

- sp_render frames the whole Asset collection, including the 10 m soil plinth around the underground floor, so its default cameras sit low (`rNN/renders/`, kept for before/after with the baseline). The primary set `rNN/renders_grade/` uses `--collection HIKS_SP_Exterior`.
- match_render adds a temporary ground plane at z -0.02. It never saves the .blend.
- Blender slots are scarce (4 machine-wide). Batch all Blender work into one pipeline.py run.

## Next steps

1. Primary review of r01. Fix every supported finding, then r02, and so on.
2. At 9.5 or higher with all gates passing: a confirmation review on the same SHA, then up to two push rounds. Otherwise apply the plateau rule (brief section 9).
3. Finish:
   - interior cutaways of the final revision
   - `README.md` and `TODO_handoff.md` in this folder
   - status.json set to done
   - send the DONE line to the coordinator
