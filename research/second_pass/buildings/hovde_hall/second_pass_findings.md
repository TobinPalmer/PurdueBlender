# Hovde Hall second pass (Rossen, 2026-12-07): measured and estimated findings

Working notes behind the second-pass builder. "Measured" means derived numerically from GIS, LiDAR or a calibrated photo; "estimated" means read by eye from photos, with the stated uncertainty. Sources are listed in `audit/hovde_hall/second_pass/reference_index.json`.

## Frames

- Local frame (manifest): metres, +X east, +Y north, origin at placement (-49.8027, 78.2442) in campus XY.
  X = (lon + 86.9137) * 111412.84 * cos(40.4274 deg) + 49.8027 ; Y = (lat - 40.4274) * 111040 - 78.2442.
- Building frame used by the builder: long axis bears 320.7 deg (39.3 deg west of north).
  - U (along the long axis, toward NW) = (-0.6334, 0.7738); V (across, toward the NE front) = (0.7738, 0.6334).
  - u = (x, y) . U ; v = (x, y) . V ; local (x, y) = u * U + v * V.
- Faces: NE = main front (Purdue Mall, portico); SW = rear (toward Elliott Hall of Music); SE end; NW end.

## GIS footprint (Purdue GIS FID 618, EPSG:4326 ring, 145 vertices) in (u, v), measured

Area 1463.7 m^2. Symmetric about u = 19.48 (portico axis).

| Element | u range (m) | v (m) |
| --- | --- | --- |
| SE end wall | u = -15.56 | |
| NW end wall | u = 54.51 | |
| Front SE pavilion | -15.56 .. -3.38 (12.18 wide) | 10.04 (projects 0.86 beyond the wings) |
| Front recessed wing (SE) | -3.38 .. 12.16 | 9.18 |
| Portico block | 12.16 .. 26.80 (14.64 wide) | 13.60 (4.42 beyond the wings) |
| Front recessed wing (NW) | 26.80 .. 42.35 | 9.18 |
| Front NW pavilion | 42.35 .. 54.52 | 10.04 |
| Rear pavilions | -15.56 .. ~-3.4 and ~42.4 .. 54.51 | -10.90 (local bumps to -11.06 near u -4.98 and 43.93) |
| Rear central wall | between the pavilions | -10.03 |
| Rear central projection | 12.47 .. 26.34 | -10.47, centre bump 15.84 .. 23.0 to about -11.07 |

Depth 19.22 m at the recessed wings and 20.94 m at the pavilions; length 70.07 m.

## LiDAR (Indiana 2018 tile in2018_29951885_12, NAVD88, ftUS converted to m), measured

- Ground median 189.72 m. Grade is flat on all four sides (+/- 0.05 m): no walkout, so the GIS basement (B = -10 ft) is fully below grade.
- Eave / top of cornice about 15.0-15.1 m above grade, matching GIS roof level R = 49 ft (14.94 m). Roof edge returns sit roughly 0.3-1 m outside the wall line (cornice overhang).
- Wings and pavilions: tile hip slopes of about 30 deg rise from the eave (15.0 m) to a flat membrane deck at 17.2-17.4 m, roughly 4-4.5 m inboard of the walls. Deck spans v about -7 .. +6.5 and u about -12 .. 52. Both ends are hipped.
- Rooftop units about 1 m tall (to about 18.3 m) at u about -5, 10, 40, 45 and v -4 .. -1.
- Central cross gable along v, from the rear wall (v about -12) to the front pediment (v about 15). Ridge about 19.5 m at u about 19.5; width about 16 m (u 11.5 .. 27.5); pitch about 20 deg.
  - About 20.2 m point at the front apex (v 13-14): the acroterion.
  - About 20.2 m point at v -11 .. -10: a rear acroterion, so the rear end of the cross roof is a pedimented gable, not a hip.
- Connector to Elliott: about 7.5 m tall, u about 13-23 from v -11 to -24, widening to u 3-37 at v -24 .. -30. It lies outside Hovde's GIS footprint and belongs with Elliott Hall (not modelled in Hovde except as noted in the change log).

## GIS levels (attributes), measured as recorded

B -10 ft (-3.05 m), G 0, F01 13.075 ft (3.99 m), F02 26.15 ft (7.97 m), F03 39.9 ft (12.16 m), R 49 ft (14.94 m). NUM_LEVELS 5.

## Photo-derived elevations

### SW rear, SE pavilion (2019 Street View, dossier capture; camera local (-14.3, -44.8), uv (-25.7, -39.4), heading 29.33 deg, f about 469 px at 1280x720; scale checked against the 14.8 m eave), estimated

- Limestone frontispiece of four pilasters (about 0.8 m wide) at s about 2.15, 4.88, 7.65, 10.45 m from the south corner (spacing about 2.77 m), spanning floors 1-2 from the base course to the belt course.
- Three window bays at s about 3.5, 6.3, 8.9 m, with windowless brick margins of about 1.6 m at each side.
- Ground floor of the pavilion faced in limestone, two windows and a centre door.
- Third floor: three windows in brick above the wide belt course; small pointed ornaments on the belt course above each pilaster. Limestone frieze and cornice with antefix-like knobs along the eave.
- Approximate heights (+/- 0.3 m): ground-floor window 0.3-2.45; base course 2.65-3.25; 1st-floor window 3.9-6.2; 2nd-floor window 7.6-10.2; belt course 10.6-11.3; 3rd-floor window 11.7-13.3; top of cornice about 14.85.

### SW rear, centre (same photo), estimated

- Brick, four storeys of windows. Third floor: five windows above the wide stone belt. Second floor: four windows plus an offset stair-landing window. First and ground floors: three windows each.
- Rear ground-level door with a stone surround and a few steps, close to the pavilion.
- Rear central projection: limestone with tall pilasters, three visible window rows and the rear pediment above. The connector attaches lower down.

### NE front (Herzog 2016 01/02 and fountain photos), estimated

- Portico: six colossal smooth Corinthian columns (diameter about 1.0 m, centre spacing about 2.5 m, about 10.1 m tall) on plinths at the portico floor (about F01, 3.99 m). Square antae behind the end columns. Entablature about 1.65 m (fasciated architrave, plain frieze, dentil cornice). Pediment about 3.7 m tall with a dentilled raking cornice and a plain jointed tympanum; anthemion acroterion about 1.1 m.
- Portico back wall: limestone ashlar, five bays. Third floor: five near-square two-light windows. Second floor: five tall windows with a transom. First floor: double doors with diamond-lattice transoms in bays C2-C4 (the centre door has an ornamental panel and hood); windows in C1 and C5.
- Grand stair: about three flights from the plaza up to F01, two central handrails, pale outer picket balustrades, cheek pedestals with lanterns.
- Plaza: four limestone pedestals with acorn/dome finials at the walk entrance; low limestone walls (site, not modelled).
- Wings: brick with a limestone base course; window bays about 3.1-3.5 m apart. Ground-floor windows near grade. First-floor windows: the bay next to the portico carries a stone triangular pediment hood. Second-floor windows tall two-light with transom. Wide limestone belt course between floors 2 and 3; short two-light third-floor windows. Limestone frieze and cornice with small knobs along the eave; red barrel clay-tile hip roof.

### NE front recessed wings, calibrated on Herzog 2016 02 (Commons, 3840 px), measured from the photo

Scale about 86.7 px/m at the wing plane (portico junctions at x 1290 and 2560 = 14.64 m GIS width; level camera with corrected verticals, on the portico axis). Heights are referenced to the cornice top = 15.05 m (LiDAR eave); +/- 0.10 m.

- **Five bays per wing**, pitch about 3.08 m. Bay centres (u): SE wing 10.72, 7.64, 4.56, 1.48, -1.60; NW wing (mirror about u 19.48) 28.24, 31.32, 34.40, 37.48, 40.56. Brick margin about 1.44 m at the portico and about 1.78 m at the pavilion.

| Element | Height above grade (m) |
| --- | --- |
| Antefix blocks on the cornice (pitch about 1.5 m, about 0.25 m tall) | to about 15.28 |
| Cornice (moulded, projecting) | 14.67 - 15.05 |
| Dentil band | 14.42 - 14.67 |
| Plain limestone frieze | 14.01 - 14.42 |
| Brick soldier course | 13.67 - 13.87 |
| 3rd-floor windows (two-light casement, 1.42 m wide) | 12.14 - 13.61 |
| Belt course: sill course 11.94-12.14, moulding to 11.71, plain band to 10.99 | 10.99 - 12.14 |
| Carved console keystone over each 2nd-floor window | about 10.50 - 10.96 |
| 2nd-floor windows (two-light with transom, 1.42 m wide) | 8.48 - 10.55 |
| 1st-floor windows (1.42 m wide; transom about 0.9 m; lower sash with centre mullion) | 4.21 - 6.57 |
| Limestone water table band | 2.65 - 3.80 |
| Ground-floor windows in brick | head about 2.54; sill about 0.3-0.5 (hedge hides it) |

- Portico floor (door thresholds) is about the top of the water table, 3.8 m.

### Historic and 2005 photos (Purdue e-Archives, pbuildings collection; analysis only, see reference_index.json for rights), estimated

- **All five 1st-floor windows of each front wing have stone architrave surrounds and pediment hoods, alternating triangular and segmental.** Counting outward from the portico: triangular, segmental, triangular, segmental, triangular (2005 Umberger photo pbuildings 1123/2741 for the NW wing; 1937-40s photos 601 and 603 for the SE wing; 1977 photo 608 shows a triangular hood beside a segmental one). Herzog 2016 02 shows the triangular hood of the bay next to the portico; trees hide the others.
- **Front pavilions** (598, 605, 610, 2253; few trees in the 1940s-50s): limestone frontispiece of four pilasters spanning floors 1-2 with three window bays, brick margins, F03 windows above the belt course; same design as the rear pavilions seen in the 2019 Street View capture. Ground floor hidden by shrubs; modelled like the rear (limestone ground storey).
- **Portico side faces** (601, about 1937-40): each side face of the portico block carries two windows per floor at F01, F02 and F03 and a ground-level opening under the stair. The loggia behind the six columns is therefore shallow, framed by solid side blocks that end in antae behind the end columns.
- **NW end face** (604, 1960s, camera NW of the building looking SE with Elliott Hall behind on the right): five window bays per floor; F01-F02 in limestone between pilasters with carved spandrel panels between the F01 and F02 windows; limestone ground storey; F03 windows in brick above the belt course with the small pointed ornaments over the pilasters. 2009 Street View captures (NW rear oblique) agree at low resolution. The SE end face (2017 Street View SE oblique) shows the same treatment where the tree allows. Bay positions on the end faces are estimated (equal spacing).
- **Roof, 1940s** (598, 605): pavilion and wing hips at one eave height; the central portion behind the portico rises to a higher flat-topped deck, with a long low monitor (skylight or penthouse, about 11 m wide and about 1 m tall) above the pediment. The 2018 LiDAR shows the modern state instead (hip slopes to a flat deck, rooftop units, cross gable with rear pediment), which the model follows.
- pbuildings 609 ("back of Hovde Hall") shows an Italianate building with round-arched windows and a bracketed cornice; it does not match Hovde (1937) and is excluded as mis-catalogued.
- 1455-1458 (colour slides, 1970s-80s, taken from a tall building to the NE) show the red tile hip roofs and the light central deck from above.

## Second-pass calibration updates (2026-12-07, later in the day)

These supersede the earlier numbers above where they differ.

- **Portico width (measured, Herzog 02):** the limestone face of the portico block is 13.6 m wide (u 12.68 .. 26.28); the GIS 14.64 m is the outline of the cornice. Six columns at u 13.19, 15.59, 18.14, 20.82, 23.37, 25.77 on 1.2 m plinths (z 3.68-3.99), centre line v 13.05; shafts 4.45-13.05 (diameter 0.92 tapering to 0.78), Corinthian capitals to 14.15.
- **Central block heights (measured, Herzog 02 + LiDAR):** architrave 14.15-14.95, frieze 14.95-15.75, dentils 15.75-16.05, cornice 16.05-16.67; the portico entablature therefore rises 1.6 m above the wing cornice (15.05). Pediment rake about 21 deg, apex about 19.55, acroterion top about 20.6 (LiDAR 20.2 point plus the photo).
- **Roof (LiDAR + ortho):** tile hips from the eave line (15.05) up to two separate flat decks at 17.3 (one per half), divided by the red-tile cross gable over the central block (eaves 16.67 at u 12.1 / 26.86, ridge 19.5, from the rear pediment at v -10.87 to the front pediment at v 13.95).
- **Rear stair window (2019 capture, re-measured):** the bay-5 rear window is about 1.0 m wide at z 6.3-9.2 (not 8.9-10.9), i.e. between the two half-landings of a dog-leg stair (see `interior_layout.md`). Bay 5 at G is a door with a stone surround; F01 of bay 5 is blank.
- **Pavilion spandrels:** on the front and rear pavilions the walls between the F01 and F02 windows are brick inside the limestone pilaster frame; carved spandrel panels occur only on the end faces (604).
- **End faces (604, estimated — superseded below by 405/374/604 calibration):** five bays at v -8.806, -4.618, -0.43, 3.758, 7.946 between six limestone pilasters at v -10.90, -6.712, -2.524, 1.664, 5.852, 10.04; limestone ground storey with five windows; F01-F02 limestone with carved spandrel panels (about 6.8-8.2); F03 in brick with finials.
- **Portico side faces (601, estimated):** each side face carries, per floor F01-F03, one glazed window near the wing (centre v about 10.05) and one unglazed opening into the loggia (centre v about 11.8, with a low railing at F01), plus a ground-level door near the wing. This fixes the loggia back wall at about v 11.2 (outer face), i.e. a loggia about 1.25 m deep behind the plinth line, consistent with the column shadows in 603.
- **Grand stair (Herzog 02, 2013 capture, 603):** top landing 3.68 (v 12.45-15.0); three flights of 8 risers (0.153) with landings at 2.456 and 1.232; cheek walls 0.6 m with pedestals; white picket railings; two pipe handrails at u 18.13 and 20.83. Historic lanterns on the cheek pedestals (603) are absent in 2016 (Herzog 02) and are not modelled.
- **Interior photographs (e-Archives, analysis only):** pada 197 (Trustees' Room, 1954), puhistphot 515 (president's office, about 1948), 278 (Elliott's office, 1940), 291/292 (office door and casing, 1944). Details in `interior_layout.md`.

## Split-research evidence additions (2026-12-07, after r01 handover)

These findings supersede the earlier estimates on the SE/NW end faces, the SW rear central projection, and the SW rear wings.

### SE and NW end faces: 6 bays (4 central in a 5-pilaster limestone frontispiece + 2 outer brick bays) and twin G entrance doors (`earchives:pbuildings/405`, `pbuildings/374`, `pbuildings/388`, `pbuildings/604`, `commons:77510`, `dossier:streetview_northwest_rear_oblique_2009`), measured from `pbuildings/405`

Elevated SSE obliques taken before tree growth (`pbuildings/374` 1940 ivy-free, `pbuildings/405` 1940s, and Public Domain postcard `commons:77510`), cross-checked against `pbuildings/604` (NW end, 1960s) and the 2009 NW Street View captures, show that both short end faces (`SE` at `u = -15.56`, `NW` at `u = 54.51`; width `20.94 m`, `v = -10.90 .. +10.04`, symmetric about `v = -0.43`) have **identical six-bay compositions** rather than five bays in full-width limestone:

- **Horizontal layout across `v = -10.90 .. +10.04` (calibrated from near-orthographic `pbuildings/405`, `+/- 0.15 m`, matching a `3.05 m = 10.0 ft` central structural module):**
  - **Outer red-brick corner zones (`v = -10.90 .. -6.44` SW side and `v = +5.58 .. +10.04` NE side, each `4.46 m` wide):** carry **one window column each** — **Bay 1** at `v = -8.72` and **Bay 6** at `v = +7.86`. At `F01` and `F02`, Bays 1 and 6 sit in red brick with flat stone architraves/keystones (**no pediment hoods**); at `F03`, in red brick above the continuous limestone belt course. (In `pbuildings/604`, thick ivy on the left/NE corner obscured Bay 1, causing the earlier 5-bay count; `2009` Street View and `pbuildings/374`/`405` expose all six bays clearly.)
  - **Central limestone frontispiece (`v = -6.44 .. +5.58`, `12.02 m` wide):** **five colossal limestone pilasters (`Pilasters 1–5`)** spanning `F01–F02` at `v = -6.44, -3.48, -0.43 (centre), +2.62, +5.58` (pitch `3.05 m`), framing **four limestone-surrounded bays (`Bays 2–5`)** at `v = -5.00, -1.94, +1.08, +4.14`.
  - **F01 hoods and spandrels in Bays 2–5:** all four central `F01` windows carry **triangular stone pediment hoods** (`T, T, T, T`); between `F01` and `F02` are **four carved rectangular stone spandrel panels**; above the belt course at `F03` are four windows in red brick, with **five small pointed stone finials** on the belt course aligned over the five pilasters.
  - **Ground storey (`G`, limestone ashlar across the full `20.94 m` width):** **Bays 1, 2, 5, and 6 are rectangular ground windows**; **Bays 3 and 4 (`v = -1.94` and `+1.08`, aligned with the central corridor) are twin recessed ground-level entrance doorways** extending to sidewalk grade (`pbuildings/405`, `374`, `388`, `604`, and BEP Ground Floor exit #2: *"Doors at both the north and south ends of the main hallway"*). A **single dark bronze wall lantern** hangs on the central limestone pier (`v = -0.43`) between the two doorways.

### SW rear central projection and pediment (`earchives:pbuildings/404`, `pbuildings/374`, `pbuildings/414`, `dossier:streetview_southeast_rear_oblique_2019`), estimated from close-up photo + GIS

`pbuildings/404` is a sharp ground-level photograph taken in the rear service drive NW of the Elliott Hall bridge looking SE directly across Hovde's SW rear central projection. Together with `2019` Street View (from SE) and the GIS footprint ring, it resolves the exact two-step rear central massing:

- **Outer 1-bay flanks (`u = 12.47 .. 15.84` SE and `u = 23.00 .. 26.34` NW, at `v = -10.47 m`):** limestone ashlar ground storey (`G`) with 1 window; **red-brick upper wall (`F01, F02, F03`)** with 1 window column (`F01` and `F02` have flat stone lintels/keystones, no hood), carrying the standard wing belt course (`10.99–12.14 m`) and horizontal wing cornice (`15.05 m`), returning `0.44 m` back to the recessed rear wings (`v = -10.03 m`).
- **Projecting 3-bay central frontispiece (`u = 15.84 .. 23.00`, `7.16 m` wide, stepping out `0.60 m` to `v = -11.07 m`):**
  - `G`: limestone ashlar base beneath the bridge (openings/service doors under the walkway).
  - `F01–F02`: **four colossal limestone pilasters** (`u ~ 16.2, 18.4, 20.6, 22.8`) rising to a limestone entablature/belt course, with **red-brick recessed bays** between the pilasters (`F02` has three tall windows with stone keystones meeting the entablature; at `F01`, the enclosed brick-and-glass-block Elliott Hall bridge attaches across all three central bays up to `z ~ 7.5 m`, directly opposite the NE portico entrance doors per `purdue:oep_hovd_bep_2026`).
  - `F03` and **rear pediment**: above the `F02` entablature, **four short limestone pilasters/piers** aligned over the main pilasters frame **three near-square `F03` windows** in dark brick fields, supporting a **3-bay triangular limestone pediment (`u ~ 15.84 .. 23.00`, not the full 14.6 m width)** with a **vertical oval/elliptical oculus framed by four radial stone keystones** in the centre of the tympanum and a carved stone **acroterion** at the apex (`pbuildings/404`).

### SW rear wings: Bay 5 stair windows and SE Bay 4 blank wall (`earchives:pbuildings/404`, `374`, `414`, `2009` and `2019` Street View, `gis:bldg_accessible_entry_hovd7`)

- **Bay 5 stair windows (`u = -1.60` SE and `u = 40.56` NW, outermost rear-wing bay next to each rear pavilion):** confirmed on **both** the SE rear wing (`pbuildings/414` 1938–39, `pbuildings/374` 1940, `2019` Street View) and the NW rear wing (`dossier:streetview_rear_northwest_context_2009`) at `z ~ 6.3–9.2 m` between `F01` and `F02`, with a normal `F03` window above, blank `F01`, and the stone-framed Staff Entrance door at `G` (confirmed for SE; NW obscured at `G` by trees/cars).
- **SE rear-wing Bay 4 (`u = 1.48`):** confirmed genuinely **blank brick at `F01` and windowless at `G`** (small vent only, with normal `F02` and `F03` windows) in both **1938–1940 archival photos (`pbuildings/414`, `pbuildings/374`)** and **2019 Street View**. This is original 1937 construction corresponding to the interior elevator/restroom stack beside the SW accessible entrance (`gis:bldg_accessible_entry_hovd7` FID 161 at `lon -86.9143247, lat 40.4279824` = local `XY (-3.18, -13.57)`, building `UV (-8.49, -11.06)`, matching the SE rear pavilion ground doorway; `convocations.purdue.edu/accessibility/`).
- **NW rear-wing Bays 1–2 (`u = 28.24, 31.32`):** confirmed in `pbuildings/404` to have standard windows at all four levels (`G, F01, F02, F03`). NW rear-wing Bay 4 (`u = 37.48`) shows normal `F02` and `F03` windows in `2009` Street View; its `F01`/`G` levels lie in deep tree shadow in `2009` Street View (`pbuildings/414` steelwork partially overlaps that bay, though Hovde has only one elevator per `purdue:oep_hovd_bep_2026`).
- **NE front pavilion ground storeys (`earchives:debris/25666`, 1938 Debris, spring 1937 photo before shrub growth):** confirms both NE front pavilions have a **limestone ashlar ground storey (`G`) with three rectangular windows** (no doors on the front pavilions, unlike the SE rear pavilion's central `G` doorway).
