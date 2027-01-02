# Physics Building (PHYS, `physics_building`): interior audit

**Grade: F interior. C+ massing.** The outline reads correctly, but a whole two-storey wing is missing on the upper floors, both big lecture halls are turned 90 degrees, PRIME Lab is on the wrong level and most rooms don't exist.

## What was compared
- Repo: `references/current_evacuation_floor_plans_physics_dept.pdf` (Physics department, 2015: sub-basement to third floor) and the five undated historic e-Archives plans (not relied on).
- Drive sheets phys-gr, 1, 2, 3 (older scanned sheets with hand notes; staged, not committed). phys-b, ab and 4 were only viewed at thumbnail size.
- Model: `physics_building_phys_3bf42f3.blend`, cuts at G, 1, 2, 3, object list, repo renders 05 to 08.
- Limits: room counts are approximate, read by eye. Directions use the plans' layout: Northwestern Ave at top, MSEE at right, Engineering Mall at bottom right.

## What is right
- Overall footprint and courtyard position on the ground and first floors.
- Northwestern-side corridor and the southeast wing corridor.
- The walkway to MSEE on floor 2.
- Two lecture halls (PHYS 112 and 114) are in the correct part of the building.
- The Grand lobby, help center and skybridge exist as spaces (their detail can't be checked from these plans).

## Critical
1. **Part of the northwest block is missing on floors 2 and 3.** Plans run that block about 14 m further southeast, holding the Physics Library (290 on floor 2, 390/388 above) and rooms 298/394/398. The model's block stops short, so that space is open air.
2. **PRIME Lab is on the wrong floor.** Plans put it in its own sub-basement and basement. The model puts the accelerator across most of the ground floor's northwest block, where the plans show dozens of offices and labs (042-079).
3. **No basement and no sub-basement.** Plans show a full basement (B10-B90 and the PRIME basement, with the MSEE tunnel) and the PRIME sub-basement.
4. **PHYS 112 and 114 are rotated 90 degrees.** Plans: one above the other (114 on the Northwestern side, 112 on the Mall side), both facing northwest toward the stages with the wavy walls. Model: side by side, facing the Mall side.
5. **Northwest block circulation is wrong on every floor.** Plans: a ring of corridors with three running northeast-southwest and two crossing, around many small rooms. Model: one corridor with about three very large rooms each side.
6. **Room count is a small fraction.** Roughly, per floor, plans show 80 to 120 rooms. The model has about 20.

## Floor by floor
**Ground**
- Critical: see 2. Rooms 001-039 in the southeast block (Help Center 011/012, labs 008/018, machine shop 026-032) are replaced by large blank bays.
- Major: restrooms are a single small room plus a few stalls; plans show several sets.

**Floor 1**
- Critical: see 4 and 5.
- Major: offices 101-105 and the rooms 118-138 are missing or merged. The southeast rooms 110-117 are reduced to about 4.
- Major: a stepped block in the courtyard does not match the 2015 plan's shape.

**Floor 2**
- Critical: Physics Library missing (see 1).
- Major: tiered classrooms 203 and 223 are flat, unfurnished space.
- Major: office rows 244-286 (about 45 rooms) are absent.
- Major: southeast wing rooms 201, 202, 204/205 and the 217/220 office suites don't match.

**Floor 3**
- Critical: upper library level and rooms 390-398 missing.
- Major: office runs 301-322 and 370-381 are replaced by a few large rooms.

**All floors**
- Major: plans show many stairs (about 8 on floor 1). The model has a lobby stair and two secondary stairs.
- Major: plans show about five elevators including a freight elevator. The cuts show only two or three plain shafts.
- Major: no restrooms modelled above the ground floor.

## Renders
07 (accelerator) shows an invented open hall on the ground floor. 06 (1F commons display) is a long empty corridor with exposed brick that the plans can't support either way. 08 (ground cutaway) makes the PRIME error and the sparse rooms plain.

## Fix order (not done, grading only)
1. Restore the northwest block on floors 2 and 3 with the library.
2. Move PRIME Lab down and add the basement levels.
3. Turn 112 and 114.
4. Rebuild corridors and rooms floor by floor from the 2015 plans.
5. Stairs, elevators, restrooms, tiered rooms 203/223.

## Fix pass (not re-graded)

`modular/buildings/physics_building_phys_3bf42f3.blend` was rebuilt from the 2015 department plans
(`modular/buildings/plan_interiors/phys.py`, `px.py`, `extra_phys.py`). The master campus file was not touched.

Addressed:
- NW block on floors 2 and 3 extended to the plan line (library 290/390, rooms 298/394/398). The old face, its windows
  and the annex roof parts inside the new block were removed.
- Basement added. PRIME accelerator removed from the ground floor.
- PHYS 112 and 114 turned to the plan, with raked seating facing northwest.
- Corridors and rooms on basement to third floor from the plan room outlines, with room labels as floor strips.
- Stairs and elevators at the plan icon positions. Restroom locations marked.

Approximate or open:
- PRIME Lab basement and sub-basement are not modelled: the plan pages have no north arrow or clear tie to the building.
- The evacuation plans show no doors, so room walls are solid and rooms are not walkable.
- Stair and elevator sizes and directions, floor heights, lecture hall tiers and seats are estimates.
- Rooms 203 and 223 are flat (tier direction not shown). No furniture or restroom fixtures.
- New NW block exterior walls are plain brick with no windows. The old roof slope along the former edge remains.
- The old interior, including the CMS mural, lobby levels and help room furniture, was removed. Skybridge and the
  ground entrance stonework were kept.
- Saved renders and the old build script `build_physics_building_second_pass.py` are out of date; re-running that
  script would undo this fix.

Follow-up (2027-01-01, requested by the owner):
- Door openings: standard 1.1 m openings (no door leaves) were cut so rooms are reachable. Their positions are assumed, not from plans. This replaces the "rooms are not walkable" line above.
- Textures: brick, stone and noise shaders were baked to packed image textures (colours and brick sizes taken from the
  existing materials) so they show in viewports and glTF exports. Interior floors, walls, stairs and wood use generic
  finishes that are not sourced from photos. Script: `modular/buildings/plan_interiors/texture.py`.

## Second fix pass (not re-graded)

Added from the phys-4, phys-ab, phys-b and phys-gr sheets (`plan_interiors/phys.py`):
- Attic: rooms 401-410, 450/460/490, air intake, attic stairs, F1 lift extension. Walls are clipped to the roof.
- Sub-basement S03x rooms and S176 T.
- PRIME wing: sub-basement and basement B151-B184, open over the diamond vault. The sheets tie it to the building, so the earlier "no tie / not modelled" note is superseded.
- Room 086 / 086A.

Approximate: sources are 1990s-era Maps & Records scans, hand-traced (about 1-2 m). PRIME basement is registered to the sub-basement on stairs and vault. Floor heights, stair directions and door gaps are approximate. PRIME tank and vault areas are unlabelled and not subdivided.

Left out: 162A, 143A, 173A/B, 169/171, 12A, 118A, 114B-D, 217A-F, 220A-D, 290A-D, 265C, B012A-H. The 2015 department plans do not list these numbers, so they are not confirmably current.

Exterior meshes unchanged.
