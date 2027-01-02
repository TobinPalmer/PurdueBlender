# Knoy Hall (KNOY), interior audit

**Grade: D.** The envelope steps, stair and elevator cores are about right. The rooms are not, and two real floors are absent.

Compared: model knoy_hall (horizontal cuts at L1-L4, object extents) against Purdue floor sheets knoy-b, knoy-gr (mezzanine), knoy-1 to knoy-5. The repo has no references/ folder for Knoy. The sheets are old scans, so some rooms may have been remodeled since. No confidential or restricted text found (text extraction on scans, a weak check). Room-level positions judged by eye from plan overlays, not surveyed.

## Right
- North-up footprint, angled NE wing, upper-floor setbacks.
- Three stairs (SE 1S01, west 1S02, NE 1S03), passenger elevator 1E01 with triangular utility room, NW external elevator 1E02.
- South-end PV and mechanical penthouse roughly where sheet 5 puts the panels and headhouse.

## Critical
1. **Basement and mezzanine missing.** Sheet b shows a full basement (B001-B044, including tiered lecture rooms around B031/B033, big labs BU01, B016, B017, B019, B038). Sheet gr shows a mezzanine level (G001-G011, B038 upper void, GU01). Model starts at L1. interior_layout.md justifies this partly with "no public below-grade floor plan exists"; that is no longer true.
2. **L1 south block lab arrangement wrong.** Sheet 1: 102, 106 and 114 are stacked north to south, with 148, 106A/B and 114A beside them to the east. Model splits the block into side-by-side N-S bays (about x -10..-3 and -3..8), so 106 and 114 are wrong in shape and position.
3. **South-end office rows missing on L2, L3, L4.** L2 207-221, L3 321-335, L4 425/427 are not there; the south facade has only stubs.
4. **L3 NE classrooms missing.** 372, 374, 376, 378 are four separate rooms along the SE side of the wing; the model has one empty diamond.

## Major
- L2: 258 suite (258A, 258B, 258C, D) is an empty diamond with no subdivisions.
- L2: west-half labs 210 / 208 / 206 / 204 have about one divider instead of three.
- L3: 306, 314, 340, 346 do not read as four rooms; dividers are fragments. Office row 309-319 on the west side largely missing south of the stair/restroom core.
- L4: west office row 407-423 missing. 422 / 416 / 425 / 427 do not read as rooms.
- L1 NE wing: the 150 suite (150A-F around an inner core) and the numbered office ring 157-199 are only a generic zigzag.
- No stair flight to the roof level. Sheet 5 shows 5S02 and 5E02 reaching it; modeled stairs stop at L4.
- Partitions on every floor stop short of each other, leaving open ends where sheets show closed rooms.

## Minor
- Column grid stands free in rooms where the sheets show far fewer columns.
- L3 has a small square enclosure near x 0, y -17 that I could not match to sheet 3.
- Lab benches are generic rows not tied to room boundaries.
- Roof walkway 5H01 not checked.

## Fix order
1. Retrace L1-L4 partitions from sheets 1-4 (replace the dissertation trace and the repeated typical plan).
2. Add the mezzanine and basement, or record the decision to leave them out against the sheets that now exist.
3. Roof stair flights.
