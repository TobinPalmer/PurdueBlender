# Hovde Hall interior layout (second pass, Rossen, 2026-12-07; updated to the r02 build)

Frame: building (u, v) metres as in `second_pass_findings.md` (u along the long axis toward NW, v toward the NE front; axis of symmetry u = 19.48; NW coordinates are the SE ones mirrored, u' = 38.96 - u). Heights are metres above grade (z = 0). Builder: `modular/buildings/second_pass/build_hovde_hall_sp_int.py` (rooms, stairs, fittings) and `build_hovde_hall_sp_place.py` (first-pass furniture moved into the rooms).

**Status: estimate.** No Purdue floor plan, room-finder map or evacuation plan for Hovde Hall was found in public sources (searches of purdue.edu, Purdue Libraries e-Archives and Wikimedia Commons, 2026-12-07). The layout below is a plausible 1937 administration-building plan derived from the exterior (window rhythm, entrances, stair windows, floor lines) and from the few public interior photographs listed at the end. Every room boundary and every space without a photograph is an **estimate**; what is measured or photographed is marked as such.

## Floor levels (measured from GIS level attributes, checked against the facade)

| Level | Finished floor (m) | Slab | Evidence | Check against openings |
| --- | --- | --- | --- | --- |
| G (ground) | 0.02 | on grade | GIS G = 0; LiDAR grade flat on all sides | G windows 0.45-2.54 |
| F01 | 3.99 | 3.69-3.99 | GIS F01 = 13.075 ft; portico floor and door thresholds at the top of the water table (about 3.8-4.0) | G heads 2.54 < 3.69; F01 sills 4.21 |
| F02 | 7.97 | 7.67-7.97 | GIS F02 = 26.15 ft | F01 heads 6.57 < 7.67; F02 sills 8.48 |
| F03 | 11.60 | 11.30-11.60 | GIS says 39.9 ft (12.16 m), but the measured F03 sills are 12.14 and the F02 heads 10.55; a floor at 12.16 would sit at the sill line, so the floor is set at 11.60 behind the limestone belt course (10.99-12.14). **Deviation from the GIS attribute, documented.** | F02 heads 10.55 < 11.30; F03 sills 12.14 (0.54 above the floor) |
| F03 ceiling | 13.75 (slab 13.75-13.95) | | estimate | F03 heads 13.61 |
| Roof | eave 15.05, deck 17.3, cross ridge 19.5 | | LiDAR | |

## Below grade (not modelled: sp_render ground constraint)

- **Level B (basement):** finished floor about -3.05 m (GIS footprint level attribute B = -10.0 ft below G). Its rooms and uses are not published: no CAMPUSDB room list, plan or photograph of it was found in public sources.
- **Fully below grade:** the LiDAR grade is flat around the building, and no areaways, light wells or basement windows appear in the 2013-2019 photographs and Street View captures, so nothing of it is visible from outside.
- **Not modelled** (brief section 1.5): `scripts/second_pass/sp_render.py` puts `SP_Ground` at the lowest z of the asset, so basement geometry would drop the ground in the official views. The first-pass sub-grade geometry (down to z -4.85) was deleted; the asset's z min is 0.0 (`audit/hovde_hall/second_pass/r01/inspect_bounds_r01.json`).

## Structure of the plan (estimate)

- Exterior walls 0.6 m thick. Interior faces: front wings v 8.58, front pavilions v 9.44, rear wings v -9.43, rear pavilions v -10.30, SE end u -14.96, NW end u 53.92.
- **Double-loaded corridor** along the long axis on every floor: corridor walls 0.2 m centred on v 1.1 and v -2.0 (clear v -1.9 .. +1.0), dark wood doors with casings and brass handles (door type from e-Archives puhistphot 291/292, 1944).
- Front rooms v 1.2 .. 8.58 (pavilions 9.44); rear rooms v -9.43 .. -2.0 (pavilions -10.30).
- Partitions (0.2 m) fall on bay boundaries so that no partition meets a window:
  - SE half: u -3.58 (pavilion / wing), -0.06, 6.10 (front wing rooms); rear: -3.58, 0.34 (stair room), 6.10.
  - NW half: mirror about u 19.48: 42.54, 39.02, 32.86; rear 42.54, 38.62, 32.86.
  - Central block side walls centred on u 13.18 and 25.78, with a plain opening to each wing corridor.
- End-face rooms: the pavilions are one room deep front and rear, split at the corridor.

## Signature spaces

### F01 entrance lobby (central block, estimate in size; function certain)
- u 13.28-25.68, v 1.2-10.7 (inner face of the portico back wall); floor 3.99, coffered ceiling 7.67 (9 x 8 grid of plaster beams 7.40-7.67); open to the cross corridor through a cased opening u 15.0-23.96, 3.2 m high.
- Entered from the portico loggia by the three doors C2-C4 (u 16.88, 19.48, 22.08; exterior evidence Herzog 2016 02); windows C1 and C5 and one side window per side (portico side faces, e-Archives 601).
- Finishes (estimate): polished marble floor with a seal medallion at the centre (the first-pass Purdue seal reduced to 2.6 m: dark marble disc with two brass bands and a brass P set flush in the floor), limestone-coloured wainscot to 5.10 on the side and corridor walls, plaster above, four recessed light panels in the coffers, two pendants on the axis hung from coffer centres (u 15.68 and 23.28; rebuilt from the first-pass fixtures: brass stem and canopy, a 1.1 m brass ring on four spokes carrying eight globes, an alabaster bowl with a brass rim and a lamp below it), four portraits on the side walls (first-pass gilt frames with second-pass painted canvases showing generic half-length sitters; the subjects are not identified), and a Frederick L. Hovde dedication plaque on F01 (estimate; a 1975 Floor 1 Hovde plaque/portrait is recorded in `purdue:campus_db_132`).
- No photograph of the lobby was found: the seal, the pendants and the portraits are kept from the first pass as plausible fittings, and their real form is undocumented.

### Main stair hall (rear central projection, estimate)
- The rear projection (u 12.47-26.49) is the natural place for the main stair; its F02 windows light a double-height hall. Inner u 13.08-25.88, v -9.87 .. -2.0; floor 3.99, ceiling 11.30 (F01-F02 double height); open to the F01 corridor through a cased opening u 16.0-22.96.
- Imperial stair: central flight u 17.98-20.98 from F01 (v -2.2) up 18 risers of 0.162 (treads 0.30) to a landing at 6.906 against the rear wall (v -7.3 .. -9.87); two return flights (u 14.5-16.9 and 22.06-24.46) of 7 risers up to F02 galleries along the side walls (v -5.5 .. -2.0), joined by a bridge at v -2.6 .. -2.0 above the foot of the central flight. Marble landing and terrazzo treads, plaster string walls with dark wood handrails, plaster guards with wood caps on the landing, galleries and bridge. Limestone-coloured dado to 5.10 with a cap on the side walls and a plaster cornice (11.10-11.30) around the hall (estimate, matching the lobby wainscot).
- The landing (top 6.906) passes above the head of the bay-5 F01 window (6.57) without crossing it; the F02 windows (8.48-10.55) are above the landing.
- Light: two 2 x 2 m ceiling panels and a pendant globe lantern on the hall axis (u 19.48, v -5.95, globe 10.10-10.65 on a brass rod) with a point lamp below it (estimate; no photograph of the hall was found).
- G level below: rear entrance hall behind the G double door of the rear projection (cased openings to the corridor); the Elliott Hall connector beyond is not part of this asset.

### F02 President's office suite (central block above the lobby; estimate)
- Purdue's President's Office is in Hovde Hall (Purdue news, 2025). Its exact room is not published; placed here behind the three central F02 windows of the portico back wall (C2-C4), the most prominent room of the building.
- Office u 15.6-23.4, v 1.2-10.7, entered from two anterooms (u 13.28-15.4 and 23.6-25.68, with windows C1, C5 and the portico side windows) through side doors at v 2.2; the anterooms open to the corridor by doors at u 14.4 and 24.56. Floor 7.97 (blue carpet), ceiling 11.30. Each anteroom has two ceiling light panels and a secretary's workstation (desk, monitor, chair) by the window (estimate).
- Finishes from e-Archives puhistphot 515 (president's office, about 1948) and puhistphot 278 (Elliott's office, 1940): dark wood panelling to 10.40 with a ledge, two built-in bookcases with book rows (u 15.63-15.98 / v 3.0-5.0 and u 23.02-23.37 / v 8.3-10.3), radiators under the three windows, a brass ceiling fixture at the centre. First-pass furniture re-placed inside the room: executive desk group, credenza, fireplace (corridor-side wall), sofa, armchair, coffee table and flags.
- **F02 corridor portrait gallery (estimate):** 12 generic past-president oil portraits in frames along the F02 main hallway walls (placement estimated; presence of the 12 past-president portraits in the second-floor hallway is documented in `purdue:uns_past_presidents_2007`).

### F02 Trustees' Room (NW front wing; arrangement from photographs, position estimated)
- e-Archives pada 179, 196 (1942) and 197 (1954) show the Trustees' Room in the Executive Building: dark flush vertical panelling to about window-head height with a ledge carrying one continuous row of small framed photographs along the corridor wall (`pada 179`), light plaster frieze above, fluted wood pilasters between the four windows, radiators under the windows, venetian blinds, three uplighter-bowl pendants on rods along the long axis (`pada 196`), a single centred wood-panelled double door in the SE end wall framed by fluted pilasters and a corniced overdoor (`pada 196`), a portrait on the NW end wall (`pada 197`), and a long dark table surrounded by wooden armchairs with low leather backs (`pada 179/196/197`).
- Placed in the NW front wing at F02 (four windows, bays u 28.24-37.48): u 25.88-38.92, v 1.2-8.58, with a single centred double door in the SE end wall framed by fluted pilasters and a corniced overdoor (`pada 196`; estimate in exact dimensions) plus corridor access. Red carpet, panelling to 10.57 (2.6 m above the floor) with a ledge and one continuous row of framed photographs above the ledge on the corridor wall (`pada 179`, estimate), three wood pilasters between the windows, radiators under the windows, a framed portrait on the NW end wall, three brass uplighter-bowl pendants on rods along the long axis (`pada 196`), plaster above, ceiling 11.30. Furnished with the boardroom table, wooden armchairs with low leather backs (`pada 179/196/197`, estimate), lectern and screens; the first-pass walnut "acoustic panel" with a gold seal was removed (no source).

## Secondary stairs (estimate from the rear facade)

The 2019 rear Street View capture shows, in the outermost rear-wing bay of each wing (u -1.60 and 40.56): a door with a stone surround and steps at G, a blank wall at F01, a stair window about 1.0 m wide at z 6.3-9.2 instead of the F02 window, and a normal F03 window. This is the signature of a dog-leg stair whose half-landings sit against the rear wall:

- Stair rooms u -3.48 .. 0.24 (SE) and 38.72 .. 42.44 (NW), v -9.43 .. -2.0; two lanes (SE: u -3.48 .. -1.72 and -1.52 .. 0.24).
- F01 (3.99) -> half-landing 5.98 at the rear wall -> F02 (7.97) -> half-landing 9.79 -> F03 (11.60); 13 / 13 / 12 / 12 risers, treads 0.28-0.305, floor landings at the corridor side (v -4.57 .. -2.0; F03 v -4.85 .. -2.0); guards with wood caps along the open well edges.
- The half-landing at 5.98 explains the blank F01 wall; the stair window 6.3-9.2 sits between the two half-landings (5.98 and the 9.49 underside of the next one).
- **G -> F01 (estimate):** dog-leg stair from G (0.02) up to a half-landing at z = 1.99 m against the rear wall serving the raised rear-wing door (whose exterior stoop rises along the rear facade toward the pavilion), then returning up to the F01 corridor landing (3.99). Exact interior riser layout is an estimate (exterior LiDAR/photo measures the SE exterior stoop landing around 1.60-1.64 m; NW rear wing has the upper stair window in 2009 Street View but no exterior door/stoop in GIS, LiDAR or the 2026 BEP).

## Other rooms (estimate)

- Offices on all floors in the remaining front and rear rooms. Each room has workstations along the window wall (desk, monitor, task chair; one shared mesh, linked duplicates), a bookshelf with a filing cabinet against a partition, and, in rooms wider than 3 m, a round meeting table with four chairs in the inner zone (shared meshes). Plaster walls, wood base, acoustic-tile ceilings with two rows of recessed emissive panels at modest strength.
- G floor: offices in the same grid; central block G: rear entrance hall and two front offices.
- F03: offices under the attic, ceiling 13.75; central block F03: three front offices and two rear offices off the corridor.
- Windows carry venetian blinds at fixed heights, varied deterministically (the 2019 rear capture and pada 197 show blinds lowered in many windows).

## Evidence list (interior)

| Source | What it shows | Used for |
| --- | --- | --- |
| e-Archives pada 179 (undated, ca. 1950s) | Trustees' Room corridor wall and table | wooden armchairs with low leather backs; continuous row of framed photos above panelling ledge |
| e-Archives pada 196 (1942) | Trustees' Room toward SE end wall | centred double door with fluted pilasters and corniced overdoor; three uplighter-bowl pendants on long axis |
| e-Archives pada 197 (1954) | Trustees' Room toward NW end wall | Trustees' Room finishes, panelling, furniture arrangement |
| e-Archives puhistphot 515 (about 1948) | President's office, dark vertical panelling | President's office finishes |
| e-Archives puhistphot 278 (1940) | Elliott's office, dark wood bookshelves | built-in bookcases |
| e-Archives puhistphot 291 / 292 (1944) | an office: light plaster walls, dark stained door with architrave casing | office doors, casings, wall colour |
| e-Archives pada 195 (1943) | portico stair top and column plinths | portico floor level |
| e-Archives pada 408 (2008) | provost's office (little room detail) | corroboration only |
| Purdue news 2025 (dossier) | building houses the President's Office and the Board of Trustees office | room functions |
| GIS footprint levels | G / F01 / F02 / F03 / R attributes | floor levels |
| 2019 rear Street View (dossier) | rear stair windows, rear door, blinds | secondary stairs, blinds |

All e-Archives images are analysis-only (rights not cleared) and stay in the cache folder; see `audit/hovde_hall/second_pass/reference_index.json`.

## Split-research interior evidence additions (2026-12-07, after r01 handover)

Note: the sections above reflect the `r02` modelled layout (incorporating the `r02` estimates for the Trustees' Room, `F02` corridor portraits, `F01` Hovde plaque, and `G -> F01` dog-leg stair with `1.99 m` half-landing). The archival and official-document findings below record the full primary-source interior evidence gathered during split research.

### Room directory, floor assignments, and layout constraints (`purdue:oep_hovd_bep_2026`, `purdue:campus_db_132`, `earchives:bot/*`)

- **Graphical floor plans:** Unobtainable in public sources; Purdue restricts architectural CAD/evacuation floor diagrams internally (`HOVD-Evacuation-Emergency-Assembly-Area.pdf` in the BEP shows only the outdoor Engineering Mall assembly map).
- **Published room numbers by floor (`purdue:oep_hovd_bep_2026`, revised 2026-03-23, supplemented by `campus_db_132` and Board of Trustees minutes):**
  - **Basement (`B`):** record storage (`BEP`); `Room B45` (Frank Dougherty painting dedicated 1977, `campus_db_132`).
  - **Ground Floor (`G`, `00s`):** `HOVD 5` (Information Technology), `9A` (Strategic Analytics), `12` (Building Deputy), `14` (Bursar / ID Card kiosk ref), `15` (room giving back-wall left-side access to the Staff Entrance stairwell), `20` (Global Partnerships), `44` (Building Receptionist), `45` (Registrar / Commencement Staff), `55` (Vice Provost for Student Life), `60` (Enrollment Management).
  - **First Floor (`F01`, `100s`):** **`HOVD 100` (Office of the Provost reception)**, **`102` (Howard Lyon Conference Room, `campus_db_132`)**, `110` (Provost Executive Assistant), `113` and `120` (the Staff Entrance stairwell opens off the hallway between `113` and `120`), `136` (Health Empowerment Initiatives), `147` (Engagement), `148` (Purdue University in Indianapolis).
  - **Second Floor (`F02`, `200s`):** **`HOVD 200` (Office of the President — reception counter and main executive suite)**, `201` (Board of Trustees Executive Committee meeting room, `bot/39635` 2009), `203` (Executive Committee meeting room, `bot/7196` 1998), `204` (Marketing & Communications), `205` (President's Office), `210` (President's Office staff, near back-hallway Staff Entrance stairwell), **`230` (Legal Counsel)**, `242` (Treasurer's office in 1995, `bot/6621`), **`246` (Chief Financial Officer & Treasurer)**, **`247` (Office of the Board of Trustees)**.
  - **Third Floor (`F03`, `300s`):** `HOVD 306A` and `313` (Administrative Operations), `319` and `320` (Purdue Global, near back-hallway Staff Entrance stairwell), `321` (Industry Partnerships), `322` and `322A` (Purdue Partnerships & Online Programs), `327` (Vending Machine Room / AED), `330` and `340` (Office of Research), `332` (Sponsored Program Services).
- **Wing orientation from room numbers:** Because the Staff Entrance stairwell at SE rear-wing Bay 5 (`u = -1.60`) sits beside `15`, between `113` and `120`, near `210`, and near `319`, low room numbers (`5–20, 100–120, 200–210, 306A–320`) occupy the **central block and SE wing/pavilion**, while high room numbers (`44–60, 136–148, 230–247, 327–340`) occupy the **NW wing/pavilion**. This independently corroborates placing the **President's Suite (`HOVD 200`) at `F02` centre** and the **Board of Trustees (`HOVD 247`) in the `F02` NW wing**.

### Entrance lobby, stairwells, elevator, and Elliott bridge level (`purdue:oep_hovd_bep_2026`, `earchives:pbuildings/404`, `earchives:bot/27769`, `gis:bldg_accessible_entry_hovd7`)

- **Lobby and main stair photographs:** Unobtainable in public repositories (no interior photo of the `F01` lobby floor, ceiling, light fixtures, or main stair appears in Commons, Purdue e-Archives, or Purdue Newsroom).
- **Documented circulation and finishes:**
  - **`F01` central cross-axis (`BEP` First Floor exit #1 + `pbuildings/404` + LiDAR):** `BEP` states First Floor exit #1 is *"Center doors facing east [NE, Engineering Fountain] located across from the Elliott Hall of Music bridge"*, and `pbuildings/404` shows the enclosed brick/glass-block bridge attaching across the 3 central bays of the SW rear projection at **`F01` (`z = 3.99 m`, bridge roof `~7.5 m`)**, with normal `F02` windows above the bridge roof. (Purdue Convocations pages refer to `F01` as the "second floor" counting `Ground` at grade as the first story.)
  - **Central basement stair & Ground exits (`BEP`):** `BEP` Basement exit #1 states *"The main staircase is in the center of the basement and leads to the Ground Floor"*; Ground Floor exits are (#1) center east doors, (#2) doors at both the north (`NW`) and south (`SE`) ends of the main hallway (confirmed as twin recessed doors on both end faces in `pbuildings/405` and `604`), (#3) the SW ADA ramp (`gis:bldg_accessible_entry_hovd7` at `u = -8.49, v = -11.06`, SE rear pavilion ground doorway), and (#4) the Staff Entrance stairwell via `Room 15`.
  - **Elevator and accessible restrooms:** `BEP` (singular *"The building's elevator"*) and `convocations.purdue.edu/accessibility/` locate the single passenger elevator in the foyer inside the SW/SE-rear accessible entrance (`HOVD7`), with accessible restrooms on `G` and `F01` (explaining the windowless `G`/`F01` wall at SE rear-wing Bay 4).
  - **Secondary ("Staff Entrance") stairwell `G -> F01`:** `BEP` confirms the Staff Entrance stairwell at SE rear-wing Bay 5 connects `B -> G -> F01 -> F02 -> F03` continuously to an outside exit; exact internal `G -> F01` riser geometry remains undocumented visually.
  - **Original 1936 interior finishes (`earchives:bot/27769`, Sept 25, 1936):** records *"interior wood trim, wainscoting, doors, and cabinet work"* and *"acoustical ceilings"*; no archival record mentions a floor seal medallion or coffered lobby ceiling.

### Presidential portraits (`earchives:bot/18840`, `purdue:campus_db_132`, `purdue:uns_past_presidents_2007`)

- **`F01` main lobby:** `Board of Trustees Minutes, April 15, 1942` (`bot/18840`, Minute XLVIII) records *"the hanging of the portrait of John Purdue in the main lobby of the Executive Building"*. `Campus Historic DB` (`buildings/132`, Donation 500) records a `1975` dedication **Plaque/Portrait of Frederick L. Hovde** on **Floor 1 (`F01`)**.
- **`F02` corridor:** Official oil-on-canvas portraits of Purdue's past presidents — **Richard Owen, Abraham C. Shortridge, Emerson E. White, James H. Smart, Winthrop E. Stone, Edward C. Elliott, Frederick L. Hovde, Arthur G. Hansen, Steven C. Beering, Martin C. Jischke, France A. Córdova, and Mitchell E. Daniels Jr.** — historically hang in the **second-floor (`F02`) hallway** outside the executive offices (`purdue:uns_past_presidents_2007`; presidential bronze busts are in PMU).

### F03 floor level and attic storey (`purdue:campus_db_132`, `earchives:bot/12509`, `bot/12576`, `ua35/3801`, `purdue:oep_hovd_bep_2026`)

- No architectural cross-section or `F03` exterior-wall interior photograph was found (`oep_aed_hovd_327_2026.jpg` shows an interior partition wall and room plaque in `HOVD 327`).
- Primary records confirm that when Hovde Hall opened in Jan 1937, the **third floor (`F03`) was unfinished shell space**, completed in **1947–1949** *"in accordance with the original plan of the Executive Building... to provide needed office space"* (`bot/12509`, May 15, 1947; Walter Scholer & Associates drawings #4650/#5680, contractor Kuhne-Simmons Construction Assoc.). `BEP` explicitly describes *"four floors, a basement and an attic. The Ground Floor and floors one, two and three are comprised of administrative offices... The attic is unused other than as a mechanical room"*, supporting a distinct `F03` office storey below an attic slab (`13.75 m`) and confirming that GIS `F03 = 39.9 ft (12.16 m)` reflects the exterior stone sill-course top (`12.14 m`) rather than the interior finished floor (`11.60 m` behind the `10.99–12.14 m` belt course).

### Post-1960 suite photographs and Trustees' Room details (`purdue:oep_aed_hovd_200`, `purdue:today_daniels_hovde_conf_2016`, `earchives:puhistphot/784, 576, 422`, `earchives:pada/196, 177`)

- **President's Office in the 1960s (`puhistphot/784` 1965-10-14; `puhistphot/576` ca. 1964–66; `puhistphot/422` colour):** medium-dark warm walnut vertical wood panelling with fluted pilaster strips, built-in bookcases, gold/black Purdue seal flag, and large framed painting remained intact in the 1960s.
- **President's Office Reception in 2026 (`oep_aed_hovd_200_2026.jpg`, March 2026):** full-height dark-metal glazed entry doors with overhead sign `200 / Office of the President`, tan linear carpet tile, cream painted walls, curved wood-panelled reception counter with dark top and glass screen, cream upholstered waiting chairs, and a stepped coved drywall ceiling with recessed downlights.
- **Executive Conference Room in 2016 (`purdue_today_daniels_hovde_conf_2016.jpg`):** polished dark wood table, black leather chairs, two tall dark-stained flush double wood doors/closets with architrave trim on cream walls, and a suspended acoustic-tile ceiling with recessed troffers.
- **Trustees' Room additional angles (`pada/196` 1942; `pada/177` 1950s; `Purdue Alumnus` Object Permanence #135):** `pada/196` looking toward the entry end wall shows a **single centred wood-panelled double door** framed by fluted pilasters and a corniced overdoor, **three** inverted-bowl pendant fixtures along the room's centreline, and four windows; `pada/177` shows a wood display cabinet of framed Trustee portraits between windows. Full Board of Trustees stated meetings moved from Hovde's Trustees' Room to Stewart Center Room 326 around 1980 (`bot/4187`), and the original inkwell-drawer Trustee table was relocated to the Wabash Dining Room in PMU (`Purdue Alumnus`).
