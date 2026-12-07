# MSEE interior layout (second pass, Rossen next30, 2026-12-07; updated for r02)

Building: Materials Science and Electrical Engineering (MSEE), id `materials_science_and_electrical_engineering_msee`. Builder: `modular/buildings/build_materials_science_and_electrical_engineering_msee_second_pass.py` (functions `zones`, `zone`, `special_zone`, `build_level`, `build_atrium`, `build_slabs`, `build_stairs`, `build_ceilings`).

**Status: mostly an ESTIMATE.** No public MSEE floor plan, room-finder map or evacuation-route sheet was found. The 2013 Building Emergency Plan (P01/P02) refers to plans in "Attachment 2", which is not in either PDF. Everything below is labelled **evidence** (with its source id from `audit/<id>/second_pass/reference_index.json`) or **estimate** (plausible for a 1987-88 Purdue research and teaching building, kept consistent with the exterior openings, the GIS floor heights and the LiDAR roof).

## Frame used in this document

- X'' runs along the long axis, + toward the SE end (EE side); bays 1..18 run from the NW end (Physics side) to the SE end; bay k centre X'' = (k - 9.5) x 3.71 m.
- Y' runs across the building, + toward the NE face (Northwestern Avenue); the SW face (Engineering Mall, the arch) is Y' = -17.335.
- z = 0 is the 1st-floor level, which is also the SW entrance terrace (LiDAR) and the finished grade at the walls.

## Levels and heights (modelled)

| Level | Floor z (m) | Ceiling z (m) | Status | Source / reasoning |
| --- | ---: | ---: | --- | --- |
| 1st floor (1F) | 0.00 | 3.60; NE lobby 5.30; atrium open 2 storeys | **evidence** for the level (GIS G datum, LiDAR terrace) | Ceiling clears the 2.75 m window heads and the 3.10-3.77 m lintel band. The NE lobby ceiling (5.30) clears the NE portal centre glazing (head 5.05, pb315 scaled). Floor modelled as a 20 mm finish plate at z 0 (nothing below grade, see below). |
| 2nd floor (2F) | 6.31 | 9.31 | **evidence** (GIS F02 +6.31) | 2F windows sill 7.02 / head 8.79; the skybridge portals start at 6.31. |
| 3rd floor (3F) | 10.79 | 13.64 | **evidence** (GIS F03 +10.79) | 3F windows sill 11.39 / head 12.93; ceiling below the 14.0 m corbel line. |
| Roof slab (R) | 15.27 | - | **evidence** (GIS R +15.27; LiDAR deck 15.42) | Flat membrane deck inside the hipped tile band; penthouses per LiDAR (tops 19.68). |

Slabs are 0.30 m thick and stop 0.05 m inside the exterior wall faces. No slab or partition crosses a window: 1F head 2.75 -> 2F slab top 6.31; 2F head 8.79 -> 3F slab top 10.79; 3F head 12.93 -> roof slab 15.27. The two tall glazed bays (8 and 11, z 4.48-9.01) and the arch fanlight (crown 8.22) open into the two-storey atrium, where the 2F slab is omitted ("two-story glass atrium", ARCHIVE_RECORD; fanlight seen from inside at gallery height in EARCHIVES_PB1137).

## Below grade (not modelled: sp_render ground constraint)

Per brief 1.5 (coordinator ruling of 2026-12-07) these fully below-grade levels are **documented here and not modelled**: `scripts/second_pass/sp_render.py` puts `SP_Ground` at the lowest z of the asset, so any basement geometry would show as a plinth in every official exterior view. r01 modelled both levels; r02 removed them (change_log r02).

| Level | Floor z (m) | Status | Rooms and evidence |
| --- | ---: | --- | --- |
| Basement (B) | about -4.85 (ceiling about -1.55) | existence **evidence** (P01: the 2013 emergency plan names the basement); depth **estimate** | **MSEE B012 lecture hall** (REGISTRAR_B012, Purdue Registrar room page and seating chart): 96 fixed tablet-arm stations (9 left-handed), exam capacity 53, tiered floor, rows A-J with a middle aisle (left block 6 seats, right block 5), 22 ft AV screen, 24 ft whiteboard, two document cameras, hearing loop. Its position in the basement is unknown (r01 estimate: SW side, X'' -29.68..-14.84). Other rooms (estimate): a classroom, teaching and research labs, storage, a mechanical room, the elevator lobby, both end stairs, and a utility connection at the NW end toward the campus tunnels. |
| Sub-basement (SB) | about -11.70 | existence **evidence** (P01 names a sub-basement); depth and extent **estimate** | Mechanical plant (estimate): air-handling units, pumps, piping; reached by a service stair from B and the elevator. r01 extent X'' -14.2..22.26, Y' -10..10 (estimate). |

Why fully below grade: the SW photos (M01, M04, M05, DD19) show the 1F floor at the entrance terrace with no basement windows, areaways or light wells, and the 1987 NE elevation (EARCHIVES_PB315, design stage) shows none on the NE face either. The NE and end walls have no ground-level photos (see `coverage_matrix.md`), so a small areaway there cannot be ruled out; none is modelled. Stairs and the elevator core start at 1F in the model.

## Plan organisation (1F-3F)

- **Central corridor** along the long axis, Y' -1.25..+1.25 (2.5 m clear), partitions 0.15 m, rooms on both sides facing the windows (double-loaded). Finishes follow ECN_HALL (evidence for type): cream walls, glossy light VCT, white lay-in ceiling with 2x4 troffers on the bay lines, honey-wood doors with narrow vision lites in white frames, framed posters. Corridor position: estimate.
- **Room modules** follow the 7.42 m two-bay grid (X'' 0, +-7.42, +-14.84, +-22.26, +-29.68), so every cross wall lands on a pier, never on glass (estimate, forced by the exterior rhythm).
- **Two enclosed end stairs** (estimate): NW stair X'' -29.68..-22.26 and SE stair X'' 22.26..29.68, NE side of the corridor, switchbacks 1F -> 3F; the SE stair continues to the roof inside penthouse A (LiDAR penthouse X'' 20.5-30.5).
- **Elevator and restroom core** (estimate): NE side, X'' 7.42..14.84, two cars facing the corridor.

## 1st floor

| Zone | X'' range | Side | Status | Notes |
| --- | --- | --- | --- | --- |
| **Max W. Brown Atrium** | -7.42..7.42 | SW | finishes **evidence** (ECE2019_BROWN, IMPRINTS2018, ARCHIVE_RECORD, EARCHIVES_PB1137); extent **estimate** | Two storeys behind the arch and the tall bays. SE (feature) wall: one-storey light blue-grey panel to 3.30 m under a beige stone band (3.30-3.75 m), pale stone base, brushed-metal title-case lettering "Max W. Brown Atrium" (~0.4 m caps); the cafe alcove opens at the wall's NE (corridor) end. NW wall: cream with a stone base and a door. Dark ceiling with linear LED strips, stone-clad feature stair with stainless rail to the 2F gallery landing (X'' -7.42..-5.52), tables and lounge seating. |
| Cafe and conference room | 7.42..14.84 | SW | **evidence** that a glass-fronted, wood-lined cafe adjoins the atrium (ECE2019_BROWN); layout **estimate** | Cafe X'' 8.4..13.6, Y' -1.4..-5.6: full-height glass front with an open doorway facing the atrium alcove (terrazzo), wood floor and cladding, counter and back bar, six pendants, four cafe tables with stools. Conference room behind it on the window side (Y' -5.6..-16.9, carpet, table, screen), reached by a passage at X'' 13.6..14.84 from the corridor. |
| **Bill and Shirley Rice Design Studio (MSEE 190)** | 14.84..29.68 | SW | finishes and furniture **evidence** (ECE2019_RICE, ECE2019_TEXT); position **estimate** | Charcoal dado, plum band from 2.65 m to the ceiling, brushed-metal title-case lettering "Bill and Shirley Rice Design Studio" (~0.32 m caps) centred at X'' 22.26 on the corridor wall facing the table rows, wood double door to its left (X'' 15.8-17.6), grey carpet tile, 24 white tables in rows (48 chairs), six maroon tablet chairs, lounge seating, presentation screen, 54 square downlights. |
| NE entrance lobby | -7.42..7.42 | NE | portal **evidence** (EARCHIVES_PB315 design elevation, LIDAR_NE_PORTAL, GIS accessible entry MSEE2); interior **estimate** | Behind the projecting NE portal: full-width glazed vestibule 2.4 m inside the doors (four door pairs, transom glass to the ceiling), terrazzo floor, 1.0 m stone wainscot, directory, lounge seating, ceiling at 5.30 m with a bulkhead down to 3.60 m at the corridor. |
| Reception / ECE advising | -14.84..-7.42 | SW | use **evidence** (IMPRINTS2018); position **estimate** | Counter, workstations, lounge chairs. |
| Open offices, ECN suites | ends and NE side | both | use **evidence** for ECN on 1F (ECN_TEXT); positions **estimate** | Office suites with desks and shelving. |

## 2nd floor (estimate except the bridges)

- Void over the atrium (X'' -5.52..7.42, SW side) with a guarded gallery edge; the gallery landing receives the atrium stair.
- Teaching and research labs on both sides (benches, fume hoods on the cross walls, shelving).
- Above the NE lobby: two service rooms and an office (X'' -7.42..7.42), behind the 2F NE windows.
- **Skybridge lobbies** at both ends on the NE side: toward EE through the SE wall portal (Y' 8.4..11.6) and toward Physics through the NW wall portal (Y' 5.62..9.22). Bridge existence and level: **evidence** (ARCHIVE_RECORD; LiDAR bridge roofs; EE_SV2025; EARCHIVES_PB315 shows both bridges). Portal widths: **estimate** from LiDAR. The bridges themselves are campus_site objects.

## 3rd floor (estimate)

Faculty office suites: a shared work/conference room on the corridor side and two private offices on the window side per 7.42 m module, both sides of the corridor, plus the end stairs and the elevator core.

## Materials and lighting

- Corridors and offices: cream paint, glossy VCT, white lay-in ceiling with emissive troffers (ECN_HALL evidence for type; layout estimate).
- Atrium: light blue-grey, cream and limestone-look walls, dark ceiling with LED strips, stone stair cladding (ECE2019_BROWN).
- Rice studio: charcoal and plum walls, grey carpet tile, downlights (ECE2019_RICE).
- Labs: black bench tops, white casework, fume hoods (estimate).
- Emission is kept moderate (troffer 2.0, pendant 3.0, screens below 1) and dimmed through the glazing so the interior never blows out in daylight exterior renders.

## Known gaps

1. No floor plan of any level; room positions other than the atrium are estimates.
2. B and SB are documented, not modelled (above); their depths are estimates. The B012 data come from the Registrar page (verified directly).
3. The NE lobby interior and the cafe layout are estimates; the NE portal itself is design-stage drawing + LiDAR evidence.
4. Archive photographs of the 1988 atrium (UA 62 Series 1, Box 14, Folder 1) were not accessible (HTTP 403); EARCHIVES_PB1137 is the only archive interior view found (fanlight from inside).
