# RAWL (Jerry S. Rawls Hall) interior audit

**Grade: F for interior accuracy.** The atrium is a handsome generic atrium. Behind it, most of Rawls Hall is missing: halls, offices, egress stairs, elevators.

Graded: 2027-01-01. Nothing was changed in the model.

## What was compared
- Model: `modular/buildings/rawls_hall.blend` (master branch), checked with section cuts at each floor, object names and bounds, and renders 07, 09, 11.
- Plans: Purdue sheets rawl-1 to rawl-4 and rawl-b (floors 2-4 and basement are CAD plots dated 2009; floor 1 is an undated scan; not in this repo), plus `references/Rawls_Hall_floor_1.pdf` (2024 Road School map), which agrees on the floor 1 layout.
- Positions below are model metres (+x east, +y north) and about +/-2 m. Floor 2-4 plans are from 2009, so later renovations are possible.
- The dossier (`interior_layout.md`) tags much of the interior as estimates because CAD plans were restricted. These sheets now replace those estimates.

## What the model gets right
- Perimeter outline, including the diagonal SE face and SW wing, reads like the plans.
- Four floors, a tall central atrium, the west commons (3011) and the skybridge to the west exist.
- RAWL 1086 is on floor 1 on the east side.

## Critical
1. **No elevators.** Plans show a pair (E01/E02) in the SW core on every floor, about (-11, -4).
2. **No enclosed egress stairs.** 1S01 (south end of SW wing), S02 (beside the elevators), S03 (NE end) and their upper floors are all absent. The only stair is the open atrium stair.
3. **Tiered halls missing.** Plans show fan-shaped halls 1011, 1057, 1062 plus 1086 on floor 1; 2058, 2070, 2082 on floor 2, with 3058 and 3082 on floor 3. Only 1086 is modelled. These halls are the defining thing about this building.
4. **RAWL 1086 is wrong.** Model: a square-on ~16 x 12 m box with 5 rows and 25 chairs. Plan: ~26 x 16 m, rotated with the diagonal SE wing, about a dozen long rows (dossier says 136 seats).
5. **Restrooms in the wrong place.** Plans stack paired restrooms in the SW core on floors 1-4 (about (-8, -12)). The model puts one small room near (33, 9), on two floors only, and fills the SW core on floor 1 with a "Career" room.
6. **Faculty offices missing.** Floors 2-4 have well over 100 offices and small rooms (2001-2031, 2091-2097; 3001-3043, 3091-3097; 4001-4045, 4062-4098). Floors 3 and 4 in the model are nearly empty or have a few large cells.
7. **Floor 4 boardroom floats in a void.** The model's boardroom (x -29..-20, y 3..10, z 15.4) sits where the floor 4 plan shows OPEN above commons 3011. The dossier itself says this slab should be cut back. Render 11 shows this invented room.

## Floor by floor
### Floor 1
- **Critical:** halls 1057 and 1062 sit where the model has open lounge, atrium furniture and small cells.
- **Critical:** hall 1011 (west end) is not modelled.
- **Major:** room 1071 and service rooms 1054, 1054A, 1054B are missing.
- **Major:** vestibules and corridors (1H02-1H07) do not match; north gallery 1H01 has a cafe and booths that no plan shows (may exist today; needs a photo).
- **Major:** stairs 1S04 missing.

### Floor 2
- **Major:** the atrium void is far too big. The plan has mostly solid floor (2H01, 2011) with a small opening of about 7 x 6 m. The model cuts a ~32 x 12 m hole.
- **Major:** large room 2011, room 2013, north office row 2015-2031, suite 2021, shelving room 2059 and rooms 2077/2079 are missing or replaced by generic cells.
- **Major:** NE offices 2091-2098A and SW offices 2001-2008 missing.
- **Major:** open stairs 2S04 and 2S05 do not match.

### Floor 3
- **Critical:** halls 3058 and 3082 missing, along with rooms 3068, 3070, 3074.
- **Major:** the atrium opening has a curved south-west edge and is narrower (about x -16..1). The model reuses one rounded-east rectangle (x -20..12) on floors 2, 3 and 4.
- **Major:** 3029 career suite, offices 3015-3043 and 3001-3009 missing.
- **Major:** stairs 3S05 and 3S06 run diagonally on the plan; the model's single straight run along y ~ -1 does not match.

### Floor 4
- **Critical:** computer lab 4082 (very large, east) missing.
- **Major:** double-loaded office rows 4017-4045, cluster 4062-4078, room 4054 and offices 4001-4009 missing.
- **Major:** the plan has two separate openings over the atrium with floor between them; the model has one big void.

### Basement
- **Major:** not modelled. Plan shows a large mechanical/storage floor (B070), corridors BH01-BH06 with a tunnel ramp, elevators and stairs. The dossier excludes it on purpose because of the render ground plane. That is a rendering limit, not accuracy.

## Existing renders
- `07` atrium: looks polished, but it is four near-identical gallery floors around one void, which is not the plan.
- `09` 1086: a small flat-walled seminar room, not the auditorium.
- `11` dean's boardroom: a room the plans do not support.

## Fix order (for whoever takes it on)
Elevators and egress stairs, SW core with restrooms, the nine tiered halls, slab openings per floor, office floors, basement.

## Fix pass, 2027-01-01 (plan-based interior rebuild, not re-graded)

Built by `modular/buildings/plan_interiors/rawls.py`. Floors 2-4 are extruded from the CAD linework of `drive_rawl-2/3/4.pdf`; floor 1 and the basement are hand-traced from `drive_rawl-1/b.pdf`. Exterior, glazing and site objects are unchanged.

- Addressed: elevators E01/E02; stairs S01, S02, S03 and the open atrium stairs; tiered halls 1011, 1057, 1062, 1086, 2058, 2070, 2082, 3058, 3082; restrooms stacked in the SW core; office floors; per-floor atrium openings; floor 4 boardroom removed; basement added.
- Where the sheets and the existing shell disagree (interior squeezed to fit, shell kept): the SW wing shell is about 3.8 m narrower than the sheets, and the NE block (rooms 2091-2097 and above) is about 4.5 m shallower.
- Approximate: stair direction, tread counts and landings; hall tier heights and chair positions; floor heights (kept from the old model). Restroom fixtures are simple blocks. No furniture in offices or labs. The floor 1 "DN" steps west of 1086 are not modelled.
- Below grade: basement geometry sits under z=0, which `sp_render.py`'s ground plane does not expect. Old beauty renders 07, 09 and 11 are stale.

Follow-up (2027-01-01, requested by the owner):
- Door openings: openings (no door leaves) were cut into rooms that were still sealed; positions are assumed, not from plans, and a few small enclosures on floors 2-4 remain closed. Also fixed: stroked room numbers and "RAMP UP" lettering had been extruded as full-height walls; numbers now lie flat on the floor.
- Textures: brick, stone and noise shaders were baked to packed image textures (colours and brick sizes taken from the
  existing materials) so they show in viewports and glTF exports. Interior floors, walls, stairs and wood use generic
  finishes that are not sourced from photos. Script: `modular/buildings/plan_interiors/texture.py`.

## Second fix pass, 2027-01-01 (not re-graded)

- Addressed on floor 1: 1011A/1011B walls; vestibules 1H02/1H03 with entry doors; 1054 series casework; 1055 and 1066
  enclosed; 1098/1098A walls; the short DN flight west of 1086. Basement: door openings cut where drive_rawl-b shows doors.
- Floor 4 walkway 4H04: already present as the Ext_Skywalk/Int_Skywalk objects (x -48 to -29), so nothing was added. The
  exterior stairs at its far west end lie outside this building and are not modelled.
- Approximate: vestibule and 1098 walls are pulled up to ~0.8 m inside the existing shell so they are not lost in it;
  direction and 1 m drop of the DN flight are read from the sheet, not dimensioned; casework heights are assumed.
- Exterior unchanged. SW wing and NE block squeeze from the first pass remains.
