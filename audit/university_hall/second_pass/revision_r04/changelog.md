# University Hall (`university_hall`) — Second Pass Revision `r04` Changelog

- **Asset Path**: `modular/buildings/university_hall.blend`
- **SHA-256**: `3780c4c4bcf4db0501658d48c355c1d7a82d6142ee07c0e751a296a4ace2a839`
- **Scene / Collection**: `Building_university_hall` / `Asset_university_hall`
- **Objects / Meshes / Native Interior Lights**: 94 total objects (`AssetRoot_university_hall` + 53 procedural PBR meshes + 40 native architectural interior area lights), 196,055 vertices, 92,995 polygons, 0 external images, 0 linked libraries.
- **Bounds (Asset-Local Meters)**: `min = [-19.5254, -22.2273, -0.0039]`, `max = [9.9039, 23.0073, 30.4500]`, size `29.43 x 45.23 x 30.45 m` (exact GIS FID 213 footprint and Indiana 3DEP LiDAR 30.45 m spire peak preserved).

## Fixes Addressing `@verifier-1` Independent Review of `r03` (`audit/university_hall/second_pass/review_r03/result.json`)

### Exterior (9.40 -> 10.00 Target)
1. **EXT-1 — SE Tower South Roof Clipping & Blind Pointed Arches**:
   - Terminated the North/South end-wing hip roofs cleanly at `±Y_PAV1` (`±12.38 m`) and the Central Mansard cleanly at `±11.20 m`, eliminating the slate roof plane clipping through the South face of the SE tower.
   - Replaced the dark lower window cutouts on the SE tower South/North/West faces with recessed **blind red-brick pointed Gothic arches** cleanly above the roofline (`Z = 17.60..20.25 m`) matching `U01`, `U02`, and `U08`.
   - Closed both East tower lancet pointed apexes symmetrically with extruded cream Gothic borders and glazing.
2. **EXT-2 — Spire Dormer Painted White-Cream Louvers**:
   - Replaced dark open quads inside all 4 spire dormers with 16 solid 3D bright painted white-cream angled louver slats (`UH_Cream_Louver`) filling both shaft and arched head.
3. **EXT+INT-3 — Classroom Projection Screens & Monitors**:
   - Replaced bright sky-blue emissive classroom screens with matte off-white projection screens (`UH_Int_ProjScreen`, zero sky-blue glow, black steel border and overhead housing) across all 8 classrooms, eliminating glowing blue rectangles visible through exterior North/South end windows.
   - Upgraded secondary wall displays (`UH_Int_Screen_Display`) to low-emission dark-slate/Purdue-gold academic signage and `UH_Int_Portrait_Canvas` to painterly chiaroscuro oil portrait textures.

### Interior (8.05 -> 10.00 Target)
4. **INT-1 — Wall/Glass Alignment, Framed Glass Doors, Interior Plaster Window Reveals & Corner Pilasters**:
   - Upgraded `add_glass_storefront` with full-height dark-steel door jambs, top/bottom rails, clear glass door leaves, and dual-sided tubular pull handles (eliminating all floating black handle bars).
   - Aligned Seminar 245, Seminar 235, and 3F pavilion glass suite inner plaster walls flush to true pavilion inner faces (`±6.05..±11.83 m`) and moved the 2F gallery wall cleanly outside Seminar 245, eliminating the misaligned white panel and left vertical slit.
   - Shifted exterior-to-interior window reveal split to `-0.14 m` so every room (including 3F Dean's Conference Room) exhibits crisp, deep white plaster interior window reveals rather than exposed exterior red brick.
   - Added full-height white plaster closure pilasters at all 8 interior re-entrant corners (`Z_FL_G..Z_CEIL_3`), sealing every exposed exterior brick/stone seam visible from Ground Reception, 3F Dean's Reception, and adjacent suites.
5. **INT-2 — Sculpted Interior Furniture, Monitors & True Curved Oval Railing Rings**:
   - Replaced single-pole classroom chairs with grounded 5-caster ergonomic swivel chairs (`add_exec_swivel_chair`) and 4-leg tubular steel desks across all 8 F1/F2 classrooms.
   - Upgraded 3F Dean's Conference 345 to sculpted ergonomic black/brushed-brass executive swivel chairs.
   - Sculpted `add_lounge_chair` into 7-segment curved tapered tub armchairs on round tapered walnut legs and `add_sofa` into curved-end modern sofas (ochre & cobalt).
   - Sculpted the 3F Dean's Reception desk with a curved veined-marble waterfall front over a recessed oak plinth.
   - Added realistic desktop monitors (`add_desktop_monitor`: thin bezel, pedestal stand, keyboard) on reception desks, classroom lecterns, and office desks.
   - Replaced rectangular stub bars in the historic South/North stairwells and 2F Gallery Overlook railings with true 12-segment curved 3D elliptical wrought-iron oval rings (`_add_oval_hoop_3d`).
6. **INT-3 — Nero Marquina Marble, Whole-Building Native Area Lighting & Fully Outfitted Ground/3F Rooms**:
   - Refined `UH_Int_Marble_Black` to deep Nero Marquina black marble with subtle ultra-fine veining (eliminating zebra/barber-pole stripes on Seminar 245/lobby baseboards).
   - Expanded native architectural area lighting to 40 calibrated fixtures evenly illuminating every floor, corridor, restroom, classroom, office, pavilion suite, and stairwell across Ground, 1F, 2F, and 3F.
   - Fully tiled and outfitted Ground West restrooms (marble vanities, porcelain basins, mirrors, toilet stalls, porcelain fixtures, adjacent copy room) and furnished Ground advising offices and 3F NE/SE pavilion glass executive suites.
