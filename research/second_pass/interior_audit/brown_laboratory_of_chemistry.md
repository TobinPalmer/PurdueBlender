# Interior audit: Brown Laboratory of Chemistry (BRWN)

**Grade: D+.** The envelope, central corridor and floor-by-floor west wing are about right. The inside is one repeated lab-bay template that ignores the plans, and the basement is missing.

## Compared
- Model: modular/buildings/brown_laboratory_of_chemistry.blend, cut at z = 1.5, 5.2, 9.4, 13.0, 16.6 m (read as floors 1 to 5; interior runs z = 0 to 18.4).
- Plans: repo references brwn-b and brwn-1 to brwn-5 (colour-coded department sheets; basement sheet carries a "revised" date in the 1990s or later that is hard to read). Drive BRWN PDFs were downloaded but not opened. Nothing from Drive committed.
- Not checked: existing renders, doors, stair object list, heights, exterior.

## What is right
- Footprint, the long east-west corridor, the south entrance lobby on floor 1.
- West wing changes by floor much as drawn: open colonnade on floor 1, none on floor 5.
- Floor 4 west wing has some south-side office partitions.

## Critical
1. **No basement.** brwn-b shows a full floor: B-series labs, LB124, the large LB144 hall with its column grid, and the sloped corridor B199C to Wetherill.
2. **Floors are copies of one template.** Each shows about six equal bays per side. Floor 1 offices, floor 2's open prep lab, and the heavily split floors 3 to 5 look essentially the same.

## Major, all floors
- The stacks of small service and support rooms between lab pairs (x120/x130/x140, x121/x161/x181 series and their shaft spaces) are absent; the model has fume hoods against single walls.
- End stairs (199H west, 199K east) do not show in any cut. The central stair and elevator core is a small generic block that does not match 199D to 199J. Verify stair objects before fixing.
- Toilet rooms by 1143/2143 and above have no recognisable fixtures.

## Major, by floor
- Floor 1: north suites 1142/1144A to E and 1152/1152A to C, the south suite 1145 to 1159, and rooms 1154, 1195 and 1182 are not formed.
- Floor 2: 2100A to D main office and 2104/2105/2107 suites are flat open strips; prep lab 2145/2151/2155 is not formed.
- Floor 3: north rooms 3100 to 3106 and 3107 A to E partitioning are missing; the 3130, 3131 and 3151 suites are missing.
- Floor 4: the 4130, 4131, 4150, 4170, 4171 suites and 4151/4155 instrument facility are missing.
- Floor 5: 5130, 5131, 5150, 5159, 5165/5171 and 5184 suites are missing.

## Minor
- Column grid in the open prep and instrument areas is not followed.

## Fix order
1. Basement. 2. Per-floor suite layouts, floors 1 to 5. 3. Support-room stacks between labs. 4. Stairs and elevators. 5. Toilets and columns.
