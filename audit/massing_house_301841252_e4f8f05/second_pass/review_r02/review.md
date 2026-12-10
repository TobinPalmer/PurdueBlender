# Review r02 — Rank 108 Pi Kappa Alpha (`massing_house_301841252_e4f8f05`)

- **Reviewer:** verifier-pika-r02 (independent; did not build this asset)
- **Reviewed:** 2026-12-10, revision r02
- **Asset:** `modular/buildings/massing_house_301841252_e4f8f05.blend`
  - sha256 `da9d99c604344ccdf320edc680cab1527de13529079229520ba2c8165fd5432d`
  - Matches `r02/fresh_open_check.json`.

## Result

| Measure | Score |
| --- | --- |
| Exterior | **9.35 / 10** |
| Interior | **9.5 / 10** |
| Overall (minimum of the two) | **9.35 / 10** |

**Accepted: NO.**

## Gates
- **Pass:** identity, reopen, collection, portability, no footprint regression.
- **Fail:** reference_coverage. Only one ground photo is archived.
- **Fail:** no_unresolved_material_discrepancy. The south-wing side door is modeled as a window.

Independent reopen (`verify_r02.py` → `verify_gates.json`) found:
- 1 scene and 1 collection with the exact names, and the AssetRoot is present.
- 0 libraries, 0 cameras, 22/22 images packed.
- 0 objects outside the asset collection.
- Bounds are identical to r01 and the fresh-open check.

## r01 findings
All five are fixed:
- **EXT-R1-1:** the plaza ΠΚΑ now reads upright, the leaf cards are gone and the ext_01 crop is fixed.
- **INT-R1-1:** the billiard lamp has rods, the range hood has a duct, the stair has stringers and the exit door is cased.
- **INT-R1-2:** both restrooms are tiled and furnished, plus a new int_13.
- **INT-R1-3:** the kitchen, billiards room and library are upgraded.
- **INT-R1-4:** the props are dressed and trim runs throughout.

## Remaining findings

| ID | Sev | Issue | Fix |
| --- | --- | --- | --- |
| EXT-R2-1 | moderate | In the photo, the 1F bay of the south outer wing's east face, next to the step-back downspout, is a shuttered half-glass door that runs to grade. The model has a window (ext_01, ext_02). | Replace it with a half-lite door and a stoop. |
| EXT-R2-2 | minor | The door lanterns are white tubes. The photo shows black carriage lanterns (ext_10, v3). | Model black framed glass lanterns. |
| EXT-R2-3 | minor | The crest is a garnet heater shield. The photo shows a white/silver diamond badge with a dark centre. | Swap the plaque. |
| EXT-R2-4 | minor | White coplanar slivers show through the brick about 0.3 m in from all four outer-wing corners, broken at the slab levels (ext_01, 04, 06, 07; v2, v5). | Pull the interior lining/partition ends inside the brick. |
| EXT-R2-5 | minor | The render-context trees show a smooth bald dome under their canopy. | Shrink or remove the core and add clumps underneath. |
| REF-R2-1 | moderate | Only one real photo (east). The N, S and W elevations and the rear doors are unverified. | Archive at least 3 more distinct real views with a coverage matrix. |
| INT-R2-1 | minor | Toilets are cylinders and urinals are boxes (int_06, int_10, int_13). | Model real fixture shapes. |
| INT-R2-2 | minor | Boxy sofas and armchairs with cube pillows (int_02, int_07), and 12-sided plates (int_04). | Bevel and cushion the upholstery; use 32+ segments for tableware. |
| INT-R2-3 | minor | The 3F study commons is sparse (int_12, plan_03). | Add tables, carrels, soft seating and a rug. |

Full criterion breakdown and fixes are in `result.json`.
