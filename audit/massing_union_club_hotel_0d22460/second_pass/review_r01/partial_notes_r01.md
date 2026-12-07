# Union Club Hotel r01 - primary review - PARTIAL NOTES (paused 2026-12-07 ~15:10Z)

Status: paused on modeler request. No Blender task running. No result.json yet.
Asset SHA-256 verified at start = 38af9560...e885 (copy in cache matches). Re-check before finishing.

## Done
- Renders (reviewer copy, Cycles CPU): cache `renders/` (13 std) + `renders/extra/` (matched m_*, close-ups c_*,
  glazing g_vest/g_mid, cutaways x_ns/x_we/x_we_north, roof_ortho.png). JPEG copies in `renders/`.
- fresh_open_check.json (pass: SHA, scene, collection, AssetRoot identity, 0 libraries, 0 external images,
  bounds and footprint digest 97e4e7cd... identical to modeler r01). inspection_copy.json.
- Comparison sheets in `comparisons/` incl. new cmp_roof_ortho_{full,south,mid,north}.jpg (tools/roof_sheet.py)
  and contact_glazing_cutaways.jpg. viewpoint_coverage.json written.
- evaluator.py written (imports eval_criteria.CRITERIA and eval_findings GATES/INTERIOR/EVIDENCE/
  REVIEWED_VIEWS/WINDOW_COUNTS/FINDINGS/UNCERTAINTIES/NOTES).

## Remaining
1. window_counts.md  2. eval_criteria.py + eval_findings.py  3. run evaluator -> result.json
4. review.md (incl. what separates score from 10)  5. SHA re-check  6. ONE send_message to modeler.

## Key findings (evidence)
- S_body east face (y 9-41): photo CDG (rms 1.5 px) + MARR-02 + plan L02/L03 give per floor pairs at
  ~16.5, 22.7 (F2-F3), 28.7, 34.8 + D-bay pair ~11.6 + F-bay pair ~39.4. Model F2-F3 pairs 14.0/17.2/20.4/23.6
  and F1-F3 28.8/32.4: two extra pairs per floor on F2-F3, 32.4 should be ~34.8, D-bay pair 10.59 vs ~11.6.
- F bay: model y 34.1-37.9 (3.8 m) vs reference ~36.7-41.6 (gable apex ~39.4-40.5): 3.4-4.5 m too far S, ~1 m narrow.
- Middle block east: reference 4 pairs (~50.9/57.0/63.0/69.1) + NE-bay pair per floor; model 5 pairs + NE bay.
- Dormers (MARR-02/MARR-01 projections agree with aerial once lean is considered; aerial lean ~0.3*h - 3 m,
  i.e. ~0 at dormer height): S_body E ref ~20-21 & ~32.5-34 vs model 17.3/26.3; S_body W ref ~21 & ~34 vs
  model 14.0/26.0; Mid E ref ~55 & ~67.5 vs model 51.0/61.5; Mid W ref ~50?/56.5/68.5 vs model 48/58.5/69 (ok-ish).
  Reference dormers are broad ~2.7 m louvred gables; model ~1.7 m steep doghouse dormers.
- Tower: reference mostly flat stone-coped parapet with small raised corner blocks + carved shield panels;
  model full regular crenellation, no panels. Black square voids on merlons (c_tower_se, m_marr01, m_cdg).
  Tower plan position matches LiDAR/aerial (x 25-31, y 40.9-47.3). Oriel and arched pairs good.
- Block A: model adds large quoins; reference plain brick with stone caps (quoins belong to PMU, outside asset).
- Porte-cochere: massing, gables, piers, lanterns, slate good (SHIEL/SHIEL-2/DD33 overlays align).
  Lettering thinner/smaller than reference. E_part ridge skylight: ref multi-panel light glazing at ridge
  (LiDAR ridge x 26.7, y 19-23); model dark flat panel at x 27.3-28.6, y 18-22.5. Flags not modelled (minor).
- Black slivers/voids: wall bases, kneelers, porte soffit band (g_vest), window frame corners (g_mid).
- North block: LiDAR flat_top 18.4-18.8 / eave 16.0-16.6 supports mansard; N_proj flat 18.0 supported by
  LiDAR -> NOT a deduction (uncertainty only). Stair penthouse 20.3-21.5 consistent with aerial.
- Plan-only faces (no photos): S_body W (plan: single ~11.0, pairs 16.5/22.6/28.8/34.9, stepped bay 36.8-42.1
  with pair 39.5; model 6 even pairs 11.5-37.5, no step); Mid W (plan single 46.4, pairs 50.9/57.0/63.4/69.1,
  step-out pair 74.5; model 6 pairs 47-73); N-block W grouped pairs vs model 10 even singles; courtyard
  x 15.33 grouped vs model 6 even. North face 7 (plausible).
- Interior: cutaways show solid black volumes, no slabs/rooms -> presence "none". Glass opaque (no voids seen
  through glazing; no depth).
- SHIEL-EXT-2 left edge = PMU east wing (Tudor arch), outside asset; not a deduction.

## Gates plan
identity pass; reopen pass; collection pass (stray default Collection/Cube/Light/Camera + Material in file,
hygiene note); portability pass; no_footprint_regression pass; no_unresolved_material_discrepancy FAIL
(S_body east windows/F bay, mid-east count, dormers contradict photos + plan); reference_coverage: decide
(west/north/courtyard faces plan-only) - lean pass-with-deductions if counts are cross-checked with plans.

## Preliminary scores (strict)
windows ~1.5/3; signature ~1.4/2.5; massing/roof ~1.35/2; materials ~1.2/1.5; consistency ~0.75/1 -> ~6.2.

## Camera note
Modeler's marr01 camera rms 152 px (does not frame photo); marr02/shiel matched cameras also off.
Reviewer solves in tools/review_views.json (cdg rms 1.5 px best).
