# University Hall (`university_hall`) — Second-Pass Changelog (r01 -> r03)

- **Building**: University Hall (672 Oval Drive, Purdue GIS FID 213)
- **Target Era**: Post-2025 renovation (rededicated Oct 25, 2025; MSKTD & Associates + Workshop Architects)
- **Asset**: `modular/buildings/university_hall.blend`
- **Collection**: `Asset_university_hall` (identity `AssetRoot_university_hall`, local coordinates in meters, X=east, Y=north, Z=up)
- **Baseline SHA-256**: `7ed748bb216108115986f276cb5558a445559be75245be95639158221d8538c1` (backup saved under `audit/university_hall/second_pass/baseline/university_hall.blend`)
- **Revision r03 SHA-256**: `2357ff662c3f1debc4ad04182ac9edd0f05a58c398a19a301315019557dcdc22`

## Summary of Complete Upgrade (Baseline -> r01 -> r02 -> r03)

### r01: Full Architectural Reconstruction (Exterior + 4-Story Walkable Interior)
- Replaced inaccurate flat rectangular baseline box (which had a fictional centered Greek portico, centered clock belfry, corner quoins, and uniform square windows) with the exact 20-vertex Purdue GIS FID 213 symmetric Victorian Second Empire plan (`43.26 m N-S x 18.00 m end wings / 19.10 m recessed center / 21.88 m across 4 corner pavilions`, centered at local `(-7.530, +0.390)`, `+1.12 deg CCW`, `Z in [0.00, 30.45 m]` matching Indiana 3DEP LiDAR `p50=19.97m`, `p90=21.87m`, `Z_max=30.46m`).
- Built true through-wall punched masonry (`0.55 m` thick walls) with zero booleans and zero wall/floor clipping across openings, realistic Cycles architectural Fresnel/shadow-passthrough glass opening into the real interior, and verified face-by-face/floor-by-floor opening hierarchy:
  - East & West 12-bay rhythm (`3 end + 1 pavilion + 4 central + 1 pavilion + 3 end`), North & South 4-bay paired end walls with central copper downspouts.
  - Distinct window heads per floor & bay: basement rectangular in rusticated limestone plinth; F1 straight projecting stepped stone lintels; F2 straight lintels on end wings vs segmental arched cream hoods on central 4 bays; F3 segmental arched hoods on end wings vs full round-headed semicircular hoods on central 4 bays; wide tripartite shouldered-arch pavilion windows on F2/F3.
  - Twin raised East 15-step stone staircases, NE & SE arched portals with paired Victorian coach lanterns, sunken central East areaway wrought-iron fence; West NW & SW grade-level double oak glazed stairwell entries with tall 3-wide multi-pane transoms.
  - Complete roof silhouette: low-hip patterned slate end wings, steep central mansard with 4 arched dormers (2E, 2W), 3 tall pavilion mansards (NE, NW, SW) with 3 grand arched dormers, 3D raised light-slate diamond motifs, copper curbs/downspouts, and the offset SE brick gabled belfry tower + steep pyramidal spire + 4 arched louvered dormers + ornate wrought-iron finial.
- Built the complete walkable 4-story renovated interior strictly aligned with BOT Exhibit A floor plans (pages 4-7) and 9 official post-2025 MSKTD interior photographs (`I03..I11`):
  - Ground Floor: CLA Student Services curved oak reception alcove, veined quartz desk, waiting lounge, **Historic 1877 Cast-Iron Columns #1 & #2**, restrooms/support core, North & South advising & open office suites.
  - First & Second Floors: Soaring 2-story **Marcel Sassola III Student Commons** + **Academy Overlook Mezzanine** with dark charcoal acoustic coffered ceiling, black cast-iron-style structural columns, oval-picket railings, **2-story Reclaimed-Timber Book Art Wall with Crestron display**, marble walkways & patterned carpets, cobalt & ochre lounge seating, cafe tables, East high-top study bar, **8 modern renovated classrooms** (slate-teal accent walls, whiteboards, screens, AV lecterns, rolling desks), and **2 East Pavilion glass-walled Seminar Rooms (`245` & `235`)** with marble/mosaic corridors & gold-framed portrait.
  - Third Floor: **CLA Dean's Suite Reception**, **Historic 1877 Cast-Iron Columns #3 & #4**, **Dean's Conference Room 345** (walnut table, 12 executive chairs, frosted black-mullioned glass wall, 2 brass drum pendants, oak credenza, framed monitor, portraits & window convectors), Faculty/Graduate Commons, and Executive/Admin offices.
  - Full 4-story North & South Stairwells (with **Historic 1877 Cast-Iron Column #5** rising through the South stairwell void) + 4-story Elevator shaft (`GE01..3E01`).

### r02: Visual Self-Audit Polish (10 Targeted Exterior + Interior Fixes)
1. Replaced overlapping cornice box ends with 4 continuous mitered polygon rings (`_add_mitered_ring`), completely eliminating dark corner z-fighting under all exterior cornice overhangs.
2. Punched real masonry cavities in the SE Tower East brick shaft for the paired Gothic lancet windows + proud diamond lozenge light, closed raking gable cornice ends/apex miters, and added arched-head louver blades inside all 4 spire dormers.
3. Replaced stepped East stair cheeks with clean monolithic sloped limestone cheek walls and coping caps.
4. Added central mansard flat roof mechanical well, standing-seam divider ribs, and rooftop mechanical curb matching Esri aerial `U09`.
5. Removed the North mezzanine bridge across the 2-story Book Art Wall so the entire timber art wall rises unobstructed from Floor 1 to the coffered ceiling (exact match to MSKTD `v12` & `v16`).
6. Split window opening reveals cleanly at the glass plane (exterior masonry outside, crisp white plaster inside behind warm oak casings).
7. Upgraded cafe chairs to sleek 4-legged modern curved-back chairs, smooth-shaded 32-segment historic & structural columns, and refined Calacatta veined marble floor tile with subtle grout grid.
8. Added true sloped steel stair stringers and sloped oval-picket balustrades + oak handrails following exact stair pitch in both stairwells.
9. Closed inner plaster corner linings inside Seminar Rooms 245 & 235 (zero brick corners peeking inside) and tuned Ground & Stairwell lighting exposure.

### r03: Final Zero-Defect Polish
1. Fixed coplanar Ground-Floor corridor marble slab overlap (`-iy_p1..iy_p1` -> `-iy_p0..iy_p0`), eliminating the dark coplanar rectangles in the Ground Floor North/South corridors visible in `cutaway_f0_ground` and `int_ground_reception`.
2. Added subtle `95 W` fill light in Ground Floor North corridor so the background hall reads warmly as in MSKTD `v13`.
