# Beering Hall (`beering_hall` / BRNG) Second-Pass Changelog — Revision `r04`

- **Asset**: `modular/buildings/beering_hall.blend`
- **SHA-256 (`r04`)**: `7791fd99fda6ed73de2fc20b5b782dc1363847c5e6e43e1481e4774145353556`
- **Baseline SHA-256**: `c87471882181febc90e23bef215bae5f9634c710358aa3294fb5321c27e9c81a` (preserved at `audit/beering_hall/second_pass/baseline/beering_hall_baseline.blend`)
- **Collection / Scene / Origin**: `Asset_beering_hall` / `Building_beering_hall` / `[-201.3499984741211, -206.14999389648438]` m (preserved; 19 objects = `AssetRoot_beering_hall` + 18 multi-material procedural PBR meshes; zero cameras/lights; zero unpacked images or external libraries)
- **Bounds (`r04`)**: `X ∈ [-37.464, 38.810]`, `Y ∈ [-35.239, 42.777]`, `Z ∈ [-0.290, 36.150]` m (matches Purdue GIS FID 251 footprint + +0.29° orientation and 2018 Indiana QL2 LiDAR roof datums: p50=16.38 m West hip ridge, p90=30.38 m 7th-floor red hip roof/NE stair block, p99=36.15 m Central Square Tower pyramidal apex).

## Revision History

### `r01` (Initial Complete Exterior + Walkable 7-Floor Interior Rebuild)
- Replaced legacy flat-roofed two-box massing with full source-backed Scholer Corp architecture across all 6 interconnected wings: 3-story West Classroom Wing (`24×3` West windows, North & South `4+portal+2` elevations with limestone canopies, lanterns & F2/F3 square cross-medallion window triplets, bracketed dark eave, red clay tile hip roof + flat central membrane well), 2-story Semicircular Auditorium Wing (`R=15.32 m`, 8 curved F1 windows, solid acoustic F2 brick drum, projecting curved limestone cornice), 2-story East Courtyard Entrance Connector, Central Square Tower (`18.3×18.35 m`, vertical limestone pilaster pavilion bays, F4–F6 windows, 6-bay louvered clerestory lantern, pyramidal red clay tile roof to `36.15 m`), 6+1 story East-West Office Bar (`6` monumental 4-story tall glazing bays with 3-pane mullions & slab-concealing dark spandrels, Floor 6 paired windows with vertical-brick center panels & continuous limestone lintels/sills, 12-bay North office elevation, Curved SE Bay with 4 curved windows/floor, 7th-floor pale precast setback penthouse with 11 windows + terrace door + white gutters/downspouts + 6 conical terrace vents + long red pitched roof), iconic 24-pier white rooftop Rotunda (Vision 21 Room 7164), and NE Brick Stair/Elevator Tower with 6 stacked East windows & rooftop vent.
- Built complete walkable 7-floor interior aligned strictly with Purdue GIS floor elevations (`F01..F07`) and official 2022 Purdue BOT Floor Plans (Pages 8–11): Grand Main Lobby (`1H01`) with curved oak welcome desk & Purdue signage, 75 m terrazzo N-S corridor (`1H02`), 8 West classrooms/floor (Floors 1–3), `BRNG 1245` fan-shaped tiered lecture room, Floor 1 Semicircular Commons & radial advising offices (`BRNG 1284`), Floor 2 `BRNG 2280` 130-seat semicircular tiered auditorium with 7 curved tiers, stage, lectern, whiteboard & dual projection screens, 4-elevator central core + 4 walkable multi-flight dog-leg staircases, twin E-W office bar corridors + 12 North offices + South lounges/suites + curved SE seminar rooms (Floors 1–6), and Floor 7 executive penthouse + circular 12-seat `Vision 21` Conference Room (`Room 7164`).

### `r02` (UV Normal Fix, Brick Calibration, Portal Transom, Lobby Polish)
- Added `nf.normal_update()` prior to planar UV projection in `MeshBuilder.flush()`, eliminating all horizontal/vertical mortar-streak artifacts on E-W walls and aligning all clay roof tile courses cleanly down-slope.
- Enriched Purdue brick material (`BRNG_Brick_Main`) to authentic deeper warm terracotta-russet with refined mortar width; matched 7th-floor North Office Bar wall to brick beneath the north red tile roof eave.
- Closed Floor 6 East Terrace return wall behind curved SE bay; sealed SW semicircular seam (`-97.8°`); exposed dark inscribed transom with Purdue gold bars inside North & South entrance portal recesses (matching B07).
- Added finished oak-wainscoted North wall & framed displays to Main Lobby (`1H01`), dual reception monitors, corridor bulletin boards & oak benches, and flipped right-side door swings into rooms.

### `r03` (Roof Slivers & Corridor Refinement)
- Clamped `semi_poly` SW corner cleanly to `WX1 - 0.15` to eliminate the flat semicircular roof membrane sliver.
- Split Floor 6 vs Floor 7 setback east wall cleanly outside the Rotunda circle (`by = 12.75..NE_Y0` above `F7`) to eliminate any masonry peeking onto the white Rotunda roof.
- Moved corridor bulletin boards strictly to solid piers between classroom doorways and inset classroom divider endpoints `0.12 m` behind corridor wall face to remove vertical seams.

### `r04` (Final Interior 10/10 Perfection Pass)
- Cleared Floor 6 return wall & coping strictly below `F7` inside the Rotunda circle and stopped 6th-floor terrace membrane outside the Rotunda so the `Vision 21` navy executive carpet floor is 100% spotless.
- Added grounded 4-leg steel chair geometry (`_add_full_chair`) with backrests to every chair across all 24 West classrooms, `BRNG 1284` Semicircle Commons, Office Bar South lounges, and Floor 7 executive conference suites (zero floating cushions anywhere).
- Moved classroom `k=0` (SW corner) whiteboard & lectern to the interior North partition wall (`facing="north"`) so all 4 South exterior windows and 3 West exterior windows remain 100% unobstructed.
- Closed the full-height North Chord acoustic wall (`by = -5.59`) of `BRNG 2280` Grand Semicircular Auditorium with rear double entry doors, vertical oak acoustic slats, and upgraded stage/auditorium downlights.
- Added dedicated ceiling troffers inside the 4-Elevator Lobby on all 7 floors, bridged Floor/Ceiling transitions smoothly at `bx = -8.0`, flipped Office Bar south corridor door swings (`swing_sign=-1.0`) cleanly into rooms, and added framed whiteboards & oak credenzas to South collaborative lounges.
