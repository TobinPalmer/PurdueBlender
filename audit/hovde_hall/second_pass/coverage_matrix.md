# Hovde Hall coverage matrix (second pass, 2026-12-07)

Rows are faces, features and interior spaces; columns are source groups. Entries: **M** measured (GIS, LiDAR, calibrated photo), **P** photo at useful resolution (estimated by eye), **L** low resolution / partial / distant, **-** none. Source ids are in `reference_index.json`.

| Face / feature / space | Commons CC/PD (Herzog 2016 01/02, fountain 01-03, panoramio, PD) | e-Archives (pbuildings, pada, puhistphot) | Street View captures in the dossier | GIS / LiDAR / ortho | Coverage |
| --- | --- | --- | --- | --- | --- |
| NE front, recessed wings (5 bays, all floors) | M (Herzog 02 calibrated) | P (601, 603, 1123, 2741, 608) | L (2013 front stairs) | M (footprint) | good |
| NE front, F01 hoods T/S sequence | P (Herzog 02, bay next to portico) | P (1123, 2741, 601, 603, 608) | - | - | good |
| NE front, pavilions | P (Herzog 01, fountain) | P (598, 605, 610, 2253) | L (2017 SE) | M | good |
| Portico columns, entablature, pediment, acroterion | M (Herzog 02) | P (601, 603, 195) | L | M (LiDAR apex) | good |
| Portico back wall (C1-C5, all floors) | M (Herzog 02) | P (603) | - | - | good |
| Portico side faces | - | P (601, SE side) | - | M (footprint) | medium (one historic oblique; NW side by symmetry) |
| Grand stair, cheek walls, railings | P (Herzog 02, fountain 02) | P (603, 195) | P (2013 front stairs) | - | good |
| SE end face | - | - | L (2017 SE oblique, tree) | M (footprint) | low (design from the NW end by symmetry) |
| NW end face | - | P (604, 1960s) | L (2009 NW rear) | M | medium |
| SW rear, pavilions | - | - | P (2019 SE rear oblique) | M | medium |
| SW rear, wings (window counts, stair bay, rear door) | - | - | P (2019 SE rear) | M | medium (SE wing seen; NW wing by symmetry, 2009 capture low resolution) |
| SW rear central projection and pediment | - | - | L (2019 SE rear) | M (LiDAR rear apex) | low-medium |
| Roofs (hips, decks, cross gable, rooftop units) | P (fountain 03 profile) | P (1455-1458 from above) | - | M (LiDAR, Esri ortho) | good |
| Materials and colours | P (Herzog 01/02 in colour) | (b/w) | P (2019, 2017 colour) | P (ortho colour) | good |
| Floor levels | - | - | facade lines | M (GIS levels) | good (F03 deviation documented) |
| F01 lobby | - | - | - | - | none: estimate |
| Main stair hall | - | - | - | - | none: estimate |
| President's office | - | P (515, about 1948; 278, 1940) | - | - | finishes only; position estimate |
| Trustees' Room | - | P (pada 197, 1954) | - | - | finishes and furniture; position estimate |
| Offices, corridors | - | P (291/292, 1944) | - | - | finishes only; plan estimate |
| Secondary stairs | - | - | P (2019 rear stair windows) | - | inferred from the facade |

## Gaps that limit certainty

- No public floor plans: the whole interior layout is an estimate (see `research/second_pass/buildings/hovde_hall/interior_layout.md`).
- SE end face: only a tree-obscured 2017 capture; modelled like the NW end face (604) by symmetry.
- Rear central projection: only low-resolution views; pilaster rhythm and window heights are estimates. The rear bump (GIS u 15.84-23.12) is kept to the GIS footprint.
- The Elliott Hall connector (LiDAR) is outside the Hovde footprint and is not modelled.
