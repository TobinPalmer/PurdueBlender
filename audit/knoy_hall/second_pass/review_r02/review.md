# Knoy Hall r02 independent review

**Exterior 9.08/10. Interior 8.29/10.** I reopened the frozen asset in Blender 5.3.0 and verified SHA-256 `a719f0b58c2cca41310bb8bc60e07807102ceeff9f0997b07a004c64cff982c2` against the exterior views, interior views and independent Cycles renders. The library has 194 objects, 193 meshes under the identity root, no linked libraries or unpacked images, and a 30-vertex reference wire identical to the r00 base. Four exterior masonry or paving meshes reach 0.05 m below paving grade. [Fresh-open and opening probes](fresh_open.json) · [Evaluator](evaluator.py) · [Result and acceptance gates](result.json)

| Exterior | Award |
| --- | ---: |
| Windows and openings | 2.82 / 3.00 |
| Signature architecture | 2.29 / 2.50 |
| Proportions and roof | 1.87 / 2.00 |
| Materials, colour and depth | 1.22 / 1.50 |
| Consistency across elevations | 0.88 / 1.00 |

The reopened geometry has 24 panes per east-bar row, 27/27/27/19 on the south, 18 on each upper north-west bar row, and 6+22 on the top west setback. Probes confirm masonry at the blank west core, southwest L2, and NE14 stair wall. The east storefront starts 2.80 m behind the main face and the west doors start 1.35 m behind theirs. All intended pane centres hit glazing and all internal seams hit bronze frames. Both entrances, the south pier and the removed west connector envelopes read much closer to the photographs. [Entrance comparisons](entrances_compared.jpg) · [Elevation and roof comparisons](envelope_compared.jpg)

The entrance fascia, sign and roof equipment now show the recognizable dimensional changes. The porch edge and letters remain more austere than the photographs. The brick joint contrast is too even, bronze glazing reads broadly dark and muted, and the west and south approach hardware is simplified. Vector CAD and oblique sources support the diagonal bands, but the north and northeast ends still lack current unobstructed close photography. [South detail](../r02/details/close_south.jpg) · [West independent view](investigate_west_site.jpg) · [Roof independent view](inspect_roof.jpg) · [Dated west source](../sources/ecn_cam67_2021_03_17_west_wall_repaired.jpg)

| Interior | Award |
| --- | ---: |
| Floor levels and slabs | 2.68 / 3.00 |
| Layout follows evidence | 2.61 / 3.00 |
| Signature spaces | 1.43 / 2.00 |
| Materials, ceilings and lighting | 1.57 / 2.00 |

Five plan cuts support the level spacing, stepped terraces and new room topology. The ground plan now shows the long west corridor, central labs, lobby and diagonal north wing. Stair B is enclosed, but the rendered flights still show open tread gaps, missing visible rail support and weak illumination. The L5 route remains an estimate from the penthouse and tower evidence. [Plan comparisons](plan_comparisons.jpg) · [Stair B](../r02/details/int_stair_B.jpg)

The lobby has the photographic brick, tan floor, blue lockers and rails, but it remains dim and the floor and furniture read more simply than the source. I placed independent cameras in the documented 106 and 114 room locations after the supplied lab cameras landed on walls. 106 has empty generic benches in place of the signature blue test rigs. Two apparent freestanding door leaves and generic tables are visible at 114, whose source shows tall trainer stands. The 346 room camera is effectively black and the saved inventory did not identify studio-specific geometry, so I could not verify that room. The reopened asset has zero light objects, and the corridor probe remains poorly lit despite the rendered troffers. [Lobby reference and render](interior_compared.jpg) · [Lab 106](inspect_lab_106.jpg) · [Lab 114](inspect_lab_114.jpg) · [Lab 346](inspect_lab_346.jpg) · [Corridor](inspect_corridor.jpg) · [Purdue lab photographs](../sources/polytechnic_knoy_interior_labs_sheet.jpg)

Correct the stair flight construction and visible guards, attach the detached lab doors to the corresponding partitions, and build and light the photographed room-specific lab features. Current north and northeast photographs are still needed to close the exterior evidence gate. Both scores and the open gates keep r02 below the 10/10 acceptance target.
