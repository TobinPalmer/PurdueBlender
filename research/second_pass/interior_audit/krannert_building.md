# Krannert Building (KRAN): plan-based interior fix (not a score)

Source: research/second_pass/buildings/krannert_building/references (public Drive scans, may predate remodels).

- Added: basement (z -9) and ground floor (z -4.5) from kran-b / kran-gr, with the six curved halls, stairs, perimeter walls, slabs.
- Replaced: floors 4-6 generic furniture, partitions and restrooms with walls traced from kran-4/5/6.
- Kept: exterior, floors 1-3 and 7, existing stair and elevator cores on upper floors.
- Limits: walls are traced from raster linework, so doors and small fixtures are approximate and offices are unfurnished.
  Floor heights below grade are assumed. Tunnels to the Union and Graduate House are not modelled.
  Existing upper stair/elevator cores do not sit exactly where the sheets draw them. Floors 2-3 were not changed.

Rebuild: modular/buildings/plan_interiors/krannert.py then build_raster.py (run on the pre-fix asset).
