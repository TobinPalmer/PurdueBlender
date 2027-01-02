# Hicks Library lower levels

Source: 2026 evacuation plans (basement and ground) in research/second_pass/buildings/hicks_library/references/.
Rebuild: `python3 trace.py <references dir> walls.json`, then run ../build_hicks_library_interior.py on hicks_library.blend.

- The ground sheet registers to the existing ground perimeter and lift core. The basement sheet is tied to it through 9 shared columns.
- The old basement layout was about 10 percent too wide. All basement-level objects (slab, perimeter, shelving, labels, lights) were scaled 0.905 in plan.
- Not surveyed: heights, door openings are plain gaps (no leaves or swing arcs), fixture counts, stair step counts.
- Rooms have no labels in the model.
