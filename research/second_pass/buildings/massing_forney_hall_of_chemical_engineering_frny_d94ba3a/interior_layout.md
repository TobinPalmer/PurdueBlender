# Forney Hall (FRNY): interior layout, evidence and estimates

- **Building id:** `massing_forney_hall_of_chemical_engineering_frny_d94ba3a`. Companion to [README.md](README.md). Source IDs refer to `audit/<id>/second_pass/reference_index.json`.
- **Model described:** second-pass builder `modular/buildings/second_pass/build_<id>_second_pass.py` (revision r01 onward; later changes are listed in `audit/<id>/second_pass/change_log.md`).
- **Frame:** README section 2. x′ runs along the SE (plaza) facade from the S corner; y′ runs along the SW (street) facade. Positions are frame metres; z is metres above grade.
- **Labels:** **M** = measured or observed in a source. **D** = derived from photo proportions scaled to measured heights. **E** = estimate: plausible for a 1939 laboratory building with a 2002–04 addition, consistent with the exterior, and not shown by any public plan.

## 1. Public evidence

| Evidence | What it gives | Limits |
| --- | --- | --- |
| CAMPUSDB room list (Purdue Libraries campus buildings DB, building 253; 80 room and plaque records) | Levels **B, G, 1, 2, 3**. Henson Atrium; Atrium Clock (G); bubble-cap distillation-column display. Named rooms: G014 Fox Unit Operations Lab, G111 Mader Fundamentals Lab, G118 A–E, G124 Lilly multimedia classroom, G125 classroom, G140 Dow multimedia auditorium, 1060 main office, 1043 Graff classroom, 1022/1033 computer labs, 1120–1196 offices, 2107 conference, 2120–2166 offices, 2189 AFM lab, 2190 polymer testing lab, 3059/3062 conference rooms, B142 undergraduate lounge, B142A reading room. | Names and numbers only; no geometry. |
| T02 (Purdue Engineering facilities page), T03 (Purdue news, 2007), DOSSIER0 | The 2002–04 addition holds the 200-seat Dow multimedia auditorium (G140), classrooms and labs. The Robert T. Henson Atrium has multi-level balconies. | Text only. |
| **I03**: Purdue Davidson School of Chemical Engineering news photo of the 2023-04-14 dedication of the Dr. Norman and Dr. Jane Li Chemical Engineering Separations Area. The school reports that the dedication took place in the Robert T. Henson Atrium. | A display wall of white hexagon tiles. The silver italic title "CHEMICAL ENGINEERING RESEARCH" with a dark outline and the dark subtitle "PUSHING THE BOUNDARIES OF KNOWLEDGE". Nine black banners crossed by a gold band, with a large Purdue "P" outline behind them. A long run of wood benches on steel frames. A light terrazzo-like floor and a suspended acoustic-tile ceiling about 3 m up. | One view. The wall's position is not stated. The low ceiling shows that the wall is not under the atrium skylight. |
| **I01**: ChE "About" page leadership photo | A cream full-height wall of horizontal panels (strips about 0.45–0.5 m high). A loose cluster of small hexagons, about 0.3–0.35 m across, in textured gold and black, at about 1.4–2.8 m. A square two-tone orange pier, and an orange surface at the far left. | Room not stated. |
| **I02**: ChE "About" page photo | A corridor with a purple-painted lower wall and a large white pinboard of photos and posters. A beige far wall with framed art, a dark floor and an acoustic-tile ceiling. | Location not stated. |
| T01 (WIEP student blog, 2023) | A student's description of Forney Hall as the department's home | Colour only; not used for any geometry. |
| D07 (Esri aerial), LIDAR | The atrium is a glazed strip between the SW wing and the addition. LiDAR first returns over the strip lie mostly in the 12–14.5 m band, below the 15.9 m 1939 eave. Gives the addition and penthouse heights. | Exterior only. |
| Exterior window rows (README section 4) | Four rows above grade (G, F1, F2, F3) and the floor-to-floor heights | Derived. |
| Public floor plans | **None found.** The kiosk floor-map page now redirects (DOSSIER0). No posted evacuation plan or room-finder map was found. | Every plan position below is therefore an estimate. |

## 2. Floor levels (D from the window rows; the addition uses the same levels)

| Level (Purdue) | Slab (structure, top) | Ceiling, 1939 wings | Ceiling, addition | 1939 window row | How the slab hides behind the facade |
| --- | --- | --- | --- | --- | --- |
| G (ground) | 0.00–0.15 | 3.05 | 3.15 | G 0.95–2.85 | Slab below the G sills; ceiling above the G heads and behind the water table (3.35–3.75) |
| 1 | 3.35–3.65 | 7.05 | 7.05 | F1 4.30–6.85 | Slab behind the limestone water table; ceiling behind the brick diaper spandrel (6.95–8.18) |
| 2 | 7.45–7.75 | 11.00 | 11.00 | F2 8.35–10.85 | Slab behind the spandrel; ceiling between the F2 heads and the belt (11.15–11.55) |
| 3 | 11.45–11.75 | 14.45 | 15.25 | F3 12.40–14.30 | Slab behind the belt, below the F3 sills |
| Roof plate | 14.55–14.75 (1939) | – | 16.60–16.75 | – | Behind the frieze and cornice (14.35–15.40); addition roof deck at 17.0 |

- **Floor-to-floor heights (1939):** G→1 3.50 m, 1→2 4.10 m, 2→3 4.00 m. F3 is the squat attic storey under the hipped roof. **D**
- **Addition:** same four levels, so that the atrium balconies and bridges meet the 1939 corridors level. **E** (the usual way an addition is joined to an existing building; no section drawing was found). The addition's window rows (G 1.0–3.0, F1 4.3–6.85, F2 8.35–10.85, F3 12.4–15.0) sit between these slabs and ceilings.
- **Double-height rooms:** G140 and G014 rise through levels G and 1 to ceilings at 7.05. The level-1 slab stops at their edges (voids x′ 32.85–50.25 × y′ 34.55–54.7 and x′ 17.0–32.85 × y′ 41.9–62.1). **E**
- **Atrium balconies and bridges:** slab tops at 3.65 / 7.75 / 11.75, level with the addition floors.
- **B level:** fully below grade and not modelled; see "Below grade (not modelled: sp_render ground constraint)" below.
- **SE stair landings vs the glass-block windows:** the half-landings at 5.50–5.70 and 9.55–9.75 sit just below the glass-block panels (6.00–7.15 and 10.10–11.30), matching F02/D03. **D**
- **No slab or ceiling crosses a window opening:** every slab sits behind a band or spandrel, and every ceiling above a window head.

### Below grade (not modelled: sp_render ground constraint)

- **Ruling:** coordinator ruling of 2026-12-07 (batch brief section 1.5, "Below grade", and reviewer rule 8). The shared review renderer `scripts/second_pass/sp_render.py` puts `SP_Ground` at the lowest z of the asset, so any below-grade geometry would lift the ground plane and show a plinth in every official exterior view. Fully below-grade levels are therefore documented here instead of modelled. No workaround (separate collections, non-mesh objects) is used.
- **Level:** B (basement), one storey under the whole 1939 building; its extent under the addition is unknown.
- **Rooms (CAMPUSDB, building 253):** B121; B137; B142 Stenerson undergraduate lounge; B142A reading room; B142D, B142E and B142F student organisation offices. **M** (names and numbers only, no geometry).
- **Depth:** slab top about 3.3–3.5 m below grade, assuming a storey like G→1 (3.50 m). **E**: no section drawing or plan was found.
- **Why it is fully below grade:** no basement windows, areaways or light wells appear in the exterior references that show the base (F01, F02, P01, P02, A425, A427); the G window sills sit about 0.95 m above grade on every face. **D**
- **Visible above grade:** nothing; so no part of B is in the modelled scope.

## 3. Plan zones and what is modelled

| Zone (frame extent) | Modelled | Status |
| --- | --- | --- |
| **SE wing (1939),** x′ 12.15–56.6, y′ 0.3–16.4 | Double-loaded corridor at y′ 7.6–10.2 on G–3. Rooms on the plaza side and on the courtyard side, with cross walls on alternate pier lines (rooms about 7.1 m). Wood doors; purple wainscot to 1.0 m on the corridor faces only, darker VCT corridor floor, pinboards and framed art between the doors (I02). Plaza-side rooms: one desk and task chair per window bay (11 per level), set back about 1.1 m from the windows. | Layout and furniture **E**, aligned with the 15-bay rhythm. Wainscot colour, pinboards and dark corridor floor M as finishes (I02); tones E. |
| **SE entrance hall and main stair,** bay 8, x′ 26.75–30.2 | Dog-leg stair from the SE entrance landing; landings behind the glass-block windows | Position **M/D** (F02/D03); stair form E |
| **SW wing (1939),** x′ 0.3–12.15, y′ 0.3–67 | Corridor at x′ 6.6–9.0 (finishes as in the SE wing). Offices along the street facade, one desk and task chair per window bay (11 per level), and rooms on the atrium side, with cross walls on pier lines. Behind the portal, an entrance hall in the pavilion (y′ 28.2–39.1), with the G passage through both corridor walls at y′ 33.64, on the axis of the central atrium bridge. | Portal M (F01, P01, A425); hall and passage **E** |
| **Head block (1939),** y′ 51–67 | Corridor ends at a cross wall (y′ 60.6); large rooms; W stair at x′ 1.0–5.4, y′ 61.0–66.7 | **E** |
| **SW-wing S stair,** x′ 1.0–5.4, y′ 1.0–5.6 | Dog-leg stair at the S corner | **E** |
| **Old SE-wing courtyard wall,** y′ 16.5–16.9, x′ 16.8–55.45 | The 1939 brick courtyard face, kept full height as the party wall between the SE wing and the addition: brick toward the addition, plaster toward the old rooms; one connecting door per floor near the E end (x′ 52.0) | Existence follows from the phasing (the addition was built against the 1939 courtyard face). Doors **E** |
| **Robert T. Henson Atrium,** x′ 12.6–16.8, y′ 16.9–50.74 | Full height under a near-flat glazed mono-pitch skylight (z 14.45 at the SW-wing side to 14.70 at the addition side; mullions about every 1.5 m; copper gutter on the 1939 side); terrazzo floor. Addition-side balconies at levels 1–3 (x′ 15.2–16.8) with glass guards and steel rails; three bridges to the SW wing at y′ 24.4 / 33.64 / 43.0. Open stair G→1 at the SE end (x′ 13.0–14.6, y′ 17.9–23.2): 20 terrazzo treads on two steel plate stringers, glass guards and steel handrails, arriving at the level-1 bridge (y′ 24.4). Bubble-cap distillation-column display at (14.6, 47.3), 9.2 m tall. Atrium Clock high on the SE end wall (z 9.0). I01 wall on the NW end wall: cream horizontal panels, a gold and black hexagon cluster and an orange pier. Four wood benches at x′ 14.0. Emissive panels under the balconies and bridges. | Location M (D07, LIDAR). Skylight form **E**, consistent with the LiDAR band and D07. Balconies M as a feature (T03); their positions E. Clock and column M as features (CAMPUSDB); positions and column height E. I01 wall M as a finish (I01); its location E. |
| **G lobby (ground-floor extension of the atrium),** x′ 17.1–32.8, y′ 29.4–43.8 | Ceiling 3.15 (suspended acoustic tile); terrazzo floor. Opens to the atrium through a 5.3 m passage (y′ 31.3–36.6) in the addition's atrium face. On its N wall (the S wall of G014, y′ 43.7, x′ 25.0–32.7) is the I03 research display: white hexagon tiles on grey grout, nine black banners with a gold band (the centre one carrying a poster), the slanted Purdue "P" outline, and the silver title and dark subtitle with the exact I03 wording. Three wood benches on steel frames stand in front (y′ 43.15). | Display content and wording M (I03). The lobby's extent and the display's position **E**: I03 shows a ceiling about 3 m up, so the display is placed in the ceilinged ground-floor space that opens off the atrium rather than under the skylight. |
| **G124 / G125 classrooms,** x′ 17.1–25.2 and 25.2–33.4, y′ 16.9–29.4 | Doors from the lobby at x′ 22.0 and 30.0. Each room: six rows of three 1.8 m tables with two sled chairs each (36 seats), facing a 4.8 m whiteboard on the S wall (the exposed 1939 courtyard brick), and an instructor table. | Names M (CAMPUSDB); positions and furniture **E** |
| **G111 / G118 Mader labs,** x′ 33.4–44.0 and 44.0–55.5, y′ 16.9–32.2 | Door from the lobby (x′ 33.4, y′ 30.8) and doors to the corridor at y′ 32.2–34.5 (x′ 36, 46, 52). Four island lab benches with reagent shelves in each lab. | Names M; positions and benches **E** |
| **G140 Dow multimedia auditorium,** x′ 32.875–50.2, y′ 34.5–52.5 | Stage at the SW end (x′ 32.875–36.275) with a light projection screen (y′ 40.2–46.8, z 1.9–5.6). 10 raked carpet rows rising NE to a rear cross-aisle at level 1 (z 3.65). **200 seats** in 10 rows of 6 + 8 + 6 with two aisles: upholstered seats and backs with shells, end standards and wood arm caps. Teaching wall: whiteboards either side of the screen, a lectern on the stage and a ceiling projector. Wood side walls; ceiling at 7.05. G doors near the stage end from the side corridors (x′ 36.9); level-1 rear door (y′ 43.5) from the crossover in the E strip. | Seat count M (T02, DOSSIER0). Position next to the crescent foyer, orientation and rake **E** |
| **Crescent foyer and E strip (G),** x′ 50.2 to the arc | Single-storey foyer behind G140 along the curved arc wall (ceiling 3.9); terrazzo floor | **E** |
| **G014 Fox unit operations lab,** x′ 20.15–32.8, y′ 43.8–62.05 | Double-height high bay (G + 1) to 7.05. Doors S (x′ 24.0, 1.8 m wide), E (y′ 55.0) and W (y′ 47.0). Steel mezzanine (x′ 21.2–31.8, y′ 49.8–52.8, grating deck at 3.48) on eight columns, with yellow safety edges, guardrails and a straight stair; four vertical vessels and columns with skirts, dished heads and flanges (ladders on two), connected by piping; a horizontal shell-and-tube exchanger on saddles; a three-pipe rack on the E wall. Level-1 viewing window (x′ 21.0–31.8, z 4.6–6.4, five mullions) from the gallery above the lobby display. | Name and 2004 date M (CAMPUSDB). Double height is the normal form of a ChE unit-operations lab. Position **E** |
| **NW rooms (G),** x′ 32.8–50.2, y′ 56.8–62.05 | Three rooms off the N corridor (y′ 52.5–56.8) | **E** |
| **Addition levels 1–3** | S labs (y′ 16.9–27.6, cross walls at x′ 24.5 / 31.8 / 39.1 / 46.4), corridor, office block (y′ 29.8–39.5, offices every 3.65 m about a spine wall at y′ 34.65), central corridor (y′ 39.5–42.0), N labs (y′ 42.0–54.6), corridor, N offices (y′ 56.8–62.05, one per NW window bay), E strip (x′ 50.2–53.1, one room per E bay). 40 lab benches as linked duplicates; each office has a desk and task chair against its spine wall (N offices: against the window wall). NE stair at x′ 50.45–53.05, y′ 52.0–57.1. On level 1 the walls stop at the G140 and G014 voids, and the E strip is an open crossover to the auditorium's rear door. | Programme M (CAMPUSDB: 1022/1033 computer labs, 1043 classroom, 2189/2190 labs, 3059/3062 conference rooms). Layout **E** |
| **N tip** | Single-storey service block with a service door | **E** |
| **Penthouses and plenum** | Closed volumes with louvres | Exterior M (LIDAR, D07); no interior |

## 4. Room programme placement (all **E** unless noted)

| CAMPUSDB rooms | Placed in |
| --- | --- |
| G111 Mader fundamentals lab, G118 A–E | Addition G, SE part (along the old courtyard wall) |
| G124, G125 classrooms | Addition G, off the lobby |
| G140 auditorium | Addition G, centre, next to the crescent |
| G014 unit operations lab | Addition G, NW part (double height) |
| Henson Atrium, Atrium Clock | Atrium (location M from D07) |
| 1060 main office suite | 1939 SW wing, level 1, near the portal axis |
| 1120–1196 faculty and graduate offices, 1142 conference | 1939 wings, level 1, along the street facades |
| 1022, 1033 computer labs, 1043 classroom (2004 plaques) | Addition, level 1 |
| 2120–2166 offices, 2107 conference | 1939 wings, level 2 |
| 2189, 2190 labs (2010 plaques) | Addition, level 2 (bench labs) |
| 3059, 3062 A/B conference, 3149–3181 offices | Level 3 |
| B121, B137, B142 A–F | Basement (not modelled; section 2) |

## 5. Materials, ceilings and light

| Element | Model | Status |
| --- | --- | --- |
| Corridor walls | Light plaster with a purple lower wall (wainscot) to 1.0 m on the corridor faces only; rooms are plain plaster | Colour M (I02); height E |
| Atrium and G lobby | Terrazzo floor; I03 display (white hexagons, black banners, gold band, "P" outline, silver title); wood benches on steel frames; I01 wall (cream panels, gold and black hexagons, orange pier); glass balcony guards with steel caps | Finishes M as features (I01, I03); placement E |
| Auditorium | Carpet treads, wood side walls, light projection screen, plaster front and rear walls | E |
| Floors elsewhere | VCT tile in the 1939 wings and on the addition's upper levels; darker VCT runs in the corridors | Dark corridor floor M (I02); tones E |
| Ceilings | Suspended acoustic tile just above the window heads | I02 and I03 both show suspended acoustic-tile ceilings; heights D/E |
| Lighting | Emissive 0.6 × 1.2 m ceiling panels on a 3.0–3.6 m grid, plus panels under the atrium balconies and bridges; dim enough not to blow out through the glazing in daylight exterior renders. Disclosure: the panel material is dimmed to about 35 % only for rays that have passed through glass (Cycles light-path transparent depth), so exterior views do not show blown-out panels; views inside the building see full brightness | E |
| Glazing | Exterior glass with a Fresnel-weighted reflection over partial transmission, so interiors read faintly; clearer glass for interior balcony and viewing windows | Visual match to F01/F02 daylight reflections |

## 6. Known limits

- No public plan exists, so every room boundary, corridor line and stair position other than the SE stair is an estimate tied to the exterior rhythm and the CAMPUSDB programme.
- The B level is not modelled (section 2, "Below grade"; coordinator ruling).
- The 1939 attic under the hips is closed by the roof plate at 14.55–14.75; its interior is not modelled.
- The I03 and I01 finishes are each known from a single photo; their walls in the building are not documented, so their placement is an estimate.
- Furniture is simple geometry, with linked duplicates where repeated: lab benches (addition levels 1–3 and the G labs), auditorium seat rows, atrium and lobby benches, classroom tables and chairs, office desks and chairs, and the G014 rig. Its layout is an estimate throughout.
