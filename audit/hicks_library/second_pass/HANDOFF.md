# Hicks Library (hicks_library) second pass: handoff

Agent: Rossen second-pass agent, conversation d8b4514a-82ae-4a9d-92ce-05257cd3e087. Mode: **exterior-only (brief 1.6)**.
Brief: `audit/second_pass_rossen_next30/AGENT_BRIEF.md`. Registry: `audit/second_pass_rossen_next30/buildings.json`.

## State (2026-12-07 07:31Z)

- Phase: research. Current asset = first pass, SHA-256 `3fc4a157b3ee6ce863edcb74155c1463706f75e7b7fb9170e2849b25cde48cf0`.
- Baseline done: `baseline_next30/inspect_detail.json`, `baseline_next30/fresh_open.json` (pass), the 13-view sp_render set in `baseline_next30/renders/`, and the contact sheet `baseline_next30/baseline_contact.jpg`.
- Provisional interior_status: **partial**. Subterranean slabs, atrium, spiral stair, stacks and ~311 furniture objects; nothing in the above-grade pavilion.

## What the real building is (evidence so far)

- A brick entrance pavilion over an underground library (opened 1982).
- A plain brick box with a crisp top edge, flat white roof, about 4.2-4.3 m above grade (2018 LiDAR).
- Recessed dark glazed bands at grade in the four mid-side notches, under the overhanging brick, with a light soffit.
- Four hipped corner berms in herringbone brick, with a light toe edge and vertical triangular cheek walls at the notches.
- See `research/second_pass/buildings/hicks_library/README.md` and `audit/batch2_hicks/purdue_physics_2023_hicks_exterior.jpg`.

## First-pass features to remove (unsupported)

- The low 2.9 m box.
- The continuous sloped apron outside the ring.
- The gravel roof and five pyramid skylights.
- The north canopy and illuminated sign.
- Plaza paving and seatwalls everywhere; the sunken lightwells.

## Harness note

`sp_render.py` frames the whole Asset collection, including the underground library down to z -9.95, so it puts its ground plane at about -9.97 and its eye cameras below grade. Plan: add an opaque earth block (site section) from z 0 down to -9.95 over the site extents, and provide my own grade-level views.

## Next steps

1. LiDAR analysis (`tools/lidar_hicks.py` -> `research/lidar/`): roof rectangle, roof and parapet height, berm slopes and toe distances, notch levels.
2. Extract images and text from the PDFs in `audit/batch2_hicks/` and look for more public exterior photos (Purdue pages and e-Archives). Write `sources/`, `reference_index.json`, `coverage_matrix.md`, `viewpoint_log.json` and `discrepancy_checklist.md`, and update the dossier.
3. Builder `modular/buildings/build_hicks_library_second_pass.py` (+ `_r01.py`). It starts from the base asset, keeps all interior objects and replaces the exterior.
4. r01 renders, comparisons, change log, commit, then the primary review.
