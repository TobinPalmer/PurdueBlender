# Potter Engineering Center: interior layout (second pass, 2026-12-07)

Every statement has a status label:
- **[E]** evidence (source named)
- **[M]** measured by this pass from evidence (registered plans, LiDAR, photos)
- **[Est]** estimate: plausible for a 1970s precast-and-brick engineering lab building and consistent with the exterior, but not documented

Coordinates are asset-local metres (+X east, +Y north, z = 0 at grade; see `audit/potter_engineering/second_pass/coverage_matrix.md`). Wall lines below were **hand-traced** by this pass from the registered 2016 plan images (`audit/potter_engineering/second_pass/sources/plan2016_*_registered_local.jpg`, 5 m grid) and the PDF room labels (`tools/plan_raster.py` `words_local`). Hand tracing is accurate to about **+/-0.5 m**; no automated wall extraction was used.

## Sources

- **2016 existing-condition floor plans** in the American Structurepoint program study (`research/second_pass/buildings/potter_engineering/sources/potter_study.pdf`, 0-based pages 51 basement, 52 mezzanine, 53 first, 54 second, 55 third, 56 penthouse). Room numbers, names and areas are PDF text; walls are raster. Registered to the asset frame by this pass with a similarity transform fitted to the GIS footprint: `x = tx - s*y_pdf`, `y = ty - s*x_pdf` (`audit/potter_engineering/second_pass/tools/plan_raster.py`). **[E][M]**
- **Study text**, same PDF:
  - p. 57: 3 storeys above grade, 1 below, a partial mezzanine and a penthouse; areas basement 30,629 sf, mezzanine 3,712 sf, F1 28,003 sf, F2 27,952 sf, F3 27,776 sf, penthouse 4,236 sf; floor-to-floor basement-F1 15'-4", basement-mezzanine 7'-8", mezzanine-F1 7'-8", F1-F2-F3-roof 14'-0"; brick cavity veneer.
  - p. 61: steel stack framing in the south-west corner splits the basement; head height about 7'-5".
  - pp. 48, 116, 140: precast panels on a 5'-4" module with 5.4 sf windows and a 1'-4" precast overhang; waffle slab; dropped acoustic ceilings; terrazzo first-floor corridors; K.S. Fu Room 234 seats 50; Malott Commons is a common area shared by the Potter Center; room 141 houses the Siegesmund Engineering Library, which was to move to the Active Learning Center (WALC). **[E]**
- **SMART Lab facilities page** (https://www.smart-laboratory.org/facilities/facilities.html, retrieved 2026-12-07): "POTR lab", a large open space and lab complex in the Potter Engineering Center, 12 workstations with desktop computers, a meeting table and tools; caption "POTR Lab facility (POTR #141)". **[E]** (post-2017 use of room 141)
- **Web summary** (search, 2026-12-07): the Malott Commons lobby renovation was dedicated in 2012. **[E]** (supports a lobby location; the exact area is not labelled on the plans)
- **LiDAR 2018** and street-view photos fix the exterior levels and the penthouse volume. **[E][M]**

No public interior photographs of the commons, corridors, the library/lab or the K.S. Fu Room were found (searches: Purdue news, Purdue e-Archives, Wikimedia Commons, Flickr; 2026-12-07).

## Levels (asset z, metres above grade)

| Level | Finished floor | Ceiling | Evidence |
| --- | --- | --- | --- |
| Basement (documented, **not modelled**; see "Below grade") | -4.06 | - | [E] p. 57 (15'-4" below F1); [M] F1 level |
| Mezzanine M060 inside basement room B060A (documented, **not modelled**; see "Below grade") | -1.72 (steel deck) | - | [E] p. 57 (7'-8" above the basement), p. 61 (steel stack framing) |
| First (F1) | +0.61 | +3.36 | [E] entrance steps, GIS F01; [M] |
| Second (F2) | +4.88 | +7.63 | [E] p. 57 (14'-0"); [M] window sill 5.65 |
| Third (F3) | +9.14 | +11.89 | [E] p. 57; [M] window sill 9.90 |
| Main roof | +13.41 (membrane) | - | [E] LiDAR median 13.41 |
| Penthouse 401 (mechanical) | +13.41 | strip roof 18.3, west arm 17.2 | [E] LiDAR |

- Floor-to-floor F1-F2-F3-roof is 4.27 m (14'-0") **[E]**.
- Ceilings are 2.75 m above each floor **[Est]**. This keeps every window (F2 sill 5.65 / head 6.25, F3 sill 9.90 / head 10.50, F1 windows 1.33-2.08, south storefront head 3.30) clear of slabs and ceilings. The plenum (waffle slab and ducts) sits behind the solid precast panel between the window rows.

## Below grade (not modelled: sp_render ground constraint)

The building has one full basement and a partial mezzanine, both entirely below grade. They are **documented here and not modelled** (brief section 1.5): `scripts/second_pass/sp_render.py` places `SP_Ground` at the lowest z of the asset collection, so any geometry below grade drops the ground and shows a plinth in every official exterior view. Revision r01 modelled both levels; r02 removed them, together with all foundation walls below z = 0. This pass identified no basement windows, light wells or walk-out openings in the street-view photos it used (`audit/potter_engineering/second_pass/viewpoint_log.json`); stair 1S05 rises from the basement to grade [E plan], and its above-grade enclosure is modelled.

- **Depth:** basement finished floor -4.06 m (4.06 m below grade, 15'-4" below F1 at +0.61) [E p. 57][M]; mezzanine M060 steel deck -1.72 m (7'-8" above the basement and 7'-8" below F1) [E p. 57].
- **Evidence:** 2016 existing-condition plans, 0-based PDF pages 51 (basement) and 52 (mezzanine), registered as described in Sources; study p. 57 (storey count, areas basement 30,629 sf and mezzanine 3,712 sf, floor-to-floor heights) and p. 61 (steel stack framing in the south-west corner of the basement, head height about 7'-5").
- **Vertical circulation that serves only the levels below grade** (not modelled):
  - stair 1S04 (x 20-23.5, y 16-21), basement to F1: its F1 floor opening is closed in the model and the enclosure at F1 is kept as a closed room;
  - stair MS04, basement to mezzanine;
  - the basement flights of stair 1S05 (the rounded south-west stair); its above-grade enclosure is modelled from grade up;
  - the basement-to-F1 flights of the D-tower stairs 1S01/1S02; the towers are modelled with a floor at F1 and flights F1-F2-F3;
  - elevator stops below F1: 1E01 serves B-F3 [E plan] and is modelled with stops F1-F3; 1E02/ME02 serves B-M-F1 [E plan] and is modelled with its F1 stop only.
- **Site detail at grade, also not modelled for the same reason:** the dock apron depression in front of the north-west loading dock (about 0.3 m deep **[Est]**); the dock platform is modelled on grade (0 to +0.61).
- **Basement rooms (page 51) [E]:**

- **Corridors:** BH02 east-west at y 40.1-42.6 (x 13.5-52.3); BH01 north-south at x 49.5-52.3 (y 2.67-42.6).
- **North rooms** (y 42.6-51.75): B038 x 18.3-28, B036 x 28-38, B034 x 38-47.5. B044 x 13.5-18.3, y 42.6-46.5 (below the dock). Areaway B038A x 18.3-21.5, y 51.75-55.5 lies under the red sloped enclosure.
- **East rooms** (x 52.3-58.3): cross walls at y 44.5, 34.0, 25.0, 20.0, 15.0, 12.5.
- **Central:** B046 x 8.7-28, y 22.5-36; walls at x 28 and x 36 (B035/B035A, cross wall y 34.3) and x 43; wall along y 22.5 (x 8.7-49.5).
- **West rooms** B047-B049 under the plaza deck (x 0.42-8.7, y 19.3-45.4), cross walls at y 37.5 and 30.5.
- **B060A** (x 8.7-18.4, y -7.5..22.5): the double-height stack room that holds mezzanine M060 (stack framing, p. 61).
- **B060** x 18.4-47.5, y 6-22.5; B050 x 18.3-25.4, y -7.5..5.5; small rooms B051-B059 along y 2.67-6.0 with dividers about every 2.4 m east of x 25.4; core x 18.4-33, y 15-22.5; B070 x 31-38, y 17-22.5.
- Areaway B038A lies under the red sloped lean-to on the north face. The lean-to is above grade and is modelled; it encloses the areaway, so the areaway itself is not visible from outside.
- **Mezzanine (page 52) [E]:** M060 (2,966 sf label; 3,712 sf gross in the p. 57 table) is a steel stack deck at -1.72 inside B060A, reached by stair MS04 and elevator ME02 (labels near x 17.4, y 19-22). The mezzanine page registration is uncertain by 3-4 m; its extent matches B060A to about +/-1 m [M].

## First floor (page 53) [E]

- **North corridor** y 40.1-42.6 (x 13.5-52.5); **east corridor** x 47.8-50.3 (y 12.4-48.3), terrazzo **[E text]**.
- **Lobby 1H01** widens to x 46.4-53.5 at y 2.67-12 behind the SE entrance; slanted wall from (51.5, 17) to (53.5, 6). Vestibules: 1H02 (SE entrance) x 53.5-58.3, y 2.67-6; 1H03 (NE entrance) x 52.5-58.3, y 48.3-51.19; 1H04 (NW dock entry) x 13.5-21, y 40.1-43.8.
- **Malott Commons** is placed in lobby 1H01 with lounge seating, low tables and a donor wall **[Est location and furnishing]**; the 2012 dedication describes it as a lobby renovation [E].
- **East rooms** (x 50.3-58.3): cross walls at y 48.3, 41.0, 33.8, 26.5, 22.5, 19.0, 17.0; wall x 54.8 (y 19-26.5); room 102 cross wall y 6.0.
- **North rooms:** 138 x 18.3-22.4, y 42.6-46.5; service area x 18.3-22.4, y 46.5-51.75; 136 cluster x 22.4-29 (walls y 48.5, x 25.4, y 45.5); 127 x 29-43.9; 127A/B x 43.9-47.5 (wall y 47.2).
- **Room 141**: x 8.7-31, y 22.5-34, plus x 18.3-31, y 34-40.1, plus x 8.7-13.4, y 34-37.5 (3,278 sf label). Siegesmund Engineering Library in 2016 [E]; after 2017 an open research lab ("POTR lab", SMART Lab) [E]. Modelled as the open lab: 12 workstation desks with monitors and chairs, a meeting table, tool benches and low shelving **[Est furnishing]**. Six small windows on its west wall [E study text] at y 23.75-36.25 **[Est positions]**.
- **Room 135** x 31-40.5, y 22.5-40.1 plus x 40.5-43.5, y 33-40.1; restrooms 131/117/119 x 43.5-47.8, y 33-40; 135C x 40.5-47.8, y 30.4-33; 165 x 40.5-47.8, y 15.8-30.4.
- **Open area 160** x 8.7-47.8, y about -7.5/4 to 22.5, with a column grid [E]; furnished as lab/workshop benches **[Est]**.
- **Core** x 18.3-31, y 15-22.5: elevator 1E02 x 18.3-20, y 20.5-22.5; stair 1S04 x 20-23.5, y 16-21; restrooms 172/173. Small rooms 169/167/135A x 32.5-38.5, y 15.5-22.5.
- **South projection:** offices 151-154 along y -7.5..-4.3 (walls x 11.3, 13.5, 16.0, 20.0); 155/157/158 at x 20-25.4 (walls y -4.0, 1.0, 5.0).
- **North-west:** 146 x 8.7-13.4, y 37.5-42.6; elevator 1E01 x 13.4-15.5, y 36.5-40.1; stair 1S03 x 15.5-18.3, y 33.5-40.6.

## Second floor (page 54) [E]

- **Ring corridor 2H01:** north leg y 40.1-42.6 (x 18.3-52.3); east leg x 49.5-52.3 (y 5.1-42.6); south leg y 2.8-5.1 (x 20.8-49.5); west leg x 18.3-20.8 (y 5.1-42.6); cross corridor y 24.8-27.5 (x 20.8-49.5).
- **North rooms** (y 42.6-51.75): 238 cluster x 18.3-23.2 (walls y 48.8, x 21.5, y 45.5); 236 x 23.2-31.5; **K.S. Fu Room 234** x 31.5-48 except room 227 (x 43-48, y 47.3-51.75).
- **K.S. Fu Room 234** (1,469 sf) [E]: seminar/conference room for 50 [E], modelled with 50 chairs at tables facing a projection screen on its west wall, carpet, and an acoustic ceiling with light panels **[Est arrangement]**. Its north wall is the north precast face, so its windows are the north F2 windows between x 31.5 and 43.
- **Central north block** (y 27.5-40.1): spine wall y 33.6; dividers x 26.6, 31.0 (wall y 37.0 between them), 34.5, 37.9, 41.3 (north half) and x 31.5, 37.9, 42.6 (south half); shaft near (46.8, 38.4).
- **Central south block** (y 5.1-24.8): walls y 17.2 (x 20.8-31.5), x 28.6 (y 17.2-24.8), x 31.5 (y 12.5-24.8), y 19.5 (x 31.5-37.9), x 37.9 (y 5.1-24.8), y 17.8 and y 12.8 (x 37.9-49.5), y 12.5 (x 20.8-37.9), y 15.5 (x 23-31.5); room 205A walls x 41.5 (y 5.1-8) and y 8.0 (x 37.9-41.5); shafts x 21.5-23, y 15-17.5 and x 46.5-48, y 8.5-11.
- **Room 205** x 37.9-49.5, y 5.1-12.8 keeps the first-pass lab-bench vignette (red-orange cabinets, sink, stools) at x 42.3-44.4, y 8.6-10.2 **[Est furnishing, kept]**.
- **West zone** (x 8.7-18.3): walls y 34.2, 27.5, 12.8 and 5.5; 264B/264 wall x 15.5 (y 5.5-12.8) and y 7.5.
- **North-west cluster:** walls x 13.0 and 15.0 (y 34.2-40.5), y 40.5, y 38.0 (x 8.7-13); stair 2S03 x 15-18.3, y 34.2-40.5; elevator 2E01 x 13-15, y 36.5-40.
- **South projection:** walls x 21.5 (y -4.5..2.15), y -4.5 (x 18.3-25.4), y -1.3 (x 21.5-25.4).
- **East offices** (x 52.3-58.3): cross walls at y 49.5, 46.3, 43.2, 39.8, 36.0, 32.6, 28.6, 22.8, 18.5, 13.5, 9.0; wall x 55.2 (y 9-32.6).
- Furnishing: lab benches in the labs, desks in the offices **[Est]**.

## Third floor (page 55) [E]

Differences from F2:
- **South corridor** y 10.3-12.8 (x 18.3-49.5); the east leg continues south to y 2.67.
- **North rooms:** 338 x 18.3-28, 336A x 28-31.5, 336 x 31.5-38.5, 334 x 38.5-48.
- **Central north:** 337 x 20.8-31.5; 335/337A x 31.5-34.5 (walls y 36.5, 33.0); 333 x 34.5-47.5.
- **Central south:** 359 x 20.8-28.6, y 12.8-24.8; wall y 18.5 (x 28.6-49.5); 355 x 28.6-34.5; 351D x 34.5-42; 351C x 42-47.5; 351A/351B split at x 38.5-40.
- **South rooms** (y 2.67-10.3): wall y 7.0 (x 25.4-46.2); office dividers x 27.75, 31.05, 34.45, 37.7, 40.9, 44.3 (y 2.67-7); wall x 37.5 (y 7-10.3).
- **Room 370** x 18.3-25.4, y -7.5..6 (wall y 6.0).
- **West:** 360 x 8.7-18.3, y 21-32.5; the 364 suite with wall x 12.0 (y -7.5..21) and office dividers at y 17.0, 13.7, 10.0, 6.5, 3.2, -0.2, -3.4 (x 8.7-12); walls y 17.5 and 13.0 (x 12-18.3).
- **East:** wall x 55.5 (y 2.67-21.5 and 33.5-51.75); cross walls y 49, 46.5 (x 55.5-58.3), 47 (x 52.3-55.5), 42.6, 40 (x 55.5-58.3), 37, 33.5, 21.5, 19.5, 16.5 (x 55.5-58.3), 12.8, 8.0.
- Furnishing: generic lab benches and office desks **[Est]**.

## Penthouse (page 56) [E] and LiDAR

Room 401 (mechanical, 3,547 sf), 401A and stair 4S04. The massing comes from LiDAR (see `discrepancy_checklist.md` item 1): strip x 27.3-39.9, y 11-43 (roof 18.3) and west arm x 15.0-27.3, y 31-39 (roof 17.2). Interior: an open mechanical room with air-handler casings and ducts **[Est]**; 4S04 at the west end of the arm, above stair 1S03/2S03 **[M]**.

## Stairs and elevators [E plan; flights Est]

- Switchback stairs in the D towers: 1S02 (NE) and 1S01 (SE), basement to roof [E]; modelled from the F1 floor to the roof (the basement flights are below grade, see above).
- 1S03/2S03 (x 15.5-18.3, y 33.5-40.6), F1-F3, continuing to the penthouse stair 4S04.
- 1S04 (x 20-23.5, y 16-21), basement to F1 [E]: below grade only, not modelled; its F1 floor is closed.
- 1S05, the rounded south-west stair (x 3.4-8.7, y -0.6..2.6), basement to grade [E]: its above-grade enclosure is modelled; the flights are below grade and not modelled.
- Elevators at x 13.4-15.5, y 36.5-40 (1E01/2E01) and x 18.3-20, y 20.5-22.5 (1E02/ME02); shafts modelled from grade, stops F1 and above only.

## Signature interior spaces

1. **K.S. Fu Room 234**: named in the study, seats 50 [E].
2. **Malott Commons**: named common area [E]; location in lobby 1H01 [Est].
3. **Terrazzo first-floor corridors and lobby** (1H01, north and east corridors) [E].
4. **D-shaped brick stair towers** 1S01/1S02 with switchback stairs [E plan; flights Est].
5. **Room 141**: Siegesmund Engineering Library until 2017, later the open "POTR lab" [E].

The mezzanine M060 stack deck in basement room B060A [E] is also a notable space, but it is below grade and is documented, not modelled (see "Below grade").

## Materials and lighting [Est unless stated]

- Terrazzo (warm grey with chips) in the F1 corridors and lobby [E text].
- Vinyl composition tile in labs; carpet in the K.S. Fu Room and offices.
- Painted block/gypsum partitions (off-white).
- 2 x 4 ft acoustic tile ceilings [E: dropped acoustic ceilings] with dim emissive troffer panels, kept low so interiors never blow out in exterior renders.
