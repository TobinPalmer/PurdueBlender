# Stewart Center r03 — primary second-pass review

- Asset: `modular/buildings/stewart_center.blend`, SHA-256 `f89b20617d0f1aecd725604dd4a010a41db9e923f42096043e20f63e35babe0c`. This matches the expected SHA, so the review is valid. Blender 5.2.3, file version 5.2.45 (not a 5.3 save).
- Review mode: exterior and interior. Acceptance threshold: 9.5. See `result.json` for the threshold approval.
- Evidence:
  - The reviewer's own renders of a cache copy: 13 sp_render views and 57 reviewer views, in `cache/stewart_center/review_r03`.
  - 30 comparison sheets in `comparisons/`.
  - Key renders in `renders/`.
  - [window_counts.md](window_counts.md) and [viewpoint_coverage.json](viewpoint_coverage.json).
  - [evaluator.py](evaluator.py), which writes [result.json](result.json).
- Starting point: review_r01 (ext 6.60, int 7.30, material-discrepancy gate failed). Tobin's commit bdd5bec9e holds no independent review of this building.

## Scores

| | Score | Accepted |
| --- | --- | --- |
| Exterior | **8.90 / 10** | no (below 9.5) |
| Interior | **8.15 / 10** | no (below 9.5) |
| Gates | all 7 pass | — |

Exterior criteria:
- Windows: 2.70 / 3.0
- Signature: 2.25 / 2.5
- Proportions and roof: 1.90 / 2.0
- Materials: 1.10 / 1.5
- Consistency: 0.95 / 1.0

Interior criteria:
- Levels: 2.80 / 3.0
- Layout: 2.55 / 3.0
- Signature spaces: 1.30 / 2.0
- Materials, lighting and glazing: 1.50 / 2.0

## What r03 fixed (verified on the reviewer's renders and glass scan)

- **Openings:** every bay count now matches the evidence (29 of 31 rows match outright; r01 matched 16 of 36).
  - Pavilions: double doors with a 2-light transom, light-grey ribbed spandrels, and 2-light 2F/3F windows.
  - West setback: 3 wide windows, plus the window at X -43.4.
  - 1H15: two door pairs.
  - North: no invented openings on the Loeb or fly-tower walls; 6 + 6 windows on the main north wall.
- **NE entrance:** the porch block is gone. It is now an open landing with steps and a ramp.
- **1913 east end:** pediment and arched window.
- **Frames:** light frames instead of bronze.
- **Cleanliness:** no black coplanar seams or roof bands anywhere.
- **Roof:** 11 dormers on the NE hips.
- **Interior:** the attic room 462, the Loeb rake and balcony, and the theatre are present and line up with the plans.

## What still separates the exterior from 10 (1.10)

1. **Brick colour, −0.30.** The brick reads salmon-pink in every neutral-light view. Every modern photo shows deep red-brown brick with dark headers. This is the most visible remaining difference.
2. **West Foyer, −0.15.** The upper grid is 4×2 instead of 4×3, and the door leaves look dark and solid instead of glazed (ea_1324).
3. **Loeb west entrance, −0.15.** The model has 3 large dark panes, solid lower panels and recessed door bays. ea_1336 shows a flush, white-framed screen of about 7 lights.
4. **Roof tile, −0.10.** It reads orange-salmon rather than terracotta red.
5. **West-wing relief, −0.10.** It is a squarish geometric plaque instead of the tall figurative relief.
6. **Loeb rear wall, −0.10.** It is straight where the plans show a curve.
7. **Smaller items, −0.20 in total:**
   - The fly-tower skylight and court deck are not confirmed by any photograph, and the tower wall sits at Y 7.5 instead of 7.2.
   - The 1913 gable ornament is simplified.
   - The spandrel stripes look busy from a distance.

## What still separates the interior from 10 (1.85)

1. **Outer-wall linings, −0.40.** Exterior brick is the inside finish of the outer walls in classrooms, lounges, Welcome, Admissions, Trustees 326, the Loeb lobby and the south lobby. The photos show painted or panelled walls.
2. **Loeb house, −0.25.** It has no vertical acoustic battens, framed panels or cove lighting lines, the balcony face is plain, and the seats are bright red instead of maroon.
3. **West Foyer, −0.30.** The mural is a pale abstract texture, not the dark figurative mural (−0.20), and the room is blown out to white (−0.10).
4. **Welcome Center, −0.20.** Offices 102A-E and the conference room are missing.
5. **Room identity, −0.25.**
   - Welcome and Admissions have none of their photographed character (−0.15): no chevron carpet, video wall, Boilermaker Station desk, clad columns or coloured furniture.
   - The pre-event lobby is a bare grey room (−0.10).
6. **Plan details, −0.25.**
   - The HSSE study rooms are orthogonal instead of canted (−0.15).
   - The Admissions offices are simplified (−0.10).
7. **Vertical circulation, −0.20.** The Loeb lobby well stops at 0.0 and the stair rooms stop at +5.2 (documented).

**Scope exclusion:** the Ground (−3.0) and Basement (−7.0) levels are not modelled (interior_layout.md section 4).

## Gates

All seven gates pass: identity, reference_coverage, no_unresolved_material_discrepancy, reopen, collection, portability and no_footprint_regression.
- The bounds sit inside registry local_bounds.
- Z 24.0 is the fly-tower vent backed by LiDAR.

## Uncertainties

- No street-level photograph shows the north service side.
- Colours were judged in the sp lighting.
- It is undocumented whether the 1913 gable ornament survived.
- The frame colour of the upper windows in the NE recess cannot be confirmed.
- The pre-event lobby was judged on the modeler's render, which has the same SHA.

The prioritised findings, each with its required correction, are in `result.json` under `findings`.
