# Union Club Hotel r01 - window and opening counts (primary review)

Frame: research-local metres (x east, y north). "Pair" = two-light window group with a stone surround.
Reference sources: CDG = circle_design_group_exterior.jpeg (reviewer camera rms 1.5 px), MARR-02 / MARR-01 =
Marriott photos (reviewer cameras rms 14.6 / 10 px), DD33 = Commons 2012 porte-cochere photo, SHIEL / SHIEL-2 =
2024 photos, PLAN L02 / L03 = 2019 Purdue BOT plan sheets (level 2 / level 3) read with tools/plan_wall.py,
calibration y = 44.3 + (sheet_x - 1700) / 18.25 (approximate, about +-0.5 m), ESRI = z20 aerial, LIDAR = 2018 DSM.
Model positions come from the r01 builder scripts (part A/B/C + lib) and were checked visually in the reviewer renders.

## East (public) faces - photo evidence

| Face / floor | Reference count (positions) | Source | Model r01 count (positions) | Result |
|---|---|---|---|---|
| S_body east, F2 | 6 pairs: D bay ~11.6, 16.5, 22.7, 28.7, 34.8, F bay ~39.4 | CDG + MARR-02 + PLAN L02 | 8 pairs: D bay 10.59, 14.0, 17.2, 20.4, 23.6, 28.8, 32.4, F bay 36.0 | **+2 pairs; 32.4 vs 34.8; F bay -3.4 m; D bay -1.0 m** |
| S_body east, F3 | 6 pairs (as F2) | CDG + MARR-02 + DD33 (y 20-30 part) + PLAN L03 | 8 pairs (as F2) | **+2 pairs, same offsets** |
| S_body east, F1 (y > 26.2, north of E_part) | pairs ~28.7, ~34.8, F bay ~39.4 (plan-inferred, trees in photos) | PLAN rhythm, CDG partial | 28.8, 32.4, F bay 36.0 | 32.4 and F bay mis-placed (low confidence) |
| D bay east gable (y ~9-14) | 1 pair per upper floor, gable with coping | MARR-02, CDG, SHIEL | 1 pair per upper floor at 10.59 | count OK, position -1.0 m |
| E_part east face (single storey) | about 3 tall windows + entrance doors under porte | DD33 (2012), MARR-02 (partial) | about 3 windows + doors | approximately OK (partly hidden) |
| E_part roof skylight | 1 ridge skylight, 6 panes, light glazing, y ~19-23 | DD33, LIDAR (no returns y 19-23) | 1 dark flat panel, x 27.3-28.6, y 18-22.5 | count OK, form/glazing simplified |
| Porte-cochere | E arch 1, S arch 1, N arch 1; lettered beam S face | SHIEL, SHIEL-2, DD33 | same | OK (lettering thinner/smaller) |
| Vestibule S face | glazed doors + side lights | SHIEL | glazed doors + side lights | OK |
| Tower east face | 3-storey limestone oriel, 3 facets x 3 floors, arched top window | MARR-01 | same | OK |
| Tower south face | arched pairs per floor | MARR-01, CDG | arched pairs per floor | OK |
| Middle block east, F1-F3 | 4 pairs (~50.9, 57.0, 63.0, 69.1) + NE-bay pair ~74.5 = 5 groups/floor | MARR-01 crop + PLAN L02/L03 | 5 pairs (50.0, 55.2, 60.4, 65.6, 70.8) + NE bay 74.975 = 6 groups/floor | **+1 pair per floor (x3)** |
| C link (y 4.8-8.8) | limestone upper with arched window, door below | MARR-02, CDG | same | OK |
| Block A NE corner (y 0.4-4.8) | 1 pair stack, plain brick corners with stone caps | MARR-02 left crop, CDG | 1 pair stack, but large quoins | count OK (quoins: see materials/signature) |

## Roof openings (dormers) - photo + aerial evidence

| Slope | Reference | Source | Model r01 | Result |
|---|---|---|---|---|
| S_body east | 2 broad (~2.7 m) louvred gable dormers at ~19-21 and ~31-34 | MARR-02, DD33 (none in y 20-28), ESRI | 2 narrow (~1.7 m) steep dormers at 17.3, 26.3 | count OK; **2nd dormer -5 to -7 m**; form wrong |
| S_body west | 2 at ~21 and ~34 | ESRI (lean-checked) | 2 at 14.0, 26.0 | count OK; **both -7 m** |
| Middle east | 2 at ~55 and ~67.5 | MARR-01, ESRI | 2 at 51.0, 61.5 | count OK; **-4 to -6 m** |
| Middle west | 3 at ~50 (shadowed), 56.5, 68.5 | ESRI | 3 at 48.0, 58.5, 69.0 | OK within 2 m |

## Faces without photos - plan or module evidence only (supported points reduced)

| Face / floor | Reference (plan) | Model r01 | Result |
|---|---|---|---|
| S_body west, F2/F3 | single ~11.0; pairs 16.5, 22.6, 28.8, 34.9; stepped bay (+0.4 m) 36.8-42.1 with pair 39.5 | 6 pairs 11.5, 16.7, 21.9, 27.1, 32.3, 37.5; straight wall | 6 groups vs 6 groups; one should be a single; drift up to 2.6 m; stepped bay missing |
| S_body west, F1 | L02 shows a glazed screen 12.6-19.6 at level 2 (F1 not analysed) | pairs as above | unverified |
| Middle block west, F2/F3 | single 46.4; pairs 50.9, 57.0, 63.4, 69.1; step-out pair 74.5 | 6 pairs 47.0-73.0 (5.2 m spacing) | count OK; single vs pair at 46-47; step-out missing; drift <= 1.5 m |
| North block west (x 0), F1-F5 | 10 windows grouped: 81.6; 85.7/87.4; 91.2/93.1; 98.7/100.6; 106.0/107.8; 113.9 | 10 even singles at 80.4 + 3.66k | count OK; **paired rhythm missing** |
| North block courtyard face (x 15.33) | 84.7/86.6, 91.6/93.5, 98.7(/100.6): grouped pairs | 6 even singles | count about OK; rhythm differs |
| North block north face (y 119.4) | room module about 3.6 m (plan estimate) | 7 per floor at x 8.4 + 3.66k | plausible estimate, unverified |
| N_cross courtyard (south) face (y ~104) | windowed face visible only in aerial lean (white frames, about 4 rows) | 5 per floor (x 17.0, 19.0, 23.9 pair, 28.8, 30.8) | unverified |
| N_proj east face | no evidence | 4 per floor | unverified |
| Connector / stair penthouse faces | aerial lean shows a windowed south face of the penthouse | windows on S face | unverified |
| South face | party wall with PMU (separate asset) | none | n/a |

## Summary

- Photo-verifiable public faces: the model has **too many window groups**: +2 pairs per upper floor on the
  S_body east face and +1 pair per floor on the middle-block east face (about 7 extra window groups on the most
  photographed elevation). F-bay and D-bay windows are shifted south by 3.4 m and 1.0 m.
- Dormer counts are right, but 5 of 9 dormers are 4-7 m from their reference positions, and the S_body east
  dormers are the wrong form (narrow doghouse instead of broad louvred gable).
- About 70 % of the facade area (all west faces, the north face, the courtyard faces and most of the 1955
  north block; estimate in viewpoint_coverage.json) has no photo. Plan
  sheets give counts that broadly agree, but the grouped-pair rhythm, singles and step-outs in the plans are
  not modelled.
