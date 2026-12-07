# University Hall (`university_hall`) — Second Pass Revision `r05` Changelog

- **Asset Path**: `modular/buildings/university_hall.blend`
- **SHA-256**: `28655f4ea92146be166e51190e5fcf3c313721d1531bfd079f4aabdb8180a22a`
- **Scene / Collection**: `Building_university_hall` / `Asset_university_hall`
- **Objects / Meshes / Native Interior Lights**: 94 total objects (`AssetRoot_university_hall` + 53 procedural PBR meshes + 40 native architectural interior area lights), 201,503 vertices, 94,506 polygons, 0 external images, 0 linked libraries.
- **Bounds (Asset-Local Meters)**: `min = [-19.5254, -22.2273, -0.0039]`, `max = [9.9039, 23.0073, 30.4500]`, size `29.43 x 45.23 x 30.45 m` (exact GIS FID 213 footprint and Indiana 3DEP LiDAR 30.45 m spire peak preserved).

## Summary of Fixes Since `r03` (`audit/university_hall/second_pass/review_r03/result.json`)

### Exterior (9.40 -> 10.00 Target)
1. **EXT-1 — SE Tower Roof Clipping & Blind Pointed Arches**:
   - Terminated N/S end-wing hip roofs cleanly at `±12.38 m` and Central Mansard at `±11.20 m` so zero slate roof clips the SE tower South face.
   - Replaced dark lower openings on SE tower South/North/West faces with recessed **blind red-brick pointed Gothic arches** cleanly above the roofline (`Z = 17.60..20.25 m`).
   - Closed both East tower lancet pointed apexes symmetrically with extruded cream Gothic borders and glazing.
2. **EXT-2 — Spire Dormer Painted White-Cream Louvers**:
   - Built 16 solid 3D bright painted white-cream angled louver slats (`UH_Cream_Louver`) filling every spire dormer shaft and arched head.
3. **EXT+INT-3 — Smooth Matte Projection Screens & Monitors**:
   - Replaced glowing sky-blue classroom screens with smooth matte off-white vinyl projection screens (`UH_Int_ProjScreen`, zero glow, zero grid lines, black steel border and overhead housing) across all 8 classrooms, eliminating blue glow visible through exterior North/South windows.
   - Upgraded wall displays (`UH_Int_Screen_Display`) to low-emission dark-slate/Purdue-gold academic UI and `UH_Int_Portrait_Canvas` to painterly chiaroscuro oil portrait textures.

### Interior (8.05 -> 10.00 Target)
4. **INT-1 — Wall/Glass Alignment, Unobstructed Framed Glass Doors, Interior Plaster Window Reveals & Corner Pilasters**:
   - Upgraded `add_glass_storefront` with full-height black-steel door jambs, kick/top rails, unobstructed single-pane clear glass door leaves (zero mullions crossing the door leaf!), and dual-sided tubular pull handles.
   - Aligned Seminar 245, Seminar 235, and 3F pavilion glass suite inner plaster walls flush to true pavilion inner faces (`±6.05..±11.83 m`) and moved the 2F gallery wall cleanly outside Seminar 245 (zero misaligned panel or left slit).
   - Cut classroom slate-teal accent walls cleanly around every classroom's oak-framed doorway (`±1.15 m`) with whiteboard/screen centered clear of the doorway so all 8 classrooms are 100% open and unobstructed.
   - Shifted exterior-to-interior window reveal split to `-0.14 m` for crisp deep white plaster interior window reveals across all floors (zero exposed exterior brick in 3F Dean's Conference Room and all classrooms/lounges).
   - Added full-height white plaster closure pilasters at all 8 interior re-entrant corners (`Z_FL_G..Z_CEIL_3`), sealing every exposed exterior brick/stone seam.
5. **INT-2 — Sculpted Furniture, Monitors & True Curved 3D Oval Railing Rings**:
   - Replaced single-pole classroom chairs with grounded 5-caster rolling ergonomic swivel chairs and 4-leg tubular steel desks across all 8 classrooms; upgraded 3F Dean's Conference 345 to black/brushed-brass 5-star rolling executive swivel chairs.
   - Sculpted smooth 12-segment curved tub armchairs (`add_lounge_chair`), smooth continuous 12-segment curved-back modern sofas (`add_sofa`, zero stair-stepping!), and sleek 8-segment curved-shell café chairs (`add_round_table_group`).
   - Built a seamless mitered veined-marble waterfall reception counter over a recessed oak plinth in 3F Dean's Reception and added realistic black-bezel desktop monitors on pedestal stands with keyboards on all reception desks, lecterns, and office desks.
   - Replaced rectangular stub ticks on historic South/North stairwell and 2F Gallery Overlook railings with true 12-segment curved 3D elliptical wrought-iron oval rings (`_add_oval_hoop_3d`).
6. **INT-3 — Subtle Nero Marquina Marble, Whole-Building Native Area Lighting & Fully Outfitted Ground/3F Rooms**:
   - Refined `UH_Int_Marble_Black` to deep Nero Marquina black marble with subtle ultra-fine veining (zero zebra stripes).
   - Expanded native architectural area lighting to 40 calibrated fixtures evenly illuminating every floor, corridor, restroom, classroom, office, pavilion suite, and stairwell across Ground, 1F, 2F, and 3F.
   - Fully tiled and outfitted Ground West restrooms (marble vanities, porcelain basins, mirrors, stalls, toilets, adjacent copy room), Ground advising wings/huddle rooms, and 3F NE & SE pavilion glass executive suites.
