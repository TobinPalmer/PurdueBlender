# Interior audit: Stanley Coulter Hall (SC)

**Grade: C+.** The plan skeleton is good (footprint, corridor ring, courtyard, north room row, the three big north rooms). South corners, several wings and most service spaces are wrong or empty.

## Compared
- Model: modular/buildings/stanley_coulter_hall.blend, cut at z = 1.4 (ground), 3.6 (floor 1), 7.9 m (floor 2).
- Plans: repo 2022 Exhibit C basement, first and second floor (Purdue BOT, 2022-10-07) and Drive sheets sc-gr, sc-1, sc-2 (Purdue Maps and Records, printed 2017). They broadly agree. Nothing from Drive committed.
- Not checked: existing renders, doors one by one, furniture against room use, heights, exterior. Room counts are by eye. The 1917 plans were not used (pre-remodel).

## What is right
- Floor 1 and 2 north office rows (170 to 192, 270 to 292) and rooms 179/183/189 and 277/283/289.
- Courtyard with circular skylight, ring corridors, east elevator (E01), south entrance steps.
- Floor 2 central rooms 231/239 are about where the plan puts them.

## Critical
- **South-west and south-east ends are empty shells on floors 1 and 2.** Plan floor 1 has the 120 to 126 suite and the 146 / 146A to H suite; floor 2 has the 220 / 220A to D suite and rooms 240, 244, 248. The model has no partitions for these.

## Major
**Ground**
- North wing: the row of six offices G070 to G080, rooms G063/G073 and the north-west service rooms G089 to G098 are missing or not followed. The model has two small unexplained boxes and mostly open space around G097.
- South-west suite G020 to G025: plan has about 6 rooms, model about 4.
- G035/G035A to D and G029A subdivisions are simplified away.

**Floor 1**
- West range is wrong: plan has three large rooms (102, 108, 114); model has five or six small cells.
- South of the courtyard: toilet rooms 127A/129A, rooms 131 to 144 and the 1H04 side corridor are not followed; plain bays instead.

**All floors**
- Elevator and shaft boxes other than east E01 do not show (by 113, by 144, north row, by 196).
- North-east stair (S04, plan corner with a full flight) and side stairs S02/S03 show only as stubs in the cuts. Check the stair object before fixing.
- No recognisable toilet rooms with fixtures.

## Minor
- Courtyard-side offices (103 to 113, 153 to 163 and their ground and floor-2 equivalents): plan has 5 to 6 per side, model 4.
- Floor 1 east range: 5 cells against 6 offices (154 to 164).
- 2022 sheets mark renovation areas (south suites, 283, some offices); the as-renovated layout is unknown, so re-check those against a newer source.

## Fix order
1. South corner suites, floors 1 and 2. 2. Floor 1 west range and the south-of-courtyard block. 3. Ground north wing. 4. Stairs, elevators, toilets. 5. Office cell counts.
