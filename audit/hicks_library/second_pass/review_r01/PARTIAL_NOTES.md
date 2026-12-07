# hicks_library r01 primary review: partial notes (PAUSED)

Paused at 2026-12-07T15:12Z on the modeler's request. Nothing in this folder is a score yet. There is no result.json.

## Status
- Asset SHA-256 checked at start and again at 15:00Z: `c8fefc15785e5308c9db92a72a73533572d97f37cb05df5b62541c0220d2faa8` (matches).
- Review copy: `cache/hicks_library/review_r01/hicks_library_review_copy.blend` (same SHA). Nothing has been saved to any .blend.
- My Blender render and raycast run (`scratch/review_render.py` with `rv_checks.py`, 35 views plus raycast facade sampling and the gate checks) was still **waiting for a machine slot** when I killed it, so it never started. No renders by the reviewer exist yet.
- Ready in the cache (`cache/hicks_library/review_r01/`):
  - `scratch/review_render.py`, `scratch/rv_checks.py`: the batched Blender job.
  - `scratch/analyze_rays.py`: raycast summary.
  - `scratch/sheets.py`: 9 comparison sheets.
  - `scratch/viewpoint_coverage_draft.json`.
  - References in `refs/`: the 2015 full-resolution photo and e-Archives 1980-82 images, each with crops.
- Resume command (one Blender run):
  `python audit/second_pass_rossen_next30/tools/run_blender.py --building hicks_library --timeout 5400 -- <cache>\hicks_library_review_copy.blend --python <cache>\scratch\review_render.py -- <cache>\renders all rays`

## New references found by the reviewer (not in the modeler's reference_index)
- **Full-resolution PHYS23 original.** Purdue Operations, `https://www.purdue.edu/operations/wp-content/uploads/2026/04/Hicks-Undergraduate-Library.jpg`, 1920x1278, credit Purdue University / Rebecca Wilcox. The EXIF date is **2015-06-04**, not 2023.
- **Purdue e-Archives (pulibraries), 1982 photos of the S and W faces, which the modeler treated as having no photo coverage:**
  - id 150: elevated, frontal view of the S face.
  - id 198: from the SE.
  - id 146: S face from State St.
  - id 151: frontal view of the W face.
  - id 206: 1980 architect sketch, Walter Scholer & Assoc.
  - Ids 147, 149 and 158 are interior views.
  - Ids 172, 186, 203, 205 and 230 show no usable fabric.
  - Credit: Courtesy Purdue University Libraries, Archives and Special Collections.

## Preliminary findings (to be confirmed against my own renders and raycast)
1. **S face: two slots missing.** e-Archives 150, 198 and 146 show two long horizontal slots, one above each of the SW and SE berms.
   - Estimated extent: x ~ -11.2..-5.8 and 5.4..11.2, z ~ 1.9-2.45 m (about 0.5 m tall).
   - Sill at the berm crest, head level with the recess head.
   - The model has none; its glazing does not reach the S wall plane outside the recess.
2. **W face: slot missing.** e-Archives 151 shows a slot above the SW berm at y ~ -6.0..-3.1, z ~ 1.95-2.3 m. The model has none.
3. **E face door position.** The 2015 photo shows the door pair (yellow "Hicks Undergraduate Library" sign) at the **south end** of the E recess, next to the south jamb. The model's door pair sits near the recess centre (modeler render `renders_grade/east.png`). To be checked in the matched view.
4. **W face door position.** e-Archives 151 puts the door pair at the S end of the W recess, y ~ -1.4..0.1. The orthophoto W walk (y -2.3..-0.6) agrees. The modeler's west render seems to show the door toward the S end; the raycast still has to confirm it.
5. **E slot proportions.** The model's slot is 0.76 m tall (z 1.88-2.64). The photos suggest ~0.5 m with the head at about the recess head (~2.4 m).
6. **Signature details.** The 2015 photo shows vertical control joints in the E/N brick; the model has none. The soffit, fascia and coping read plausibly.
7. **Massing, berms and site.**
   - The box, height, berms and notches agree with the GIS ring, LiDAR and orthophoto. Exterior bounds match the GIS ring bbox to within ~0.02 m, which points to the footprint gate passing.
   - The berm brick pattern, hip bands, toe and stone caps match the 2015 photo (D13).
   - The paving east of the NE berm differs between the 2015 photo and the 2023 orthophoto (D12). This is site only.
8. **Gate notes so far.**
   - Collection `Asset_hicks_library` exists, with the root `AssetRoot_hicks_library`. Identity and parenting still to be confirmed in the run.
   - No libraries or images (first inspection).
   - Cameras Cam_HIKS_01-07 appear to sit at stale coordinates (~-88, +317): a hygiene note, not scored.
   - The 2026 berm metal coverings (D9) are unverified, which is an uncertainty for the material-discrepancy gate.
9. **Interior presence (unscored).** The first-pass underground study floor remains: slabs, columns, stair, stacks, furnishings and the Stewart tunnel connector. Provisional level "partial", pending cutaways.

## Remaining steps after resume
1. Run the batched Blender job.
2. Analyse the raycast output.
3. Build the comparison sheets.
4. Write the opening-count table, viewpoint_coverage.json, evaluator.py, result.json and review.md.
5. Do the final SHA check.
6. Send the rule-13 message.
