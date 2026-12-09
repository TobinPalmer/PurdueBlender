# Lambertus Hall r02 — primary review: PARTIAL NOTES (paused)

Status at 2026-12-08T03:18Z: **paused by coordinator. This is not a result.** No `result.json` has been written yet.
The asset SHA-256 was `74f6708a050bfa32a389f833535ff5321ec76b8c1cc8f14addb7423ab1341334` at my last check (02:21Z), as expected.

## Render job state
- Main render job (task-584) was still **queued (position 14 of 30), not rendering**, and was killed as instructed. No Blender process of mine is left.
- Done renders in the cache: 13 official `sp_render` views and `own/elev/ortho_west.png`.
- To resume, re-queue once:
  ```
  python audit/second_pass_rossen_next30/tools/run_blender.py --building lambertus_hall --timeout 14400 --wait 36000 --no-quick --log "<cache>\render_main2.log" --tail 60 -- "<cache>\lambertus_hall_r02_copy.blend" --python "<cache>\scripts\review_render_lmbs.py"
  ```
  - `<cache>` = `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\lambertus_hall\review_r02`.
  - Phase A (official views) and existing PNGs are skipped. 20 own views are pending, plus 8 render_extra views (3 matched interiors, 5 plan cuts).

## Done (in this folder)
- `window_counts.md`: final per-facade, per-floor counts.
- `viewpoint_coverage.json`: still needs a small update (68 entries; two new REQ 10/11 refs; int0028/n290 are the north lobby).
- `evaluator.py`: ready; it reads `review_data.json`, which is not written yet.
- Comparison sheets (reference | render):
  - `cmp_west_ortho_vs_photos.jpg`
  - `cmp_roof.jpg`
  - `cmp_east_plan.jpg`
  - `cmp_north_c01.jpg`
  - `cmp_plans_L1-L3_slices.jpg`
  - `cmp_plans_L3-L5_slices.jpg`
- `evidence_catwalk_plan_C.jpg`: plan C zooms. Lambertus's void has no walkway; Dudley's lab on the same sheet has the walkway, a DN stair and crane rails.
- Cache: inspection outputs, `scripts/make_review_data.py` (exterior and gates drafted; render-dependent items marked TBD) and `scripts/make_sheets.py`.

## Provisional findings (verified from plans, photos, geometry or builder code; render-dependent checks pending)
1. **West S bay: 8 lites vs 7** (L2–L4 and the L5 ribbon). Confirmed by mullion count in `ortho_west`, plans C–F and the dedication photo.
2. **East windows.** All 74 are 2.0–2.3 m wide and evenly spaced. The plans show paired 1.52 m lites. Counts are right.
3. **East M block L1: 3 windows vs 1** (plan B).
4. **North face** (one distant pano, medium confidence):
   - the slot is modelled as a curtain wall, where the pano shows punched windows;
   - the north band has a brick band the pano doesn't show;
   - the NW projection is brick-framed, where the pano shows light grey (low–medium confidence).
5. **East notch glass** is 0.42–0.45 m too deep: the GIS line / plan glazing is at x 18.76 / 18.85.
6. **Brick reads pink-mauve.** Renders: hue 12–15°, saturation 0.23–0.27. Photos: 21–27°, 0.34–0.48.
7. **High-bay catwalk** (x 9.0–10.6, full length) has no Lambertus evidence.
   - Plan C draws no walkway in Lambertus's void.
   - The cited photos (ennead_6866, bsa_n248/n266, dedication_highbay_0067) are Dudley's construction lab: '2 TON' crane label (Lambertus's crane is 5-ton), abp kiosk.
   - The Lambertus photos (int0001, lightsout, int0028/n290) show no catwalk, white walls with windows, yellow runway beams and round pendants. The model has grey runway beams and linear LEDs.
8. **North lobby.**
   - The model has an enclosed L1 wood room at x 9.0–12.6, y 27–31, where plans B/C show an open lobby under the L2 box.
   - The model puts a door in the high-bay north glass wall; the plans show zero doors.
   - The glass wall ends at x 9.0 instead of 8.15.
9. **East alcoves** (modeler-acknowledged): an L1 west wall and door; 1.67/1.76 m deep vs ~2.10 m; the S alcove is not mirrored; the L2 void walls are glass rather than solid.
10. **Gates (provisional).**
    - identity, reference_coverage, reopen, collection, portability, no_footprint_regression: pass.
    - **no_unresolved_material_discrepancy: fail** (items 1–4).

Provisional scores are not stated: they depend on the pending renders (matched west views, roof ortho, interiors, cutaways).
