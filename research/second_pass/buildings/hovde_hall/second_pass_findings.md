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

## Split-research evidence additions and Request 7–8 calibrations (2026-12-07)

These findings supersede the earlier estimates on the SE/NW end faces, the SW rear central projection/pediment, and the SW rear wings (including an explicit correction to our `d902de48` note on the rear projection flank material after unmasking the colour `2019` Street View capture and fitting 3D camera/LiDAR projections).

### SE and NW end faces: 6 bays, CAD pilaster coordinates, twin G doors, lantern, and brick-bay trim (`purdue_footprint.json`, `earchives:pbuildings/405`, `374`, `388`, `604`, `commons:77510`, `dossier:streetview_northwest_rear_oblique_2009`)

Elevated SSE obliques taken before tree growth (`pbuildings/374` 1940 ivy-free, `pbuildings/405` 1940s, and Public Domain `commons:77510`), cross-checked against `pbuildings/604` (NW end, 1960s), `2009` NW Street View, and the `145`-vertex CAD footprint ring (`purdue_footprint.json`), confirm that both short end faces (`SE` at `u = -15.565`, `NW` at `u = 54.51`; width `20.94 m`, `v = -10.90 .. +10.04`, symmetric about `v = -0.40`) have **identical six-bay compositions**:

- **Measured horizontal layout from `purdue_footprint.json` (`+/- 0.03 m` CAD vertices, verified on `pbuildings/405` and `604`):**
  - **Central limestone frontispiece (`v = -6.50 .. +5.69`, `12.19 m` wide, ashlar face `+0.05 m` proud of brick):** **five colossal limestone pilasters (`0.76 m` wide, projecting `+0.15 m` proud of brick)** at centres **`v = -6.12, -3.26, -0.40 (centre), +2.46, +5.31`** (pitch **`2.86 m`**, clear bay width `2.10 m` between pilaster shafts), framing **four central bays (`Bays 2–5`)** at centres **`v = -4.69, -1.83, +1.03, +3.89`**.
  - **Outer red-brick corner zones (`v = -10.90 .. -6.50` SW side and `v = +5.69 .. +10.04` NE side, each `4.38 m` wide):** carry **one window column each** — **Bay 1** at **`v = -8.70`** and **Bay 6** at **`v = +7.86`** (`+/- 0.15 m`).
- **Upper-storey trim (`pbuildings/374`, `405`, `604`):**
  - **Central `Bays 2–5` (in limestone):** all four `F01` windows carry **triangular stone pediment hoods** (`T, T, T, T`); between `F01` and `F02` are **four carved rectangular stone spandrel panels** (`z ~ 6.8–8.2 m`); at `F03` are four windows in red brick above the continuous `10.99–12.14 m` belt course, with **five pointed stone finials** on the belt course aligned over the five pilasters.
  - **Outer brick `Bays 1` and `6` (`F01` and `F02`):** windows (`1.42 m` wide, matching wing heights `4.21–6.57 m` and `8.48–10.55 m`) sit directly in red brick (**no stone side architrave and no pediment or flat cornice shelf**), with a **projecting limestone sill (`~0.15 m` high)** and a **flat brick jack-arch lintel carrying a central carved limestone keystone** at **both** `F01` (`keystone z ~ 6.57–6.95 m`) and `F02` (`console keystone z = 10.50–10.96 m` meeting the belt course, identical to the wing `F02` windows).
- **Ground storey (`G`, coursed limestone ashlar across full `20.94 m` width, `z = 0.0 .. 3.80 m` water table):**
  - **Bays 1, 2, 5, 6 (`v = -8.70, -4.69, +3.89, +7.86`):** rectangular `G` windows (`1.42 m` wide, `z ~ 0.45–2.54 m`).
  - **Twin `G` corridor entrance doors in Bays 3 and 4 (`centres v = -1.83` and `+1.03`, `purdue:oep_hovd_bep_2026` Ground Floor exit #2):** calibrated on `pbuildings/604` (`20.6 px/m` horizontal, `22.6 px/m` vertical), each doorway is **`1.42–1.45 m` wide × `2.52 m` tall (`z = 0.02 .. 2.54 m`, head aligned with adjacent `G` window heads)**, set in a **square-cut limestone ashlar reveal recessed `~0.25–0.35 m`** (estimated from shadow width in `405` and `604`).
  - **Central wall lantern (`v = -0.40` pier between the twin doors, `pbuildings/604`):** single dark bronze hexagonal/rectangular bracket lantern, **estimated size `~0.25 m` W × `0.30 m` D × `0.55 m` H**, mounted at **centre `z = 1.85 m` (`z ~ 1.58–2.13 m`, `+/- 0.15 m`)**.

### SW rear central projection, full-width cross-gable pediment, and Elliott Hall bridge (`2018 LiDAR`, `purdue_footprint.json`, `dossier:streetview_southeast_rear_oblique_2019`, `earchives:pbuildings/404`, `374`, `commons:77510`, `dossier:aerial_world_imagery`)

3D camera projection of the 2018 LiDAR point cloud (`in2018_29951885_12`) and GIS vertices onto both the unmasked colour `2019` Street View capture and `pbuildings/404` resolves the rear central projection (`u = 12.47 .. 26.34`, `13.87 m` wall width, symmetric about `u = 19.48`) completely:

- **Material correction (`Request 8b`, correcting `d902de48`):** unmasking the colour `2019` Street View capture (`RGB` scan across `x = 268..348` below `y = 187`, outside any UI overlay) proves the **entire 5-bay rear projection (`u = 12.47 .. 26.34`, `z = 0 .. 16.13 m`) is faced in pale Indiana limestone ashlar** — the 1-bay outer flanks are **limestone, NOT red brick** (in `pbuildings/404`, the brick bay on the left edge is recessed NW wing Bay 1 at `u = 28.24`). Dark red-brown brick infill occurs **only** inside the narrow recessed window margins and `F01–F02` spandrels (`z = 6.57–8.48 m`) between the **four colossal pilasters of the 3 central bays (`u ~ 16.5..22.4`)**, matching the pavilion frontispieces.
- **Stepped 5-bay plan from `purdue_footprint.json` (measured):**
  - **Outer 1-bay limestone flanks (`u = 12.47 .. 15.84` SE and `u = 23.00 .. 26.34` NW, outer ashlar face `v = -10.47 m`, `0.44 m` proud of `v = -10.03 m` brick wings):** each flank has solid limestone piers framing a `1.30 m`-wide, `0.11 m`-recessed (`v = -10.36 m`) vertical window slot (`centres u = 14.09` SE and `u = 24.72` NW) containing `F01` (`4.21–6.57 m`) and `F02` (`8.48–10.55 m`) windows with a flat dark/stone spandrel between them, **plain coursed limestone ashlar at `G` (no `G` window)**, and **blank limestone ashlar at `F03` (`12.14–14.45 m`, no `F03` window)**.
  - **Central 3-bay limestone bump (`u = 15.84 .. 23.00`, `7.16 m` wide, stepping out `0.50–0.60 m` to `v = -10.96 m` wall / `v = -11.07 m` pilasters):** **four colossal limestone pilasters (`~0.76 m` wide, centres `u ~ 16.25, 18.40, 20.56, 22.71`)** framing three central bays (`centres u = 17.32, 19.48, 21.64`).
- **Vertical heights on bump and flanks (`Request 7b, 7c`, measured from LiDAR ledges + calibrated `2019` SV / `404`, `+/- 0.12 m`):**
  - **Colossal pilasters:** `z = 3.80 .. 10.99 m` (shafts + capitals above water table).
  - **Main belt / entablature above colossal pilasters:** **`z = 10.99 .. 12.14 m`** (LiDAR horizontal ledge `12.14 m`), running continuously at one level across the brick wings, the 1-bay limestone flanks, and the 3-bay bump.
  - **`F02` windows and keystones:** window openings **`z = 8.48 .. 10.55 m`** (`1.42 m` wide), with carved stone console keystones **`z = 10.50 .. 10.99 m`** meeting the belt soffit.
  - **`F03` zone (`z = 12.14 .. 14.45 m`):** on the **3-bay bump**, **four short limestone piers (`z = 12.14 .. 14.45 m`, width `~0.76 m`)** aligned over the colossal pilasters frame **three rectangular `F03` attic windows (`z = 12.35 .. 13.95 m`, width `~1.42 m`)** in recessed dark surrounds; on the **1-bay flanks**, `z = 12.14 .. 14.45 m` is **solid windowless limestone ashlar**.
  - **Upper entablature and horizontal cornice (`both bump and 1-bay flanks`):** limestone architrave/frieze **`z = 14.45 .. 15.55 m`**, dentil band and projecting horizontal cornice **`z = 15.55 .. 16.13 m`** (**measured LiDAR horizontal cornice ledge `z = 16.12–16.15 m`** across `v = -11.04 .. -11.41`). Both 1-bay limestone flanks carry this **`z = 16.13 m` horizontal cornice** (`1.08 m` higher than the `15.05 m` brick wing cornice, matching `2019` SV and `pbuildings/404`), **not** the `15.05 m` wing cornice.
- **Full-width rear pediment, cross-gable termination, and oculus (`Request 7a, 7b`, reconciled from 2018 LiDAR + `2019` SV + `404` + `374` + `commons:77510`):**
  - **Reconciliation:** the rear limestone pediment and cross-gable roof span the **full 5-bay projection width** — wall `u = 12.47 .. 26.34` (`13.87 m`), cornice overhang **`u0 .. u1 = 12.10 .. 26.86` (`14.76 m`)** — **not** the 3-bay bump alone. In 2018 LiDAR (`v = -11.6 .. -10.0`), the roof slope descends continuously at one uniform pitch from ridge `u = 19.48` (`z = 19.50–19.60 m`) across `u = 15.84 / 23.00` (`z = 18.00 m`) all the way to the outer flank eaves at `u = 12.10 / 26.86` (`z = 16.40–16.55 m`, just above the `16.13 m` horizontal flank cornice). Over the central 3 bays (`u = 15.84 .. 23.00`), the tympanum and raking cornice **step `0.50 m` forward in `v`** with the bump (`LiDAR` overhang `v = -11.53 m` on `u = 16..23` vs `v = -11.21 m` on `u = 12.4..15.8, 23.0..26.4`), creating the small shadow break at `u = 23.00` that foreshortening in `pbuildings/404` previously disguised as a 3-bay pediment.
  - **Pediment numbers:** base `u0..u1 = 12.10 .. 26.86` (wall `12.47 .. 26.34`, central `0.50 m` forward step over `15.84 .. 23.00`); horizontal cornice base **`z = 16.13 m`** (raking eave top `16.40–16.55 m` at `u = 12.10 / 26.86`); raking cornice **apex `z = 19.50–19.60 m`** at `u = 19.48`; **rear acroterion top `z = 20.17–20.4 m`** (`LiDAR` point `20.17 m` at `u = 19.29, v = -10.50`); **rake angle `22.7 deg`** (`dz/du = 0.418`, measured LiDAR). Over `v = -10.0 .. -6.0`, the `22.7 deg` cross-gable slopes intersect the `15.05 -> 17.25 m` wing hip roofs along `u ~ 12.1 -> 14.0` and `26.9 -> 24.9`.
  - **Vertical oval oculus (`pbuildings/404` + `2019` SV, estimated `+/- 0.15 m`):** centred at **`u = 19.48, z = 17.40 m`** on the bump tympanum (`v = -10.96`); glazed oval opening **`~1.05 m` H × `0.75 m` W** (`z ~ 16.88 .. 17.93 m`), moulded limestone surround **`~1.35 m` H × `1.05 m` W**, with **four projecting radial stone keystones** (`N/S/E/W`, overall **`~1.55 m` H × `1.20 m` W**).
- **`F01` Elliott Hall pedestrian bridge and `G` storey under the bridge (`Request 7c, 8a`):**
  - **`F01` bridge (`pbuildings/404`, `aerial_world_imagery`, `2018 LiDAR`, `purdue:oep_hovd_bep_2026`):** an enclosed brick-and-glass-block pedestrian bridge connects Hovde's **`F01` (`z = 3.99 m` floor)** central cross-corridor (`directly opposite the NE portico entrance doors`, `BEP` First Floor exit #1) to Elliott Hall across **`u = 15.84 .. 23.00` (`7.16 m` exterior width, all 3 central bump bays at `v = -11.07`)**, with underside soffit at **`z ~ 3.70–3.80 m`**, roof deck at **`z = 7.12 m`**, and side parapets/coping to **`z = 7.55 m`** (measured LiDAR, below `F02` sills `8.48 m`). The bridge structure (`v < -11.07`) lies outside Hovde's GIS ring (belongs to Elliott Hall). Inside the bridge enclosure, the exact doorway in Hovde's `F01` rear wall (`u = 19.48, v = -10.96`) is hidden from view (**estimate: centred corridor double door `~1.8–2.0 m` wide × `2.3–2.5 m` high, `u ~ 18.5..20.5, z = 3.99..6.4 m`**, matching the opposite `F01` portico door module; flanking `F01` bump bays `u = 17.32, 21.64` were covered when the bridge was built in 1939–40).
  - **Bump `G` storey under the bridge (`z = 0.0 .. 3.80 m`):** `purdue_footprint.json` records outer limestone corner piers at `u = 15.94..16.15` and `22.80..23.00` (`v = -11.07`) with a `0.71 m` recess between them (`u = 16.15..22.80` at `v = -10.36`) inside the dark ground-level portal under the bridge. `purdue:oep_hovd_bep_2026` Ground Floor exits list **no** exit door at the rear central projection (only NE center doors, N/S hallway end doors, SW ADA ramp `HOVD7`, and SE Room 15 Staff Entrance); `pbuildings/404` confirms plain coursed limestone ashlar on the flanks/corner piers, while the shadowed `v = -10.36` wall behind the bridge piers is **unobservable in detail (plain limestone ashlar or obscured ground windows; no public/exit door)**.

### SW rear wings: SE vs NW stair-bay entrances, SE Bay 4 blank wall, and pavilion G storeys (`2018 LiDAR`, `purdue_footprint.json`, `2019` and `2009` Street View, `purdue:oep_hovd_bep_2026`, `earchives:debris/25666`)

- **SE rear-wing Bay 5 ("Staff Entrance" raised stoop and stairs, `Request 8c`):**
  - **Measured horizontal position (`purdue_footprint.json`):** projecting limestone door surround spans **`u = -2.86 .. -1.22` (`1.64 m` wide, projecting `0.20 m` to `v = -10.23 m`)**, with a **clear recessed doorway `u = -2.55 .. -1.52` (`1.03 m` wide, centre `u = -2.04 m`, `1.35 m` NW of the SE rear pavilion wall `u = -3.39`)**.
  - **Landing height, flight direction, cheek wall, and guard (`2018 LiDAR` + calibrated `2019` SV `9.7 px/m`):** LiDAR non-ground returns (`22` points) and `2019` Street View confirm a **single side flight rising SE toward the pavilion** from grade at **`u ~ +0.8 m` (`z = 0.0`)** (`u = +0.42` at `z = 0.49 m` -> `u = -0.02` at `z = 0.92 m` -> `u = -0.54` at `z = 1.26 m`, length `~2.3 m`, `~10–11` steps) onto a **flat landing against the pavilion corner (`u = -1.52 .. -3.39, v = -10.03 .. -11.75`, depth `~1.72 m`)** at **measured LiDAR `z = 1.64 m` (`1.58–1.71 m`; `2019` SV `1.60 m`, `+/- 0.10 m`; model's `1.99 m` half-landing is `~0.35 m` higher)**. Door head is at **`z = 4.00 m`** (stone lintel top **`z = 4.73 m`**, rising above the `2.65–3.80 m` water table); the stoop is retained by a **red-brick cheek wall (`v ~ -11.75 m`) capped with pale limestone coping** (sloped along the steps, horizontal on the landing) and a **dark metal pipe/picket guard railing (`top z ~ 2.55 m`)**.
- **NW rear-wing Bay 5 (`u = 40.56`, `Request 8c` — asymmetry confirmed):**
  - `2009` Street View (`dossier:streetview_rear_northwest_context_2009`) confirms the **upper dropped stair window (`z ~ 6.3–9.2 m`)** and normal `F03` window exist on NW rear-wing Bay 5, mirroring SE above `F01`.
  - **However, at `G`, the NW rear wing does NOT mirror the SE raised exterior entrance/stoop:** (1) `purdue_footprint.json` runs straight from `u = 26.34` to `u = 42.34` (`v = -10.04`) with **no** door surround; (2) `2018 LiDAR` across `u = 38.5 .. 43.0, v = -13.5 .. -9.8` hits bare ground (`cls = 2`, `z = 0.27–0.30 m`) with **zero** step or landing returns in `z = 0.5 .. 3.0 m`; and (3) `purdue:oep_hovd_bep_2026` lists **only** the SE Staff Entrance stairwell (`Rm 15 / 113–120 / 210 / 319`) as an exterior stairwell exit. (What opening, if any, sits at `G` in NW Bay 5 behind the trees is obscured in `2009` SV — estimate either blank brick or a standard `G` window, with no exterior stoop.)
- **SE rear-wing Bay 4 (`u = 1.48`):** confirmed genuinely **blank brick at `F01` and windowless at `G`** in `pbuildings/414` (1938–39), `pbuildings/374` (1940), and `2019` Street View (interior single elevator + `G`/`F01` accessible restroom core beside `HOVD7`). NW rear-wing Bays 1–2 (`u = 28.24, 31.32`) have standard windows at all four levels (`pbuildings/404`); NW Bay 4 (`u = 37.48`) has normal `F02`/`F03` windows (`2009` SV) and obscured `G`/`F01`.
- **Pavilion ground storeys (`NE` front vs `SE` rear vs `NW` rear, `Request 7e`):**
  - **NE front pavilions (`earchives:debris/25666`, spring 1937 shrub-free):** limestone `G` storey with **three windows and no doors**.
  - **SE rear pavilion (`2019` SV, `gis:bldg_accessible_entry_hovd7`):** limestone `G` storey with **two flanking windows and a central accessible doorway (`HOVD7`, `u = -8.49, v = -11.06`)**.
  - **NW rear pavilion (`u = 42.34 .. 54.50, v = -10.90`, `Request 7e`):** `G` is obscured by dense trees in `2009` Street View (no direct photo exists), so it is an **estimate**, but both `purdue:oep_hovd_bep_2026` (Ground Floor exit list) and `gis:BldgAccessibleEntry_view` record **no exit or accessible door** on the NW rear pavilion — strongly supporting **three `G` windows and no door** (matching the NE front pavilions).
