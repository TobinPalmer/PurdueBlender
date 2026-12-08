# AGAD second pass: handoff (Opus modeler 85b3a03a)

Updated 2026-12-07 21:59 EST. Read this file and `status.json` to resume after a restart.

## RESUMED (21:21 EST, coordinator UNPAUSE 02:21Z)
- **Queued (main lane), re-queue both if a restart kills them:**
  1. r01 chain B (task-1568, queued 21:22, position 11): same command as in PAUSED below.
  2. r02 chain AB (task-1647, queued 21:28, position 25): build + part A + part B in ONE job (new part `AB` in
     `agad_chain.py`, 21:30):
     `python audit/second_pass_rossen_next30/tools/run_blender.py --building agricultural_administration_building --no-quick --timeout 14400 --wait 43200 -- --python "<abs>/audit/agricultural_administration_building/second_pass/tools/agad_chain.py" -- r02 AB --pin "<abs cache>/agricultural_administration_building/tmp/r02_builder.pin"`
  - If r02 AB dies after its build step, do NOT rerun AB (it re-saves the asset): run `-- r02 B` instead.
- **r02 is FROZEN and was re-frozen at 21:57** before its AB job started: `_r02.py` sha256 `20f3f168...` (full
  hash in status.json and the pin; the first freeze `11c24ecd...` was never built). The re-freeze adds research
  answer 3 (b23778df) and the pediment correction: apex 17.08, 24°. See change_log r02, "Re-freeze at 21:57 EST".
  - Express checks: probe_build_dryrun (20 objects, bounds unchanged, footprint 1.47e-6 m) and chain AB `--dry`,
    errors [].
  - Never edit `_r02.py` again once `r02/chain_AB_progress.json` exists. New work goes into the main builder as
    r03 (`_r03.py`, `r03_builder.pin`).
- **r01 review views checked** (21:25): no new defects; see change_log r02.
- **Research:** answer 3 arrived at 21:45 and is applied. Request 4 was sent at 21:52, with `RR-PENDING ... 4` to
  the coordinator. It covers the pediment cross-check, the E10 pilaster at −2.83 (now −2.905, provisional) with
  E4/E5, and the stair-window tier count. Its answers go into r03.
- **Next:** when r01 B finishes: sheets, change_log r01, status in_review, commit, primary review of r01 (while
  r02 AB waits). Then fold the review findings and research answers into r03 in the main builder.

## PAUSED (20:26 EST, coordinator request: user asked to halve running agents)
- **r01 chain A FINISHED during the pause** (20:30:41 EST, errors []; steps build, matched_cameras and review_views_A all ok). The 7 review views (N/S/E/W/NE/NW/SE), `inspection.json` and `render_settings_partA.json` are in `r01/` and were committed as bookkeeping only. Nobody has looked at them yet.
- **r01 chain B was KILLED by me at about 20:22** (coordinator: cancel queued jobs). Re-queue it on resume:
  `python audit/second_pass_rossen_next30/tools/run_blender.py --building agricultural_administration_building --no-quick --timeout 14400 --wait 43200 -- --python "<abs>/audit/agricultural_administration_building/second_pass/tools/agad_chain.py" -- r01 B`
  - The wrapper output showed only queue lines. The Blender log `.git/next30/logs/blender_agricultural_administration_building_20261207_195912_21940.log` shows it had a slot from 20:17:58 and saved baseline `eye_east` at about 20:21. That file is in `baseline_next30/_eye_ew/` and was not moved up, so the re-run renders eye_east and eye_west again.
  - The stale `r01/chain_B_progress.json` (steps []) was deleted.
- **r02 WIP** is in the main builder and committed for the pause. It is not frozen and has not had a dry run; AST OK.
  - Pair centre strip 0.36 m and main-window frames 0.11 m.
  - Lighter, more reflective glass.
  - More cream blinds.
  - Roof base colour set to the dossier value.
  - Scene engine Cycles.
  - Method and evidence: `change_log.md`, section r02.
- **Research:** request 3 (a)(b)(c) has been open since 19:45. Addenda (a+) (S07 opening about 2.64–2.67 m frame to frame, centre strip 0.36) and (d) (cornice colour) were sent at 20:17. No reply yet.
  - My S09 check after sending (d): the sunlit cornice reads pale (S09 median sRGB 167, 176, 185 against r01 V09 97, 101, 102). So the dark S03 cornice is probably shade, and #C2BEB4 stays unless research says otherwise.
- **Resume order:**
  1. Look at the 7 r01 review views (already committed).
  2. Re-queue chain B.
  3. When it finishes: view the outputs, run `make_sheets.py r01 --prev baseline`, update change_log r01, set status `in_review`, commit.
  4. Start the primary review of r01 with `make_review_prompt.py`.
  5. Build r02: fold in the review findings and research answers, express dry run of the main builder, freeze `_r02.py` with a pin, run the dry runs, then queue chains A and B.

## Where things are
- **Builder:** `modular/buildings/build_agricultural_administration_building_second_pass.py`.
- **Frozen r01 copy:** `..._second_pass_r01.py`, sha256 `7237d4685e75...`, re-frozen 19:59 EST after the 19:53 restart (adds the 2.75 m pair windows and uneven F2 sills of edef91d1). The full hash is in `status.json` and in the pin file `cache/<id>/tmp/r01_builder.pin`.
  - **r01 is BUILT** (chain A, 19:59:49 EST): asset sha256 `f5375efb4b13...`, `r01/build_record.json`, cache copy `assets/r01_f5375efb4b13.blend`. Never touch `_r01.py` again; new work goes into the main builder as r02.
  - Re-freeze while chain A has not started: copy main to `_r01.py`, write the new sha256 into the pin, then run the express dry runs of chain A (`--pin`) and chain B.
  - Once `r01/chain_A_progress.json` exists, chain A has started. From then on, never touch `_r01.py`; use r02.
- **Chain driver:** `second_pass/tools/agad_chain.py <rev> A|B [--pin F] [--dry]`, run through `run_blender.py --no-quick --timeout 14400 --wait 43200`.
  - **Part A:** build/save, cache copy, `build_record.json`, matched cameras S03/S07/S08/S09, review views N/S/E/W/NE/NW/SE.
  - **Part B:** baseline eye_east/eye_west, then review views SW/roof/eye_* and 13 close-ups. These need `r01/build_record.json` plus a matching cache copy.
- **Express tools** (read-only, express lane):
  - `probe_build_dryrun.py <out.json>`
  - `probe_export_tris.py <out.npz> --builder <abs>`, then `overlay_preview.py <npz> <dir> --views S03,S09 --tag X`. Diagnostic projection only, not a render. The fitted S09 camera puts the model about 16 px (about 0.4 m) to the viewer's right of the photo across the whole pavilion; scale and heights match.
  - `inspect_detail.py`
  - `evidence_pack.py`: labelled diagnostic crops for research requests.
- **Evidence for research request 2:** `second_pass/r01/evidence/` (index.json).
- **Camera-fit sign (19:11 EST):** research `blender_camera_fit` shifts use the overlay convention (u = k*x/d + shift); Blender's lens shift is the opposite sign (`tools/probe_shift_sign.py`). `agad_chain.py` negates them unless a fit has `shift_convention: blender`. Research lead told not to flip the numbers without that key.
- **Sheets:** `tools/make_sheets.py <rev> [--prev baseline|rNN]` (plain Python; tested on copies in `cache/<id>/tmp/sheets_test`).
- **Change log:** `second_pass/change_log.md` (baseline + r01; r01 asset SHA filled after chain A).

## Queue (main lane)
- See PAUSED above. Chain B needs `r01/build_record.json` plus the matching cache copy (both exist).

## Research requests open
- **Request 3** was answered at 21:45 (b23778df) and is applied in the r02 re-freeze.
- **Request 4** (21:52 EST) is open:
  1. Pediment apex and slope cross-check. My evidence: S03 +0.38 m, S09 +0.5 m, shifted-LiDAR rake fits.
  2. The E10 0.7 m pilaster at −2.83, and E4/E5 positions.
  3. The stair-window tier count (S07 shows at least 5).
- Research leads sleep and do not wake from my messages; the coordinator was sent `RR-PENDING ... 4`.

## Decisions in r01 (research answer 2, commits 1bedff0d / 52e50fce)
- **Global datum:**
  - Water table 2.70–3.02, sill course to 3.36.
  - F1 3.36–6.68. F2 lug sills 8.26–8.50, openings 8.50–11.50, tall trapezoidal keystones up to the architrave.
  - E2/W2 stair windows crown at 11.65.
  - Capitals 11.88–12.48, architrave 12.48–12.90 (= GIS F03).
  - Brick frieze 12.90–13.78.
  - Bed moulding 13.78–13.84, modillions 13.84–14.08 (0.30 W × 0.24 H at 0.60), corona 14.08–14.40, crown 14.40–14.66.
- **North centre (E05 bay N6) at true scale**, no remapping (`zp()` was removed):
  - Frame c±2.95/2.30, panelled jambs, keystone 0.40→0.50 up to 12.48.
  - Sidelights c±(1.80–2.30), glazed 3.30–4.98 over raised-border dados. Columns c±1.53 on 0.36 plinths.
  - Door 2.47 × 3.31 with a 4-light transom (bar 3.80). Impost blocks 4.98–5.71.
  - Archivolt to 6.63. ERECTED at 5.87, A.D. 1908. at 5.56. Cartouche.
  - Spandrel to 7.20; 2-part sill band to 7.65 on 2 corbels under the mullions.
  - Window 4.60 × 4.30, 3 × 4 lights plus the arch head.
- **Stair:** 7 equal risers from z 0 to the 1.67 landing. The +0.28 walk is not modelled because the ground is flat at z 0. Front at d 2.20, so Y max is 16.884 (manifest 16.887).
  - Cheek blocks step down toward the front: rear block to 1.92 (cap), front block to 1.45.
  - 3 rails.
- **Pilasters and corners:**
  - Giant pilasters c±(3.00–4.15) with capitals.
  - Plain brick corner piers to the architrave with console pendants c±(4.55–5.60): a 4-block drop 11.05–12.48 and paired scroll consoles 12.52–13.84.
- **Pediment:**
  - Finial cap to 17.05.
  - Brick wing blocks behind the eave ends (u 0–1.30 and 10.32–11.62) to **15.85**. Research said about 15.55; my S03/S09 crops read at least 15.9. Research re-checked and confirmed 15.85–15.95 (8441666b).
- **Terrace and porch walls** now start at Z_BASE, so there is no coplanar overlap with the shell top.

## Open
- `fresh_open_check` and `inspect_detail` for r01 are done (1d8535c2).
- Matched renders V03/V07/V08/V09 have been looked at. Gaps against the photos: roof darker and browner, glass near-black, pair centre strip too narrow. All three are addressed in the r02 WIP.
- Next: the resume order above.
