# Union Club Hotel second pass: working research notes (exterior only)

Started 2026-12-07 ~02:00 EST. Working notes; the final findings go to the dossier README second-pass section, coverage_matrix.md, viewpoint_log.json and discrepancy_checklist.md.

## GIS ring in local metres (from the live GIS geojson, WGS84 to metres at lat 40.4253)

Local frame: x east from the ring's west edge, y north from the ring's south edge. Campus XY is approximately (235.80 + x, -284.83 + y) (bounds match the first-pass mesh: X 235.802-276.507, Y -284.826 to -165.414). Values to about 0.1 m.

| v | x | y | v | x | y | v | x | y |
|---|---|---|---|---|---|---|---|---|
| 0 | 4.55 | 76.74 | 18 | 30.48 | 76.95 | 36 | 25.10 | 2.75 |
| 1 | 4.55 | 78.57 | 19 | 30.64 | 46.15 | 37 | 25.11 | 0.61 |
| 2 | 0.04 | 78.59 | 20 | 30.66 | 42.47 | 38 | 4.71 | 0.41 |
| 3 | 0.00 | 115.22 | 21 | 30.67 | 40.88 | 39 | 4.71 | 0.00 |
| 4 | 6.55 | 115.28 | 22 | 21.44 | 40.84 | 40 | 4.50 | 0.00 |
| 5 | 6.59 | 119.33 | 23 | 21.28 | 26.14 | 41 | 3.54 | 0.98 |
| 6 | 32.19 | 119.42 | 24 | 29.83 | 26.26 | 42 | 3.53 | 3.31 |
| 7 | 32.22 | 116.54 | 25 | 29.73 | 17.96 | 43 | 4.50 | 4.29 |
| 8 | 34.89 | 116.60 | 26 | 40.71 | 17.71 | 44 | 4.71 | 4.29 |
| 9 | 34.94 | 106.53 | 27 | 40.71 | 11.08 | 45 | 4.70 | 8.76 |
| 10 | 32.50 | 106.50 | 28 | 30.02 | 11.05 | 46 | 5.21 | 8.76 |
| 11 | 32.46 | 103.94 | 29 | 29.98 | 8.94 | 47 | 5.24 | 41.57 |
| 12 | 15.28 | 103.91 | 30 | 20.24 | 8.78 | 48 | 8.88 | 41.52 |
| 13 | 15.38 | 82.88 | 31 | 20.24 | 4.67 | 49 | 8.83 | 44.21 |
| 14 | 24.03 | 82.48 | 32 | 22.98 | 4.67 | 50 | 14.29 | 44.16 |
| 15 | 23.98 | 79.51 | 33 | 22.98 | 4.81 | 51 | 14.13 | 76.64 |
| 16 | 27.27 | 79.55 | 34 | 25.24 | 4.81 | 52 | 7.59 | 76.74 |
| 17 | 27.34 | 76.95 | 35 | 25.24 | 2.75 | | | |

Plan reading (with the 2024 Esri aerial, north up):

- South block: body x 5.2-21.4, y 8.8-41.6; east part x 20-30, y 8.9-26.3; south end x 4.7-25.1, y 0.4-8.8 with a small chamfered projection at the SW corner (v39-v44, x 3.5-4.7, y 0-4.3).
- Porte-cochere arm: x 29.7-40.7, y 11.1-17.9 (6.7 m N-S x 11 m E-W). It reaches the drive lane curb; the aerial shows a gable roof with an E-W ridge here and its shadow on the drive just north of it. The Grant Street drive lane (curb island) runs N-S in front of it.
- Grant Street courtyard notch: x 21.3-30.6, y 26.1-40.8 (trees in the aerial).
- Middle block: x 14.1-30.6, y 40.9-77.0, east face on Grant Street at x 30.6. West face x 14.1 (y 44-77) faces the PMU service court.
- Connector: x 15.4-30.5, y 77-82.9.
- North block: west wing x 0-15.3, y 78.6-104; north cross-wing x 0-32.5, y 103.9-119.4 with an east projection x 32.5-34.9, y 106.5-116.6. East courtyard x 15.4-32.5, y 82.9-103.9 opens to Grant Street.
- GIS fields: F01..F06 = 0, 9.6, 19.2, 28.8, 38.4, 48 (feet: floor-to-floor 9.6 ft = 2.93 m); B = -9.5 (basement); R = 63.1 ft = 19.23 m (roof); Extrution 72 ft = 21.95 m; NUM_LEVELS 7 (B + 6). Units are inferred (feet), not documented; these are probably the tallest wing's values.

## Photo viewpoints (on-disk dossier sources)

- MARR-EXT-02 (`marriott_exterior_dusk.jpg`) and CDG-EXT-01 (`circle_design_group_exterior.jpeg`): the same viewpoint, elevated across Grant Street (probably the parking garage's west edge, local x about 60-70), looking west at the porte-cochere. Frame covers roughly local y -7 to +35 on the x = 30 face.
- MARR-EXT-01 (`marriott_exterior.jpg`): low, in or beside the drive lane south-east of the porte-cochere, looking north-north-west along Grant Street. The porte-cochere's east gable is foreshortened to the right; the south slope of its roof and the lower entrance canopy (fascia sign with two lanterns) are on the left; the crenellated brick tower with the full-height limestone angled bay is about 40 m beyond the porte-cochere; the long 3-storey + dormer wing recedes north beyond it.

## Element sequence on the Grant Street (east) face, south to north (MARR-EXT-02 / CDG-EXT-01)

A. 2-storey + raised-basement brick block (south, left edge): slate gable roof with the ridge parallel to the street and a stone-coped north gable parapet; a one-storey projecting bay with a large Tudor-arched traceried window and a stone parapet band; stone-quoined brick corner pier with a carved stone panel; paired multi-light windows with stone surrounds on both floors and basement windows below.
B. Tall brick corner pier/stack with stone quoins and stone cap, rising to the roof line.
C. Recessed limestone-faced link, flat roof with parapet: Tudor-arched multi-light window on the upper floor, a door below.
D. 3-storey brick projecting bay with a stone-coped front gable; paired windows; stone bands at sill and head lines and a stone/brick checker band above the ground floor.
E. Entrance canopy and porte-cochere: lower flat canopy with a stone fascia lettered UNION CLUB HOTEL and two wall lanterns over the revolving/glazed entrance doors; the porte-cochere has a steep slate gable roof with an E-W ridge, a stone-coped east gable with stone bands, brick gable, stone beam lettered UNION CLUB HOTEL (raised dark letters), and four brick piers with stone bands and caps (two at the east edge on the drive curb, two at the building side). The roof also has a lower south slope over the entrance area.
F. 3-storey wing behind the porte-cochere: eave stone band, slate roof with two small gabled dormers with louvres, a second stone-coped front gable bay (3 storeys) north of the porte-cochere; paired 1-over-1 (multi-light look) windows with stone surrounds; stone sill and head bands.
G. Further north (out of these frames): crenellated tower with the limestone angled bay (MARR-EXT-01), then the middle block's long east face.

## Open questions

1. Exact tower position (MARR-EXT-01 depth estimate: about 40 m beyond the porte-cochere; probably at the south end of the middle block near v21/v22, x 21-31, y 41-50). Needs the high-zoom aerial (crenellated flat roof) and another photo.
2. North block and north end: no photo yet.
3. West faces (PMU service court side): no photo yet.
4. Wing heights: LiDAR segmentation pending.
