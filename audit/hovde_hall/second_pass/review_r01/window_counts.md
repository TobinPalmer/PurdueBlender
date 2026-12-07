# Hovde Hall r01: window and door counts, reference vs model

Independent primary review (review_r01). The model counts come from a geometry query of the `HOVD2_Glazing` and
`HOVD2_Exterior_Doors` objects on the review copy (SHA `bd1d8ae7…a5b1fb`). I then checked them by eye on my own
renders of that copy (cache `views/`): o_front, o_rear, o_end_se, o_end_nw, m_herzog01, m_herzog02, m_tyler2013,
m_rear2019, m_nw2009, m_se2017, m_77510, x_end_se, x_end_nw, x_rear_centre and x_front_pav_se. I also checked the zoom
crops zz_ofront_sepav_x3, zz_orear_nwwing_x25, zz_orear_centre_x25 and zz_orear_nwpav_x3, and sheets s01 and s03–s12
in `sheets/`.

Model frame: u runs along the long axis (+u = NW, portico axis u = 19.48 m) and v runs across it (+v = NE front).

Bay positions (u, m):

- SE pavilion: −12.2 / −9.5 / −6.7
- SE wing: −1.6 / 1.5 / 4.6 / 7.6 / 10.7
- centre: 14.3 / 16.9–17.2 / 19.5 / 21.8–22.1 / 24.7
- NW wing: 28.2 / 31.3 / 34.4 / 37.5 / 40.6
- NW pavilion: 45.7 / 48.4 / 51.2

The dossier numbers the rear-wing bays from the centre outward: Bay 4 = u 1.5 and Bay 5 = u −1.6 (the stair bay).

Floors:

- G: ground, z 0.02 m
- F01: z 3.99 m, the portico floor
- F02: z 7.97 m
- F03: z 11.60 m, above the main belt course

"W" = window and "D" = door. ✗ marks a mismatch that counts in the exterior rubric, with its deduction ID from
`result.json`.

## NE front

| Part | Floor | Reference | Model | | Reference evidence |
| --- | --- | --- | --- | :-: | --- |
| SE and NW pavilions (each) | G | 3 W, no door | 2 W + central D (u −9.8 / 48.1) | ✗ W3 | Street View 2017 front-SE oblique (`streetview_front_southeast_oblique_2017.png`, current); e-Archives debris 25666 (1937, analysis-only, same) |
| pavilions (each) | F01–F03 | 3 / 3 / 3 | 3 / 3 / 3 | ✓ | Herzog 2016 01/02, purdue_2015_front, purdue_flowers, SV 2017 |
| pavilions (each), not a count | F01 | pediment over the centre window, flat corniced hoods over the outer two; limestone between the four pilasters at F01–F02 | plain surrounds; brick between the pilasters | ✗ S2, M4 | debris 25666; SV 2017 (`z_sv17_x4.jpg`); purdue_flowers (`z_flowers_left_x3.jpg`) |
| SE and NW wings (each) | G–F03 | 5 / 5 / 5 / 5 | 5 / 5 / 5 / 5 | ✓ | Herzog 2016 01/02, Tyler 2013 photosphere, SV 2017 |
| portico back wall | F01 | 5 bays: 3 central doors + 2 W | 3 D (with transoms) + 2 W | ✓ count (door type ✗ W6) | Herzog 2016 02, Tyler 2013 |
| portico back wall | F02 / F03 | 5 / 5 | 5 / 5 | ✓ | Herzog 2016 02 |
| central podium (under the grand stair) | G | no openings on the front | none | ✓ | Herzog 2016 02 |
| portico side returns (each) | G–F03 | only seen in e-Archives pbuildings 601 (1937–40); openings per floor not certain | 1 D (G) + 1 W per floor | ? | coverage gap (part of W7) |

## SW rear

| Part | Floor | Reference | Model | | Reference evidence |
| --- | --- | --- | --- | :-: | --- |
| SE pavilion | G | W–D–W | W–D–W | ✓ | Street View 2019 SE-rear oblique (`streetview_southeast_rear_oblique_2019.png`) |
| SE pavilion | F01–F03 | 3 / 3 / 3 | 3 / 3 / 3 | ✓ | SV 2019 |
| SE wing (u −1.6 … 10.7) | G | 4 W (u 1.5–10.7; the u 10.7 bay is behind a tree) + stair-bay D (u −1.6) raised to the G–F01 half-landing (sill about 2 m up) in a limestone surround, reached by exterior steps with a railing | 3 W (none at u 1.5) + plain D at grade | ✗ W4 (door S5) | SV 2019 (`z_sv19_wing_x3.jpg`, `z_rear2019_pair.jpg`) |
| SE wing | F01 | 4 W (u 1.5–10.7); stair bay blank | 3 W (none at u 1.5); stair bay blank | ✗ W4 | SV 2019 (`z_sv19_bay_u15_x5.jpg`: F01 window in the u 1.5 bay); sheet s12 |
| SE wing | F02 | 4 W + stair W dropped below the row (u −1.6), about as wide as the other windows | 4 W + stair W 1.0 × 2.9 m (centre z 7.75), narrower | ✓ count (width, part of W4) | SV 2019, sheet s12 |
| SE wing | F03 | 5 | 5 | ✓ | SV 2019 |
| NW wing (u 28.2 … 40.6) | G / F01 | not visible (trees in SV 2009); taken as the mirror of the SE wing: 4 W + D / 4 W | 3 W + D / 3 W (none at u 37.5) | ✗ W4 (inferred) | SV 2009 NW-rear oblique shows only the F02–F03 rows |
| NW wing | F02 / F03 | 4 + stair W / 5 | 4 + stair W / 5 | ✓ | SV 2009 |
| NW pavilion | G–F03 | W–D–W / 3 / 3 / 3 | W–D–W / 3 / 3 / 3 | ✓ | SV 2009 (partly), symmetry |
| central projection (u 12.5 … 26.5) | G / F01 | hidden by the brick Elliott connector, whose top meets the F02 sill line (bridge at F01) | 4 W + D (u 19.5) / 5 W | ? | not scored (the connector is not part of this asset) |
| central projection | F02 / F03 | 5 / 5 tall windows of equal height between 6 limestone pilasters, red-brown spandrel panels between the two rows | 5 / 5; the F03 windows are clearly shorter than the F02 windows; cream spandrels | ✓ count (F03 height ✗ W5, spandrels ✗ M2) | SV 2019 (`z_sv19_proj_rows_x6.jpg`, `z_sv19_rearcentre_x6.jpg`), sheet s11; e-Archives pbuildings 404 / 414 |
| central projection | attic (frieze above F03, below the pediment) | 3 small, wide attic windows over the three central bays | none | ✗ W5 | SV 2019, sheet s11; my view `x_rear_centre.jpg` |

How the rear-projection rows were assigned: in `z_sv19_proj_rows_x6.jpg` (original Street View pixel rows) the lower
tall row (y 260–287) lines up with the wing F02 row (251–280), the upper tall row (220–248) with the wing F03 row
(215–232), and the attic windows (203–215) sit above the wing F03 heads, in the frieze. The top of the brick connector
(about 287–290) meets the wing F02 sill line, so the connector covers G and F01. This agrees with the dossier, the BEP
(F01 exit "across from the Elliott Hall of Music bridge") and pbuildings 404, so the bridge level is not in doubt.

The dossier's split research (`second_pass_findings.md` lines 142–150) reads the same rows as F01/F02 plus three F03
windows over the central bays, with blank flanks. That reading puts the connector top below the F01 sill (about 4.2 m),
which contradicts both the alignment above and the dossier's own bridge roof of about 7.5 m (`interior_layout.md`
line 110). Under either reading the model's upper rear rows (5 shorter windows and no small windows) do not match the
photograph, so W5 stands. The modeler should still fix the levels against LiDAR before rebuilding.

The u 1.5 contradiction: the dossier (`interior_layout.md`, split research) explains a "windowless G/F01 wall at
SE rear-wing Bay 4" by an elevator and restrooms. SV 2019 shows normal windows in that bay at G and F01, and the
model has neither the elevator nor the restrooms.

## SE and NW ends (each)

| Floor | Reference | Model | | Reference evidence |
| --- | --- | --- | :-: | --- |
| G | 6 bays: W in bays 1, 2, 5, 6 (2 and 5 partly behind trees); twin recessed doors in bays 3–4 flanking a central pier with a lantern | 5 W, no door | ✗ W1, W2 | e-Archives pbuildings 374 (`z_pb374_zoom.jpg`), 388, 405; Commons 77510 (public-domain postcard, sheet s03); SV 2017 / 2019 (outer bay and brick); NW end: pbuildings 604, SV 2009 |
| F01 | 6 W (pedimented and corniced hoods on the 4 frontispiece bays) | 5 W, no hoods | ✗ W1 (hoods S1) | same |
| F02 | 6 W | 5 W | ✗ W1 | same |
| F03 | 6 W | 5 W | ✗ W1 | same |

The ends have the wrong count on all four floors: 5 bays at 4.2 m spacing (v −8.8 … 8.0) where the references show
6 bays. The brick outer bays and the 4-bay limestone frontispiece with 5 colossal pilasters are replaced by a
uniform limestone grid (S1, M1). The twin entrance, which appears in every view of the ends, is also missing.

## Summary of mismatches (both faces counted where mirrored)

| Mismatch | Openings affected | ID |
| --- | --- | --- |
| ends: 5 bays instead of 6, F01–F03 | 2 faces × 3 floors × 1 = 6 windows missing; the rhythm of every row is wrong | W1 |
| ends: G twin doors missing, G window rhythm | 2 faces × (2 D missing; 5 W where there should be 4 W + 2 D) | W2 |
| front pavilions: door instead of a centre window at G | 2 D extra, 2 W missing | W3 |
| rear wings: bay at u 1.5 / 37.5 blank at G and F01; stair windows too narrow | 4 W missing (2 verified, 2 inferred); 2 W undersized | W4 |
| rear central projection: no attic windows above F03; F03 windows shorter than F02 | 3 attic W missing; 5 W undersized | W5 |
| portico F01: timber doors instead of glazed metal doors; no hood over the centre door | 3 D wrong type | W6 |
