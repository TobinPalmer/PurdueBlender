# Mechanical Engineering r05: independent primary review (session round 2)

- **Asset:** `modular/buildings/mechanical_engineering.blend`, SHA-256 `23c40401fa483cfd5065b3ee82f44c72f1d4231762b03a18ac74c3f25ffaeb13`. It matched at the start and again at the end, so the review is **valid**. The file was saved by Blender 5.2.45, not 5.3.
- **Mode:** exterior and interior.
- **Exterior score: 8.45 / 10. Interior score: 8.85 / 10.** Neither reaches the 9.5 threshold, so the building is **not accepted**.
- **Failed gates:** `reference_coverage` and `no_unresolved_material_discrepancy`.
- **Passed gates:** `identity`, `reopen`, `collection`, `portability` and `no_footprint_regression`.
- **Machine-readable result:** [result.json](result.json). It was written by [evaluator.py](evaluator.py).

## Method
- Renders were made from a byte-identical cache copy with Cycles on the CPU:
  - the 13 official views from `sp_render`;
  - 30 reviewer views from [rv_views_r05.py](rv_views_r05.py): 16 exterior matches, 7 interiors, 3 glazing close-ups and 4 cutaways.
- I opened the copy fresh and checked it ([reopen_inspection.json](reopen_inspection.json)).
- Reference coverage is recorded in [viewpoint_coverage.json](viewpoint_coverage.json).
- Side-by-side comparison sheets (reference | render):
  - [cmp_portal.jpg](cmp_portal.jpg)
  - [cmp_gatewood.jpg](cmp_gatewood.jpg)
  - [cmp_aerial_corner.jpg](cmp_aerial_corner.jpg)
  - [cmp_m17_roof.jpg](cmp_m17_roof.jpg)
  - [cmp_interior_a.jpg](cmp_interior_a.jpg)
  - [cmp_interior_b.jpg](cmp_interior_b.jpg)
  - [cutaways_glazing.jpg](cutaways_glazing.jpg)
- Starting point: the independent review_r04 (exterior 8.05, interior 8.70).
- Fixed in r05 and confirmed here:
  - the copper gutter is now dark green instead of mint;
  - the 1932 roof crown deck is charcoal;
  - the glass block on the 1932 NE end;
  - the triple F3 window on the pavilion;
  - the chalkboard band in the classroom.

## Exterior: 8.45

| Criterion | Max | Awarded | Main deductions |
| --- | ---: | ---: | --- |
| Windows and openings | 3.0 | 2.50 | Gatewood g1 glazing is a single narrow sash per bay; M02, M24 and I17 show paired or wide modern aluminium units (−0.25). The glass block on the 1942 east stair is undersized and the office bays use 2x2 panes instead of 2x3 sash (−0.10). Rear faces have only plan and aerial evidence (−0.15). |
| Signature architecture | 2.5 | 2.05 | The crest is a vertical shield, not a horizontal octagon (−0.15). The portal arch surround is heavy and the fanlight is small (−0.15). The penthouses are plain boxes (−0.10). The diamond panels on the 1942 parapet are missing (−0.05). |
| Proportions, massing and roof | 2.0 | 1.85 | The red band on the 1929 roof is nearly full width; M17 shows a narrower gable with dark flanks (−0.10). Gatewood corner massing against M24 is unresolved (−0.05). |
| Materials and colour | 1.5 | 1.15 | Brick is a light salmon colour instead of dark clinker red-brown (−0.20). The east-wing flat roofs are light instead of charcoal (−0.10). The 1929 gable is tile-red instead of muted brown (−0.05). |
| Consistency across views | 1.0 | 0.90 | Residual loss from rear faces verified only by plans and aerials (−0.10). |

## Interior: 8.85

| Criterion | Max | Awarded | Main deductions |
| --- | ---: | ---: | --- |
| Floor levels and slabs | 3.0 | 2.80 | The r04 behind-glass drycheck hits are still open (−0.10). The ramp and stair between the level changes are not modelled (−0.10). |
| Layout follows evidence | 3.0 | 2.70 | Bar partitions follow the 2015 plans, not the 2025 ones (−0.15). The I28 glazed corridor is missing (−0.10). The 1929 shop equipment is placeholder boxes (−0.05). |
| Signature spaces | 2.0 | 1.65 | The storefront glazing and display cases in the atrium are missing (I18, −0.15). The portal stair is enclosed; I27 shows it open (−0.15). The classroom is not tiered and lacks linear lighting (−0.05). The Heavilon clock is a strong match. |
| Materials, ceilings and lighting | 2.0 | 1.70 | Glass guardrails render as dark opaque panels (−0.15). Bar corridor finishes do not match 2025 (−0.10). Carpet on F2 and chairs behind the Gatewood glass (−0.05). |

- **Scope exclusion:** all basements. They are fully below grade and documented in `interior_layout.md`.
- The cutaways show complete slabs, rooms and furniture on every above-grade level, and the floor counts agree with the window rows.

## What separates each score from 10
- **Exterior (1.55 short):**
  - Gatewood glazing system and window sizes (largest single item);
  - brick colour across the building;
  - 1932 portal crest and arch proportions;
  - flat-roof colours and the 1929 roof;
  - penthouse detailing;
  - 1942 entrance-bay details;
  - remaining rear-elevation coverage, which needs ground photos rather than modelling.
- **Interior (1.15 short):**
  - storefronts in the atrium ground floor;
  - an open portal stair;
  - clear glass guardrails;
  - the 2025 bar corridors (layout and finishes);
  - the open drycheck items;
  - the level-change connections.

## Window counts
- Reference and model agree on every face except three: the Gatewood g1 F1 and F2 window composition, and the 1942 glass-block panel. The full table is under `evidence.window_counts` in [result.json](result.json).

## Uncertainties
- M13 and M17 disagree on the width of the 1929 roof. I give M17 more weight because it is newer (2023).
- I am not sure which face of the Gatewood corner M24 shows.
- Three of my interior cameras missed their targets: atrium F2, portal stair and the 1942 wing. I judged those spaces from the modeler's pose-matched renders and from the cutaways, and deducted nothing for my own camera misses.
