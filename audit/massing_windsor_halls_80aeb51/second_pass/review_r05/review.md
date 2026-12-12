# Windsor Halls r05 independent review

**Exterior 8.67/10; interior 7.44/10. Neither passes the 10.00 target.** This is a review of the exact scratch candidate, SHA-256 `f563066547134fbcb063ea8e47458c84499e14c2d784b0a13acd34acfc418176`, independently fresh-opened in Blender 5.3.0. The baseline is the r04 reviewed hash `d62f137c5170d21b3edeb5441a416f079180104f54052661e5e2f8b5e00e4187`. The figures are criterion sums, not rounded acceptance scores. Shealy and Duhme are separate assets. [Evaluator](evaluator.py) · [Result and gates](result.json) · [Geometry probe](geometry_probe.py) · [Comparison script](geometry_compare.py).

## Scores and evidence

| Exterior | Award / maximum | Basis |
| --- | ---: | --- |
| Windows and openings | 2.62 / 3.00 | Carry r04: repeated casements and garden-level relationships remain approximate. Retained facade geometry is supported by face comparison; see glazing caveat below. |
| Signature architecture | 2.10 / 2.50 | Carry r04: source Vawter stairs and terrace exceed the simplified modeled approach, portal and oriel details remain approximate. |
| Proportions and roof | 1.80 / 2.00 | Carry r04: shell and roof face geometry and transforms are unchanged; north dining lobe and tall trim tips remain uncertain. |
| Materials, color and depth | 1.28 / 1.50 | Carry r04: brick and limestone still too uniform versus source. |
| Whole-building consistency | 0.87 / 1.00 | Carry r04: incomplete courtyard/dining facade reference coverage. |

The [exterior reference contact](exterior_reference_contact.jpg) includes Vawter's north approach; the candidate's indicative exterior render is dark and not a matched verification of all elevations. The detailed r04 review supplied the broader source/view evidence; polygon comparison supports carrying its awards for retained geometry, not a new claim that unseen elevations are accurate. The geometry comparison checks local polygon coordinates and material names, transforms and modifiers; it does not establish photographic fidelity or test all shader-node parameters. Vawter's approach, repetitive glazing, Dining Court north lobe and material variation still need source-matched work.

| Interior | Award / maximum | Basis and change from r04 |
| --- | ---: | --- |
| Floor levels and slabs | 2.25 / 3.00 | Down 0.10 for the wide, vertically unbounded face filter and unverified upper-space consequences. Dining grade and connections remain unverified. |
| Layout follows evidence | 1.86 / 3.00 | Unchanged. A service/seating distinction is visible, but no sourced plan establishes boundaries, positions, 500-seat capacity, all eight service areas or residence arrangements. |
| Signature spaces | 1.60 / 2.00 | Up 0.07 for a photo-informed dining transition and fireplace vignette; its room and location remain hypothetical. Wood parlor still lacks the photographed arch, continuous wainscot, carved fireplace and carpet. |
| Materials, ceilings and lighting | 1.73 / 2.00 | Up 0.13 for low wood grid, light service ceiling, clay-like tile and counters, with simplified lighting, furniture and sightlines. |

The [2005 Scholer/Denker photographs](dining_reference_contact.jpg) show a window-lined seating edge, dark coffered wood, a lighter service ceiling and guarded counters, and a distinct fireplace dining view. Compare [r04 dining](../r04/int_01_dining_grand_marketplace.png) with r05 [seating](../r05/int_seating.png), [service](../r05/int_service.png) and [fireplace](../r05/int_fireplace.png). R05 is closer in broad ceiling and finish character than the old high truss and plank floor. The new service zone remains a mostly empty single rectangular hall with three generic counters, a brick wall and simplified furniture; the fireplace view lacks the photo's more enclosed, paneled room and round tables. These are indicative camera views, not matched recreations. The [Wood reference](../review_r03/sources/wood_living_room.jpg) was compared directly to the r04 Wood parlor render; the shared interior furniture/wall geometry outside the filtered area is retained but the review does not assert all unseen rooms are untouched by the filter.

The photographed glazing admits daylight and shows an outside view, but r05 views read dark/opaque and the inherited window spacing differs. Correct the actual visual access to daylight and exterior through the relevant windows, after identifying which windows and outside conditions are supported. The sources do not prove a precise plan, relative locations of all pictured spaces, actual floor elevations, or that 2005 finishes and furnishings persist today. The architect describes a basement renovation and an approximately 500-seat, eight-service-area program; this does not by itself give a measurable section or justify relocating the whole floor. Obtain a dated plan/section and current, identified photos before asserting exact relationships.

## Saved-geometry audit

Fresh Blender 5.3.0 opens of both saved files found 62 baseline and 63 candidate objects, 20/20 candidate images packed and no linked libraries; expected asset collection exists. Compared as multisets of local polygon vertex coordinates and material slot names, all mesh faces are unchanged except the two interior meshes, glazing and the added r05 dining mesh. The exterior shell and roof meshes and their transforms are unchanged. Three dining lights moved. This is geometry evidence, not a full check of light data, all materials, rendering or master integration.

* `Windsor_Glazing`: 1,066 to 1,056 faces, **10 removed**. All ten use `WND_Glass_Plain`, in five vertical/sloping pairs at x approximately -13 and -8, y 22.2–35.3, z 1.27–1.865 m. Their positions and paired counter-guard shape are consistent with old interior service guards; they do not look like exterior facade panes. The shared glazing mesh nevertheless did change. No other face in that mesh was removed or added by the geometric comparison. Confirm visual exterior transmission independently; do not state that the glazing mesh was untouched.
* `Windsor_Interior_Furniture`: **13,202 faces removed**, including oak, food, stainless steel, porcelain, signage and guard-associated pieces, with vertex bounds x -15.60 to 12.38, y 22.00 to 35.50, z 0.32 to 7.07 m.
* `Windsor_Interior_Walls_Floors`: **648 faces removed**, including 455 plaster, 178 walnut, six oak floor, six lobby mosaic, two white ceiling and one slate floor face. Removed vertices extend x -15.50 to 18.92, y 22.04 to 35.46, z 0.305 to 11.21 m. Some high walnut is consistent with the former truss, but plaster and ceiling faces also extend above the new ceiling and into the eastern x range. Face-center selection can remove a whole polygon extending beyond the box; deleted material names or heights alone do not prove collateral damage. The consequences for the upper enclosure and adjoining lobby need cutaways before declaring them preserved. The revised tile covers much of the deleted floor, but the isolated slate face and boundaries require inspection.

## Required next actions and gates

1. Generate baseline/candidate cutaways and boundary closeups, inspect every filtered material and upper/lobby transition, and restore or deliberately replace any unintended wall, ceiling, floor or guard faces. Recheck saved geometry afterward.
2. Obtain dated dining plans/sections and current identified views; resolve floor level, circulation, room relationships, program and real glazing mapping. Complete service and fireplace details only as evidence supports them.
3. Make the window-side seating visually open to the exterior where supported; improve dining finishes, ceiling fixtures, service equipment and fireplace room from the photos. Refine Wood parlor against its architect photo.
4. Correct inherited Vawter terrace/portal, varied opening details, north dining lobe and facade finishes with matched evidence; document any remaining obstructed elevations. Update the dedicated builder to reproduce the reviewed revision before another build.

Identity, independent reopen, expected collection and packed-image/no-library checks pass. Reference coverage, unresolved discrepancies and interior geometry-integrity gates fail; no acceptance. Structural shell non-regression passes the geometry comparison, while exterior glazing appearance and upper-space integrity remain open. Master integration and placement were not inspected.

Sources: [Scholer Windsor Dining Court](https://schooldesigns.com/Projects/purdue-university-windsor-dining-court-2/) (2005 project; image date/current state not independently established); [r04 review](../review_r04/review.md) and [source index](../reference_index.json). Source photos and r05 indicative renders reproduced here for review. No master, markers or alignment were opened or checked.
