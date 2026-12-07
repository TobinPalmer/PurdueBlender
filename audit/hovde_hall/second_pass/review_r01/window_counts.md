# Hovde Hall r01: window and door counts, reference vs model

Independent primary review (review_r01). Model counts come from a geometry query of the `HOVD2_Glazing` and
`HOVD2_Exterior_Doors` objects on the review copy (SHA `bd1d8ae7…a5b1fb`). They were then checked by eye on my
orthographic and close-up renders (`views/` list in `result.json`). Model frame: u runs along the long axis
(+u = NW, portico axis u = 19.48 m), v runs across it (+v = NE front).

Bay positions (u, m): SE pavilion −12.2 / −9.5 / −6.7; SE wing −1.6 / 1.5 / 4.6 / 7.6 / 10.7; centre 14.3 /
16.9–17.2 / 19.5 / 21.8–22.1 / 24.7; NW wing 28.2 / 31.3 / 34.4 / 37.5 / 40.6; NW pavilion 45.7 / 48.4 / 51.2.
Floors: G (ground, z 0.02 m), F01 (z 3.99 m, the portico floor), F02 (z 7.97 m), F03 (z 11.60 m, above the main
cornice band).

"W" = window, "D" = door. A ✗ marks a mismatch that counts in the exterior rubric.

## NE front

| Part | Floor | Reference | Model | | Reference evidence |
| --- | --- | --- | --- | :-: | --- |
| SE and NW pavilions (each) | G | 3 W, no door | 2 W + central D (u −9.8 / 48.1) | ✗ | Street View 2017 front-SE oblique (`streetview_front_southeast_oblique_2017.png`, current state); e-Archives debris 25666 (historic, same) |
| pavilions (each) | F01–F03 | 3 / 3 / 3 | 3 / 3 / 3 | ✓ | Herzog 2016 01/02, purdue_2015_front, SV 2017 |
| SE and NW wings (each) | G–F03 | 5 / 5 / 5 / 5 | 5 / 5 / 5 / 5 | ✓ | Herzog 2016 01/02, Tyler 2013 photosphere, SV 2017 |
| portico back wall | F01 | 5 bays: 3 central doors + 2 W | 3 D (with transoms) + 2 W | ✓ | Herzog 2016 02, Tyler 2013 |
| portico back wall | F02 / F03 | 5 / 5 | 5 / 5 | ✓ | Herzog 2016 02 |
| central podium (under the grand stair) | G | no openings on the front | none | ✓ | Herzog 2016 02 |
| portico side returns (each) | G–F03 | only seen in e-Archives pbuildings 601 (1937–40): openings per floor not certain | 1 D (G) + 1 W per floor | ? | coverage gap (0.1 deducted for unsupported points) |

## SW rear

| Part | Floor | Reference | Model | | Reference evidence |
| --- | --- | --- | --- | :-: | --- |
| SE pavilion | G | W–D–W | W–D–W | ✓ | Street View 2019 SE-rear oblique (`streetview_southeast_rear_oblique_2019.png`) |
| SE pavilion | F01–F03 | 3 / 3 / 3 | 3 / 3 / 3 | ✓ | SV 2019 |
| SE wing (u −1.6 … 10.7) | G | 4 W (u 1.5–10.7; the u 10.7 bay is behind a tree) + stair-bay D (u −1.6) in a raised limestone surround with steps | 3 W (no W at u 1.5) + plain D | ✗ | SV 2019 (`z_rear2019_pair.jpg` in my cache: reference above, modeler's r01 render below, same crop) |
| SE wing | F01 | 4 W (u 1.5–10.7); stair bay blank | 3 W (no W at u 1.5); stair bay blank | ✗ | SV 2019 |
| SE wing | F02 | 4 W + tall stair W dropped below the row (u −1.6) | 4 W + stair W (1.0 × 2.9 m, centre z 7.75) | ✓ | SV 2019 |
| SE wing | F03 | 5 | 5 | ✓ | SV 2019 |
| NW wing (u 28.2 … 40.6) | G / F01 | not visible (trees in SV 2009); by symmetry 4 W + D / 4 W | 3 W + D / 3 W (no W at u 37.5) | ✗ (inferred) | SV 2009 NW-rear oblique shows only the F02–F03 rows; the mirror of the SE wing is assumed |
| NW wing | F02 / F03 | 4 + stair W / 5 | 4 + stair W / 5 | ✓ | SV 2009 |
| NW pavilion | G–F03 | W–D–W / 3 / 3 / 3 | W–D–W / 3 / 3 / 3 | ✓ | SV 2009 (partly), symmetry |
| central projection (u 14.3 … 24.7) | F01–F03 | 5 bays per floor: brick 1-bay flanks + 3-bay limestone frontispiece (4 pilasters); the F01 centre connects to the Elliott bridge | 5 / 5 / 5, all limestone, no bridge opening | ✓ count (✗ composition, scored under signature and materials) | e-Archives pbuildings 404 / 414; SV 2019 (partly hidden by the bridge and trees) |
| central projection | G | under the bridge; not clearly visible in any current reference | 4 W + D (u 19.5) | ? | not scored |

## SE and NW ends (each)

| Floor | Reference | Model | | Reference evidence |
| --- | --- | --- | :-: | --- |
| G | 6 bays: W in bays 1, 2, 5, 6 (2 and 5 partly behind trees), twin recessed doors in bays 3–4 flanking a central pier with a lantern | 5 W, no door | ✗ | e-Archives pbuildings 374 (`z_pb374_zoom.jpg`), 388, 405; Commons 77510 (public-domain postcard); SV 2017 / 2019 (outer bay and brick); NW end: pbuildings 604, SV 2009 |
| F01 | 6 W (pedimented hoods on the 4 frontispiece bays) | 5 W, no hoods | ✗ | same |
| F02 | 6 W | 5 W | ✗ | same |
| F03 | 6 W | 5 W | ✗ | same |

The ends have the wrong count on all four floors: 5 bays at 4.2 m spacing (v −8.8 … 8.0) where the references show 6
bays. They are also missing the twin entrance, which appears in every view of the ends.

## Summary of mismatches (both faces counted where mirrored)

| Mismatch | Openings affected |
| --- | --- |
| ends: 5 bays instead of 6, F01–F03 | 6 rows × (6 vs 5) = 6 windows missing, and the rhythm of every row is wrong |
| ends: G twin doors missing, G window rhythm | 2 faces × (2 D missing; 5 W where there should be 4 W + 2 D) |
| front pavilions: door instead of a centre window at G | 2 D extra, 2 W missing |
| rear wings: bay at u 1.5 / 37.5 blank at G and F01 | 4 W missing (2 verified, 2 inferred) |
