# MSEE interior layout (second pass, Rossen next30, 2026-12-07)

Building: Materials Science and Electrical Engineering (MSEE), id `materials_science_and_electrical_engineering_msee`. Builder: `modular/buildings/build_materials_science_and_electrical_engineering_msee_second_pass.py` (functions `zones`, `zone`, `special_zone`, `build_level`, `build_atrium`, `build_slabs`, `build_stairs`, `build_sb` (sub-basement), `build_ceilings`).

**Status: mostly an ESTIMATE.** No public MSEE floor plan, room-finder map or evacuation-route sheet was found. The 2013 Building Emergency Plan (P01/P02) refers to plans in "Attachment 2" that is not in either PDF, and the linked ECE route page now redirects to a general index. Everything below is labelled **evidence** (with its source id from `audit/<id>/second_pass/reference_index.json`) or **estimate** (plausible for a 1988-89 Purdue research and teaching building, made consistent with the exterior openings, the GIS floor heights and the LiDAR roof).

## Frame used in this document

- X'' runs along the long axis, + toward the SE end (EE side); bays 1..18 run from the NW end (Physics side) to the SE end; bay k centre X'' = (k - 9.5) x 3.71 m.
- Y' runs across the building, + toward the NE face (Northwestern Avenue); the SW face (Engineering Mall, the arch) is Y' = -17.335.
- z = 0 is the 1st-floor level, which is also the SW entrance terrace (LiDAR).

## Levels and heights

| Level | Floor z (m) | Ceiling z (m) | Status | Source / reasoning |
| --- | ---: | ---: | --- | --- |
| Sub-basement (SB) | -11.70 | open to structure | **estimate** (existence is evidence) | P01 lists a sub-basement; depth estimated for a mechanical level (AHUs, pumps), 6.85 m floor-to-floor below B. Footprint limited to X'' -22.26..22.26, Y' -10..10 (estimate). |
| Basement (B) | -4.85 | -1.55 | **estimate** (existence is evidence) | P01 lists a basement; REGISTRAR_B012 lead (MSEE B012, 96 tiered seats) puts teaching space here. Fully below grade on all faces (no basement windows in M01/M04/M05). |
| 1st floor (1F) | 0.00 | 3.60 (atrium open 2 storeys) | **evidence** for level (GIS G datum, LiDAR terrace) | GIS FID646 floor attributes use G = 0; SW terrace is at this level (LiDAR). Ceiling estimated to clear the 2.75 m window heads and the 3.10-3.77 m lintel band. |
| 2nd floor (2F) | 6.31 | 9.31 | **evidence** (GIS F02 +6.31) | 2F windows sill 7.02 / head 8.79 sit 0.71 m above the floor; skybridge portals start at 6.31. Ceiling above the 9.08 m ear line. |
| 3rd floor (3F) | 10.79 | 13.64 | **evidence** (GIS F03 +10.79) | 3F windows sill 11.39 / head 12.93. Ceiling below the 14.0 m corbel line. |
| Roof slab (R) | 15.27 | - | **evidence** (GIS R +15.27; LiDAR deck 15.42) | Flat membrane deck inside the hipped tile band; attic/penthouse mechanical per P01 ("attic equipment") and LiDAR penthouses (tops 19.68). |

Slabs are 0.30 m thick and stop 0.05 m inside the exterior wall faces. No slab or partition crosses a window: every slab edge sits between a head line and the next sill line (1F head 2.75 -> 2F slab top 6.31; 2F head 8.79 -> 3F slab top 10.79; 3F head 12.93 -> roof slab 15.27). The two tall glazed bays (8 and 11, z 4.48-9.01) and the arch fanlight (crown 8.22) open into the two-storey atrium, where the 2F slab is omitted, so they also have no slab behind them (this matches the archive's "two-story glass atrium").

## Plan organisation (all levels above SB)

- **Central corridor** along the long axis, Y' -1.25..+1.25 (2.5 m clear), partitions 0.15 m. Rooms on both sides face the exterior windows (double-loaded corridor). Evidence for the corridor type and its finishes: ECN_HALL photo (cream walls, light resilient floor, lay-in ceiling with 2x4 troffers, wood doors with narrow vision panels in steel frames). Its position is an estimate.
- **Room modules** follow the 7.42 m two-bay grid (X'' = 0, +-7.42, +-14.84, +-22.26, +-29.68), so every cross wall lands on a pier between windows, never on glass (estimate, forced by the exterior rhythm).
- **Two enclosed end stairs** (estimate, code-plausible for a 75 m building): NW stair X'' -29.68..-22.26 and SE stair X'' 22.26..29.68, both on the NE side of the corridor, Y' 1.25..5.0, switchback flights from B to 3F; the SE stair continues to the roof inside penthouse A (LiDAR penthouse X'' 20.5-30.5, Y' 0.5-7.5).
- **Elevator and restroom core** (estimate): NE side, X'' 7.42..12.42, two cars facing the corridor, men's and women's rooms behind; shaft walls run B to roof slab.
- **Service stair SB -> B** (estimate): a switchback (`STAIRS['SB']`) inside the basement 'sbstair' room on the NE side, X'' 14.84..22.26, Y' about 6..10; the B slab has the matching opening (`stair_hole('SB')`). The room also holds an AHU.

## Level by level

### Sub-basement (estimate)

Mechanical plant: air-handling units along Y' -6, pump sets along Y' +3.2, open concrete room with exposed structure, reached by the service stair. Evidence only for the level's existence (P01).

### Basement (estimate except the lecture lead)

- SW side: storage (NW end), **tiered lecture hall** X'' -29.68..-14.84 (REGISTRAR_B012 lead: 96 fixed tiered stations; seat rows rise toward the NW, lectern and whiteboard wall at the SE end), classroom X'' -14.84..-7.42, teaching/research labs X'' -7.42..22.26, storage, mechanical room at the SE end.
- NE side: service/utility room at the NW end ("tunnel" zone, toward the campus utility tunnels; estimate), NW stair, labs, elevator core, service-stair room with an AHU, SE stair, storage.

### 1st floor

| Zone | X'' range | Side | Status | Notes |
| --- | --- | --- | --- | --- |
| **Max W. Brown Atrium** | -7.42..7.42 | SW | finishes **evidence** (ECE2019_BROWN, IMPRINTS2018, archive "two-story glass atrium"); extent **estimate** | Behind the arch and the two tall bays (bays 8-11). Two storeys high (2F slab omitted), dark ceiling with linear LED strips, blue-grey feature wall with metal letters, pale stone base, stone-clad feature stair with stainless handrail rising to a 2F gallery landing at X'' -7.42..-5.52, collaboration tables and lounge seating. |
| Café | -3.71..3.71 | NE (opens to the atrium across the corridor) | **evidence** that a glass-fronted, wood-lined café sits at the atrium edge (ECE2019_BROWN); position **estimate** | Glass storefront on the corridor line with a 1.8 m doorway at its NW end, counter and café tables. |
| Lobby / NE entrance | -7.42..-3.71 | NE | **estimate** | Inside the NE door at bay 8 (Northwestern Avenue side; the door position itself is an estimate, see `discrepancy_checklist.md`). |
| Reception / ECE advising | -14.84..-7.42 | SW | use **evidence** (IMPRINTS2018: ECE advising and administrative offices on the 1st floor); position **estimate** | Counter, workstations, lounge chairs. |
| Open offices | -29.68..-14.84 | SW | **estimate** | |
| Conference room | 7.42..14.84 | SW | **estimate** | |
| **Bill and Shirley Rice Design Studio (MSEE 190)** | 14.84..29.68 | SW | finishes and furniture **evidence** (ECE2019_RICE, ECE2019_TEXT: converted first-floor lab near the atrium); position **estimate** | Charcoal walls, maroon upper band with letters, wood double door, white tables in rows, grey chairs, red lounge chairs, grey carpet tile. |
| ECN central staff suites | ends and NE side | both | use **evidence** (ECN_TEXT: ECN on the 1st floor, 104 and 150 hallways); positions **estimate** | Office suites with desks and shelving. |
| Stairs, elevator core | as above | NE | **estimate** | |

### 2nd floor (estimate except the bridges)

- Void over the atrium (X'' -5.52..7.42 on the SW side) with a guarded gallery edge; the gallery landing at X'' -7.42..-5.52 receives the atrium stair.
- Teaching/research labs on both sides (benches, fume hoods on the cross walls, shelving).
- **Skybridge lobbies** at both ends on the NE side: toward EE through the SE wall portal (Y' 8.4..11.6) and toward Physics through the NW wall portal (Y' 5.62..9.22), portal heads at z 9.10. Bridge existence and level: **evidence** (Purdue Archives building record: two pedestrian skyways toward EE and Physics; LiDAR bridge roofs; EE Street View 2025 shows the SE bridge). Portal widths: **estimate** from LiDAR (+-1 m). The bridges themselves are campus_site objects, not part of this asset.

### 3rd floor (estimate)

Faculty office suites (`suite3`): a shared work/conference room on the corridor side and two private offices on the window side per 7.42 m module, on both sides of the corridor, plus the end stairs and the elevator core.

## Materials and lighting (interior)

- Corridors and offices: cream paint, light resilient floor (VCT), white lay-in ceiling with 2x4 emissive troffers on a regular grid (ECN_HALL evidence for type; layout estimate).
- Atrium: blue-grey and limestone-look walls, dark ceiling with LED strips, stone stair cladding, stainless rails (ECE2019_BROWN evidence).
- Rice studio: charcoal and maroon walls, grey carpet tile (ECE2019_RICE evidence).
- Labs: epoxy-black bench tops, white casework, fume hoods (estimate, typical for MSE/ECE labs).
- Lecture hall: tiered seat rows in blue upholstery with continuous writing counters (estimate).
- Emission levels are kept low (troffer 1.2, LED strip 3.0, screens 0.6) so the interior never blows out in daylight exterior renders.

## Known gaps

1. No floor plan of any level; room positions other than the atrium are estimates.
2. Basement and sub-basement depths are estimates; the lecture hall size relies on a search-summary lead (B012, 96 seats) that was not opened directly.
3. The NE entrance position and the café position relative to the atrium are estimates.
4. Archive photographs that might show the 1988 atrium (UA 62 Series 1, Box 14, Folder 1) were not accessible (HTTP 403).
