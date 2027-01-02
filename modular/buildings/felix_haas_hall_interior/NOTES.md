# Felix Haas Hall interior

Sources (research/second_pass/buildings/felix_haas_hall/references/): haas-1/2/3.pdf (Maps & Records, 10/2017) for floors 1-3; haas_ground_floor.pdf (CS room diagram, 2016, not to scale) for the ground floor.
Rebuild: `python3 trace.py <references dir> walls.json`, then run ../build_haas_interior_from_sheets.py on felix_haas_hall.blend.

- Replaces the invented fit-out. Exterior and the hidden archive collection are untouched.
- Ground floor room sizes are approximate (diagram).
- Not surveyed: floor heights (kept the model's 3.7 m), door leaves, stair step counts. Floor 3 walls are cut under the hipped roof.
- Not modeled: G064, which the sheets put in the low projection on the west side, outside the modeled shell. Furniture and room labels.
