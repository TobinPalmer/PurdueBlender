# American Railway Building: second-pass review r01 (primary, exterior-only)

- **Building:** `american_railway_building` (README second-pass rank 22)
- **Asset:** `modular/buildings/american_railway_building.blend`, committed in 072a734
- **SHA-256:** `fbd1abc7cfc26d5d574dfd57b5208c5e0f543494acb6b9e6dbfdff23cf6b135c`. The expected SHA was verified before the review, re-hashed by `evaluator.py` at write time, and matches the cache copy (`valid: true`).
- **Reviewer:** Independent second-pass visual review agent (conversation 7c7f1247-8bdb-4b00-8523-7aa7d4d563e6). Fresh, primary review.
- **Mode:** exterior-only (brief 1.6). The interior is not scored; there is a presence note below.
- **Machine-readable result:** [result.json](result.json), written by [evaluator.py](evaluator.py)

## Result

| | |
| --- | --- |
| **Exterior score (unrounded)** | **8.80 / 10** |
| Acceptance threshold | 9.5 |
| Failed gates | `no_unresolved_material_discrepancy` |
| **accepted / overall_accepted** | **false / false** |
| Interior | presence **partial**, not scored (exterior-only) |

| Criterion | Max | Awarded |
| --- | ---: | ---: |
| Windows and openings | 3.0 | 2.65 |
| Signature architecture | 2.5 | 1.90 |
| Proportions, massing and roof | 2.0 | 1.95 |
| Materials and colour | 1.5 | 1.30 |
| Consistency across views | 1.0 | 1.00 |
| **Total** | **10.0** | **8.80** |

The r01 model is a strong, well-measured shell:

- The footprint is exactly the GIS FID 107 rectangle.
- The coping is at the LiDAR 9.66 m.
- Every opening count and centre agrees with the 2015 plans and with the photos.
- The SW entrance and the S03/S05 matches line up closely.
- The '1926' block sits on the correct (corner C) side.

What keeps it below 9.5 is mostly the frieze:

- The two continuous **soldier-course belts** that band the frieze in every photo are missing on all four faces.
- The trim around them is wrong: wedge keystones and oversized corner blocks, and the tablet font is a sans-serif.
- The **SE storefront** is narrower than the real one and has the wrong configuration.
- The brick is too uniform and its mortar too white.

## Reference coverage

My own inspection is in [viewpoint_coverage.json](viewpoint_coverage.json). I started from the modeler's `reference_index.json` and the dossier, and added two web searches of my own. Those confirmed identity facts and the 2017 renovation, but found no new NW or NE imagery.

| Face / feature | Best references | Status |
| --- | --- | --- |
| SW (inscription face) | S03 (current, frontal oblique), p.104 (pre-2015, near-frontal), S01 (1926) | good |
| SE (long face) | S05 (Structurepoint 2017), S03 (oblique), S01 | good |
| Corner blocks B, C, D; frieze | S05, S03, p.104 x4 crop | good |
| NW (alley) | p.104 (steep, pre-2015 oblique, low resolution); 2015 plans | weak. **Note:** the modeler's "no photograph of NW" (D08, coverage_matrix) is wrong; p.104 shows it |
| NE lower wall | 2015 plans; S05 shows the upper part only, foreshortened | weak |
| Roof | aerial imagery / LiDAR (S06, S07) | adequate for the massing |

Coverage gaps cost **0.20** supported points in total (windows 0.10, signature 0.05, roof 0.05).

## Matched views and comparison sheets

I rendered 27 views of my own, using Cycles CPU on the cache copy (cameras in [tools/review_render_meta.json](tools/review_render_meta.json)):

- 4 orthographic elevations, 4 corner obliques and a roof view
- matches to S03, S05 and p.104, plus a frontal SE view for S01
- 6 close-ups, 3 views through the glazing, a cornice close-up
- 2 cutaways and 2 plan cuts

Comparison sheets (reference | render):

- [cmp_s03.jpg](cmp_s03.jpg): S03 (SW + SE corner C) vs `match_s03`. Silhouette, openings and the SW door line up; the frieze belts are missing.
- [cmp_s05.jpg](cmp_s05.jpg): S05 (SE + NE corner B) vs `match_s05`. Openings line up; storefront, fence, belts and corner block differ.
- [cmp_zoom_s05_cornerblock_door.jpg](cmp_zoom_s05_cornerblock_door.jpg): corner-B block at x4 and SE door at x3, at identical pixels.
- [cmp_p104.jpg](cmp_p104.jpg): p.104 vs `match_p104`. Qualitative only, because the fit does not reproduce the photo.
- [cmp_s01_1926.jpg](cmp_s01_1926.jpg): 1926 photo vs `obl_S_cornerC` and the frontal SE view (historic state only).
- [cmp_details_a.jpg](cmp_details_a.jpg), [cmp_details_b.jpg](cmp_details_b.jpg): crops of the frieze, tablet, SW ground, NE face and SE door.
- Contact sheets of every render:
  - [views_elevations.jpg](views_elevations.jpg)
  - [views_obliques_roof.jpg](views_obliques_roof.jpg)
  - [views_closeups.jpg](views_closeups.jpg)
  - [views_glazing.jpg](views_glazing.jpg)
  - [views_cutaways.jpg](views_cutaways.jpg)

## Window counts (reference vs model)

Corners: D-C is the SW face, C-B is SE, B-A is NE, and A-D is NW.

| Face | Floor | Reference | Model | Match |
| --- | --- | --- | --- | --- |
| SE | upper | 6 round arches (S05, S01, plans) | 6. Centres u 2.05, 4.17, 6.85, 9.01, 11.68, 13.81 m | yes |
| SE | ground | 4 windows + central entrance | 4 windows + central entrance | count yes; **entrance width and configuration wrong** |
| NW | upper | 6 round arches (p.104, plans) | 6 | yes (treatments inferred) |
| NW | ground | 6 windows, no door | 6 windows, no door | yes (treatments inferred) |
| SW | upper | rect - arch - rect (S03, S01) | rect (u 1.91) - arch (u 4.141) - rect (u 6.37) | yes |
| SW | ground | window - door - window | window - door (limestone surround, lamps, card reader) - window | yes |
| NE | upper | rect - arch - rect (S05, plans) | rect - arch - rect | yes |
| NE | ground | 2 windows near B; A end blank | 2 windows (u 1.91, 4.14); A end blank | yes. **Fence hides the heads** that show over the real fence |

The imposts, rowlock arch rings, soldier lintels and stone sills are present on all faces. S01 (1926) shows the historic SE door in bay 4 with steps; the model correctly follows the current (post-2017) state.

## Deductions

### Windows and openings: 2.65 / 3.0

- **-0.20, SE storefront** (`match_s05`, `close_se_door`):
  - The model has a ~1.77 m black double glass door.
  - S05 shows a storefront about 2.5 m wide (1.43x the model's opening at identical pixels): one door with its pull on the left stile, between two fixed sidelights.
  - S05 also shows a longer soldier lintel, with the lamps at the frame edges.
  - D04 is marked "resolved", but S05 contradicts it.
- **-0.05, yard fence** (`match_s05`, `close_ne_face`): at 2.48 m, the fence hides the NE ground window heads and lintels that are visible above the real fence in S05.
- **-0.10, coverage:** the NW and NE treatments are inferred (NW from one steep pre-2015 oblique; the NE lower wall is unphotographed).

### Signature architecture: 1.90 / 2.5

- **-0.35, frieze soldier belts missing on all four faces** (`close_sw_upper`, `close_se_corner_frieze`, `close_cornice_cornerC`, all elevations, `match_s03`, `match_s05`):
  - The real frieze has two continuous soldier courses: one directly under the cornice, and one at corner-block level framing the tablet, with the keystones rising to it.
  - Evidence: S03, S05, p.104 and S01.
  - The model's frieze is plain running bond between the arch rings (z 6.41) and the cornice, with no geometry or material change.
- **-0.10, tablet:** the model uses small sans-serif letters on one uninterrupted slab. The real letters are incised serif Roman capitals filling most of the tablet height, on jointed stones (p.104 x4 crop).
- **-0.10, trim proportions:**
  - The keystones are tapered wedges; the real ones are narrow rectangular blocks.
  - The corner blocks are ~1.5x too long and ~1.2x too tall against S05 (real block ~0.30-0.35 x 0.42 m), and sit slightly high in the S03 match.
- **-0.05, coverage:** the NE and NW details are mirrored by symmetry.

### Proportions, massing and roof: 1.95 / 2.0

- **-0.05, roof equipment:** 2 vents and no hatch, approximate (D15, aerial imagery only).
- The massing, the footprint (exactly FID 107, 15.855 x 8.282 m), the 9.66 m coping, and the cornice and parapet datums are well supported.

### Materials and colour: 1.30 / 1.5

- **-0.10, brick:** the model has one uniform red with bright, near-white, even mortar. The real wall is a blended red to purple-brown brick with dark flashed units and grey mortar (S03 overcast, S05 sun).
- **-0.05, base strip:** the model has a pale 0.20 m concrete strip; the current photos show brick down to the mulch (D14).
- **-0.05, fence colour:** near-black in the model; S05 shows a bronze/khaki slat fence. The dark chain-link deeper in the yard in S03 partly supports a dark tone, so the deduction is kept small.

### Consistency across views: 1.00 / 1.0

- No defects show through the glazing in any view:
  - The upper ceiling (6.40 m) is above the arch crowns (6.06-6.13 m).
  - The upper slab top (3.52 m) is below the upper glass bottom (3.54 m).
  - There are no voids, clipping or light leaks.
- The geometry is the same in every view.

## Gates

| Gate | Status | Evidence |
| --- | --- | --- |
| identity | pass | AMERICAN RAILWAY BUILDING tablet + '1926' block; GIS FID 107; counts match the plans and photos |
| reference_coverage | pass (with gaps) | see above; -0.20 supported points |
| no_unresolved_material_discrepancy | **fail** | Frieze soldier belts missing on all faces and absent from `discrepancy_checklist.md`; D04 marked resolved, contradicted by S05 |
| reopen | pass | My own fresh open of the cache copy in Blender 5.2.3 (inspect exit 0), plus a 27-view Cycles batch, exit 0 |
| collection | pass | `Asset_american_railway_building` with `AssetRoot` at identity; 307 meshes all parented to it; 0 without a material |
| portability | pass | No libraries, images or fonts; 0 linked IDs |
| no_footprint_regression | pass | Shell bounds = FID 107 rectangle (+/-7.927 x +/-4.141 m local), z 0-9.66. FID 110 is correctly the equipment yard (D02) |

## Interior presence (not scored)

**partial.** Seen in `cut_long`, `cut_cross`, `plan_ground`, `plan_upper` and the three glazing close-ups.

What exists:
- two floor slabs (z 0.04-0.24 and 3.33-3.52 m)
- a 13-tread stair
- an upper ceiling at 6.40-6.45 m, with an unlit plenum above
- pendant lights
- an open-plan office fit-out on both floors: 22 workstations with chairs, a cafe counter, a lounge sofa, a teaming table, a glass partition and a focus booth

What is missing:
- enclosed rooms (the mechanical room behind the blank NE ground wall, restrooms)
- a researched `interior_layout.md`

The cutaways blow out from the strong interior lights, but the exterior views do not.

## What separates this from 10

1. **Frieze soldier belts.** This is the biggest item and the reason the gate fails:
   - Add two continuous soldier courses on all four faces.
   - Upper belt: directly under the cornice (about z 7.62-7.83).
   - Lower belt: at corner-block level (about z 6.77-6.97), its bottom flush with the corner blocks and the keystone tops butting it.
   - On SW the two belts frame the tablet.
2. **SE storefront:**
   - Widen it to ~2.5 m centred on the face, with a single ~1.0 m door (left-stile pull) between two ~0.7 m sidelights.
   - Lengthen the lintel and put the lamps at the frame edges.
   - Reopen and resolve D04.
3. **Tablet:** serif Roman capitals (incised look) at ~70-80% of the tablet height, with stone joints.
4. **Keystones:** narrow rectangular blocks rising to the lower belt.
5. **Corner blocks:** ~0.30-0.35 m per face x ~0.42 m. Re-check them in the S03 and S05 matches.
6. **Brick:** blended red/purple-brown with flashed units, and grey, thinner-looking mortar.
7. **Base strip:** remove it, or make it thin and dark at grade.
8. **Yard fence:** ~1.9-2.0 m high at the NE face, in bronze/khaki, so the NE window heads show.
9. **Notes:** list the belts as a discrepancy and cite p.104 for NW (D08, coverage matrix).
10. **Roof vents:** refine them from aerial imagery, or keep them as a labelled estimate.

Items 1-8 are worth about 1.0 point together. The remaining 0.2 is the coverage-limited part (NW and NE inferred, roof equipment from aerial imagery), which needs better NW/NE photos to recover.

## Uncertainties

- The p.104 camera fit does not reproduce the photo, so p.104 is used qualitatively.
- S03 is probably later than S05; their fence types differ.
- The storefront width, the corner-block size and the belt heights are estimated from photo pixel ratios, so the z values are approximate.
- The D13 phase polygons were not retrieved.
- The roof equipment is known from aerial imagery only.

## Reproducibility

The scripts are in [tools/](tools/):
- `inspect_copy.py`, producing `inspect.json`
- `review_render.py`, the 27 views (Cycles CPU, 16 samples)
- `make_sheets.py`, `zoom_s05.py`, `prep_refs.py` and `crops2.py`
- `review_render_meta.json`, the camera metadata

The renders and the asset copy are in the reviewer cache (`cache/american_railway_building/review_r01/`), which is not committed. The asset in the working copy was never opened for writing or saved.
