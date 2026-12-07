# AGAD second pass: handoff (Opus modeler 85b3a03a)

Updated 2026-12-07 18:40 EST. Read this file and `status.json` to resume after a restart.

## Where things are
- **Builder:** `modular/buildings/build_agricultural_administration_building_second_pass.py`.
- **Frozen r01 copy:** `..._second_pass_r01.py`, sha256 `5a077197569b...` (full hash in `status.json` and in the pin file `cache/<id>/tmp/r01_builder.pin`).
  - Re-freeze while chain A has not started: copy main to `_r01.py`, write the new sha256 into the pin, then run the express dry runs of chain A (`--pin`) and chain B.
  - Once `r01/chain_A_progress.json` exists, chain A has started. From then on, never touch `_r01.py`; use r02.
- **Chain driver:** `second_pass/tools/agad_chain.py <rev> A|B [--pin F] [--dry]`, run through `run_blender.py --no-quick --timeout 14400 --wait 43200`.
  - **Part A:** build/save, cache copy, `build_record.json`, matched cameras S03/S07/S08/S09, review views N/S/E/W/NE/NW/SE.
  - **Part B:** baseline eye_east/eye_west, review views SW/roof/eye_*, 13 close-ups.
- **Express tools** (read-only, express lane):
  - `probe_build_dryrun.py <out.json>`
  - `probe_export_tris.py <out.npz> --builder <abs>`, then `overlay_preview.py <npz> <dir> --views S03,S09 --tag X`. Diagnostic projection only, not a render.
  - `inspect_detail.py`
  - `evidence_pack.py`: labelled diagnostic crops for research requests.
- **Evidence for research request 2:** `second_pass/r01/evidence/` (index.json).

## Queue (main lane)
- r01 chain A and r01 chain B, re-queued 17:35 EST after the server restart. At 18:24, A was at position 11 of 28.

## Decisions in r01
- **North centre (E05 bay N6) rebuilt from S03/S04/S05/S09 and archival pb120:**
  - One limestone frame, outer c±2.95.
  - Sidelights, then columns, then a double door with a 4-light transom.
  - Impost entablature; archivolt over the ERECTED / A.D. 1908. tympanum (built-in font converted to a mesh: object AGAD_Inscription).
  - Bracketed sill band; 3×4-light window with an arch-head panel; keystone at the architrave.
  - 7-riser stair, cheek blocks, 3 rails.
- **Heights:** the north centre was measured with the architrave at 12.50 (photo datum). It is mapped linearly onto the dossier datum between the landing (1.47) and ARC0 = 11.65, a factor of 0.923 (`zp()`). If research confirms a higher architrave, set `NC_A_PHOTO = ARC0` to get the identity mapping. Raising the datum also means raising CAP0/CAP1, ARC0/ARC1, the F2 heads and the stair-window heads globally.
- **Cornice:** modillions 0.30 wide at 0.60 spacing (photos); raking modillions 0.28 wide at 0.60 along the rake.
- **North stair:** front at d = 2.20; cheek caps at d ≤ 2.19, so the manifest Y bound of 16.887 is kept (Y max 16.884).

## Open
- **Research ANSWER 2 is pending.** The most important part is (b), the entablature datum. Photo internal proportions give an architrave bottom of about 12.4–12.6 (eave 14.66 from LiDAR); the fitted-camera overlays for S03 look consistent with the dossier datum. This stays Unverified until the research lead answers.
- **After chain A:** run `fresh_open_check` and `inspect_detail` (express), look at the renders, commit, then write the comparison sheets.
- **Then:** change_log r01, comparison/contact sheets, the primary reviewer (`review_r01/`).
