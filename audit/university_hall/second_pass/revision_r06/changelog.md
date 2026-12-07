# University Hall (`university_hall`) — Second Pass Revision `r06` Changelog

- **Asset Path**: `modular/buildings/university_hall.blend`
- **SHA-256**: `bafb27ff805809caf4eb288acdb509c15c9a5326dc47b13bcc4d9ba37761e02e`
- **Scene / Collection**: `Building_university_hall` / `Asset_university_hall`
- **Objects / Meshes / Native Interior Lights**: 95 total objects (`AssetRoot_university_hall` + 54 portable procedural PBR meshes + 40 calibrated native Cycles architectural area lights), 203,083 vertices, 95,280 polygons, 0 external images, 0 linked libraries.
- **Bounds (Asset-Local Meters)**: `min = [-19.5254, -22.2273, -0.0039]`, `max = [9.9039, 23.0073, 30.4500]`, size `29.43 x 45.23 x 30.45 m` (exact GIS FID 213 footprint & Indiana 3DEP LiDAR 30.45 m spire peak preserved).

## Surgical Fixes Addressing ALL 4 Findings from `@verifier-1`'s `review_r05` (`audit/university_hall/second_pass/review_r05/result.json`)

1. **`EXT-R05-1` — Watertight SE Spire Tower Gable (zero daylight slit)**:
   - Raised all four brick gable triangles (`Z_TWR_GABLE + 0.24`) cleanly into the overhanging white raking cornice soffits and added solid 0.45 m brick rake soffit caps connecting front and back gable faces. Zero sky gap visible from any oblique or close-up angle.
2. **`INT-R05-1` — Removed Redundant 1F Corridor Wainscot Blocking Doorways**:
   - Removed the redundant unbroken marble-base/oak-wainscot loop in `build_first_and_second_floors` (`yc - 3.28..yc - 3.22`) that ran across the lower half of both 1F South classroom doorways and the 1F North gallery portal (`add_int_wall_with_door(..., wainscot=True)` already builds doorway-aware wainscoting on every wall). All classroom and gallery portals are now 100% open and walkable.
3. **`INT-R05-2` — Zero Coplanar Z-Fighting on Curved Sofas**:
   - Replaced the overlapping box + end-cylinder seat construction in `add_sofa()` with a single unified extruded stadium/pill polygon (22 perimeter vertices, single top cap, single bottom cap, smooth side quads) and offset bolster arms & curved backrest 4 mm above the seat plane (`z_st + 0.004`), eliminating every black Cycles coplanar crescent on the 1F ochre sofa and 1F/3F cobalt sofas.
4. **`INT-R05-3` — Doored & Fully Fixtured Ground Floor Men's & Women's Restrooms**:
   - Split the Ground Floor East restroom wall (`X = -1.65..-1.50`) cleanly with oak-framed entry doorways into BOTH South Women's (`Y = -4.40`) and North Men's (`Y = +1.70`) restrooms and extended the marble floor and enclosure cleanly around the Elevator Shaft (`Y = 2.65..5.45`) with zero dead voids.
   - Removed the featureless dark-gray block and workroom counter from the North restroom.
   - Built architectural restroom fixtures along N/S walls completely clear of all West windows: veined marble vanities with 3 porcelain basins, chrome gooseneck faucets & framed mirrors in both restrooms; 3 individual privacy stalls with pilasters, inset stall doors, hinges, chrome latches, and sculpted 3-part porcelain toilets in South Women's; 2 individual privacy stalls with inset doors/toilets plus 2 wall-hung porcelain urinals with flush valves and privacy dividers in North Men's.
