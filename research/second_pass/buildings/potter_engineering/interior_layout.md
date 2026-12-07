# Potter Engineering Center: interior layout (second pass, 2026-12-07)

Status of every statement: **[E]** = evidence (source named), **[M]** = measured from evidence by this pass, **[Est]** = estimate (plausible for a 1970 precast/brick engineering lab building, consistent with the exterior, not documented).

## Sources

- **2016 existing-condition floor plans** in the American Structurepoint program study (`sources/potter_study.pdf`, 0-based pages 51 basement, 52 mezzanine, 53 first, 54 second, 55 third, 56 penthouse). Room numbers, names and areas are PDF text; walls are raster. Registered to the asset frame by this pass (IoU 0.86 against the GIS footprint): `x = tx - s*y_pdf`, `y = ty - s*x_pdf` (see `audit/potter_engineering/second_pass/tools/plan_raster.py`). Partitions are extracted from the raster by `tools/extract_partitions.py` into `audit/potter_engineering/second_pass/partitions.json`. **[E][M]**
- **Study text** (same PDF, pp. 48, 116, 140): precast panels on a 5'-4" module with 5.4 sf windows and a 1'-4" precast overhang; brick cavity veneer; waffle slab; dropped acoustic ceilings; terrazzo first-floor corridors; K.S. Fu Room 234 seats 50; Malott Commons is a common area shared by the whole Potter Center; room 141 houses the Siegesmund Engineering Library (to move to the Active Learning Center). **[E]**
- **SMART Lab facilities page** (https://www.smart-laboratory.org/facilities/facilities.html, retrieved 2026-12-07): "POTR lab ... located in the Potter Engineering Center (POTR), a large open space and lab complex", 12 workstations with desktop computers, a meeting table, tools; caption "POTR Lab facility (POTR #141)". **[E]** (post-2017 use of room 141)
- **LiDAR 2018** and street-view photos fix the exterior levels and the penthouse volume. **[E][M]**

No public interior photographs of the commons, corridors or the K.S. Fu Room were found (searches: Purdue news, Purdue e-Archives, Wikimedia Commons, Flickr; 2026-12-07).

## Levels (asset z, metres above grade)

| Level | Finished floor | Ceiling | Evidence |
| --- | --- | --- | --- |
| Basement | -4.06 | -1.40 (dropped) | [E] plan count; [M] stair flights and F1 level; depth [Est] |
| Mezzanine M060 (south-west only) | +2.74 (half level above F1 in the high-bay basement/F1 zone) | +4.5 | [E] mezzanine plan; height [Est] |
| First (F1) | +0.61 | +3.36 | [E] entrance steps, GIS F01; [M] |
| Second (F2) | +4.88 | +7.63 | [E] GIS F02 = F01 + 14 ft; [M] sill 5.65 |
| Third (F3) | +9.14 | +11.89 | [E] GIS F03 = F01 + 28 ft; [M] sill 9.90 |
| Main roof | +13.41 (membrane) | - | [E] LiDAR median 13.41 |
| Penthouse (mechanical 401) | +13.41 | strip roof 18.3, west arm 17.2 | [E] LiDAR |

Floor-to-floor 4.27 m (14 ft) **[E]**; ceilings 2.75 m above each floor **[Est]**, which keeps every window (F2 sill 5.65 / head 6.25, F3 sill 9.90 / head 10.50) clear of slabs and ceilings. The plenum (waffle slab + ducts) sits behind the solid precast band between window rows.

## Floor by floor

### Basement (page 51) [E]
Rooms under the main square and the south projection; west rooms B047-B049 extend under the west plaza deck; corridors BH01 (east, along x 50-52.5) and BH02 (y 40-43); stairs BS01 (SE tower), BS02 (NE tower), BS03 (x 11-13, y 33-37) and BS05 (rounded SW stair); high-bay labs B060/B060A. Partitions from the extraction. Furnishing: none (only partitions, doors as gaps, ceilings) **[Est]**.

### Mezzanine (page 52) [E]
M060 (2,966 sf) at x 9.5-19, y -7.5..22.5, with stair MS04 and elevator ME02 at x 19-22, y 18-22. Modelled as a slab at +2.74 inside the south-west part. **Level [Est]**.

### First floor (page 53) [E]
- **Room 141** (3,278 sf, x 8.7-30, y 21-41): Siegesmund Engineering Library in 2016 [E]; after 2017 an open research lab ("POTR lab", SMART Lab) [E]. Modelled as an open lab: 12 workstation desks with monitors, a meeting table, tool benches and low shelving **[Est furnishing]**. Six small windows on its west wall [E study text]; positions [Est].
- **Room 160** (7,789 sf, x 8.7-47, y -7.5..21): large open area with a column grid [E]; furnished as open lab/workshop benches **[Est]**.
- Offices 151-158 in the south projection [E]; room 135 (1,082 sf) and 165 [E].
- **Corridor/lobby 1H01** (2,303 sf) along the east side, widening toward the SE entrance [E]; terrazzo floor [E study text]. **Malott Commons** placed here with lounge seating, a donor plaque wall and pendant/panel lighting **[Est location]**.
- Vestibules 1H03 (NE), 1H02 (SE), 1H04 (NW dock entry) [E]; stairs 1S01 (SE tower), 1S02 (NE tower), 1S03 (x 11-13, y 33-37), 1S04, 1S05 (rounded SW) [E]; elevators 1E01/1E02 [E]; corridors 143/123 (y 40-43) [E].

### Second floor (page 54) [E]
Ring corridor 2H01: north leg y 40-43, west leg x 18.5-22, east leg x 50-52.5, south leg y 2.2-5; central labs x 22-50, y 5-40 with a cross corridor at y 24-27; offices 204-228 along the east; labs 262/264/268 on the west; room 205 (x 41-47, y 6-13) keeps the first-pass lab-bench vignette (red-orange cabinets, sink, stools) **[Est furnishing]**.
- **K.S. Fu Room 234** (1,469 sf, x 30-47, y 43.5-51.75) [E]: seminar/conference room for 50 [E]; modelled with 50 chairs at tables facing a projection screen on the west wall, carpet, acoustic ceiling with light panels **[Est arrangement]**. Its north wall is the north precast face, so its windows are the north F2 windows between x 30 and 47.

### Third floor (page 55) [E]
Similar ring corridor; rooms 333, 337, 351x, 355, 359, 334/336/338, 360, the 364 suite and 370/374/376. Partitions from the extraction; furnishing: generic lab benches in labs and desks in offices **[Est]**.

### Penthouse (page 56) [E] and LiDAR
401 mechanical (3,547 sf), 401A and stair 4S04. Massing from LiDAR (see discrepancy_checklist item 1); interior: open mechanical room with air-handler boxes **[Est]**.

## Signature interior spaces

1. **K.S. Fu Room 234**: named in the study, seats 50 [E].
2. **Malott Commons**: named common area [E], location [Est].
3. **Terrazzo first-floor corridors** (1H01, 143/123) [E].
4. **D-shaped brick stair towers** 1S01/1S02 with switchback stairs [E plan; flights Est].
5. **Room 141**: former Siegesmund Engineering Library (to 2017) and later open research lab [E].

## Materials and lighting [Est unless stated]
Terrazzo (warm grey with chips) in F1 corridors and lobby [E]; vinyl tile in labs; carpet in the K.S. Fu Room and offices; painted block/gypsum partitions (off-white); 2x4 acoustic tile ceilings [E dropped acoustic ceilings] with emissive troffer panels kept dim so interiors never blow out in exterior renders.
