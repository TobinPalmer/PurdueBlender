# Neil Armstrong Hall of Engineering: interior layout (r09+)

Scope: the interior that `modular/buildings/build_neil_armstrong_hall_interior.py` builds, called from
`build_neil_armstrong_hall_second_pass.py`. Each space below is marked **evidence** (seen in a public source listed in
`audit/neil_armstrong_hall/second_pass/reference_index.json`) or **estimate** (inferred from the exterior, the facade
rhythm or normal US academic practice). There are no room-by-room drawings, so most room lines are estimates.

Coordinates: asset local metres. x runs east along Stadium Ave, y runs north. The west wing uses its own frame (a, b)
from the brick S corner (`WL(a, b)` in the builder).

## Storeys

| Item | Value | Basis |
|---|---|---|
| Bar + SE wing slab tops | L1 0.05, L2 5.95, L3 11.95 | **evidence**: exterior window rows and the floor-line transoms (photos 2016_01/02, Kawneer north). **Estimate**: storey height 5.9-6.0 m |
| West wing | L1 double height to the W2 slab (top 8.25), glass top floor W3 at 11.95 | **evidence**: two-storey window units on the wing faces. **Estimate**: W2 level |
| Lower level, partial sub-basement | not modelled (see "Below grade" below) | **evidence**: Purdue News 2007, Purdue OEP, FRP structural description |
| Slabs | 0.25 m; undersides 5.70 / 8.00 / 11.70 behind the transoms | **estimate**; the window check confirms no slab or ceiling crosses glass |
| Ceilings | L1 4.2, L2 10.0, L3 15.9 (bar); lay-in grid with linear lamps | **evidence** for the finish: MDPI Sensors 2020 fig. 5 corridor photos (painted CMU, polished floor, lay-in ceiling, oak doors). **Estimate** for the heights |

## Below grade (not modelled: sp_render ground constraint)

Brief section 1.5: fully below-grade levels are documented here and not modelled, because the shared
`scripts/second_pass/sp_render.py` puts its ground plane at the asset's lowest point. The asset's lowest geometry is at
z -0.1 (base course and steps), so the official renders keep the ground at grade.

| Level | What is known | Depth | Evidence |
|---|---|---|---|
| Lower level (basement) | One full storey under the whole footprint, Purdue's level "B". The 2008 shelter-in-place plan and Sensors 2020 fig. 7 show: a corridor spine along the bar with rooms on both sides; the elevator core and stairs under the L1 core; restrooms; service rooms (electrical, mechanical, telecom); the SE wing rooms; and in the west wing the tiered lecture rooms **B061** (west part) and **B071** (north end). Hall **1010** also appears on that plan (south-centre of the wing), so its lowest rows probably start below grade | about 4.5-5.5 m below grade (**estimate**, one storey) | Purdue News 2007 ("four floors, including a lower level"); Purdue Office of Emergency Preparedness (four accessible levels: lower, grade, two upper); FRP structural description ("basement"); `purdue_ene_2008_shelter_plan_basement.jpg`; `mdpi_sensors2020_fig7_basement_plan.jpg`; corridor finishes in `mdpi_sensors2020_fig5_basement_corridors.jpg` |
| Partial sub-basement | Mechanical/service level under part of the footprint; extent unknown | unknown | FRP structural description ("partial sub-basement") |

The model keeps all of ARMS 1010 at and above L1 (rake top 1.88 m, stage at L1) because of the ground constraint. B061 and
B071 are not modelled; the L1 rooms above them are estimates. The stairs and lifts stop at L1 in the model; their
shafts are not carried below grade.

## Signature spaces

### South atrium (x -45.85 .. -22, y -12.5 .. -0.5), full height
- **Evidence** (purdue2007 atrium, Apollo-rig and dedication photos; Commons 2025 interior-with-capsule photo):
  - glazed lab wall on the north side, three storeys high, between white floor bands;
  - curved balcony at L2;
  - red sloped ceiling with white steel trusses under it;
  - suspended Apollo command-module replica: matte medium grey, blunt rounded base, "UNITED STATES" over a small flag on
    the cone, thin cables (Commons 2025);
  - grey vestibule inside the rear doors at the sunshade curtain wall;
  - polished mid-grey stone floor with strong reflections (Commons 2025; the 2007 photos show a lighter finish);
  - east wall of large cream stone-look panels, with groups of narrow vertical slots by the lab-wall corner (Commons 2025);
  - a glass guard along the lab wall at L1 over an opening to the lower level (Commons 2025). The lower level is not
    modelled (see Below grade), so neither are the opening and its guard.
- **Estimate**:
  - balcony curve (Bezier) and truss count/spacing (6 trusses at 4 m);
  - ceiling slope (16.1 m at the lab wall, falling 0.143 m per m toward the curtain wall);
  - capsule height (heat-shield rim at 7.6 m) and the cable rig (four cables from the hatch ring splaying up to the red
    ceiling; the photo shows thin cables but not where they end);
  - the spot-light cans on the truss chords, the panel module (1.5 x 1.2 m) and the slot sizes;
  - bench positions.
- First-pass objects re-used:
  - compass inlay (scaled 0.4);
  - command module, heat shield and docking probe, re-finished in grey (the first pass had a white cone over a gold base);
    a shallow dome under the heat shield gives the blunt rounded base;
  - the first-pass service module and engine nozzle stay hidden inside the capsule, as they were in r8 (the photo shows
    the command module alone);
  - four cables, re-rigged from the hatch ring to the ceiling (in r8 they hung beside the cone and ended in mid-air);
  - the four RCS blocks, which floated about 1 m off the cone in r8, now serve as the spot-light cans on the truss
    chords, with the four first-pass spacecraft spot lights in them, aimed at the capsule;
  - lounge group 1.

### NW entrance lobby + Hall of Heroes (x < -58, y 3 .. 13.6), three-storey void behind the glazed west end
- **Evidence**:
  - lobby void and gallery seen through the NW glass (2016_01/03 photos);
  - astronaut display cases (Commons 2013 lunar-sample display);
  - entrance location on the MDPI fig. 4 / ResearchGate fig. 4b plan.
- **Estimate**: feature-stair position and run (2 flights of 17 risers), gallery depth, void guards.
- First-pass objects re-used:
  - L2/L3 balconies, re-fitted as the gallery along the north glass;
  - honor wall, Hall of Heroes floor, 4 display clusters, 4 study-table clusters (lobby L1 and atrium balcony L2), lounge group 0.

### ARMS 1010 lecture hall (west wing L1)
- **Evidence**: the room exists, and the first pass modelled it.
- **Estimate**:
  - location in the west wing, between a lounge strip on the SE face and corridor A at b 19.5-22.5;
  - size (a 5.9-26.1, b 3.35-19.5).
- **Fix**: the first-pass hall was moved in as one rigid group, and its seating was re-ordered so the rake rises away from the stage. The first pass had its highest riser at the stage.
- **Added**: side-aisle steps, a rear cross aisle and a ceiling at 7.4 m.

### High-bay studio (x 8 .. 30, y -12.25 .. 1.3, L1 + L2 double height)
- **Evidence**: loading dock on the courtyard side at x 16-21 (user review; exterior overhead door with a 1.0 m sill).
- **Estimate**:
  - a high bay behind the dock;
  - painted CMU walls;
  - observation glass from the L2 corridor;
  - studio benches;
  - steel joists;
  - dock platform at truck-bed height.
- First-pass objects re-used:
  - 5 x 2 high-bay luminaires and their lights, re-hung under the L3 slab;
  - the r8 stair flight, landing and rail. The first pass modelled the flight flat at mid-height; it is now sheared into a stair up to a 2.75 m inspection platform.

## Bar storeys (x -48 .. 64)

| Zone | Layout | Basis |
|---|---|---|
| North offices west of the core | 3.67 m offices between y 11.8 and the north wall, doors on corridor COR_W (y 9.0-11.8) | **estimate**: the office module follows the north window pitch |
| Labs between COR_W and the atrium | 4 labs, x -48 .. -12, glazed to the atrium | **evidence**: glazed lab wall (atrium photos). **Estimate**: lab widths |
| Core (x -12 .. -2.5) | restrooms (tile), egress stair CST, two elevators (stainless doors) | **estimate**: core position near the plan's centre line (fig. 4b shows a core; size estimated) |
| South rooms west of the high bay | labs/classrooms y -12.25 .. -4.6, doors on the south corridor | **estimate** |
| East of the core | corridor COR_E (y 1.3-4.1); north rooms (labs, classrooms, offices); east stair EST in the north band; south rooms and the ESX corridor (x 46.6-49.2) to the SE wing | **estimate**: corridor pattern after fig. 7 (basement plan) and the ENE 2008 shelter plan |
| L3 | same north band; south band of labs and offices, x -22 .. 64 (no high bay) | **estimate** |
| East entrance lobby (x > 64) | full-height lobby with lounge seating; south wall opens to the SE corridor (3.5 m) and has a door to the SE corner room | **evidence**: east entrance (Street View, webcam). **Estimate**: interior |

## West wing

| Level | Layout | Basis |
|---|---|---|
| L1 | ARMS 1010; lounge strip with sofas and lockers; feature stair 1 in the double-height stair hall behind the SW entrance window; WH2 classroom; restrooms; study room by the NW window | **estimate**, except the SW side entrance (evidence: DD_24, user review) |
| W2 (8.25) | two room bands with corridor A; rooms round the stair hall; glazed overlook into the lobby part; feature stair 2 up to W3 | **estimate** |
| W3 (11.95) | open office under a lay-in ceiling, guards round the stair opening | **evidence**: glass top floor (exterior). **Estimate**: use |

## SE wing (L1, L2; glass top floor W3)

- **Evidence**: wedge outline (ResearchGate fig. 4b plan, LiDAR roof edges); exterior window pitch about 3.7 m on both faces.
- **Estimate**:
  - one room band along each exterior face, with cross walls on the window piers;
  - the SW corridor (v 5.25-7.45 from the SW face) lines up with the ESX corridor;
  - the SE corridor (6.75-8.95 from the SE face) opens into the east lobby;
  - the inner triangle holds the enclosed egress stair up to W3 and two store rooms.
- The stair opening `SE_STAIR_HOLE` (x 54.0-60.28, y -17.6 .. -14.4) is shared with the exterior builder's roof and top-floor openings. It moved 1.5 m east in r09, so the stair lobby clears the SE corridor.

## Finishes and lighting

- **Evidence** (MDPI fig. 5; atrium photos):
  - painted CMU in corridors and cores;
  - polished concrete corridors;
  - polished grey stone in the atrium (Commons 2025), terrazzo in the lobbies;
  - lay-in ceilings with linear lamps;
  - oak doors with vision panels;
  - white panels and steel in the atrium.
- **Estimate**:
  - carpet in offices and on W2/W3;
  - blinds: closed along the ARMS 1010 lounge strip, part-lowered on about 40% of the bar's top-row windows;
  - area fill lights (atrium 3, NW lobby 2, high bay 1).

## Checks built into the module
- `window_check()` samples 0.6 m inside every glazed opening and reports any slab or ceiling crossing it. The result is
  in the build log (`ARMS_INT window check`).
- Furniture is placed only where its footprint plus a margin lies inside the room. Stair openings are excluded.
- Every first-pass object is kept and re-placed from its stored r8 world matrix (custom property `sp_r8_world`), so a re-run gives the same result.
