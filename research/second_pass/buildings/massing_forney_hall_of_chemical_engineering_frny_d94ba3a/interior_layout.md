# Forney Hall (FRNY): interior layout, evidence and estimates

- **Building id:** `massing_forney_hall_of_chemical_engineering_frny_d94ba3a`. Companion to [README.md](README.md). Source IDs refer to `audit/<id>/second_pass/reference_index.json`.
- **Frame:** the building frame from README section 2. x′ runs along the SE (plaza) facade from the S corner; y′ runs along the SW (street) facade. All positions below are frame metres, and z is metres above grade.
- **Labels:** **M** = measured or observed in a source. **D** = derived from photo proportions scaled to measured heights. **E** = estimate: plausible for a 1939 laboratory building with a 2002–04 addition, consistent with the exterior, and not shown by any public plan.

## 1. What public evidence exists

| Evidence | What it gives | Limits |
| --- | --- | --- |
| CAMPUSDB room list (Purdue Libraries campus buildings DB, building 253; 80 room or plaque records) | <ul><li>Levels **B, G, 1, 2, 3**.</li><li>Henson Atrium features: the Atrium Clock and a bubble-cap distillation-column display.</li><li>Named rooms: G014 Fox Unit Operations Lab, G111 Mader Fundamentals Lab, G118 A–E, G124 Lilly multimedia classroom, G125 classroom, G140 Dow multimedia auditorium, Henson Atrium, Atrium Clock (G lobby), 1060 main office, 1043 Graff classroom, 1022/1033 computer labs, 1120–1196 offices, 2107 conference, 2120–2166 offices, 2189 AFM lab, 2190 polymer testing lab, 3059 and 3062 conference rooms, B142 undergraduate lounge, B142A reading room.</li></ul> | Room numbers and names only; no plan geometry. |
| T02 (Purdue Engineering facilities page), T03 (Purdue news, 2007), DOSSIER0 | <ul><li>The 2002–04 addition contains the 200-seat Dow multimedia auditorium (G140), classrooms and labs.</li><li>The Robert T. Henson Atrium has multi-level balconies.</li></ul> | Text only. |
| I03 (ChE news 2023, Henson Atrium photo) | White hexagon display wall with a gold emblem, wood benches, terrazzo-like floor, tall atrium volume | One view. |
| I01, I02 (ChE "About" page interiors) | <ul><li>I01: orange hexagonal acoustic wall panels.</li><li>I02: corridor with purple wainscot/accent band, light walls, suspended ceiling.</li></ul> | Exact location in the building is not stated. |
| D07 (Esri aerial), LIDAR | The atrium is a glazed skylight strip between the SW wing and the addition; addition and penthouse heights | Exterior only. |
| Exterior window rows (README section 4) | Floor count (four rows above grade: G, F1, F2, F3) and floor-to-floor heights | Derived. |
| Public floor plans | **None found.** The kiosk floor-map page now redirects (DOSSIER0). No posted evacuation-plan photo or room-finder map was found. | Every plan position below is therefore an estimate. |

## 2. Floor levels (D from the window rows, with the same levels used in the addition)

| Level (Purdue) | Slab (structure, top) | Ceiling, 1939 wings | Ceiling, addition | 1939 window row | How the slab hides behind the facade |
| --- | --- | --- | --- | --- | --- |
| G (ground) | 0.00–0.15 | 3.05 | 3.15 | G 0.95–2.85 | Slab below the G sills; ceiling above the G heads and behind the water table (3.35–3.75) |
| 1 | 3.35–3.65 | 7.05 | 7.05 | F1 4.30–6.85 | Slab behind the limestone water table; ceiling behind the brick diaper spandrel (6.95–8.18) |
| 2 | 7.45–7.75 | 11.00 | 11.00 | F2 8.35–10.85 | Slab behind the spandrel; ceiling between the F2 heads and the belt (11.15–11.55) |
| 3 | 11.45–11.75 | 14.45 | 15.25 | F3 12.40–14.30 | Slab behind the belt, below the F3 sills |
| Roof plate | 14.55–14.75 (1939) | – | 16.60–16.75 | – | Behind the frieze and cornice (14.35–15.40); addition roof deck at 17.0 |

- **Floor-to-floor heights (1939):** G→1 3.50 m, 1→2 4.10 m, 2→3 4.00 m; F3 is the squat attic storey under the hipped roof. **D**
- **Addition:** uses the same four levels so that the atrium balconies and bridges connect level with the 1939 corridors. **E** (this is the usual way an addition is joined to an existing building; no section drawing was found).
- **B level:** CAMPUSDB lists B121, B137, B142 (Stenerson undergraduate lounge), B142A (reading room) and B142D–F (student organisation offices). B is entirely below grade and invisible from outside. **It is not modelled.** The project's review renderer puts its ground plane at the lowest point of the asset, so any below-grade geometry would appear above ground in every exterior view. This omission is deliberate and recorded in the discrepancy checklist.
- **Stair landings vs the SE glass-block windows:** the SE stair's half-landings are at 5.50–5.70 and 9.55–9.75, just below the glass-block panels (6.00–7.15 and 10.10–11.30). This matches the photographed glass-block placement (F02/D03). **D**
- **No slab or ceiling crosses a window opening** in the 1939 wings or the addition: every slab sits behind a band or spandrel, and every ceiling sits above a window head.

## 3. Plan zones and what is modelled

| Zone (frame extent) | Modelled | Status |
| --- | --- | --- |
| **SE wing (1939),** x′ 12.15–56.6, y′ 0.3–16.4 | <ul><li>A double-loaded corridor at y′ 7.6–10.2 on G–3.</li><li>Rooms on the plaza side, with cross walls on every second pier line (about 7.1 m rooms), and rooms on the courtyard side.</li><li>Wood doors; purple wainscot (I02 colour) on the corridor walls.</li></ul> | Layout **E** (era-typical lab or office plan aligned with the 15-bay rhythm). Wainscot colour M (I02). |
| **SE entrance hall and main stair,** bay 8, x′ 26.75–30.2 | <ul><li>A dog-leg stair rising from the SE entrance landing.</li><li>Landings behind the glass-block windows.</li></ul> | Position **M/D** (SE entrance plus glass-block stair windows in F02/D03); stair form E. |
| **SW wing (1939),** x′ 0.3–12.15, y′ 0.3–67 | <ul><li>A corridor at x′ 6.6–9.0.</li><li>Offices along the street facade and rooms on the atrium side.</li><li>Cross walls on pier lines.</li></ul> | **E** |
| **Main SW entrance passage,** portal bay 9, y′ 31.9–35.4 | <ul><li>A raised terrazzo passage from the arched portal straight through to the atrium, on the axis of the central atrium bridge.</li><li>This passage is the G main-corridor crossing.</li></ul> | Portal position M (F01, P01, A425); the through-passage is **E**. |
| **Head block (1939),** y′ 51–67 | <ul><li>The corridor ends in large rooms.</li><li>The W stair is at x′ 1.0–5.4, y′ 61.0–66.7.</li></ul> | **E** |
| **SW-wing S stair,** x′ 1.0–5.4, y′ 1.0–5.6 | A dog-leg stair at the S corner | **E** |
| **Old SE-wing courtyard wall,** y′ 16.42–16.90, x′ 12.6–55.5 | <ul><li>The 1939 brick courtyard wall, kept as the wall between the SE wing and the addition and atrium, full height.</li><li>Door openings on every floor.</li><li>The atrium's SE end wall carries the orange hex panels.</li></ul> | The wall's existence follows from the phasing (the 2002–04 addition was built against the 1939 courtyard face). Door positions are **E**. |
| **Robert T. Henson Atrium,** x′ 12.6–16.8, y′ 16.4–50.7 | <ul><li>Full height under the mono-pitch skylight; terrazzo floor.</li><li>Balconies on the addition side at levels 1–3 (x′ 15.2–16.8), with glass guards and steel rails.</li><li>Three bridges to the SW wing at y′ 24.4 / 33.64 / 43.0.</li><li>An open stair G→1 at the SE end.</li><li>The white hexagon display wall with gold emblem at the NW end (I03).</li><li>Orange hexagon acoustic panels on the SE end wall at levels 1–2 (I01).</li><li>The atrium clock on the addition wall at level 2 (CAMPUSDB "Atrium Clock").</li><li>Four wood benches (I03).</li><li>A bubble-cap distillation-column display (CAMPUSDB), kept and rebuilt from the first-pass tower.</li></ul> | <ul><li>Location and skylight: M (D07, LIDAR).</li><li>Balconies: M as a feature (T03); their positions are E.</li><li>Display wall and benches: M as features (I03); their placement is E.</li><li>Orange panels: M as a feature (I01); placing them in the atrium is E.</li><li>Clock and bubble-cap column: M as features (CAMPUSDB lists the Atrium Clock and a bubble-cap column display for the Henson Atrium); their positions and the column height are E.</li></ul> |
| **G140 Dow multimedia auditorium,** x′ 33.6–53.2, y′ 31–56 | <ul><li>Stage and screen at the SW end.</li><li>10 raked rows rising NE to the level-1 slab; **200 seats** in rows of 6 + 8 + 6.</li><li>Double-height volume to 7.05; wood side walls; carpet.</li><li>The interior sign is kept from the first pass.</li></ul> | Seat count M (T02/DOSSIER0: 200 seats). Location next to the crescent foyer, orientation and rake are **E**. |
| **Crescent (arc block)** | A single-storey foyer (4.4 m) with a terrazzo floor along the auditorium's NE side | **E** |
| **G124 / G125 classrooms,** x′ 17.2–33.4, y′ 17.2–31 | Two classrooms off the atrium | Room names M (CAMPUSDB); position **E** |
| **G014 Fox unit operations lab,** x′ 20.2–32.6, y′ 44–62 | <ul><li>A double-height (G + 1) high bay.</li><li>A steel mezzanine platform; vertical columns and vessels.</li></ul> | Name and 2004 date M (CAMPUSDB). Double height is the normal form of a ChE unit-operations lab. Position is **E**. |
| **Addition levels 1–3** | <ul><li>A central corridor at y′ 39.5–42.0, with labs and offices on both sides (cross walls at x′ 24.5 / 31.8 / 39.1 / 46.4).</li><li>Lab benches as linked duplicates.</li><li>The NE stair at x′ 50.0–53.0, y′ 52.0–57.3.</li></ul> | Programme M (CAMPUSDB: 1022/1033 computer labs, 1043 classroom, 2189/2190 labs, 3059/3062 conference rooms). Layout **E** |
| **N tip** | A single-storey service block with a service door | **E** |
| **Penthouses, plenum** | Closed volumes (louvres) | Exterior M (LIDAR, D07); no interior |

## 4. Room programme placement (all **E** unless noted)

| CAMPUSDB rooms | Placed in |
| --- | --- |
| G111 Mader fundamentals lab, G118 A–E | 1939 wings, G level (courtyard-side rooms) |
| G124, G125 classrooms | Addition G, off the atrium |
| G140 auditorium | Addition G, next to the crescent |
| G014 unit operations lab | Addition G (double height), NW part |
| Henson Atrium, Atrium Clock | Atrium (location M from D07) |
| 1060 main office suite | 1939 SW wing, level 1, near the portal axis |
| 1120–1196 faculty and graduate offices, 1142 conference | 1939 wings, level 1, office rows along the street facades |
| 1022, 1033 computer labs, 1043 classroom (2004 plaques) | Addition, level 1 |
| 2120–2166 offices, 2107 conference | 1939 wings, level 2 |
| 2189, 2190 labs (2010 plaques) | Addition, level 2 (bench labs) |
| 3059, 3062 A/B conference, 3149–3181 offices | Level 3 |
| B121, B137, B142 A–F | Basement (not modelled; section 2) |

## 5. Materials, ceilings and light

| Element | Model | Status |
| --- | --- | --- |
| Corridor walls | Light plaster, with a purple wainscot band to 1.0 m | Colour M (I02); height E |
| Atrium | Terrazzo floor, white display wall, orange hex panels, wood benches, glass balcony guards with steel caps | M as features (I01, I03); exact finishes E |
| Floors | VCT tile in the 1939 wings and on the addition's upper levels; terrazzo on the addition G level and in the atrium; carpet in the auditorium | E |
| Ceilings | 0.6 m grid acoustic tile, just above the window heads | E (I02 shows a suspended ceiling) |
| Lighting | Emissive 0.6 × 1.2 m ceiling panels on a 3.2–3.6 m grid, kept dim enough not to blow out through the glazing in daylight exterior renders | E |
| Glazing | Exterior glass is transparent with a Fresnel-weighted reflection, so interiors read faintly; interior balcony and atrium glazing is a clearer glass | Visual match to F01/F02 daylight reflections |

## 6. Known limits

- No public plan exists, so every room boundary, corridor line and stair position other than the SE stair is an estimate tied to the exterior rhythm.
- The B level is omitted (section 2).
- The 1939 attic space under the hips is closed by the roof plate at 14.55–14.75; its interior is not modelled.
- Furniture is limited to lab benches, auditorium seats and atrium benches, all as linked duplicates.
