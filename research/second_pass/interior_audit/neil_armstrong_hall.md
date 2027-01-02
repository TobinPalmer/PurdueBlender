# Neil Armstrong Hall of Engineering (ARMS): interior audit against floor plans

**Grade: 1.5 / 10.** The interior is an invented layout inside a roughly right three-part massing. Almost no room, stair, elevator or restroom is where the plan puts it, and the largest floor is missing. Nothing in the model was changed by this audit.

## Sources and method

- Blueprint: `research/second_pass/buildings/neil_armstrong_hall/references/ARMS_floor_plans_basement_to_3rd.pdf` (Building ARMS-1393; Basement, 1st, 2nd, 3rd). The large gray dots on the sheets are the sender's collection points, not building features. The sheets carry no date.
- Model: `modular/buildings/neil_armstrong_hall.blend` on master, read on 2027-01-01 (opened in Blender 5.2.6; the file was saved by 5.3, so a newer-version warning appears).
- Horizontal cuts of the model at z = 1.3, 7.3, 9.3 and 13.1 m were laid over the plans. Scale is 28 plan pixels per metre at 600 dpi, derived from the sheet's 1st-floor Exterior Gross Area (54,565 sq ft) and cross-checked on main-bar depth (plan 29.0 m, model 29.3 m). Anchor: north-west apex of the main bar. Treat positions as good to a few metres, not centimetres.
- Overlays: `arms_audit_overlay_L1.jpg`, `arms_audit_overlay_L2.jpg`, `arms_audit_overlay_L3.jpg` in `research/second_pass/buildings/neil_armstrong_hall/`.
- Model coordinates below are asset-local metres (x east, y north).
- `research/second_pass/buildings/neil_armstrong_hall/interior_layout.md` (written before these plans were in the repo) says there were no room-by-room drawings and most room lines are estimates. The comparison confirms it. That file and the builder should now be treated as superseded for layout.

Severity: **S1** critical (wrong building), **S2** major (wrong space or circulation), **S3** moderate, **S4** minor.

## Findings

### S1-1. Basement is completely missing
- Plan: a full floor, 57,939 sq ft gross, the largest of the four (about 27% of the 211,269 sq ft on the sheets).
  - Public and teaching: B070 Building Commons with B070A cafe backbar, B070B storage, B070C walk-in cooler; classrooms B061 and B071; B098, B098B, B098.2 class labs; B096 Demonstration Studio, B096A Innovation Studio, B096B Prototyping Studio; B103 EPICS lab; B089 open lab.
  - Research: B107/B107A, B119, B145, B146/B146A, B175/B175A, B191 Spacecraft Design Lab, B195 Drop Tower, B197, B130 Structures Research Lab, B160 Synthesis Lab, microscopy suite B203 to B231.
  - Service: B050 Mechanical Room, B066 Electrical Vault, B054 telecom, restrooms B083/B085 and B133/B135, corridors BH01 to BH05, stairs BS02, BS03, BS05, BS06, BS07, BS09, BS10, elevators BE01 to BE03.
- Model: no geometry below z = -0.1. No basement rooms, stairs or shafts. The builder note says this is because the shared renderer puts its ground plane at the lowest point. That is a render-script limit, not a fact about the building.
- The plan also shows an exterior stair down to the basement on the south side of the west wing ("DN To B065"). Not in the model.

### S1-2. Footprint and wing positions do not match the plan
- Plan: north-west apex to east tip about 140.6 m; west tip to east tip about 160 m.
- Model: about 154.5 m and 176 m (x -93 to 83).
- Independent of scale: measured from the north-west apex, the inner corner where the south-east wing leaves the south face sits at 0.775 of the north facade length on the plan (93.3 / 120.4 m) and 0.90 in the model (112 / 124.5 m). The south-east wing is displaced roughly 15 m east.
- East chamfer (north-east corner to east tip): plan about 31 m at about 50 degrees from the facade line; model about 41 m at about 43 degrees.
- Effect: every room east of the core is stretched, and the model's open "east entrance lobby" (x > 64) is largely beyond where the plan's building ends (about x 69).
- This also affects the exterior. Check it against an aerial or OSM footprint before rebuilding; only the plan was used here.

### S1-3. The atrium is in the wrong place, and the real one is filled with walls
- Plan: 1040 Study/Lounge is the triangular atrium between the west wing and the main bar (about x -64 to -38 at its long side), open to below at levels 2 and 3, with stair 1S05 running along its north-east edge.
- Model: full-height "South atrium" at x -45.85 to -22, y -12.5 to -0.5, about 18 m east of the real centre. It occupies what the plan shows as 1098.1 Open Lab and project rooms on L1, 2098 Build/Manufacturing Lab on L2 and 3098 Teaching Lab on L3.
- Model west-wing partitions and lounge furniture run straight through the real 1040.
- Stair 1S05: missing.
- The Apollo capsule group (centre about x -35.5, y -5.8) therefore hangs where L2 and L3 of the plan have labs. The plan does not show the capsule, so its true hanging point is not verified.

### S1-4. Bridges and level-2 floor heights are wrong
- Plan: bridges 2H02 and 3H02, each curved on one side, cross the atrium from the west wing to the main bar with "open to below" on both sides. No step or stair is drawn between wing and bar at either level.
- Model: no bridge at either level. The west wing's second floor is at z 8.2 while the bar's is at z 5.9, a 2.3 m mismatch between floors the plan joins.

### S1-5. Third floor of the west wing is empty
- Plan: 3001 and 3041 conference rooms, 3033 Dean's Office, offices 3007 to 3035, workstations 3000.3 to 3000.11, 3006 copy/break, 3047 kitchenette, 3000.12 coat room, restrooms 3061/3063, corridors 3000/3H01, stairs 3S03/3S04, elevator 3E01.
- Model: shell only. The z = 13.1 cut has no partition or furniture anywhere in the wing.

### S1-6. Stairs do not match
- Plan: NW stair 1S06/2S06/3S06 in the north-west apex; atrium stair 1S05; west-wing stairs 1S03/2S03/3S03 and 2S04/3S04; central stair 1S07/2S07/3S07 (about x 0.5, y -8); east stair 1S09/2S09/3S09 (about x 60.5, y -4); plus the seven basement flights.
- Model:
  - NW apex stair: missing. The balcony/gallery slabs (x -68.6 to -58.6, y 13.6 to 16.8) sit where the plan has stair 1S06.
  - An invented "feature stair" stands in the NW lobby (around x -60, y 0 to 13).
  - Core stair at about x -4, y 0 to 4: roughly 10 m from 1S07.
  - East stair geometry around (x 52-56, y 8) has no counterpart; the stair near (x 56, y -16) is about 12 m from 1S09.
  - A stair in the far west of the wing (about x -80, y -18) has no counterpart on the plan.
  - One loose flight with landing and rail (`ARMS_Stair_Flight`, x 26 to 29) goes to an invented inspection platform.
  - Atrium stair 1S05 and the west-wing stair pairs are not where the plan has them.

### S2-1. Elevators are misplaced
- Plan: 1E01 in the west wing beside the restrooms (about x -70, y -1); 1E02 and 1E03 as a stacked pair in the core (about x 5).
- Model: "two elevators" in a core at x -12 to -2.5, about 12 m west of the real pair, shown only as stainless door faces with no cab or shaft. No west-wing elevator found.

### S2-2. Restrooms are misplaced
- Plan: 1025/1027 in the west wing (about x -76), 1133/1135 in the core (about x 13 to 18), repeated on the upper floors (2061/2063, 2133/2135, 3061/3063, 3133/3135).
- Model: fixture groups at x -64 to -58 and x -12 to -6. West-wing pair is about 13 m off, core pair about 22 m off.

### S2-3. ARMS 1010 lecture hall faces the wrong way
- Plan: rows run north-west to south-east, the curved front wall is on the south-west side, aisle steps climb "UP" toward the north-east. The audience faces south-west.
- Model: rows run south-west to north-east, chalkboard and screens at the north-west end (x -63.6, y -17.1), risers climb south-east. The audience faces north-west, about 90 degrees off.
- Model has 5 risers occupying a narrow band; the plan's raked seating lines fill most of the room. The curved front wall, the fan-shaped side walls and both side stair runs do not follow the plan.
- The room's general position is close. That is one of few things right.

### S2-4. West wing levels 1 and 2 are wrong room for room
- Plan L1: 1021 Classroom, 1028 wedge-shaped Classroom, 1010, 1013 Study, 1014 Fire Security, 1034 Atrium Storage, 1H05 West Vestibule, 1H07 Northwest Vestibule, corridor/atrium 1H01.
  - Model: no 1028 wedge room with its curved wall, no 1013/1014/1034, corridors cross rooms, and the partitions do not follow any of these outlines. Only the NW entry is close (x -71 to -66).
- Plan L2: suite 2000.3A to 2000.3F, reception 2000.2, 2001 to 2009 offices and conference rooms, large 2008 conference room, perimeter offices 2013 to 2041, kitchenette 2034, copy 2032, IDF 2004, electrical 2006, two loop corridors.
  - Model: a coarse rectangular grid of larger cells. Perimeter office row, reception and corridor loop are not there.

### S2-5. Main bar L1 is wrong room for room
- Plan west to east: 1065 MSE Hammer Lab, 1069 Project Storage, 1095 Project Computing Lab, 1101 Instructional Lab, 1103 and 1109 Classrooms, 1H09 North Central Vestibule; south side 1098.1 Open Lab, 1098A, 1102/1104, 1098.2, 1098 Prototyping Labs with a long curved glass wall, 1098B/1098C Team Labs.
  - Model: a row of about seven small office cells on the north face where the plan has five large labs and classrooms; curved wall missing; 1098 suite missing.
- Plan east block: about 17 narrow offices (roughly 2.7 m) on the north face (1207 to 1259), corridor 1H03, an island of offices, grad rooms, storage and IDF (1206 to 1264, 1161/1163), 1261 Counseling Center, main corridor, then a south office row 1339 to 1355.
  - Model: about eight large full-depth cells on the north face and a few more on the south. Corridor 1H03, the island and the south office row are missing.
- Plan: 1128 Receiving/Maintenance and 1337 IDE/MDE Undergraduate Center.
  - Model: an invented two-storey "high bay studio" (x 8 to 30) with dock, steel and observation glass. Nothing on L1 or L2 of the plan is a high bay there, and it removes floor where the plan has rooms on L2.

### S2-6. Main bar L2 is wrong room for room
- Plan: 2085 to 2109 labs, 2098 Build/Manufacturing, 2106/2106.1/2114 computer labs, 2118 lounge, 2201 Graduate Center with workstations, office run 2203 to 2235, grad offices 2121 to 2181, 2191 Mech Testing Lab, 2130 to 2172 materials and microscopy labs, 2H04 Building Commons.
- Model: guessed labs and classrooms. No grad center, no office run at the plan's module, materials labs absent, slabs missing in parts of the south band and south-east wing.

### S2-7. Main bar L3 is wrong room for room
- Plan: 3085 to 3112 labs and classrooms, 3106/3106A-C and 3106.2/.4 research labs, 3118 to 3132, office run 3201 to 3237 (about 19 offices), 3183 Visualization Lab, 3191 Two-Phase Flow Lab with 3191A Drop Tower, about a dozen grad rooms 3141 to 3175, 3300 Study Lounge.
- Model: office, lab and classroom cells at a different module; the grad-room block, drop tower and study lounge are not there.
- "Open to below" areas on the plan (central curved void near 3112 and the triangle at 3H04.2) are floored over in the model.

### S2-8. South-east wing is wrong on all three floors
- Plan: a ring of small perimeter offices (1301 to 1335, 2301 to 2333, 3301 to 3335) around an inner core of reception, copy/file, conference (1314, 2326, 3326) and workstation space.
- Model: a crossing pair of corridors with a few cells, and the whole wing is shifted east (S1-2). Reception areas, conference rooms and most perimeter offices are missing.

### S2-9. No structural column grid
- Plan: a regular grid of square columns through the bar, wings and vestibules.
- Model: no interior column grid in any cut (only atrium window posts and a few isolated squares).

### S3-1. Vestibules and entrances are incomplete
- Plan: 1H05 West, 1H07 Northwest, 1H08 South, 1H09 North Central vestibules, plus entries at the central stair and east stair.
- Model: NW entry is modelled near the right place. The others are not modelled as vestibule rooms.

### S3-2. Furniture is generic and sits in invented rooms
- Desks, class tables, lab benches and lounge sets are placed to suit the estimated layout, so nearly all of them move when walls are corrected. Fixed plan features (cafe counter, lab casework and sinks, lockers B122/B128/B170, reception counters 1300.1, 2300.1) are absent or not where drawn.

### S3-3. Doors and openings
- Doors were not checked one by one. The corridor walls have openings in places, but since walls do not match the plan, no door can be counted as correct.

## What is roughly right
- The three-part massing: long main bar, angled west wing, south-east wedge, with a curved top floor on the west wing.
- Main-bar depth (29.3 m model, 29.0 m plan) and north facade length (within about 4%).
- North-west entry location and the general location of ARMS 1010.
- The idea of a tall atrium with a suspended capsule, even though it is in the wrong place.

## Not verifiable from these plans
Floor-to-floor heights, ceiling heights, finishes, colours, furniture counts, the Apollo replica, statue and Hall of Heroes displays. No grade was given for them.

## Suggested rebuild order (not done here)
1. Confirm the footprint and move the south-east wing and east end.
2. Rebuild slabs and voids: atrium, bridges, level-2 heights, basement.
3. Place stairs, elevators, restrooms and columns.
4. Trace partitions floor by floor from the PDF, then refit furniture.
