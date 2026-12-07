# Peirce Hall: coverage matrix (exterior)

Coverage rating: **photo** = direct photograph usable for bays/details; **oblique** = photo at a steep angle or distance;
**aerial/LiDAR** = only plan-view evidence; **none** = no evidence, built from the building's own module (assumption).

| element | best evidence | rating | limitation / what is assumed |
|---|---|---|---|
| West face, all rows | P1 (frontal, 2022) | photo | 15 px/m: muntin counts and sill heights +-0.1 m |
| West low-zone screen | P1 (edge of frame) | oblique | screen height 2.5-3 m, pier, handrail only partly visible |
| North face, west segment | PS-SIGN (2014, NW) | oblique | bay x positions +-0.5 m; group near x -9.5 inferred |
| North face, connector zone | GIS + LiDAR | aerial/LiDAR | blank because PSYC connector abuts it |
| North face, east segment | SC-SV (2017) | oblique | bays +-0.7 m; middle row type not visible -> blind panels like the west segment (A) |
| East face, north group | SC-SV | oblique | ground row hidden; middle row real windows |
| East face, middle and south groups | none | none | rhythm copied from the west face (A) |
| Notch north wall (south-facing) | Esri aerial | aerial/LiDAR | bay x positions only; rows assumed G/M/T like the west face |
| Main south wall above low zone | Esri aerial | aerial/LiDAR | three bays in x; rows above 3.1 m assumed |
| Projection faces | none | none | sparse module (A) |
| Wing east/south/west faces | none | none | sparse module (A) |
| Low zone top / south parapet | LiDAR | aerial/LiDAR | roof vs grating unknown -> solid deck |
| Notch low element | LiDAR | aerial/LiDAR | 0.85-0.9 m box, purpose unknown -> plain concrete box |
| Roof units and stacks | LiDAR + aerial | aerial/LiDAR | sizes from LiDAR cells (+-0.5 m), shapes generic |
| Heights (roof, parapet, low zone) | LiDAR QL2 2018 | measured | +-0.1 m (QL2 vertical accuracy) |
| Footprint | campus GIS | measured | kept from the first pass |

**Photo gaps** (accepted, coordinator 07:39Z: missing photos are not a blocker): east face below the top row, NE corner at ground level,
notch walls, wing and projection faces, low-zone south face. These were built from aerials, LiDAR, GIS and the building's own bay module;
each assumption is listed in `second_pass_findings.md` and in `audit/peirce_hall/second_pass/change_log.md`.
No Street View or other gated imagery was fetched by this agent; only images already in the repo were used.
