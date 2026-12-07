# Wetherill Laboratory of Chemistry: coverage matrix (second pass, Rossen batch)

Sources are the ids in `reference_index.json`. Level of coverage: **D** = direct, detailed (counts and details readable); **P** = partial or oblique; **I** = indirect (plan, aerial, LiDAR or text); **-** = none.

## Exterior faces and features

| Face / feature | purdue_front | optics_exterior | oep_wthr_png | sv_north_service | sv_northwest | sv_northeast | andrew_se_2019 | ludomir 2022 (2) | georgeon 2017 | sergeev 1999 | esri z20 / BEP map | IN 2018 LiDAR | GIS footprint |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| South W wing (7 cols) | D | - | P | - | - | - | - | D (names) | P | P? | I | I | I |
| South pavilion / portico | D | D | - | - | - | - | P | D | P | - | I | I (stairs) | I |
| South E wing (7 cols) | D | - | - | - | - | - | P | - | P | - | I | I | I |
| West face (12 cols) | - | - | D | - | P (N end) | - | - | - | - | P? | I | I | I |
| North NW block (6 cols) | - | - | - | P | D | - | - | - | - | - | I | I | I |
| North recess (11 cols) | - | - | - | D | P | P | - | - | - | - | I | I | I |
| North NE block (6 cols) | - | - | - | P | - | P | - | - | - | - | I | I | I |
| East face (S part) | - | - | - | - | - | - | P | - | - | - | I | I | I |
| East face (N part) + connector | - | - | - | - | - | P | P | - | - | - | I | I | I |
| Tile roof band + hips | D (S) | P | D (SW) | P (N) | P | P | P | P | P | D | D | D | - |
| Flat roof, stacks, penthouse | P | - | P | P | - | - | P | - | P | D | D | D | - |
| Light courts | - | - | - | - | - | - | - | - | - | - | D | D | - |
| Central hall roof (11.3) | - | - | - | - | - | - | - | - | - | - | D | D | - |
| Cornice / copper | D | D | D | D | D | P | P | D | P | P | - | I | - |
| Name panels / frieze text | D | P | - | - | - | - | - | D | - | - | - | - | - |

Gaps: the east face is covered only obliquely (Andrew 2019, NE street view): its column count and pitch are estimates (south-wing rhythm). The NE block north face is seen only at an angle; it is assumed to mirror the NW block. Court walls are seen only from above. The west face has one good oblique (OEP) and no frontal view.

## Interior spaces

| Space | bcce_2006_program_p24 (2nd-floor plan) | oep_wthr_page | chem_leighty_commons | accessibility_tours | esri / LiDAR | exterior photos | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Floor count, levels | I (floor numbering) | D (floors B,1-5) | - | - | I (cornice, roof levels) | D (window rows) | measured windows + estimate FFLs |
| 2nd floor corridor ring and ranges | D | - | - | - | - | - | evidence (2006) |
| 1st, 3rd, 4th floors | I (rooms "1st floor below", "3rd floor above") | P (room numbers) | - | - | - | P (window rhythm) | estimate extrapolated from the 2nd floor |
| 5th floor (attic) | - | D (exists) | - | - | I (roof band, flat roof) | - | estimate |
| Basement | - | D (exists) | - | - | - | - | estimate (not modelled in detail) |
| WTHR 200 lecture hall | D (outline, seating, doors) | D (1st-floor lecture room list) | D (Commons outside it) | D ("Large Classroom") | D (roof at 11.3) | - | evidence + estimated section |
| Main entrance lobby / Leighty Commons | D (lobby outline) | - | D (text) | - | - | D (doors, landing +1.0) | evidence + estimated fit-out |
| Light courts | D (W court; E court = roof of WTHR 120) | - | - | - | D | - | evidence |
| Stairs and elevator | D (positions on 2nd floor) | - | - | D (elevator route) | - | - | evidence (2nd floor) / estimate (others) |
| Labs, fume hoods | P (lab room sizes) | P ("research labs on all floors") | - | - | D (stack clusters) | P (AC units, louvers) | estimate |
| East entrance / connector | D (connector, "1st floor ground level") | - | - | D | P | P | evidence |

No public interior photos of the labs or of WTHR 200 were found (Purdue news, Commons, search). The interior fit-out is therefore an estimate built on the 2006 plan and the official texts; see `research/second_pass/buildings/wetherill_laboratory_of_chemistry/interior_layout.md`.
