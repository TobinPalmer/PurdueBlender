# Potter Engineering r05 independent review

**Exterior 9.33/10 · Interior 9.18/10.** The revision falls below the 10.0/10 threshold for both and fails the material-discrepancy gate. The [evaluator result](result.json) records the award for each criterion and the evidence used.

I independently reopened `modular/buildings/potter_engineering.blend` in Blender 5.3.0 and verified SHA-256 `bee1935bb2efa02d2a965f70baf7417666ca0ea8afb93f3603bd135f1576d7ee`. Its named scene contains `Asset_potter_engineering` with an identity root. The export has 166 objects, 164 of them meshes, zero external libraries, zero external image files and zero meshes without materials. Evaluated bounds agree with r04 to the documented precision. My six supplemental renders and the principal exterior render set identify the same asset SHA-256. [Fresh-open checks](reopen.json) · [Review camera metadata](review_views.json) · [Principal exterior inspection](../r05/exterior/inspection.json)

## Exterior

| Criterion | Award |
| --- | ---: |
| Windows and openings | 2.92 / 3.00 |
| Signature architecture | 2.18 / 2.50 |
| Proportions, roof and silhouette | 1.91 / 2.00 |
| Materials, color and depth | 1.38 / 1.50 |
| Whole-building consistency | 0.94 / 1.00 |

- The upper precast windows now have the near-square openings visible in the north archive view. The actual saved mesh contains 18 north, 30 east, 14 south, 14 west, and two south-projection strip panes per row, for 156 panes. Typical clear glass is 0.79 × 0.64 m, consistent with the 5.4 ft² study figure. Both towers retain one wider slot on each upper floor. The grade-level doorway visible on the SW 1S05 enclosure remains unreconciled with the dossier's schedule of zero exterior doors there. [North detail](north_precise.jpg) · [SW view](../r05/exterior/southwest.png) · [Pane measurements](reopen.json) · [Purdue Archives photo](../sources/archives_166_potter_ne_entrance.jpg)
- The north and south precast fields have more legible depth. The model also adds isolated contrasting rectangles a short distance below each window. The photos instead show the lower shelves near the glass, plus a different termination of the fin feet at the lower band. The modeled surface remains comparatively clean and uniform. The warm precast and restrained pale tower courses are closer to the references. [North detail](north_precise.jpg) · [South oblique](south_terrace_oblique.jpg) · [2020 webcam](../sources/ecn_cam68_2020_potter_ne_tower_4kcrop.jpg)
- The SE entrance now has a broader stair, brick cheeks and a landing. The visible stair rise and forecourt still read substantially lower than the dated photographs. The reconstructed south ramp overlaps the southwest brick projection by about 2.25 m of its length, and the r05 terrace omits several photographed retaining-wall offsets. The NW dock retains its clear span and has a better bollard layout. [SE review view](southeast_approach.jpg) · [Purdue exterior photo](../sources/purdue_exterior_full_potr_dscf1157.jpg) · [Civil study sheet](../sources/study2016_p067_civil_and_p271_minutes.jpg) · [NW view](../r05/exterior/northwest.png)
- The roof is now fully in frame and matches the ortho's main shapes and equipment clusters. Finer roof joints, vent profiles and the darker recessed runs beneath the west penthouse precast are simplified. Direct photographic coverage is still incomplete for the north and east penthouse faces and for west ground-level openings. The close camera comparisons are approximate. [R05 roof](../r05/exterior/roof.png) · [IndianaMap ortho](../sources/indianamap_ortho_potter_2023.jpg) · [2015 west webcam](../sources/ecn_cam18_2015_potter_west_full.jpg)

## Interior

| Criterion | Award |
| --- | ---: |
| Floor levels and slabs | 2.92 / 3.00 |
| Layout follows evidence | 2.78 / 3.00 |
| Signature interior spaces | 1.67 / 2.00 |
| Materials, ceilings, lighting and glazing | 1.81 / 2.00 |

- The 4S04 guard and upper landing are visible from an independent penthouse camera, but the dark scene limits verification of the complete arrival route. The NE tower now has neutral aggregate and more light. The coarse mottling and concentrated fixture glare continue to obscure parts of the stair. [4S04 arrival](stair_4s04_arrival.jpg) · [NE stair](../r05/details/int_tower_NE_stair.png) · [Registered penthouse plan](../sources/plan2016_penthouse_registered_local.jpg)
- Room 141 now has a finer quarter-turned carpet, warmer wall tones and furnishings around the netted arena. The adjacent pool still reads as a rigid white tank with square corners and water at the rim. The SMART Lab photo shows a soft gray skirt, a rounded tubular edge and blue patterned lining. The arena grid remains heavier and more rigid than the photographed net. [Pool and arena render](../r05/details/int_room141_pool_arena_F1.png) · [SMART Lab photos](../sources/smartlab_potr141_interior_sheet.jpg)
- Labs 256 and 337 show waffle soffits and suspended strips, and 337 now has red-orange casework. Part of 254 still shows acoustic tile and troffers, and the rooms omit much of the piping, conduit and equipment visible in the study. The modeled fixtures are brighter than the reference, and the furniture and fixtures read as generic in parts of the interior. The area 160 teaching lab is now furnished, with bench details estimated. The source supports the program and relative locations of Malott Commons and K.S. Fu, and the furnishings remain estimated without direct room photos. [254](lab_254.jpg) · [256](lab_256.jpg) · [337](../r05/details/int_room337_waffle.png) · [Second-floor plan](../sources/plan2016_second_registered_local.jpg) · [2016 lab photos](../sources/study2016_potr_labs_interior_sheet.jpg)

The evidence combines a 2016 study, post-2017 SMART Lab imagery and 2023 teaching lab use. The building-wide fit-out has not been verified on a single date. The documented basement and mezzanine exclusions remain in force. The master and campus placement were outside this review.
