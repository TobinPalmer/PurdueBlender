# University Church (`massing_university_church_84b2a1b`) — Second-Pass Discrepancy Checklist

Status key: **resolved** (evidence decides), **interpretation** (reasoned architectural choice), **estimate** (system-consistent fill where occluded), **open** (unverified).

All coordinates below use the **manifest-local metre frame** (`+X` east, `+Y` north, `+Z` up, origin at `placement_origin_xy_m = [323.89398193359375, -140.80984497070312]`, `z = 0.00 m` at South/West sidewalk grade `187.75 m NAVD88`). Source IDs match `audit/massing_university_church_84b2a1b/second_pass/reference_index.json`.

---

## D1. 90-degree cardinal rotation & wrong-wing placement in first-pass asset (`preview.png`, `preview_east.png`): resolved
- **Baseline defect:** `build_massing_university_church_84b2a1b.py` placed the 4-column portico facing **East (`+X`)** on the East Wing (`x_local = +23.3 m`), ran a small E–W gable behind it, and placed the bell tower near `(x_local = +4.4, y_local = +8.2)`.
- **Evidence (`IND-ORT-2023`, `ESRI-Z20`, `COMMONS-PAN-2013` GPS `40.425695, -86.909767`, `PINOLA-2023` showing Union Club Hotel across N. Grant St at far left, `OEP-UC-2026`):**
  - The monumental 4-column portico is at **`V14–V17` (`x_local = -24.87..-12.77 m, y_local = -21.29 m`)**, facing **due SOUTH (`-Y`)** onto W. North Street opposite Grant Street Parking Garage.
  - The **1959 Sanctuary Nave (`UC 114`)** is the **West Wing (`V18–V19..V00–V04`, `x_local = -27.37..-10.67 m, y_local = -17.43..+18.93 m`)** with a **N–S gable ridge at `x_local = -19.01 m`**.
  - The **Bell Tower & Spire** sit at the NE junction of the Nave and North Connector (`center x_local = -8.73 m, y_local = +10.54 m`).
  - The **North Connector / Cloister Wing** runs **E–W** (`x_local = -10.73..+9.58 m, y_local = +2.64..+15.68 m`).
  - The **1939 Westminster Building** is the **East Wing** (`V07–V11`, `x_local = +9.12..+23.20 m, y_local = -15.64..+10.10 m`) with its own **N–S gable ridge at `x_local = +16.15 m`** and monumental Palladian entrance facing **SOUTH (`-Y`)** at `V09–V10` (`y_local = -15.64 m`).

## D2. Uniform `11.7 m` 3-storey flat-roofed shell & fake horizontal white stripes (`preview.png`): resolved
- **Baseline defect:** Extruded the entire 20-vertex GIS ring uniformly to `z = 11.70 m` as a flat-roofed 3-storey block wrapped in 4 continuous white horizontal string courses (`z = 0.65, 4.05, 7.35, 10.70 m`) and `105` generic 3-storey punched windows.
- **Evidence (`LIDAR-2018` 3D plane fits with `0.026–0.039 m` RMS, `DEBRIS-1960`, `COMMONS-PAN-2013`, `PURDUE-DB464`):**
  - **Every major wing has a `29.7°–30.0°` (`~7:12`) pitched slate gable roof** — there are NO flat main roofs and NO mid-wall horizontal white string courses:
    1. **1959 West Sanctuary Nave:** double-height sanctuary (`UC 114`) + South gallery; limestone water-table `z = 0.00..0.80 m`, red-orange brick walls `z = 0.80..9.61 m`, continuous smooth Indiana limestone entablature (architrave + frieze + cornice) `z = 9.61..10.64 m`, 30.0° dark charcoal-grey slate gable roof rising to **ridge `z = 15.44 m`**.
    2. **North Chancel Bump-out (`V00–V03`, `x_local = -24.55..-13.76 m, y_local = +18.93..+21.29 m`):** stepped-down roof below the Nave's north gable (`eave ~10.64 m`, hip/gable peak **`z = 13.55 m`** per `LIDAR-2018` & `IND-ORT-2018`).
    3. **1959 North Connector / Cloister Wing:** **1-storey** volume (`eaves z = 4.00 m` South & North, 29.7° natural grey slate E–W gable **ridge `z = 7.72 m`** at `y_local = +9.16 m`), plus a red-brick chimney with limestone cap near the north eave (`x_local = -0.90 m, y_local = +15.36 m, z_top = 7.93 m`).
    4. **1939 East Wing:** **2 storeys + raised basement**; red-orange brick walls to a **white-painted classical boxed cornice (`z = 9.35..9.76 m`)**, 29.9° natural grey slate N–S gable rising to **ridge `z = 13.80 m`** (`x_local = +16.15 m`), with a centered North Gable square brick chimney rising to **`z_top = 15.55 m`**.

## D3. Underscaled `6.2 m` portico vs. full-height `14.08 m` monumental portico (`preview_east.png`): resolved
- **Baseline defect:** Modeled a miniature `4.2 m`-tall entablature / `6.2 m` pediment pasted onto the bottom half of an `11.7 m` brick wall, with dark wood doors and only 2 flanking columns of windows.
- **Evidence (`DEBRIS-1965`, `COMMONS-PAN-2013`, `PINOLA-2023`, `LIDAR-2018`):**
  - Portico spans **`V15–V16` (`12.10 m` wide, `x_local = -24.85..-12.75 m`)**, projecting `3.85 m` south of the Nave front wall (`y_local = -17.43 -> -21.29 m`), approached by **7 full-width limestone risers** (`y_local = -23.6..-21.3 m`, landing `z = 1.34 m`) with 3 black iron handrails.
  - **4 freestanding smooth tapered Roman Doric / Tuscan Indiana limestone columns** (`x_local = -24.15, -20.58, -17.02, -13.45 m`, 6 ashlar drum courses, shaft dia `~0.92 m` tapering to `~0.78 m`, square plinth + Attic base `z = 1.34..1.89 m`, Doric capital `z = 9.22..9.55 m`) + **2 square limestone anta pilasters** engaged against the South brick wall at `y_local = -17.43 m`.
  - Portico entablature (`z = 9.55..10.64 m`) continues the Nave's main entablature seamlessly around the portico; 3-bay coffered white ceiling soffit with a central suspended bronze hexagonal lantern (`z ~ 6.4..7.1 m`).
  - **Triangular ashlar limestone pediment** (`base z = 10.64 m`, **apex `z = 14.08 m`** at 29.6° pitch) containing a centered **circular oculus** (`center z = 12.34 m`, grille dia `~0.97 m` with **`5x5` white square lattice**, molded limestone ring + **2 carved horizontal S-scroll volute brackets**).
  - **Nave South Front Wall (`y_local = -17.43 m`)** behind the columns has **3 vertical axes** (`x_local = -22.37, -18.80, -15.23 m`):
    - **Ground/F1 (`z = 1.34..3.85 m`):** **3 white-painted 8-panel double doors** with rectangular leaded-oval transoms (`z = 3.85..4.48 m`; center transom in `PINOLA-2023` holds a dark sign `"UNIVERSITY CHURCH / 320 NORTH STREET"`). Left & right doors have molded limestone surrounds with **flat projecting cornices (`z_top = 5.36 m`)**; the **center door** has a taller surround crowned by a **broken swan's-neck scrolled pediment & central carved urn finial (`z_top = 6.43 m`)**.
    - **Gallery level (`z = 7.79..9.09 m`):** **3 square `4x3` (12-pane) white-sash windows** (`~1.30 x 1.30 m`) with limestone sills and flat brick soldier-arch lintels.

## D4. Sanctuary Nave East (`3` arches) vs. West (`5` arches) & windowless North Chancel: resolved
- **Baseline defect:** Repeated small 3-storey windows uniformly on every edge.
- **Evidence (`COMMONS-PAN-2013`, `DEBRIS-1959`, `DEBRIS-1960`, `DEBRIS-1962-INT`, `IND-ORT-2023`, `ROADSCHOOL-P1`):**
  - **East Nave Wall (`V13–V12`, `x_local = -10.67 m, y_local = -17.37..+2.54 m`, exposed `19.91 m` south of Connector):** **3 tall round-headed Georgian windows** centered at `y_local ~ -10.8, -5.4, 0.0 m` (`5.40 m` bay spacing), width `~1.42 m`, limestone sill `z = 1.91 m`, spring line `z = 6.92 m`, arch intrados crown `z = 7.88 m`, radial brick arch + **projecting tapered limestone keystone (`z_top = 8.19 m`)**. Glazing is **`3 columns x 6 rows` (18 panes)** below a semicircular **radial fanlight** (`4` radial muntins + inner concentric arch). South of Window 1 (`y_local ~ -14.5 m`) is a full-height flat brick pilaster (`0.55 m` wide, `0.10 m` proud) + 3 dark-bronze downspouts along the wall.
  - **West Nave Wall (`V18–V19`, `x_local = -27.37 m, y_local = -17.49..+18.83 m`, `36.33 m` along N. Grant St):** **`DEBRIS-1959` + `IND-ORT-2023` prove 5 identical tall round-arched Georgian windows** on the same `5.40 m` module (`y_local ~ -10.8, -5.4, 0.0, +5.4, +10.8 m`), each aligned over a **visible rectangular basement window-well** along Grant St (`keep well geometry >= z = 0.0 m` per D10).
  - **North Chancel (`V00–V03`, `y_local = +21.29 m`):** `DEBRIS-1962-INT` proves the interior choir/chancel north wall is solid paneled woodwork with **ZERO exterior windows** on `V01–V02`. `ROADSCHOOL-P1` + `IND-ORT-2023` show an exterior exit stair/door at the **NW recess (`V19–V00`, Room `135`)**.

## D5. Bell Tower position, `3x6` limestone belfry grids, corner urns, swag lantern & `33.62 m` octagonal copper spire: resolved
- **Baseline defect:** Built a `6.1 m` box at wrong coordinates with tiny 5-slat louvers and a squat 4-sided pyramid (`tip 28.54 m`).
- **Evidence (`LIDAR-2018`, `COMMONS-PAN-2013`, `DEBRIS-1960`, `PURDUE-DB464`, `IND-ORT-2023`):**
  - Square red-brick tower shaft (`~5.80 x 5.80 m`, centered at `x_local = -8.73 m, y_local = +10.54 m`) rising to a **projecting molded Indiana limestone cornice at `z = 17.42 m`**.
  - **Belfry openings (`z = 8.14..15.77 m`, `~2.45 m` wide x `7.63 m` tall):** flush limestone outer frame subdivided by **2 heavy vertical mullions & 5 horizontal transoms into a `3 x 6` = 18-cell grid**, each cell glazed with a dark `2x2` muntin cross. Directly observed on **South** and **East** faces; modeled on **West** and **North** above adjacent roof intersections (`interpretation` from 2-face symmetry).
  - **4 carved limestone urn finials** (`z = 17.42..18.49 m`) at the 4 corners of the `17.42 m` cornice deck.
  - **Square Indiana limestone lantern stage** (`~4.30 x 4.30 m`, `z = 17.42..20.80 m`) with recessed rectangular panels bearing **carved classical swag/festoon garlands** on each face, capped by a molded cornice at `z = 20.80 m`.
  - **8-sided (octagonal) verdigris green copper spire:** battered octagonal vertical-seam drum (`r ~ 1.75 -> 1.55 m`, `z = 20.80..23.55 m`) + molded copper collar (`z = 23.55 m`) + **12-tier horizontal-seam octagonal needle spire** (`z = 23.55..32.05 m`) + copper finial orb (**`z = 32.28 m` measured in `LIDAR-2018` & `32.27 m` in `DEBRIS-1960`**) + Latin cross (**`z_top = 33.62 m`**).

## D6. North Connector 6-bay limestone courtyard loggia & switchback ADA ramp: resolved
- **Evidence (`PURDUE-DB464`, `COMMONS-PAN-2013`, `PINOLA-2023`, `IND-ORT-2023`):**
  - Along `V12–V11` (`y_local = +2.64 m, x_local = -10.77..+9.03 m`, `19.80 m`), a smooth **Indiana limestone arcade fascia** forms **6 equal segmental-arch bays** (`3.30 m` pitch, 5 intermediate square piers `~0.48 m` wide, arch spring `z ~ 2.95 m`, crown `z ~ 3.35 m` with raised keystone tabs under the `4.00 m` eave).
  - Recessed brick rear wall (`y_local ~ +4.3 m`, `1.65 m` loggia depth) from West to East: **Bay 1:** `3x3` white window; **Bay 2:** white single door; **Bay 3:** `4x3` window; **Bay 4:** `4x3` window; **Bay 5:** `4x3` window; **Bay 6:** white single door served by the aluminum switchback ADA ramp.

## D7. 1939 East Wing — South Gable Palladian composition & 6-bay 2-storey West Courtyard facade: resolved
- **Evidence (`DEBRIS-1963`, `DEBRIS-1960`, `DEBRIS-1957`, `PURDUE-DB464`, `IND-ORT-2023`, `LIDAR-2018`):**
  - **South Gable (`V10–V09`, `y_local = -15.64 m, x_local = +9.21..+23.32 m`, `14.11 m` wide):** 3-bay symmetrical Georgian gable (`eave returns z = 9.76 m`, `apex z = 13.80 m`) with flat brick corner & flanking pilasters:
    - **Center bay (`x_local = +16.26 m`):** 8 wide limestone/concrete steps between brick cheek walls (`threshold z = 1.66 m`), classical white pilastered double-door portal + 4-pane transom (`z = 1.66..5.52 m`), paneled plaque spandrel + 5-panel white Chippendale balustrade (`z = 5.52..6.53 m`), and **giant F2 3-part Palladian window** (`center 3x5+fanlight arch to z = 10.99 m`, flanked by `1x5` sidelights to `z = 9.31 m`), all set inside a **2-storey molded white semicircular arch + keystone (`z_top = 12.60 m`)** that breaks the horizontal white cornice returns.
    - **Left & Right bays (`x_local ~ +11.6 m` & `+20.9 m`):** **F1 carved white limestone blind urn-pediment tablet (`z = 2.86..5.12 m`)** below an **F2 vertical elliptical/oval bull's-eye oculus (`z = 6.69..8.00 m`, `0.92 x 1.31 m`)** with 4 white keystones.
  - **West Courtyard Wall (`x_local = +9.12 m`):** **6 evenly spaced bays (`~3.8 m` pitch)** of white `6-over-6` double-hung windows on **F1 (`z ~ 2.35..4.45 m`)** and **F2 (`z ~ 6.15..8.25 m`)**, plus rectangular basement windows (`z ~ 0.35..1.25 m`).

## D8. Rear/alley elevations (North Connector N, East Wing N & E) via `ROADSCHOOL-P1` & orthos: partial / estimate
- Rotating `ROADSCHOOL-P1` **90° clockwise** (`North = Left`) registers every room and corridor to GIS FID 797:
  - **Connector North (`V05–V06`, `y_local = +15.68 m`):** 1 exterior exit door in West vestibule (`x_local ~ -7.0 m`, matching `IND-ORT-2018` concrete walk) + small restroom/classroom windows (`estimate`).
  - **East Wing North Gable (`V07–V08`, `y_local = +10.10 m`):** centered external/flush square red-brick chimney (`x_local = +16.15 m`, `~1.3 x 0.9 m`, `z_top = 15.55 m`); flanking F1/F2 `6-over-6` windows (`estimate`).
  - **East Wing East Wall (`V08–V09`, `x_local = +23.20 m`):** `P1` shows N & S stairwell exit doors (`y_local ~ +8.5 m` & `-13.5 m`) and 4 classrooms (`175, 179, 187, 195`) matching a **6-bay F1/F2 `6-over-6` rhythm** mirroring the West wall (`estimate`). Note: the low brown shed at `x_local = +23.3..+26.8 m` (`z ~ 3.2 m`) sits **outside** GIS FID 797 and must NOT be modeled to preserve `no_footprint_regression`.

## D9. Lifecycle continuity (`2026`), post-2020 sign changes & `V2` exclusion: resolved
- **Lifecycle:** `OEP-UC-2026` (revised **2026-04-09**) + `IND-ORT-2023` + `PINOLA-2023` confirm University Church stands unaltered in active Purdue classroom use (`UC 114` 273 seats, `UC B014` 75 seats; East Wing leased).
- **Signs:** Exclude freestanding pre-2021 lawn signs (`Christian Bookstore` in 2013, `K-SW Square` in 2019); model the current dark `"UNIVERSITY CHURCH / 320 NORTH STREET"` panel in the center South door transom (`PINOLA-2023`).
- **`V2` (`411 N. 7th St., Lafayette`):** permanently excluded.

## D10. Critical asset & `sp_render` gates for the modeler: resolved
1. **Local coordinate frame:** Subtract `[323.89398193359375, -140.80984497070312]` from campus XY (`old builder used raw campus XY before localization!`) and preserve GIS FID 797 bounds `[-27.54..+23.32, -21.35..+21.34] m` (allow portico steps only within existing `local_bounds_m` `[-27.72..+27.72, -21.52..+21.52]`).
2. **`sp_render.py` ground plane (`z >= 0.00 m`):** `sp_render.py` places `SP_Ground` at `min_z` of `Asset_<id>` (`baseline min_z = -0.0375 m`). Keep all geometry at **`z >= 0.00 m`**; represent basement window-wells as low `0.15 m` above-grade coping curbs with dark horizontal covers at `z = 0.01 m`, never sunken pits below `z = 0`.
3. **Portability gate:** Purge the stray linked library `essentials_brushes-gp_draw.blend` flagged in `buildings.json` `prepared_scan`.
4. **Exterior-only glazing:** Keep existing interior objects (or add clean floor slabs at `z = 1.34 m` / `7.2 m` in Sanctuary and `z = 1.66 m` / `5.65 m` in East Wing + dark interior backing planes) so no slabs cut across tall arched windows and no hollow voids show through glazing.
