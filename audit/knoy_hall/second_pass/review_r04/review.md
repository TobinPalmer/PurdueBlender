# Knoy Hall r04 independent review

**Exterior 9.08/10 · Interior 9.18/10.** Room 346 is now visible from the original camera and Stair B lighting has improved. A partition still crosses the modeled studio. The revision remains below the 10.0/10 threshold. [Evaluator result](result.json)

I independently reopened SHA-256 `7e1c9d68590a087f4db8deb7fff8097933af243843823279ce39b5ba10010473` in Blender 5.3.0. It contains the expected export collection, identity root, 215 objects, 197 meshes and 17 lights, with no external libraries or unpacked images. The unchanged 30-vertex footprint wire, opening schedule, export and portability checks passed. Independent and builder render metadata identify the same frozen file. [Fresh reopen and pane probes](reopen.json) · [Independent cameras](render_meta.json) · [Exterior render metadata](../r04/exterior/render_meta.json) · [Room render metadata](../r04/labs/render_meta.json)

## Exterior

The exact r03/r04 comparison of vertex coordinates, polygon indices, material slots, matrices, shader settings and lamp properties reports changes to six interior lights, one cart, one L3 door, the L3 partitions and the L3 ceiling troffers. It found no change to exterior objects or materials. Fresh r04 views show the same recognizable porch, blank west core, south strip openings and stepped roofs. The r03 deductions remain for uncertain lower diagonal pane counts, simplified porch and south exit hardware, repetitive mortar and glazing contrast, and limited current close coverage of the north and northeast faces. [Exact revision comparison](compare_to_r03.json) · [NE](../r04/exterior/ne.jpg) · [SW](../r04/exterior/sw.jpg) · [Roof](../r04/exterior/top.jpg) · [r03 exterior findings](../review_r03/review.md)

## Interior

| Criterion | Award |
| --- | ---: |
| Floor levels and slabs | 2.88 / 3.00 |
| Layout follows evidence | 2.73 / 3.00 |
| Signature spaces | 1.76 / 2.00 |
| Materials, ceilings and lighting | 1.81 / 2.00 |

- **Room 346.** The original center camera now reaches the cyclorama at 3.49 m instead of hitting a wall just 0.008 m away. The monitor cart, green stage, curved cove and lighter pendant exposure are visible. Lateral rays still hit `KNOY_L3_TypicalPlan_InteriorPartitions` around x = 0.08–0.09 m, y = −17.28 to −17.87 m, inside the reconstructed studio. The independent view shows the remaining white partition cutting off the green stage. The documented production rig and larger open floor are still simplified. [Studio and monitor cart](verify_lab346.jpg) · [Alternate camera](verify_346_partition_overlap.jpg) · [Studio ray probes](studio_camera_probe.json) · [Purdue room photographs](../sources/polytechnic_knoy_interior_labs_sheet.jpg)
- **Stair B and remaining interiors.** The softer stair light improves the view of the landing, closed risers, support and rails. A smaller hotspot remains. Labs 106 and 114 retain the test rigs and trainer stands, with approximate fixture detail. Reopening confirms both stray illustrative doors remain absent. The interior and exterior reference coverage gaps from r03 still apply. [Stair B](verify_stairB.jpg) · [Lab 106](../r04/labs/inspect_lab_106.jpg) · [Lab 114](../r04/labs/inspect_lab_114.jpg) · [r03 interior findings](../review_r03/review.md)

Remove the inherited component where it crosses the studio, then verify an unobstructed stage view from both sides and a continuous approach from the north door. The material-discrepancy and full reference coverage gates still fail. Campus placement and below-grade labs were outside this review.
