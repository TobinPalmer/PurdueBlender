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
- **SMART Lab facilities page & embedded video** (`https://www.smart-laboratory.org/facilities/facilities.html`, retrieved 2026-12-07; composite saved at `audit/potter_engineering/second_pass/sources/smartlab_potr141_interior_sheet.jpg`): real interior colour photos of `POTR #141` ("POTR lab") showing medium warm tan/taupe striped carpet tiles (quarter-turn parquet), cream/beige painted walls with ~4" dark brown/charcoal vinyl cove base, white 2x4 suspended acoustic ceiling grid with recessed 2x4 flat-lens/parabolic fluorescent troffers in parallel rows, green-lettered ceiling exit sign, grey/blue metal workbenches with overhead pegboard/bin racks, 3D printer station, grey cubicles, whiteboards, and netted indoor aquatic robot pool. **[E]**
- **2016 study POTR interior photos & interior-design assessment** (`potter_study.pdf` p. 59 `x590`, pp. 61, 128, 143, 159, 188, and Appendix A `Lab Condition Assessment | POTR` pp. 220–253 assessed 2013-04-09; composite at `audit/potter_engineering/second_pass/sources/study2016_potr_labs_interior_sheet.jpg`; note p. 108 depicts Grissom Hall and pp. 86–104 depict Young/Stewart/Schleman Halls and are excluded): over 30 real colour photos of POTR rooms (`1E01, 205, 209, 231, 235, 238, 252, 254, 256, 257A, 263, 265, 277, 337, 337A, B028, B033, B034`) plus finish text confirming F1 terrazzo floors **and** terrazzo base, corridor wallcoverings, **exposed aggregate walls in D-tower stairwells** (`pp. 159, 188`), flush medium-oak corridor doors in dark hollow-metal frames, 2x4 acoustic ceilings with 2x4 recessed troffers in typical labs/corridors, and exposed concrete two-way waffle slabs with suspended strip fluorescents in rooms `254, 256, 337`. **[E]**
- **Malott Commons primary location proof**: July 2011 POTR Directory (`https://engineering.purdue.edu/ECE/AboutUs/Safety/POTR-directory-7-2011.pdf`) lists `Office of Professional Practice: Rooms 110, 114, 118`; `potter_study.pdf` p. 49 records the 2012 Malott gift to OPP creating *The Malott Commons* shared by the entire Potter Center; on the 2016 Existing First Floor Plan (`p. 54`, `study2016_cad_evidence_sheet.jpg`), former room `110` is replaced by **open pink `COE Flex Space` `102` (`732 SF`, `x = 50.3..58.3, y = 6.0..17.2`)** with **zero west corridor partition** into widened SE lobby `1H01` (`2,303 SF`) and 3 east windows; CoE Minutes (`p. 271` item 16, `study2016_p067_civil_and_p271_minutes.jpg`) describe Malott Commons as *"Considered a laptop space; little tables for formal teaming"*, and pp. 128/143 note entrance/commons combines terrazzo and carpet tile. **[E][M]**
- **LiDAR 2018**, **IndianaMap 3-inch ortho**, **ECN archive webcams (`cam18` 2015, `cam68` 2020)**, and **Street View photos** fix the exterior levels, openings, and penthouse volume/cladding. **[E][M]**

No standalone public interior photograph of Malott Commons (`102`/`1H01`) or K.S. Fu Room `234` was found (`engineering.purdue.edu/ECN/Resources/Tools/RAT/Entities/Potter` returned HTTP 401 login-required and was skipped per rules); Wikipedia/Purdue records note NASA Small Payload Project (PUGAS STS-7) hardware was displayed in the Potter lobby.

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
- **Lobby 1H01 & Malott Commons (102 + 1H01):** Lobby `1H01` (`2,303 SF`) widens behind SE entrance vestibule `1H02` (`x = 53.5..58.3, y = 2.67..6.0`; note the 4 small squares along `x = 48.0, y = 3.7..6.5` on `p. 54` are interior partition/column elements between `1H01` and Room `160`, not exterior windows). Space **`102` (`732 SF`, shaded pink = `COE Flex Space`, `x = 50.3..58.3, y = 6.0..17.2`)** — formerly OPP Room `110` in the 2011 directory before the 2012 Malott gift to OPP — has **NO west corridor wall** on the 2016 Existing First Floor Plan (`p. 54`, `study2016_cad_evidence_sheet.jpg`): it opens seamlessly across its full `11.2 m` width into `1H01` along the diagonal floor-finish boundary `(51.5, 17.2)` to `(53.5, 6.0)`, bounded on the north by OPP suite `114/114B/114C` (`y = 17.2`), on the south by `1H02` (`y = 6.0`), and daylit by **3 wide/tall full-bay east storefront windows (`y ~ 6.6..8.9, 9.6..12.0, 12.8..15.3 m`, visible in `purdue_exterior_full_potr_dscf1157.jpg` `px 708..765`)** **[E][M]**. CoE Minutes (`p. 271` item 16) confirm Malott Commons is furnished as a **laptop and small-table formal teaming lounge**, with terrazzo in `1H01` transitioning to carpet tile in `102` (`pp. 128, 143`) **[E]**. Vestibules: `1H03` (NE entrance) `x = 52.5..58.3, y = 48.2..51.19` (solid east brick wall per CAD `p. 175`); `1H04` (NW dock entry) `x = 13.5..21.0, y = 40.1..43.8`.
- **East rooms** (`x = 50.3..58.3`): open Malott Commons alcove `102` (`y = 6.0..17.2`, no west wall); north of `y = 17.2`, enclosed OPP/admin suites with cross walls at `y = 17.2, 19.0, 22.5, 26.5, 33.8, 41.0, 48.2` and longitudinal wall `x = 54.8` (`y = 19.0..26.5`). Note: CAD base plans (`potter_study.pdf` pp. 54–56, 121, 133, 175, 177, 179) show exact corridor door swings throughout F1–F3 **[E]**.
- **North rooms:** `138` `x = 18.3..22.4, y = 42.6..46.5`; service area `x = 18.3..22.4, y = 46.5..51.75`; `136` cluster `x = 22.4..29` (walls `y = 48.5, x = 25.4, y = 45.5`); `127` `x = 29..43.9`; `127A/B` `x = 43.9..47.5` (wall `y = 47.2`).
- **Room 141**: `x = 8.7..31, y = 22.5..34`, plus `x = 18.3..31, y = 34..40.1`, plus `x = 8.7..13.4, y = 34..37.5` (`3,278 SF` label). Siegesmund Engineering Library until summer 2017 (`p. 258` minutes) **[E]**; after 2017 (until SMART Lab relocated to IU Bloomington in Fall 2025) ~`1,200 SF` of the complex housed SMART Laboratory's `"POTR Lab facility (POTR #141)"` **[E]**. Verified interior finishes, equipment & **exact room placement** from `smart-laboratory.org/facilities/facilities.html` (`dronearena.png`, `indoorpool.png`, `yt_HVe2VBl7SM8.jpg` in `smartlab_potr141_interior_sheet.jpg`; note `motioncapture.png` has white VCT and depicts `HEAV #101`, excluded): **medium warm tan/taupe striped carpet tiles (quarter-turn parquet), cream/beige painted walls with ~4" dark vinyl base, white 2x4 acoustic grid with recessed 2x4 fluorescent troffer rows, green-lettered ceiling exit sign, 12 desktop workstations (aligned E–W in the south bay `y ~ 23..28` with the `y = 23.66..25.49` southern west-window triplet), meeting table, grey/blue metal workbenches with overhead pegboard/bin racks, two 3D printers (incl. LulzBot TAZ 6), a safety-netted drone/robot arena (`5.0 x 3.5 x 2.5 m` / `16' x 11' x 8'`) tucked into the NW corner against the west & north walls (`x ~ 8.7..13.7, y ~ 30.7..35.4 m`, starting immediately north of the `y = 28.6..30.4` northern west-window triplet and enclosing the `y = 31.8` west-wall pilaster with a white projection screen), and an Intex indoor aquatic robot pool (`3.0 x 2.0 x 0.84 m` / `9'10" x 6'6" x 33"`) standing immediately EAST of the arena's east net (`x ~ 13.8..15.8, y ~ 31.5..34.5 m`, against the `1S03`/alcove walls)** **[E][M]**. On Existing F1 Plan (`0-based p. 53`) and CAD `p. 175`, Room 141's west wall (`x = 8.7`) has **two triplets (`[3]+[3] = 6` small windows, matching study text) at `y = 23.66, 24.57, 25.49 m` and `y = 28.6, 29.5, 30.4 m`** above a `1.6 m`-wide **raised brick planter curb (`x = 7.1..8.7, y = 22.8..31.0`, top `z ~ 1.05 m`)** over basement room `B049` (`0-based p. 51`, CAD `p. 133`, civil `p. 67`), and solid brick north of `y = 31.0` **[E][M]**.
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
- **Room 205** `x = 37.9..49.5, y = 5.1..12.8`: verified by `potter_study.pdf` p. 221 (`study2016_potr_labs_interior_sheet.jpg`) to have **red-orange painted steel lab base cabinets with black epoxy resin countertops**, sink, cream speckled 12x12 VCT flooring, and 2x4 dropped acoustic ceiling **[E]**. Note also rooms `254` and `256` (`pp. 231–233`) and F3 room `337` (`p. 242`) have **exposed raw grey concrete two-way waffle-slab ceilings** with suspended 4-ft/8-ft industrial strip fluorescents rather than dropped tile **[E]**.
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

Room 401 (mechanical, 3,547 sf), 401A and stair 4S04. The massing comes from LiDAR (see `discrepancy_checklist.md` item 1): strip x 27.3-39.9, y 11-43 (roof 18.3, ribbed cream precast fin cladding on all sides) and west arm x 15.0-27.3, y 31-39 (roof 17.2, windowless red-brown brick with a double roof-access door on its north wall at x ~ 24.8, y = 39.0 [E plan p. 57]). Interior: an open mechanical room with air-handler casings and ducts **[Est]**; 4S04 at the west end of the arm, above stair 1S03/2S03 **[M]**.

## Stairs and elevators [E plan; flights Est]

- Switchback stairs in the D towers: 1S02 (NE) and 1S01 (SE), basement to roof [E]; modelled from the F1 floor to the roof (the basement flights are below grade, see above).
- 1S03/2S03 (x 15.5-18.3, y 33.5-40.6), F1-F3, continuing to the penthouse stair 4S04.
- 1S04 (x 20-23.5, y 16-21), basement to F1 [E]: below grade only, not modelled; its F1 floor is closed.
- 1S05, the rounded south-west stair (x 3.4-8.7, y -0.6..2.6), basement to grade [E]: its above-grade enclosure is modelled; the flights are below grade and not modelled.
- Elevators at x 13.4-15.5, y 36.5-40 (1E01/2E01) and x 18.3-20, y 20.5-22.5 (1E02/ME02); shafts modelled from grade, stops F1 and above only.

## Signature interior spaces

1. **K.S. Fu Room 234** (`1,469 SF`): named seminar/conference room on F2 north wall (`x = 31.5..48`), seats 50 (max 80, video conferencing per `p. 271` item 15) **[E]**; layout/furniture **[Est]**.
2. **Malott Commons (`102` + `1H01`)**: `732 SF` open east-windowed lounge alcove `102` (`x = 50.3..58.3, y = 6.0..17.2`, zero west wall, 3 east windows) opening directly into `2,303 SF` SE entrance lobby `1H01`; laptop/small-table formal teaming lounge (`p. 271` item 16) with terrazzo + carpet tile (`pp. 128, 143`) **[E][M]**.
3. **Terrazzo first-floor corridors and lobby** (`1H01`, north and east corridors) with terrazzo base and corridor wallcovering (`p. 128`) **[E]**.
4. **D-shaped brick stair towers** `1S01` (SE) and `1S02` (NE): switchback stairs with **exposed aggregate interior wall finishes** (`pp. 159, 188`), **double-leaf (`~1.48 m` / `5'-0"`, CAD `p. 175`) F1 exterior egress door** (`y ~ 0.5..2.0` SE; `y ~ 51.9..53.4` NE), and **1 narrow vertical slot window per upper floor (F2, F3) on the straight east wall (`x = 52.7`) only** (`0` slots on curved walls) **[E][M]**.
5. **Room 141** (`3,278 SF`): Siegesmund Engineering Library until summer 2017, then SMART Lab `"POTR Lab facility (POTR #141)"` with photo-verified striped tan carpet tiles, beige walls, 2x4 ceiling/troffer rows, metal workbenches, 3D printers, cubicles, and indoor robot pool **[E]**.

The mezzanine `M060` stack deck in basement room `B060A` **[E]** is also a notable space, but it is below grade and is documented, not modelled (see "Below grade").

## Materials and lighting [E where cited; otherwise Est]

- **Corridors & Commons:** Terrazzo flooring and terrazzo base (warm grey with chips) in F1 corridors and lobby `1H01`, transitioning to carpet tile in Malott Commons alcove `102` (`pp. 61, 128, 143`) **[E]**.
- **Labs & Room 141:** Speckled cream/grey-white 12x12 VCT with ~4" dark brown/charcoal vinyl cove base in standard labs (`pp. 221–250`); medium warm tan/taupe quarter-turn striped carpet tiles in Room `141` (`smartlab_potr141_interior_sheet.jpg`); raised white access-floor tiles in electronics lab `277` (`p. 246`) **[E]**; carpet in K.S. Fu Room `234` and offices **[Est]**.
- **Walls, Stairwells & Doors:** Off-white/cream painted CMU/gypsum partitions in labs/rooms; **exposed aggregate concrete/masonry walls in D-tower stairwells** (`pp. 159, 188`); **flush medium-oak solid-core wood corridor doors in dark hollow-metal frames** (some with narrow/square vision lites) and gold-on-black room signs (`pp. 225, 243`); metal lab base/wall cabinets in **red-orange (`205, 337`), light blue-grey (`231, 254`), or olive-green (`238, 263`)** with black epoxy resin tops **[E]**.
- **Ceilings & Lighting:** White 2x4 fissured acoustic tile grid with recessed 2x4 acrylic-lens/parabolic fluorescent troffers in typical labs, offices, corridors, and Room `141` (`pp. 222–246`, `smartlab_potr141_interior_sheet.jpg`); **raw grey exposed two-way concrete waffle slab** with exposed ductwork and suspended 4-ft/8-ft 2-lamp industrial strip fluorescents in select labs (`254, 256, 337`, `pp. 232–242`) **[E]** (keep emissive strength low so interiors never blow out in exterior renders).
