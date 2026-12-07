# Wetherill second pass: working research notes (Rossen batch)

Working file; the formal deliverables are `reference_index.json`, `coverage_matrix.md`, `viewpoint_log.json`, `discrepancy_checklist.md`, the dossier README and `interior_layout.md`.
Cache (raw files): `C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\wetherill_laboratory_of_chemistry\` (= `<cache>`).

## Frames

- Campus frame (from `audit/official_building_references.json`): origin_lat 40.4274, origin_lon -86.9137, x_m_per_degree 84810.604, y_m_per_degree 111040.
- Asset local = campus - placement origin (51.0402793884, -103.1483306885).
- Purdue GIS footprint FID 257 (`research/.../sources/purdue_footprint.json`). Attributes: NUM_LEVELS 7; B -11 ft, G 0, F01 13.0625 ft, F02 26.125 ft, F03 39.2 ft, R 51.2 ft ("unverified"); Elevation 620.2 ft.

## Footprint ring (local m, measured from GIS)

(-38.66,30.60) (-17.67,30.74) (-17.65,28.35) (17.36,28.59) (17.34,30.99) (38.44,31.13) (38.52,20.31) (38.45,3.75) (38.66,-28.10) (14.47,-28.15) (14.49,-30.94) (-14.08,-31.13) (-14.10,-28.30) (-38.27,-28.47)

- South main wall y~-28.3; central pavilion projects to y~-31.0 between x -14.1 and 14.5 (28.6 m wide, 2.8 m deep).
- North wall y~30.6-31.1 at the ends; recessed to y~28.4-28.6 between x -17.7 and 17.4 (service recess).
- East wall x~38.5 (kinks at y 20.3 and 3.75 where the Brown connector attaches; connector outside the asset).
- West wall x~-38.3 (S) to -38.7 (N).

## Roof and massing (Esri z20 aerial + IN 2018 LiDAR; heights m above grade, ground ref 188.97 m NAVD88)

- Perimeter band of red tile roof, outward-sloping, hipped at the corners and over the pavilion. Band ~6 m wide. Eave ~14.7-15.0 at the wall line, rising ~29 deg to curb/ridge ~18.0-18.1.
  - W band x -39..-33; E band x 33..39; S band y -29..-23 (pavilion own hip: eave 14.8 at y -32, up to 18.0 at y -26); N band y 27..22 hipped at NW/NE corners.
- Flat main roof behind the band at 17.5-17.6, dense ductwork, fans, many silver exhaust-stack clusters (aerial: clusters near N side y 20-25 and S side y ~-17).
- Two light courts with low infill roofs: W court x -26..-15, y -17..-4, roof 3.3; E court x 15..26, y -15..-3, roof 3.5-5.2 (small structure in the middle). Court walls light coloured with windows.
- Central lower block x -9..9, y -16..5: light flat membrane roof at 11.3 = the WTHR 200 lecture hall volume (confirmed by the BCCE 2nd-floor plan, see below).
- High points ~22.0-22.3: penthouse/stacks at x 13..18, y 12..16 (light rectangular penthouse in aerial near x 15-20, y 15-22); scattered stacks 19-20.
- Aerial relief displacement shifts roof features ~3-4 m north; use LiDAR positions.
- Ground: south lawn +0.0..+0.2 (raised lawn beds with low limestone curbs); south sidewalk/plaza ~-0.6; entrance stairs -0.62 (y -38), -0.3 (y -37), +0.4 (y -36), +0.49 (y -35), +0.83 (y -34), landing +0.95..1.0 (y -33..-32), pavilion face y -31; west plaza +0.2..+0.6; north ~-0.06 (recess -0.25..-0.6); east ~-0.5 (accessible entrance under the Brown connector).

## Facades (photos)

- S, W, N: four above-grade window rows.
  - Row D (1st floor, base story): dark multi-pane windows near grade; limestone base.
  - Wide limestone belt above row D.
  - Rows C, B (2nd, 3rd floors): tall 6/6 double-hung (each sash 3 wide x 2 high) in limestone surrounds, joined by a limestone spandrel/name panel between C and B -> continuous vertical limestone strips.
  - Limestone belt above row B.
  - Row A (4th floor): shorter 6/6 in limestone surrounds, brick panels between.
  - Copper (verdigris) cornice: crown + dentil course over a limestone frieze, ~14.2-14.9.
  - Dark charcoal frames; some window AC units; red-brown brick with darker headers.
- South window columns (pitch ~3.17 m, windows ~1.5-1.75 wide, brick panels ~1.1-1.4):
  - W wing x -38.3..-14.1: 7 columns at about -34.9, -31.6, -28.4, -25.25, -22.1, -19.0, -15.8; SW corner limestone-framed bay with quoins (~3.4 m to first window).
  - E wing x 14.5..38.7: 7 columns at about 17.0, 20.1, 23.25, 26.6, 29.75, 32.9, 36.0.
  - Pavilion x -14.1..14.5: W end bay window (~-11.6), blank brick panel (~-9.5..-7.6), 5 portico bays (~-6.2, -3.1, 0.2, 3.5, 6.8), blank brick panel (~8.6..10.6), E end bay window (~12.7).

### Session 2026-12-07 (second sitting) additions

**Frieze and name panels**
- Frieze text reads **"WETHERILL CHEMISTRY LABORATORY"** (clear in `<cache>\crop_frieze.jpg`, from `purdue_front.jpg` box (1700,1300,2800,1750)). The dossier's "WETHERILL LABORATORY OF CHEMISTRY" is the building's name, not the frieze text.
- Pavilion W end-bay panel = **BOYLE** (not NOBEL). E end bay = **BERZELIUS**.
- East wing panels confirmed from the front photo: BUNSEN, CURIE, DALTON (consecutive from the pavilion). Recessed rectangular limestone panels with incised capitals, within limestone strips continuous with the window surrounds.
- West wing FARADAY, GIBBS, PASTEUR, RAMSAY come from the 2022 Ludomir detail; exact column placement unconfirmed (assume the 4 columns nearest the pavilion, W->E). Other wing panels unknown: plain panels, labelled uncertain.

**Portico details** (`crop_front_pav.jpg`, `front_grid.jpg`)
- 6 Ionic pilasters (volute capitals with egg-and-dart) frame 5 bays.
- Each bay: row C window, relief panel (Greek-key meander top band, motif, label band), row B window.
- Entablature with frieze text; attic (4th-floor) row of 5 short 6/6 windows over the bays plus the end-bay windows; attic piers limestone with a narrow recessed vertical brick strip; carved scallop shells at the pier bases on the entablature.
- Rusticated limestone base with 3 dark recessed doors and carved shell/anthemion crests above them at the pilaster bases; dark plaque between doors; iron scroll grilles in the 2 outer low openings.
- Green fluted lamp posts with lanterns on the stair cheek walls.
- Composition W->E: [W end bay: quoined limestone frame, window column, BOYLE] [tall blank brick panel] [portico] [blank brick panel] [E end bay: BERZELIUS; ground floor large dark grey door/panel].

**West facade (OEP SW view `web/WTHR.png`)**
- About 12 row-A window columns over 59 m (projective fit, pitch ~4.5-4.8 m: wider than the south wings' 3.17 m).
- S->N (s = metres from the SW corner; y = -28.47 + s, x ~ -38.3..-38.7):
  - SW corner bay: quoined limestone with brick strips, window at s~4.2.
  - Pilastered section: wide limestone pilasters with volute capitals at s~6.5, 11.2, 15.8, 20.5; windows at s~8.9, 13.4, 18.1 between thin brick strips; recessed limestone spandrel panels between rows C and B; limestone entablature belt above.
  - Wing-type section to the north: windows at s~22.9, 28.8, 33.2, 37.6, 42.4, 47.0, 51.4, 55.9; limestone surrounds and thick brick piers, no pilasters.
  - NW corner at s~59.
- Asymmetric facade; possible reason a 2-storey space (perhaps the former chemistry library) in the SW wing. Unverified; label it.

**North faces** (street view 2017 `streetview_north_service_2017.png`, camera ~(-0.6, 37.7), heading 180)
- North recess (x -17.65..17.36, y~28.4-28.6): 11 window columns at ~3.0 m pitch centred near x=-0.15 (-15.15 ... 14.85).
  - Rows A, B, C: 6/6 windows with limestone sills and plain brick heads, no limestone surrounds; copper cornice; limestone water table.
  - Row B: louver at column 10 (easternmost). Row C: louver at column 9.
  - Row D (ground): cols 0-1 drive-under loading opening (~3.5 m tall; yellow bollards); col 2 window with AC unit; col 3 blank panel; col 4 window with AC unit; cols 5-9 blank grey panels; col 10 tall door-like opening.
  - Small vents between rows.
  - Projective height fit (ground -0.6, eave 14.9, equal sill spacing): D -0.24..1.62; C 3.31..5.70; B 7.34..9.72; A 11.37..13.37; cornice bottom 14.19; eave 14.9; sill spacing 4.03 m.
- NW block north face (x -38.66..-17.67, y~30.6): ~6 window columns (pitch ~3.2 m), all brick, limestone belt at the 4th-floor sill, wide limestone belt above the ground row, limestone base, ground row of grey panels, copper dentil cornice. NE block (x 17.36..38.44, y~31.1) assumed to mirror it (6 columns).

**East face** (Andrew 2019 SE view)
- Window columns with limestone strips and brick piers, similar to the south wings; SE corner bay with limestone quoins; ~8 columns visible between the SE corner and the connector; pitch unresolved (use the south-wing 3.17 m rhythm, estimate).
- Connector to Brown: modern limestone + dark glazing block at y~3.75..20.31, outside the ring; modelled only as a wall stub/abutment.

**Floor levels (decided estimate, coherent with all measured evidence)**

| Level | FFL (m) | Basis |
| --- | --- | --- |
| B | ~-4.2 | GIS B -11 ft below G, plus 1st at -0.6 |
| 1st | -0.6 | semi-raised base storey at east/north grade; row D sills -0.24 |
| 2nd | 2.6 | row C sill 3.31 (0.71 above floor); entrance landing +1.0 is a split level (1.6 m half flights) |
| 3rd | 6.6 | row B sill 7.34 |
| 4th | 10.6 | row A sill 11.37 |
| 5th (attic) | 14.5 | under the tile band/flat roof; lit from the courts |
| Flat roof | 17.5 | LiDAR |

- GIS levels (G 0, F01 3.98, F02 7.96, F03 11.95, R 15.6) are flagged "unverified" by the GIS and contradict the window/cornice measurements (discrepancy).

**2nd-floor plan (BCCE 2006 program book p.24, `sources/purdue_bcce_program_historical.pdf`)**
- Page orientation: east up; rotated copy `<cache>\bcce_plan_northup.png` / `bcce_wthr_northup.jpg` has north up.
- Georeference of `bcce_wthr_northup.jpg` (x2.5 crop): x = -38.5 + (px-85)/13.28, y = 30.7 - (py-148)/13.25 (checks: recess -18.2..18.0 vs -17.7..17.4; pavilion -14.0..14.2 vs -14.1..14.5, front y -31.0 vs -31.0).
- WTHR 200 (tiered lecture hall): x -9.5..9.5, y -16.6..5.3 (matches the LiDAR lower block exactly).
  - Seat rows are concentric arcs that bow south (ends further north than the middle) -> centred on a lecture bench at the NORTH end (bench zone y ~0.7..5.3).
  - About 20 rows at ~0.95 m pitch from y ~0.7 to ~-15.9.
  - Two door openings in the south wall at x -5.4..-3.1 and 3.3..5.6 (from the south corridor/lobby = back of the hall), a 2.4 m square booth/control box at the back centre (x -1.2..1.2, y -14.4..-16.6).
  - OEP lists WTHR 200 among the "1st floor lecture rooms" -> the bench is at 1st-floor level and the rake rises to the 2nd-floor entry at the back. Estimate: floor from -0.6 (bench) to 2.6 (back row/entry).
- W court (open square): x -26.5..-14.0, y -17.0..-3.3 (matches LiDAR W court). X-marked shaft/void "262 B": x -14..-9.5, y -3.3..-11.
- WTHR 120 "1st floor below": x 9.5..26.6, y -3.3..-17.0 = the E court (1st-floor room roofed at 3.5-5.2).
- Corridor ring "2H03"/"2H02": north upper corridor y ~17.7..19.6; north lower corridor y ~5.3..8.7 (along the hall's north wall); west corridor x ~-29.5..-26.8; south corridor y ~-20.0..-17.0; east corridor x ~26.6..29.6.
- Ranges: north range y 19.6..30.7 (rooms 250, 248, 236, 234, 232, 231, 230); inner north band y 8.9..17.7 (245, 242 large lab, stair 238, 229/228, 227, 225); west range x -38.5..-29.5 (255, 258, 265 A-E, 268, restroom M); south range y -20.0..-28.3 (273 A-C, 277, 279 A, 285, 281, 201, 206, 208, 210 A/B); east range x 29.6..38.5 (WTHR 214, 212, 211); NE block (WTHR 217 x 18.4..27.8, y 9.0..20.7; rooms C/E/F/G x 28.5..38.3).
- Main lobby in the pavilion: x -4.2..4.4, y -20..-31 between rooms 281 (W) and 201 (E), with stair arrows (split-level entry).
- Stairs: central north (x -5.0..-2.4, y 9.0..16.3); SW of WTHR 200 (x -13.6..-9.9, y -16.6..-11.0); west wall (x -37.4..-34.7, y 6.0..8.7) and SW (x -37.7..-35.1, y -20.0..-17.8); SE near 211 (x 32.7..36.0, y -19.7..-17.8); N near 230A (x 7.1..9.3, y 19.2..23.0).
- Elevator: "Elevator" label at the south corridor just SE of WTHR 200 (x ~9.3..12.3, y ~-16.6..-18.5).
- Connector links to Brown from the east range at y ~17-21 and y ~3.4-6.4 (1st floor wheelchair entrance, ground level).

**Other interior facts (official pages)**
- OEP: shelter for "WTHR 1st floor lecture rooms ... WTHR 104, 160, 172 and 200".
- Research labs on all floors; NMR facility WTHR 365, 367, 369; WTHR 140 (deputy office), WTHR 173A (safety office); Chemistry Resource Room WTHR 117b.
- Leighty Commons (2014): "transforming the Wetherill main entrance into a collaborative and vital commons ... Located outside of Wetherill Room 200 Lecture Hall ... Suspended above the Wetherill entrance is a caffeine molecule light sculpture."
- Accessibility tours: "Large Classroom Wetherill 200 is preferred"; east entrance under the Brown connector, elevator route.
- ACS National Historic Chemical Landmark 2013; built in phases 1928-1955.

## Interior evidence (earlier notes)

- Accessible route (OEP/accessibility tours): east entrance under the Brown connector; "take the first left, at the end of the hallway turn right, the elevator is on the right"; plus a main staircase.
- Leighty Commons with Catalyst Cafe outside WTHR 200's main entrance; Nobel laureate displays; multimedia hallway display; Ei-ichi Negishi bust display.
- Wetherill connects to Brown on B, 2, 3, 4 (BEP). Brown floor plan snippet (OEP AED page) shows a 2nd-floor corridor "TO WTHR" at the west end of BRWN 2100.
- First-pass interior (keep and improve): 5 full-plate slabs at 3.2 m pitch (0.08 ... 12.88), generic symmetric corridors, two stair cores at x +-30, elevators, lab casework and fume hoods per floor, Leighty Commons set (tables, chairs, cafe counter, cubbies, display, caffeine-molecule LED sculpture) floating in the centre at the old 2nd-floor height.

## First-pass errors

- Flat roof; 5 generic floors at wrong levels; uniform window grid; no courts; no lecture-hall volume; pavilion portico detail not matching the reliefs/pilaster count; frieze wording; Commons placed where WTHR 200 really is.
