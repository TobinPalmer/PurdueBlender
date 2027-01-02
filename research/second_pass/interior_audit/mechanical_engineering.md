# Mechanical Engineering (ME), interior audit

**Grade: C-.** The best-grounded of my recent batch: wings, main corridors and several lab stacks match. Upper-floor room layouts are often filled with repeated small cells where the plans show large rooms, suites or office blocks.

Compared: mechanical_engineering.blend (horizontal cuts at z 2.4, 6.5, 10.0, 13.9, rotated into the plan frame) against references/Mechanical_Engineering_floor_plan_2026_01..05.jpg (evacuation plans: current, schematic, low resolution). The 2022_01 renovation exhibit was used for orientation only. 2015_01 (pre-renovation study) and the 2011 sheets were not compared sheet by sheet. Floor levels differ between wings, so a single cut can miss a wing's floor. Schematic plans support topology, not dimensions.

## Right
- Overall massing: 1929 bar, middle lab wing, 1932 bar, angled Gatewood wing, double-height atrium, no third floor on the west shop bars.
- Main corridor of the 1932 bar; middle-wing first-floor lab stack (1048 to 1026); second-floor Commons 2156 left open; offices 2160-2170.

## Critical
1. **Basement missing.** 2026_01 shows B102-B172 under ME/Gatewood and B084/B086 under the west bar. Nothing in the model below z 0.
2. **1932 bar, second floor:** 2051, 2053, 2004 and the 2008 suite (2008A-G) are replaced by a uniform run of small offices on both sides.
3. **1932 bar, third floor:** suites 3061 (3061A-H) and 3003 (3003A-J) are absent; large rooms 3021, 3018 and 3006 are chopped into uniform cells.
4. **Gatewood second floor:** the double-loaded inner office block (2141-2157, 2185-2201 area) is not built; a few large bays and partial perimeter offices stand in.
5. **Gatewood third floor:** 3164 is one large room on the plan; the model has a row of small offices there, apparently carried up from 2160-2170 below.

## Major
- Gatewood third floor: 3139, 3141 and 3151 merge into one hall with desk rows.
- Gatewood first floor: perimeter offices 1186-1200 and rooms 1203 / 1191 / 1185 are not subdivided; long unbroken diagonal walls only.
- West (1929) bar first floor: inner rooms 1067, 1072, 1073, 1078, 1079 and the 1083-1091 suite are missing; two plain office columns instead.
- Restrooms: no fixtures found (no object named for toilets, urinals or sinks, none visible in the cuts), though plans show restrooms on ground through third floors.
- Elevators: plans show several shafts; none is identifiable in the model by name or in the cuts. Needs a visual check.

## Minor
- Ground floor west bar: G086 / G088-G092 cluster is simplified.
- Middle wing: 1026A / 1032A and the 2038A / 2038B / 2034 split are weak or absent.
- Stairs appear only as small flight symbols; not checked for continuity between floors.

## Fix order
1. Replace the repeated cells on 1932 bar floors 2-3 and Gatewood floors 2-3 with the 2026 plan topology.
2. Subdivide Gatewood first floor.
3. Restrooms and elevator shafts.
4. Decide on the basement.
