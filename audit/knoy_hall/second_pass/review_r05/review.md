# Knoy Hall r05 independent review

**Exterior 9.08/10 · Interior 9.32/10.** The Room 346 partition no longer interrupts the studio. The revision remains below the 10.0/10 threshold because of exterior coverage gaps and several unresolved finish and equipment details. [Evaluator result](result.json)

I independently reopened SHA-256 `aabd52525c5fa9fc619c0b339d6036d9f297a9d254d90383f479388743bde7de` in Blender 5.3.0 and matched it to all new render and probe metadata. The expected scene and export collection contain 215 objects, 197 meshes, 17 lights and the identity root. There are no linked libraries or unpacked image dependencies. The 30-vertex footprint wire matches the base. The exact r04 comparison identifies changes only in `KNOY_L3_TypicalPlan_InteriorPartitions`, with no material changes. This supports the exterior and unaffected interior findings carried forward from r04. [Reopen and opening checks](reopen.json) · [Revision comparison](compare_to_r04.json) · [Independent render metadata](render_meta.json) · [r04 review](../review_r04/review.md)

## Exterior

All five exterior awards remain the same as r04. The east porch and lettering, west recess and hardware, south wall openings, tiered roofs and PV equipment still read consistently. The dated sources leave gaps at the current north and northeast elevations, and the model’s mortar contrast, tonal glazing variation and approach detailing remain simplified. [r04 exterior evidence](../review_r04/review.md) · [Unchanged north and northeast views](../r04/exterior/ne.jpg) · [Unchanged roof view](../r04/exterior/top.jpg)

## Interior

| Criterion | Award |
| --- | ---: |
| Floor levels and slabs | 2.88 / 3.00 |
| Layout follows evidence | 2.84 / 3.00 |
| Signature spaces | 1.78 / 2.00 |
| Materials, ceilings and lighting | 1.82 / 2.00 |

- **Room 346.** Both independent cameras now see the open green floor, curved cove, monitor cart and suspended luminaires across the width of the shot. The 288 repeat rays hit the cyclorama 270 times, structural columns 12 times and the cart six times, with zero hits on the inherited partition. Twenty short horizontal rays cleared the north doorway, and all 12 floor probes across the doorway hit a surface at z = 9.390–9.412 m. The photographed room has a more extensive production ceiling grid and set equipment than the modeled approximation. [Two independent stage views](verify_lab346.jpg) · [Alternate stage view](verify_346_partition_overlap.jpg) · [Room ray probes](studio_camera_probe.json) · [Doorway and floor probes](studio_entry.json) · [Purdue lab photographs](../sources/polytechnic_knoy_interior_labs_sheet.jpg)
- **Stairs and teaching labs.** Stair B keeps the more evenly lit landing, continuous risers, supports and rails verified in r04. The distinctive Lab 106 mechanical test frames and Lab 114 hose trainers remain, along with estimated equipment details. The full upper circulation and service-level finish evidence remains incomplete. [Verified unchanged Stair B](../review_r04/verify_stairB.jpg) · [Lab 106](../r04/labs/inspect_lab_106.jpg) · [Lab 114](../r04/labs/inspect_lab_114.jpg)

The studio obstruction is resolved. The full reference coverage and material-discrepancy gates remain failed. Campus placement and below-grade labs were outside this review.
