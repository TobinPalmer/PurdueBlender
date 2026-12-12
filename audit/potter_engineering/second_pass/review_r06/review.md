# Potter Engineering r06 independent review

**Exterior 9.43/10 · Interior 9.50/10.** The revision falls below the 10.0/10 threshold for both and fails the material-discrepancy gate. [Evaluator result](result.json)

I reopened `modular/buildings/potter_engineering.blend` in Blender 5.3.0 and verified SHA-256 `2bbfb6f826ffec17d876d42d813537371b4b4954dfa79d80065bc54ab221d346`. The saved file, render metadata and independent reopen agree. The named scene contains `Asset_potter_engineering` with an identity root. The export has 166 objects, 164 of them meshes, and zero external libraries, external image files or meshes without materials. Evaluated bounds agree with r05 and r04 to the documented precision. [Fresh reopen](reopen.json) · [Independent camera metadata](review_views.json) · [Exterior inspection](../r06/exterior/inspection.json) · [Detail render metadata](../r06/details/render_meta.json)

## Exterior

| Criterion | Award |
| --- | ---: |
| Windows and openings | 2.92 / 3.00 |
| Signature architecture | 2.28 / 2.50 |
| Proportions, roof and silhouette | 1.91 / 2.00 |
| Materials, color and depth | 1.38 / 1.50 |
| Whole-building consistency | 0.94 / 1.00 |

- The upper precast fields retain 18 north, 30 east, 14 south, 14 west and two south-projection strip panes per row. The 0.79 × 0.64 m clear panes remain consistent with the study's 5.4 ft² glazing figure. Continuous cream sills now sit just below the glazing in place of the contrasting plaques from r05. The fin feet still meet the lower band more simply than the archive photo. Both towers retain one slot per upper floor, and the SW 1S05 exterior opening still needs direct corroboration. [North detail](north_precise.jpg) · [Source photograph](../sources/archives_166_potter_ne_entrance.jpg) · [Measured panes](reopen.json) · [SW view](../r06/exterior/southwest.png)
- The south ramp no longer intersects the brick projection. The saved ramp mesh begins at x = 25.63 m and the opposing east face of the wing reaches x = 25.43 m. That leaves a 0.20 m gap at the foot of the ramp, and raised brick cheeks prevent entering from the sides. The modeled SE stair and terrace remain shallow compared with the photographed rise, landing and offsets. Current grade and historic steps need separate verification. [Ramp close-up](south_ramp_clearance.jpg) · [Measured clearance](reopen.json) · [SE approach](southeast_approach.jpg) · [Purdue exterior photograph](../sources/purdue_exterior_full_potr_dscf1157.jpg)
- All four principal faces, four obliques and the full roof remain legible. The ortho supports the major rooftop features. Finish and vent detail, west penthouse recesses and the surface variation of the precast and brick remain simplified. The north and east penthouse facades and ground-level west cannot be fully checked with the available sources. [Roof render](../r06/exterior/roof.png) · [IndianaMap ortho](../sources/indianamap_ortho_potter_2023.jpg) · [2015 west webcam](../sources/ecn_cam18_2015_potter_west_full.jpg)

## Interior

| Criterion | Award |
| --- | ---: |
| Floor levels and slabs | 2.97 / 3.00 |
| Layout follows evidence | 2.87 / 3.00 |
| Signature interior spaces | 1.82 / 2.00 |
| Materials, ceilings, lighting and glazing | 1.84 / 2.00 |

- The Room 141 pool now has the photographed gray fabric profile, rounded tubular rim and printed liner. The finer arena net is an improvement, although its edges and supports remain visually taut and uniform. The revised Malott seating has distinct cushion and arm profiles. Direct photos are still missing for the Malott and Fu configurations. [Room 141 render](../r06/details/int_room141_pool_arena_F1.png) · [SMART Lab photos](../sources/smartlab_potr141_interior_sheet.jpg) · [Malott render](../r06/details/int_malott_commons_F1.png)
- The independent Room 254 view confirms continuous waffle construction above the pictured work area, and 256 also shows the exposed soffit and strip fixtures. The study's piping, conduit and room-specific equipment are still sparsely modeled. The furniture and finishes combine documented examples with estimates for unphotographed areas. [Room 254](lab_254.jpg) · [Room 256](lab_256.jpg) · [Registered F2 plan](../sources/plan2016_second_registered_local.jpg) · [Study photographs](../sources/study2016_potr_labs_interior_sheet.jpg)
- The independent 4S04 view now shows the guard, upper treads and adjacent landing clearly. The builder's 4S04 view remains almost black, and the complete circulation route through the mechanical suite needs a separate check. The NE stair run is more legible, with remaining glare and coarse aggregate. [Independent 4S04 detail](stair_4s04_arrival.jpg) · [Builder 4S04 detail](../r06/details/int_penthouse_4S04.png) · [NE tower](../r06/details/int_tower_NE_stair.png) · [Penthouse plan](../sources/plan2016_penthouse_registered_local.jpg)

The evidence spans the 2016 study, later SMART Lab photographs and 2023 teaching lab use. Building-wide current fit-out and the status of the SE approach are unverified. The documented below-grade exclusions remain in force. Master placement was outside this review.
