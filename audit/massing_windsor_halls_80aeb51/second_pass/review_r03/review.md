# Windsor Halls r03 independent review

**Exterior 8.49/10. Interior 7.04/10.** I reopened the saved r03 asset in Blender 5.3 and verified SHA-256 `95ef156233051123f18869686305285d310ccce410482e2f24a02cd7aacef7aa`. The intended collection contains 62 objects, eight meshes and 53 lights, with an identity root and 20 packed images. The regenerated staged render set records the same asset hash. The review covers Wood, Warren, Vawter and Windsor Dining Court. Shealy and Duhme are separate assets. [Reopen checks](fresh_open.json) · [Mesh bounds and image packing](extent_probe.json) · [Render-set check](../r03/fresh_open_check.json) · [Evaluator](evaluate.py) · [Scored evidence](result.json)

| Exterior criterion | Awarded |
| --- | ---: |
| Windows and openings | 2.62 / 3.00 |
| Signature architecture | 2.10 / 2.50 |
| Proportions and roof | 1.65 / 2.00 |
| Materials, colour and depth | 1.25 / 1.50 |
| Whole-building consistency | 0.87 / 1.00 |

Matched views confirm canted limestone oriels, Tudor-arched doors, paired upper casements, the garden-level window rhythm and the restored Wood service annex. The limestone is still bright and uniform compared with the actual close photographs. Vawter's foreground terrace and retaining steps are reduced, and the numbered bays remain more repetitive than the observed casements. The roof mesh reaches 22.39 m, while the recorded residence-hall LiDAR maxima are 18.77–19.48 m. Narrow chimney tops can be underrepresented in the raster, but the height difference and the tall model stacks warrant another measurement. The northern Dining Court lobe also remains incomplete. [Wood plaza](../r03/ext_11_hero_photomatch_wood_plaza_sculpture.png) · [Vawter](../r03/ext_12_sv04_photomatch_vawter_north_portal.png) · [Warren](../r03/ext_13_sv01_photomatch_warren_south_portal.png) · [Roof](../r03/ext_09_top_down_roof_plan.png) · [2018 height data](../sources/ndhm_heights_windsor_2018.json)

| Interior criterion | Awarded |
| --- | ---: |
| Floor levels and slabs | 2.35 / 3.00 |
| Layout follows evidence | 1.86 / 3.00 |
| Signature spaces | 1.40 / 2.00 |
| Materials, ceilings and lighting | 1.43 / 2.00 |

The r03 rooms and furnishings are coherent, but the prior review largely evaluated them as representative interiors. Primary sources establish additional differences. The architect describes the Windsor Dining Court renovation as multiple below-grade restaurant-like rooms with seating for 500 and eight service areas. r03 shows a much smaller single trussed hall and five main stations at the modeled ground setting. Purdue's generic residence plan also shows a different storage arrangement. [Dining cutaway](../r03/plan_01_dining_court_cutaway.png) · [Purdue Housing](https://www.housing.purdue.edu/my-housing/options/residence-halls/windsor.html) · [Scholer project description](https://schooldesigns.com/Projects/purdue-university-windsor-dining-court-2/)

The newly collected Wood Hall photograph shows a patterned coffered ceiling, historic wall sconces, a carpeted floor, bookcases flanking the fireplace, and a wide arch over the curtained bay. r03 models the stone hearth but depicts a plain ceiling, drum pendant and polished tile. The oriel lounge, bathrooms and furnished residence rooms improve on the r02 renders, while most actual room arrangements and exact interior details remain unverified. [Wood parlor render](../r03/int_06_wood_f1_grand_parlor.png) · [Wood parlor reference](sources/wood_living_room.jpg) · [Architect's Wood Hall portfolio](https://www.rgcollaborative.com/projects/Education/purdue-university-wood-hall) · [Source provenance](sources/index.json)
