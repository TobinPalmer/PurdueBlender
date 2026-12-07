# Forney Hall of Chemical Engineering: second-pass primary review, r01

| Field | Value |
| --- | --- |
| Building id | `massing_forney_hall_of_chemical_engineering_frny_d94ba3a` (rank 14) |
| Asset | `modular/buildings/massing_forney_hall_of_chemical_engineering_frny_d94ba3a.blend` |
| SHA-256 | `d801bd3b394179c42bb2bf9d4d9089e8016094c3388b505f5c098acad33de32e`: matched at the start and again when `evaluator.py` ran (`valid: true`) |
| Reviewer | Independent second-pass visual review agent, fresh primary reviewer |
| Mode | Exterior and interior |
| **Exterior score** | **8.55 / 10**: not accepted (threshold 9.5) |
| **Interior score** | **8.75 / 10**: interior not accepted |
| Failed gate | `no_unresolved_material_discrepancy` |
| Overall accepted | **false** |
| Machine-readable result | [result.json](result.json), produced by [evaluator.py](evaluator.py) from `data_meta.json`, `data_exterior.json` and `data_interior.json` |

## Method

- I copied the asset to `cache\...\review_r01\copy_r01.blend` and rendered only that copy, in Cycles on the CPU, through `run_blender.py`. No `.blend` was saved.
- I ran my own fresh-open check on the copy (`fresh_open_check.json`, exit 0).
- I rendered 39 views of my own: 6 matched to reference cameras I solved myself, 4 face-normal elevations, the roof plan, 10 close-ups, 3 glazing close-ups, 4 cutaways, 4 floor plans and 7 interior views. I also ran a BVH ray analysis of every glazed opening.
- I checked the footprint against the manifest bounds and GIS, and the heights against LiDAR (D08).
- I checked window counts face by face and floor by floor, and measured details with same-bay ruler crops against F01.
- The official `sp_render` set was queued behind the shared five-slot Blender limit and cancelled unrendered; see Uncertainties. The modeler's official r01 contact sheet uses the same SHA, and I checked that it does not contradict my views.

## Exterior rubric

| Criterion | Max | Awarded | Deductions |
| --- | ---: | ---: | --- |
| Windows and openings | 3.0 | **2.55** | −0.25 rear and addition faces unphotographed (supported points withheld); −0.10 envelope void on the addition NW face; −0.05 slab edges showing through the SW bay-17 spandrel and the addition NW piers; −0.05 sash subdivision simplified and windows 5–8% taller than F01 |
| Signature architecture | 2.5 | **1.95** | −0.20 diamond-lattice spandrels where F01 shows decorative-bond panels; −0.15 course lines simplified (F3 sill course, dentil strips, G water table); −0.15 SE entrance simplified (no broken pediment, cartouche, glazed door or domed-finial cheek walls); −0.05 extra downspout at the S corner on the SE face |
| Proportions, massing and roof | 2.0 | **1.85** | −0.10 rooftop plant layout differs from P02 and D07; −0.05 addition articulation known only from plan and height data |
| Materials and colour | 1.5 | **1.25** | −0.10 dark high-contrast spandrel brick; −0.05 penthouse light grey where P02 shows it dark; −0.05 emissive panels make the glazing read lit; −0.05 brick uniform, mortar light |
| Consistency across views | 1.0 | **0.95** | −0.05 z-fighting on the addition parapet coping |
| **Total** | 10 | **8.55** | |

**What the model gets right (verified):**
- SW face: 17 bays. SE face: 15 bays.
- Pavilion with portal, arched window and roundel.
- Hip roofs with copper gutters.
- Eave 15.4–15.9 m (LiDAR 15.9), ridge 18.7 m (LiDAR 18.6), mechanical penthouse 26.5 m (LiDAR 26.5); the NE arc is single-storey.
- Henson Atrium skylight at x′ 12.6–16.8, matching the D07 glazed strip.
- Walls sit on the GIS outline.
- Clean glazing, with no slabs behind any window.

## Window counts

| Face | Floor | Reference | Model | Source | Match |
| --- | --- | --- | --- | --- | --- |
| SW (17 bays) | G | 16 + portal | 16 + portal | F01, A425, P01, P02 | yes |
| SW | F1 | 16 + arched window | 16 + arch | F01, A425 | yes |
| SW | F2 | 16 + roundel | 16 + roundel | F01, A425 | yes |
| SW | F3 | 17 | 17 | F01, A425, P02 | yes |
| SE (15 bays) | G | 14 + entrance | 14 + door | A427/D05, P01, F02 | yes |
| SE | F1 | 14 + glass block | 14 + glass block | F02/D03 | yes |
| SE | F2 | 14 + bay 8 | 14 + glass block | A427, F02 (occluded) | count yes; bay-8 type unverified |
| SE | F3 | 15 | 15 | A427/D05, P01 | yes |
| Head-block NW | G–F3 | 2 bays seen | 5 / floor | P02 | partial |
| SE-wing NE end | G–F3 | no photo | 5 / floor | none | unverified |
| Addition NE side and arc | G/F1/F2/F3 | no photo | 6/7/7/7 + arc | D07/D08 massing | unverified |
| Addition NW face | G/F1/F2/F3 | no photo | 6/6/8/8 (+1) and a void at G | D07/D08 massing | unverified |
| Atrium faces | all | no photo | old windows; curtain wall | none | unverified |

## Comparison sheets (reference | render)

**Exterior**
- [cmp_F01_S_corner.jpg](cmp_F01_S_corner.jpg)
- [cmp_P02_SW_from_W.jpg](cmp_P02_SW_from_W.jpg)
- [cmp_F02_SE_fountain.jpg](cmp_F02_SE_fountain.jpg)
- [cmp_A425_SW_historic.jpg](cmp_A425_SW_historic.jpg)
- [cmp_A427_SE_historic.jpg](cmp_A427_SE_historic.jpg)
- [cmp_P01_aerial_1939.jpg](cmp_P01_aerial_1939.jpg)
- [cmp_roof_D07.jpg](cmp_roof_D07.jpg)
- [cmp_SW_portal.jpg](cmp_SW_portal.jpg)
- [cmp_SE_entrance.jpg](cmp_SE_entrance.jpg)

**Interior**
- [cmp_int_I01_atrium.jpg](cmp_int_I01_atrium.jpg)
- [cmp_int_I02_corridor.jpg](cmp_int_I02_corridor.jpg)
- [cmp_int_I03_display.jpg](cmp_int_I03_display.jpg)

**Detail evidence**
- [evidence_spandrel_F01_vs_model.jpg](evidence_spandrel_F01_vs_model.jpg)
- [evidence_courses_F3_ruler.jpg](evidence_courses_F3_ruler.jpg)
- [evidence_courses_G_ruler.jpg](evidence_courses_G_ruler.jpg)
- [evidence_NW_void.jpg](evidence_NW_void.jpg)

**Contact sheets of my own views**
- [contact_exterior_reviewer.jpg](contact_exterior_reviewer.jpg)
- [contact_cutaways_reviewer.jpg](contact_cutaways_reviewer.jpg)
- [contact_interior_reviewer.jpg](contact_interior_reviewer.jpg)

Coverage, including which gaps cost points, is in [viewpoint_coverage.json](viewpoint_coverage.json).

## Interior rubric

| Criterion | Max | Awarded | Deductions |
| --- | ---: | ---: | --- |
| Floor levels and slabs | 3.0 | **2.70** | −0.20 documented B level (B121, B137, B142 A–F) not modelled; −0.10 slab edge and slits open through the envelope at z ≈ 7.6 |
| Layout follows evidence | 3.0 | **2.90** | −0.05 offices, classrooms and conference rooms are bare shells; −0.05 the G corridor runs out through the NW void with no door or wall |
| Signature interior spaces | 2.0 | **1.50** | −0.20 Li display (I03): hexes about 2.5× too large, undersized title, plain banners, plank benches, terrazzo not legible; −0.15 G014 platform floats with no columns, stair or guardrails, and the vessels are bare cylinders; −0.10 auditorium: blocky seats and light-leak slits; −0.05 atrium: monolithic stair and I01 hexes at 0.76 m |
| Materials, ceilings, lighting and glazing | 2.0 | **1.65** | −0.15 SW corridor unlit (black beyond about 5 m); −0.05 no pinboards or framed art (I02); −0.05 wainscot inside rooms and a light floor where I02 shows a dark one; −0.05 skylit atrium reads dim; −0.05 panels make the windows read lit from outside |
| **Total** | 10 | **8.75** | |

**Verified as correct:**
- Slabs sit at G 0, L1 3.35–3.65, L2 7.45–7.75 and L3 11.45–11.75, behind the bands and spandrels. No slab crosses any glazing (ray analysis and glazing close-ups).
- The SE stair landings sit below the glass-block panels.
- The atrium location and width follow D07 and LiDAR.
- All four signature spaces are present: Henson Atrium, Li display, G140 with 200 seats, G014 high bay.
- Every estimate is labelled M/D/E in `interior_layout.md`.

## Findings and required corrections (priority order)

1. **Spandrel panels (about 40 bays), high.** Replace the dark diamond lattice with a framed rectangular decorative-bond (basket-weave/header) panel in field-brick colour, as in F01 at 5× and P02.
2. **Course lines, high.** Add a continuous F3 sill course, then two thin limestone strips with a brick dentil course between them. Seat the G windows directly on a continuous limestone water table of about 0.6 m, and drop the individual G sills.
3. **SE entrance at bay 8, high.** Add a scrolled/broken pediment with a cartouche over limestone pilasters, a glazed door, and stone stair cheek walls carrying three cross-hatched domed finials (F02/D03).
4. **Addition NW void (x′ 50.4–53.45, z 0–3.4), high.** Close it with brick or with a service door and frame. This also closes the interior plan.
5. **SW corridor lighting, high.** Add ceiling panels on the documented 3.0–3.6 m grid on every level, and check every corridor.
6. **Li display (I03), high.** Rescale the hexes to about 0.3 m. Enlarge the title and subtitle to I03 proportions. Add the banner texts and graphics, put the benches on steel frames, make the terrazzo legible, and light the lobby.
7. **Slab edges, medium.** Fill the hole in the SW bay-17 spandrel and close the slits in the addition NW piers.
8. **Sash and heights, medium.** Use a short upper transom row over taller lower lites, two wide. Trim window heights by about 5% to the F01 ruler.
9. **Rooftop plant and penthouse, medium/low.** Add the 3–4 thin stacks near the pavilion seen in P02. Fill the SE-wing deck and the addition roofs as in D07. Clad the penthouse dark grey or black.
10. **Glazing in daylight, medium.** Make windows read dark with sky reflection, as in F01/P02, while the interiors stay lit.
11. **G014 and atrium, medium.**
    - G014: add platform columns, a stair and guardrails, and give the vessels piping and frames.
    - Atrium: build an open stair, rescale the I01 hexes to 0.3–0.35 m, and let daylight in through the skylight.
12. **Minor, low.**
    - Remove the extra SE downspout at the S corner.
    - Fix the coping z-fighting.
    - Vary the brick and darken the mortar.
    - Remove the auditorium slits and refine the seats.
    - Add I02-style pinboards and art, limit the wainscot to corridors and use a darker corridor floor.
    - Add basic furniture to the rooms.
    - Model the B level if the pipeline allows it.
    - Find photos of the rear and addition faces.

## Gates

| Gate | Status | Evidence |
| --- | --- | --- |
| identity | pass | Names and SHA match. Geometry is Forney's 1939 L plus the 2004 addition on GIS485/GIS12, with LiDAR heights. |
| reference_coverage | pass | Street faces, entrances and roofs are covered. Gaps are documented and cost supported points. |
| no_unresolved_material_discrepancy | **fail** | AGENTS.md l.66: the wrong spandrel motif on about 40 bays (F01), the SE entrance surround and stair (F02), and the open void on the addition NW face are unresolved material exterior mismatches. |
| reopen | pass | My own fresh open of the copy: exit 0; scene, collection and root found; SHA OK. |
| collection | pass | `Asset_<id>` contains `AssetRoot` at identity. |
| portability | pass | No linked libraries, no external images, a material on every object. |
| no_footprint_regression | pass | Bounds exceed the manifest by about 1.35 m only through eave and gutter overhang. Walls sit on the GIS lines. 1939 wing depth is 12.6 m (D07: about 12.4 m). |

## Uncertainties

- About 45% of the perimeter has no photographs: the addition NE/NW faces, the SE-wing NE end, the head-block NW/NE faces and the atrium faces. I treated these faces as supported-points reductions, not as errors.
- The type of SE bay 8 at F2 cannot be read in the references.
- The m_F02 and m_A425 camera fits are approximate. I compared rhythm and features, not pixel overlay.
- The basement omission comes from a renderer constraint (the ground plane is placed at the asset's lowest point). Whether to waive it is outside this review.
- Interior positions are the modeler's labelled estimates; no public plans exist.
- **official_set_status:** I queued the official `sp_render` set at 11:38Z. Other buildings held all five Blender slots for about 77 minutes, so I cancelled it at 12:55Z rather than tie up a slot after the review was finished.
  - Scoring rests on my own 39 views, which cover every face, the S, W, NE and N obliques, the roof and all interior spaces.
  - I looked at the modeler's r01 `contact_official.jpg` (same SHA d801bd3b3941) only as secondary context. It agrees with my views: the same massing, lit-looking windows, the diamond spandrels in eye_east, and a light-grey penthouse.

## What separates each score from 10

**Exterior, 8.55, short by 1.45:**
- **Fixable modelling defects, 1.15:** spandrel motif and colour (0.30), course lines (0.15), SE entrance (0.15), NW void (0.10), slab-edge holes (0.05), sash and heights (0.05), downspout (0.05), roof plant (0.10), penthouse colour (0.05), lit-looking glazing (0.05), brick variation (0.05), coping z-fighting (0.05).
- **Reference coverage, 0.30:** points withheld for unphotographed faces (0.25 windows, 0.05 proportions). These come back only with photos of the rear and addition faces.
- Fixing items 1–4 resolves the failed gate. Reaching 9.5 also needs most of the medium items.

**Interior, 8.75, short by 1.25:**
- Basement level (0.20).
- Envelope and slab closure (0.15 across two criteria).
- Bare rooms (0.05).
- Signature-space fidelity (0.50): Li display hex scale and graphics, G014 platform and equipment, auditorium, atrium stair and hexes.
- Lighting and finishes (0.35): SW corridor, I02 dressing, wainscot and floor, atrium daylight, glazing glow.
