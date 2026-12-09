# Second-Pass Exterior Research Dossier — Wood Street Parking Garage (`massing_wood_street_garage_pgw_2fa056e`)

- **Official Building Name:** Wood Street Parking Garage (`PGW`, Purdue Building No. `1140`, `GIS_BID = BID0000793`)
- **Street Address:** 120 S Grant Street, West Lafayette, IN 47907-2076 (northeast quadrant of W Wood Street & S Grant Street, directly east across S Grant Street from Ernest C. Young Hall and directly south of Jerry S. Rawls Hall)
- **Queue Rank / Owner / Mode:** Rank `144` | Owner: `Rossen` | Mode: `exterior_only` (`AGENT_BRIEF.md` §1.6, `SESSION_2026-12-08.md` §C)
- **Construction & Tunnel Integration:** Completed ca. March 1981 (`BUILT = 1981-03-01` in `D01`; ~1,000-space capacity, `321,195 GSF` in `D01`, `D04`); connected at its subterranean lower level (`Deck 1` / `NW Core`) to the Purdue central underground pedestrian tunnel system linking `PGW`, `Rawls Hall` (`2003`), `Krannert`, `Young Hall`, `PMU`, and `Stewart Center` (`D04`, BOT `1999-04-02` p. 9)
- **Target Reference Condition:** Contemporary exterior (`2023–2026`), verified structurally invariant across `2003–2023` ground/rooftop photographs and multi-epoch `2005 / 2013 / 2018 / 2023` orthophotos (`S01`–`S12`)
- **Baseline Asset Inspected:** `modular/buildings/massing_wood_street_garage_pgw_2fa056e.blend` (`SHA-256: ec96675691a6fad923bd564bf04fd8be3817bb5af2f79825b266dfaf9966d4e1`, first-pass score `8.7/10`, `79` objects; saved by Blender `5.2.3`)
- **Companion Files:** [`coverage_matrix.md`](coverage_matrix.md), [`viewpoint_log.json`](viewpoint_log.json), [`discrepancy_checklist.md`](discrepancy_checklist.md), [`research_report.md`](research_report.md), [`reference_index.json`](../../../../audit/massing_wood_street_garage_pgw_2fa056e/second_pass/reference_index.json), and [`sources/`](../../../../audit/massing_wood_street_garage_pgw_2fa056e/second_pass/sources/) (`S01`–`S13`)

---

## 1. Identity, Coordinate Frame, Site Context & 8-Deck Reconciliation

### 1.1 Building Identity, Surrounding Street Grid & Boundary Scope
The **Wood Street Parking Garage (`PGW`)** is an eight-level (`321,195 GSF`, `302,486 ASF`, `~1,000` spaces) precast prestressed concrete multi-story parking structure (`D01`, `D04`). Confirming surrounding neighbors in Purdue GIS (`D01`) and OpenStreetMap (`D03`) prevents a common cardinal-street confusion:
- **West (`X ≈ -28.7 m`):** **South Grant Street** (two-way street running N–S), across which stands **Ernest C. Young Hall (`YONG`, `155 S Grant St`)**, with the **Rawls–Krannert 4th-floor glass skybridge** spanning S Grant St immediately north of PGW (`Y ≈ +72 m`, `S01`–`S04`).
- **South (`Y ≈ -81.5 m`):** **West Wood Street** (running E–W), approached across a `~23 m` landscaped apron containing PGW's primary northbound **`ENTER`** and two-lane southbound **`EXIT`** driveways (`S10`, `D03`). Across W Wood St & S Grant St to the southwest stands **Dauch Alumni Center (`DAUC`, `403 W Wood St`)**, and to the west-northwest stands **Hawkins Hall (`HAWK`, `430 W Wood St`)**.
- **North (`Y ≈ +57.5..+70.2 m`):** A `12.6 m`-wide one-way eastbound campus service drive + 60-space bicycle parking corral (`OSM 1093270461`) separating PGW's North facade and **`PGW1` ADA pedestrian lobby** from **Jerry S. Rawls Hall (`RAWL`, `100 S Grant St`)** (`S02`, `S03`, `S10`, `D02`, `D03`).
- **East (`X ≈ +19.4..+60.5 m`):** Purdue surface parking **Lot 15** (`OSM 314010936`), whose west row of surface stalls backs directly against PGW's East precast curb wall (`S10`–`S12`).
- **Asset Boundary:** `Asset_massing_wood_street_garage_pgw_2fa056e` owns the 18-vertex GIS `FID 254` structure (`main garage + 3 perimeter towers`), rooftop ramp walls/bollards/light poles, immediate portal threshold gates/bollards/clearance bars, and the small freestanding `~2.2 × 1.8 m` white South exit booth at `(+16.5, -60.0) m` (`S10`). Surrounding streets, Lot 15 asphalt, Rawls skybridge, and street trees remain outside the asset.

### 1.2 Local Coordinate Frame, Azimuth & Exact 18-Vertex GIS Perimeter
- **Campus Origin:** `lat 40.427400°, lon -86.913700°` (`+X` East, `+Y` North, `+Z` Up, metres).
- **Asset Placement Origin (`(0, 0)` local):** Bounding-box midpoint of Purdue GIS `FID 254` (`live FID 583`), at campus world **`X = +313.53060834 m, Y = -503.85230335 m`** (`lat 40.422862°, lon -86.910001°`), local bounds `X ∈ [-19.3723, +19.3723] m`, `Y ∈ [-60.4126, +60.4126] m`.
- **Structural Axis Rotation (`0.55°` CCW from True N–S):** Do **not** build axis-aligned `X = const` walls! The GIS polygon's long East wall (`v08` -> `v09`, `115.021 m`) runs on bearing **`179.35°`** and West main wall (`v02` -> `v14`, `115.125 m`) on **`179.68°`** (mean longitudinal axis **`179.5°`**, transverse E–W axis **`89.5°`**):
  - **Main Double-Tee Garage Rectangle (`~34.91 m × 115.07 m`):** Bounded by NW (`-16.512, +57.341`), NE `v08` (`+18.066, +57.578`), SE `v09` (`+19.372, -57.435`), and SW `v14` (`-15.875, -57.784`).
  - **Three Projecting Perimeter Tower Footprints in `FID 254` (`S13`):**
    1. **`T2` NW Elevator/Stair Core (`v01`–`v07`):** `v01 (-16.874, +57.339)` -> `v02 (-16.512, +57.341)` -> `v03 (-16.530, +60.402)` -> `v04 (-14.294, +60.413)` -> `v05 (-14.295, +59.974)` -> `v06 (-6.905, +59.959)` -> `v07 (-6.910, +57.344)` (`9.96 m` E–W × `3.07 m` N projection).
    2. **`T3` SW Glazed Stair Tower (`v10`–`v13`):** `v10 (-9.886, -57.768)` -> `v11 (-9.858, -60.356)` -> `v12 (-15.222, -60.413)` -> `v13 (-15.248, -57.779)` (`5.37 m` E–W × `2.63 m` S projection, inset `0.63 m` east of `v14`).
    3. **`T1` Mid-West Glazed Elevator/Stair Tower (`v15`–`v00`):** `v15 (-16.300, -2.556)` -> `v16 (-19.334, -2.577)` -> `v17 (-19.372, +2.842)` -> `v00 (-16.518, +2.861)` (`3.03 m` W projection × `5.42 m` N–S).
- **Vertical Ground Datum (`Z0`) & `sp_render.py` Constraint:**
  - Median 2018 3DEP QL2 bare-earth elevation across the surrounding apron (`n = 8,878` class-2 ground pts) is **`Z0 = 185.343 m NAVD88` (`608.08 ftUS`, matching GIS `Elevation = 607.9 ft`)**, mapped to **`z = 0.00 m`** (`S13`).
  - Natural grade slopes **`2.40 m` (`7.9 ft`)** from North to South/East: North Rawls drive **`+1.47 m`** (`186.81 m`), West Grant St North **`+0.56 m`** (`185.90 m`), East North **`+0.40 m`** (`185.75 m`), West Grant St South **`-0.34 m`** (`185.00 m`), South W Wood St apron **`-0.80 m`** (`184.54 m`), East Lot 15 South **`-0.94 m`** (`184.40 m`).
  - **Hard `sp_render.py` Rule (`AGENT_BRIEF.md` §1.5–1.6):** Keep **every vertex in `Asset_massing_wood_street_garage_pgw_2fa056e` at `z >= 0.00 m`** so `SP_Ground` sits flush at `z = 0.00 m` with zero exposed basement plinth.

### 1.3 Complete Reconciliation of GIS `NUM_LEVELS = 8`, `R = 78`, & LiDAR Multi-Deck Returns
First-pass audits left unresolved why GIS `FID 254` reports `NUM_LEVELS = 8`, `G = 0, F01 = 10 .. F07 = 70, R = 78` while street views show `5` or `6` upper spandrels. Oblique 2018 3DEP LiDAR pulses entering the East facade (`S13`, `quantify_exact_schedule.py`) measured **seven consecutive precast spandrel top ledges** at the flat turnaround datum: **`+2.06 m`, `+5.08 m`, `+8.10 m`, `+11.12 m`, `+14.19 m`, `+17.20 m`, and `+20.28 m`**, proving an **exact `3.048 m` (`10'-0.0"`) story-to-story structural module** with a **`1.08 m` (`42.5 in`) parapet guardwall height** above each deck (`+20.28 - 19.20 = 1.08 m`):
1. **`Deck 1` (`G`, Semi-Subgrade / Tunnel Level):** Turnaround `z = -2.07 m` (`crown -0.62 m` at `Y = 0`). Accessed by vehicles via the downward-sloping Bay `W08` Grant St ramp portal (`S04`) and South W Wood St low grade (`-0.80 m`), and connected at `T2` to the underground campus pedestrian tunnel (`D04`). *(Below `z = 0.00 m` portion omitted per `sp_render.py` rule; `321,195 GSF / 44,117 SF = 7.28` enclosed/decked ratio confirms `Deck 1` + `Decks 2–8` = `8` total occupied levels!)*
2. **`Deck 2` (`F01 = 10 ft`):** Turnaround `z = +0.98 m` (`crown +2.43 m`; spandrel top `+2.06 m`). Exits directly **at northern street grade (`+0.56..+1.47 m`)** through **Bay `W01`** onto S Grant St (`S02`, `S03`, `S10`)!
3. **`Decks 3–7` (`F02 = 20 ft` .. `F06 = 60 ft`):** Five suspended clear-span double-tee levels at turnaround `z = +4.00, +7.02, +10.04, +13.11, +16.12 m` (`crowns +1.50 m` higher at `Y = 0`; spandrel tops `+5.08, +8.10, +11.12, +14.19, +17.20 m`).
4. **`Deck 8` (`F07 = 70 ft`, Open-Air Roof Deck):** Turnaround **`z = +19.20 m` (`63.0 ft`)**, rising at `3.3%` to **`z = +20.70 m` (`67.9 ft` ≈ GIS `F07/Extrution = 70 ft`!)** at the `Y = 0` central crown, framed by a `+1.08 m` roof parapet (`+20.28..+20.39 m` at N/S ends, **`+21.80 m`** at center crown).
5. **GIS `R = 78 ft` (`23.774 m`) Explained to the Millimeter:** LiDAR `p98` top of the **Mid-West Glazed Elevator/Stair Tower (`T1`)** and the central glazed stair shaft of **`T2`** is **`+23.78 m = 78.02 ft`** — `R = 78` is the **stair/glazed-shaft roof datum (`23.78 m`)**, NOT the main parking parapet (`+20.35..+21.80 m`), while `T2`'s precast elevator machine penthouse rises one overrun higher to **`+27.83 m` (`91.3 ft`, matching `campus_buildings` `Extrution = 96 ft`)**!

---

## 2. Sub-Volume Massing & Split-Sloped Deck Topology (`S06`, `S10`–`S13`)

Every deck (`Decks 2–8`) follows the **exact same antisymmetric (`180°` point-symmetric) double-helix split-ramp geometry** directly measured on `Deck 8` by `37,770` 3DEP LiDAR points (`S13`) and `3-inch` orthophotography (`S10`):

| Zone / Element | Plan Bounds (`X, Y` in m) | Measured `Deck 8` Surface `z` (`HAG` rel. `Z0`) | Measured Top Parapet / Roof `z` (`HAG`) | Structural Geometry & Slope Rule |
|---|---|---|---|---|
| **North Flat Turnaround Crossover** | `X = -16.5..+18.1 m`, `Y = +45.0..+57.5 m` (Bay `01` + `2.5 m`) | **`+19.20 m`** (`[+19.14..+19.27]`) | **`+20.35 m`** (`N & W/E ends`) | Horizontal E–W crossover aisle connecting West & East bays (`U-turn tire tracks in S10`). |
| **South Flat Turnaround Crossover** | `X = -15.9..+19.4 m`, `Y = -57.7..-45.0 m` (Bay `13` + `2.5 m`) | **`+19.20 m`** (`[+19.14..+19.24]`) | **`+20.35 m`** (`S & W/E ends`) | Horizontal E–W crossover aisle above W Wood St `ENTER`/`EXIT` portals (`S10`, `S13`). |
| **Central High Crown Crossover** | `X = -16.3..+18.8 m`, `Y = -3.7..+3.7 m` (`Bay 07`, `G07`–`G08`) | **`+20.70 m`** (`[+20.68..+20.75]`) | **`+21.80 m`** (`W & E parapets`) | Level `+1.50 m` (`5'-0"` half-story) high crown with an **`~8.0 m` central gap (`Y = -4..+4 m`)** in the center shear wall for E–W crossover (`S10`). |
| **West Bay — South & Center Rise (`Bays W06`–`W12`)** | `X = -16.3..+1.26 m`, `Y = -45.0..+10.97 m` (`G13` -> `G06`) | Slopes **UP `+3.33%`** (`-45 m`: `+19.20 m` -> `0 m`: `+20.70 m` -> `+11.0 m`: **`+20.90 m`**) | **`+20.35 m` -> `+21.80 m`** (**`6`** precast spandrel tiers) | Continuous `3.33%` northward up-ramp; terminates at **`G06` (`Y = +10.97 m`)** in an L-shaped `+1.08 m` concrete guardwall (`S03`, `S10`, `S13`). |
| **West Bay — North Lower Ramp (`Bays W02`–`W05`)** | `X = -16.5..+1.26 m`, `Y = +10.97..+45.0 m` (`G06` -> `G02`) | **Drops `-2.95 m` (`1` story) at `G06` to `+17.95 m`**, then slopes **UP `+3.6%`** to `+19.20 m` at `+45 m` | **`+19.05 m` -> `+20.28 m`** (**`5`** precast spandrel tiers!) | Directly creates the unmistakable **1-band step** on the West facade at Column `G06` (`Y = +10.97 m`) (`S03`, `S11`, `S13`)! |
| **East Bay — North & Center Slope (`Bays E02`–`E08`)** | `X = +1.26..+18.8 m`, `Y = -10.97..+45.0 m` (`G09` -> `G02`) | Slopes **UP `+3.33%`** from `+45 m` (`+19.20 m`) -> `0 m` (`+20.70 m`) -> `-11.0 m` (**`+20.88 m`**) | **`+20.39 m` -> `+21.85 m`** (**`6`** precast spandrel tiers) | Exact `180°` rotational mirror of West Bay! Terminates at **`G09` (`Y = -10.97 m`)** in an L-shaped `+1.08 m` concrete guardwall (`S10`–`S13`). |
| **East Bay — South Lower Ramp (`Bays E09`–`E12`)** | `X = +1.26..+19.3 m`, `Y = -45.0..-10.97 m` (`G13` -> `G09`) | **Drops `-2.95 m` (`1` story) at `G09` to `+17.93 m`**, then slopes **UP `+3.6%`** southward to `+19.20 m` at `-45 m` | **`+19.05 m` -> `+20.35 m`** (**`5`** precast spandrel tiers!) | Directly creates the unmistakable **1-band step** on the East facade at Column `G09` (`Y = -10.97 m`) (`S11`–`S13`)! |
| **`T2` — NW Elevator & Stair Core** | `v01`–`v07` (`X = -16.87..-6.91 m`, `Y = +57.34..+60.41 m`) | Serves `Decks 1–8` + tunnel | Penthouse **`+27.83 m`**; glass slots **`+23.8 m`**; E shoulder **`+21.8..+23.6 m`** | Twin-shaft elevator overrun + glazed scissor/switchback stair & `PGW1` ADA lobby (`S02`, `S03`, `S13`). |
| **`T1` — Mid-West Glazed Tower** | `v15`–`v00` (`X = -19.37..-16.30 m`, `Y = -2.58..+2.86 m`) | Serves `Decks 1–8` | Glazed shaft **`+23.78 m` (`78.0 ft`)**; cheek piers **`+23.0 m`** | Projecting Grant St glazed stair/elevator shaft centered in `Bay W07` (`S01`, `S03`, `S04`, `S13`). |
| **`T3` — SW Glazed Stair Tower** | `v10`–`v13` (`X = -15.25..-9.86 m`, `Y = -60.41..-57.77 m`) | Serves `Decks 1–8` | Corner glass & pier **`+22.34 m`**; E pier **`+21.9 m`** | Corner-wrapped smoked-bronze stair shaft at W Wood & S Grant (`S01`, `S10`, `S13`). |

---

## 3. Per-Face, Per-Bay & Per-Floor Opening Schedules

### 3.1 Exact 14-Column (`13`-Bay) Longitudinal Structural Grid (`G01`–`G14`, `S12`)
Algorithmic pixel-peak detection on the `2005` East oblique orthophoto (`S12`) and `2013/2023` West orthophotos (`S10`–`S11`) locks in the exact symmetric **`376'-0"` (`114.605 m` centerline-to-centerline; `115.05 m` outer-to-outer)** precast column grid along the `179.5°` longitudinal axis:

| Grid Line | Imperial Module Step | Distance `s` South from `G01` (`m`) | Approx. Local `Y` (`m`) | West `X` (`m`) | East `X` (`m`) | Structural Role |
|---|---|---:|---:|---:|---:|---|
| **`G01`** | `0'-0"` (North Wall) | `0.000` | `+57.34` (W) / `+57.58` (E) | `-16.51` | `+18.07` | North corner columns (`v02` West, `v08` East) |
| **`G02`** | `+24'-0"` (`7.315 m`) | `7.315` | `+50.03` (W) / `+50.26` (E) | `-16.47` | `+18.15` | South jamb of Bay `W01` Grant St portal; N turnaround line |
| **`G03`** | `+32'-0"` (`9.754 m`) | `17.069` | `+40.27` | `-16.42` | `+18.26` | Typical `32'` ramp bay column |
| **`G04`** | `+32'-0"` (`9.754 m`) | `26.822` | `+30.52` | `-16.36` | `+18.37` | Typical `32'` ramp bay column |
| **`G05`** | `+32'-0"` (`9.754 m`) | `36.576` | `+20.77` | `-16.31` | `+18.48` | Typical `32'` ramp bay column |
| **`G06`** | `+32'-0"` (`9.754 m`) | `46.330` | **`+11.01`** | `-16.25` | `+18.59` | **NORTH RAMP STEP LINE** (`West facade steps UP +1 band going south!`) |
| **`G07`** | `+24'-0"` (`7.315 m`) | `53.645` | `+3.70` | `-16.21` | `+18.68` | North frame of central crown (`v00 = +2.86 m` inside Bay `07`) |
| **`G08`** | `+24'-0"` (`7.315 m`) | `60.960` | `-3.62` | `-16.17` | `+18.76` | South frame of central crown (`v15 = -2.56 m` inside Bay `07`) |
| **`G09`** | `+24'-0"` (`7.315 m`) | `68.275` | **`-10.93`** | `-16.13` | `+18.84` | **SOUTH RAMP STEP LINE** (`East facade steps DOWN -1 band going south!`) |
| **`G10`** | `+32'-0"` (`9.754 m`) | `78.029` | `-20.69` | `-16.07` | `+18.95` | Typical `32'` ramp bay column |
| **`G11`** | `+32'-0"` (`9.754 m`) | `87.782` | `-30.44` | `-16.02` | `+19.06` | North transition of SW ground retaining wall (`Bays W11–W13`) |
| **`G12`** | `+32'-0"` (`9.754 m`) | `97.536` | `-40.19` | `-15.97` | `+19.18` | Typical `32'` ramp bay column |
| **`G13`** | `+32'-0"` (`9.754 m`) | `107.290` | `-49.95` | `-15.92` | `+19.29` | S turnaround line |
| **`G14`** | `+24'-0"` (`7.315 m`) | `114.605` | `-57.78` (W) / `-57.44` (E) | `-15.88` | `+19.37` | South corner columns (`v14` West, `v09` East) |

### 3.2 West Elevation Schedule (`S. Grant Street`, Read North `G01` -> South `G14`)
- **Bay `W01` (`G01`–`G02`, `7.32 m` wide, `+57.34..+50.03 m` — `OBS` in `S02`, `S03`, `S04`, `S10`):**
  - **Ground (`z = 0.00..+3.55 m`):** Full-width **2-lane vehicular exit/entry portal** (`clear opening ~6.6 m wide × ~2.55 m high`, overhead hanging clearance bar reading `7'-2" CLEARANCE` at `z = +2.18 m`), protected at jambs by `2` safety-yellow steel pipe bollards (`Ø 0.16 m × 1.10 m`) and flanked along the north pedestrian ramp by white curved `0.05 m` steel pipe guardrails (`S02`, `S03`).
  - **Upper Tiers (`Decks 3–8`):** **`5` warm-buff precast spandrels** (`height 1.35 m`, horizontal across turnaround) separating **`4` open ventilation slots** (`height 1.70 m`), top parapet at **`+20.28 m`**.
- **Bays `W02`–`W05` (`G02`–`G06`, `4 × 9.754 m = 39.02 m`, `+50.03..+11.01 m` — `OBS` in `S02`–`S04`, `S11`):**
  - **Ground (`z = 0.00..+2.06 m`):** Solid precast base/curb wall (`z = 0.00..+1.15 m`) with a dark horizontal ventilation slot (`~0.90 m` tall) beneath the lowest sloped spandrel (`S03`, `S04`).
  - **Upper Tiers:** **`5` precast spandrels** + **`4` open slots** (`1.70 m` clear), all sloping **downward `-3.33%`** going South (`top parapet +20.28 m` at `G02` -> **`+19.05 m`** at `G06`).
- **Bay `W06` (`G06`–`G07`, `7.32 m` wide, `+11.01..+3.70 m` — `OBS` in `S02`, `S03`, `S10`, `S11`, `S13`):**
  - **1-Story Step-Up at `G06`:** Right at Column `G06`, an additional top spandrel tier appears (`top parapet jumps from +19.05 m to +21.76 m`!), giving **`6` precast spandrels + `5` open upper slots** (plus a `~+22.1 m` concrete ramp pit guardwall box visible just behind the `W06` parapet in `S02`/`S03`)! Ground level has a low precast base + open ventilation slot.
- **Bay `W07` (`G07`–`G08`, `7.32 m` wide, `+3.70..-3.62 m`) — Mid-West Glazed Tower `T1` (`v00`–`v17`–`v16`–`v15` — `OBS` in `S01`, `S03`–`S05`):**
  - Tower projects `3.03 m` west (`X = -16.30..-19.37 m`) across `5.42 m` (`Y = +2.86..-2.58 m`), leaving narrow `~0.90 m` recessed concrete hyphen returns to `G07` and `G08`.
  - **West Face (`X = -19.35 m`):** North & South smooth precast concrete cheek piers (`width ~1.40 m`, `z = 0.00..+23.00 m` with `3.048 m` horizontal rustication joints) frame a **`~2.62 m`-wide dark smoked-bronze glass curtainwall** (`2` vision panes wide × **`8` vertical levels**: `z = 0.00..+2.40 m` dark-bronze glazed lobby door + transom, and **`7` warm-lit stair/elevator landing bays** rising to **`z = +23.78 m [78.0 ft]`**).
  - **North (`v17`–`v00`) & South (`v15`–`v16`) Returns (`3.03 m` deep):** Each carries a **`~1.10 m`-wide full-height smoked-bronze glass return slot** (`z = +0.90..+23.78 m`) set between the outer cheek pier and main garage wall (`glowing warm amber in S03 & S04`).
- **Bay `W08` (`G08`–`G09`, `7.32 m` wide, `-3.62..-10.93 m` — `OBS` in `S04`, `S05`, `S10`):**
  - **Ground (`z = 0.00..+2.45 m`):** Full-bay **vehicular lower-level ramp entrance portal** (`clear width ~6.5 m`, paved S Grant St curb cut apron, `2` yellow steel pipe bollards at jambs, dark recessed ramp threshold leading into `Deck 1`, `S04`, `S10`).
  - **Upper Tiers:** **`6` precast spandrels + `5` open upper slots** (`top parapet +21.76 -> +21.55 m`).
- **Bays `W09`–`W13` (`G09`–`G14`, `4 × 9.754 m + 7.315 m = 46.33 m`, `-10.93..-57.78 m` — `OBS` in `S01`, `S04`, `S05`):**
  - **Ground Tier (`z = 0.00..+3.40 m`):** In **`Bays W09`–`W10`** (`-10.93..-30.44 m`), a low `~1.0 m` precast curb wall leaves a **tall dark ground-level open slot** (`~1.6 m` high); in **`Bays W11`–`W13`** (`-30.44..-57.78 m`), the ground tier closes into a **solid full-height smooth precast retaining/shear wall** (`S01`)!
  - **Upper Tiers:** **`6` precast spandrels + `5` open upper slots**, sloping **downward `-3.33%`** from `+21.55 m` (`G09`) to **`+20.35 m`** (`G14`, horizontal across turnaround `Bay W13`).

### 3.3 South Elevation Schedule (`W. Wood Street`, Read West `v14` -> East `v09`, `35.25 m` Total Width)
- **SW Glazed Stair Tower `T3` (`v13`–`v12`–`v11`–`v10`, `X = -15.25..-9.86 m`, `Y = -57.77..-60.41 m`, top `+22.34 m` — `OBS` in `S01`, `S10`):**
  - Inset `0.63 m` east of SW corner column `v14` (`-15.88 m`), projecting `2.63 m` south.
  - **West Return (`v12`–`v13`, `2.63 m`) & SW Corner Wrap (`X = -15.25..-13.05 m`):** **`2` West panes × `2` South panes × `7` upper tiers** of dark smoked-bronze curtainwall (`mullion spacing ~1.10 m`), rising from a ground-floor dark-bronze **glazed pedestrian entrance door** (`facing West/SW at z = 0.00..+2.35 m`) up to **`+22.34 m`**.
  - **Central Precast Pier (`X = -13.05..-11.45 m`, `1.60 m` wide):** Full-height warm-buff precast concrete shaft rising to **`+22.34 m`**.
  - **East Recessed Glass Slot & Flank Pier (`X = -11.45..-9.86 m`):** **`1`-pane wide (`~0.75 m`) full-height recessed smoked-bronze glass slot** (`z = +0.80..+21.90 m`), bordered on the east (`v10`–`v11`, `~0.85 m` wide) by a precast flank pier stepping at **`+21.90 m`** (`S01`).
- **South-West Clear-Span Bay (`v10` to Central Spine Column `T3`, `X = -9.89..+1.75 m`, span `11.64 m` — `OBS` in `S01`, `S09`, `S10`, `D03`):**
  - **Ground (`z = 0.00..+2.85 m`):** Western half (`X = -9.89..-4.60 m`, centered on `OSM 6660736080` at `X = -7.04 m`) is the **1-lane Northbound `ENTER` vehicular portal** (`clear height >= 2.35 m` with yellow-striped `7'-2" CLEARANCE` hanging bar, yellow bollards, & automated ticket/gate arm `S09`); eastern half (`X = -4.60..+1.75 m`) has a low precast retaining wall behind the landscaped tree island (`S10`).
  - **Upper Tiers (`z = +2.85..+20.35 m`):** **`6` horizontal precast spandrels + `5` open slots** (`1.35 m` spandrel / `1.70 m` slot), divided at `X = -4.07 m` by a flush `0.04 m` vertical precast panel joint (zero intermediate proud columns!).
- **Central Spine Proud Column (`T3`, `X = +1.75 m`, `width 0.70 m × depth 0.55 m`):** Rises `z = 0.00..+20.55 m` (`S01`, `S10`).
- **South-East Clear-Span Bay (`T3` to SE Corner `v09`, `X = +1.75..+19.37 m`, span `17.62 m` — `OBS` in `S01`, `S10`, `D03`):**
  - **Ground (`z = 0.00..+2.85 m`):** Western margin (`X = +1.75..+6.40 m`) has a low precast base wall; central/eastern span (`X = +6.40..+14.90 m`, centered on `OSM 6660736077` at `X = +10.45 m`) is the **2-lane Southbound `EXIT` vehicular portal** divided by a `~1.1 m` concrete center gate/card-reader island, flanked at `(+16.5, -60.0) m` just outside the SE bay by the **white rectangular exit booth** (`~2.2 m E–W × 1.8 m N–S × 2.5 m tall` with dark window band & flat overhang roof, `S10`).
  - **Upper Tiers (`z = +2.85..+20.35 m`):** **`6` horizontal precast spandrels + `5` open slots** across two flush `8.81 m` panel lengths meeting at a vertical joint at `X = +10.56 m`, terminating in proud SE corner column `v09` (`+19.37 m`).

### 3.4 North Elevation & NW Core Schedule (`Rawls Drive`, Read East `v08` -> West `v01`, `34.94 m` Total Width)
- **North-East Clear-Span Bay (`v08 = +18.07 m` to Spine Column `X = +0.78 m`, span `17.29 m` — `OBS` in `S10`, `S11`, `S13`):**
  - **Ground (`z = 0.00..+2.06 m`):** Solid smooth precast base/retaining wall (`North drive sits at +1.47 m`, zero vehicular portals; 60-bike rack outside).
  - **Upper Tiers (`z = +2.06..+20.39 m`):** **`5` horizontal precast spandrels + `5` open slots** (`plus low base wall`), two `8.65 m` flush panels meeting at `X = +9.42 m`, proud spine column at `X = +0.78 m`.
- **North-West Open Span (`Spine Column X = +0.78 m` to `v07 = -6.91 m`, span `7.69 m` — `OBS` in `S02`, `S10`):**
  - Directly visible behind Rawls Hall in `S02`: solid precast lower base + **`5` horizontal precast spandrels + `4–5` open slots** up to **`+20.39 m`**.
- **NW Elevator & Stair Core `T2` (`v07 = -6.91 m` -> `v01 = -16.87 m`, `Y = +57.34..+60.41 m` — `OBS` in `S02`, `S03`, `S10`, `S13`, `D02`):**
  1. **East Precast Shoulder Pier (`X = -6.91..-8.15 m`, `Y = +59.96 m`):** Smooth precast pier rising to `+21.80 m` with dark metal cap flashing.
  2. **East Smoked-Bronze Curtainwall Slot (`X = -8.15..-10.15 m`, `2.00 m` wide):** `2` panes wide × `7` tiers of dark smoked-bronze glass, topped by a **`~35°` raked header** sloping up westward from `+21.80 m` to `+23.60 m` (`S02`)!
  3. **Middle Precast Pier (`X = -10.15..-11.95 m`, `1.80 m` wide):** Warm-buff precast shaft rising to `+23.60 m` (`3.048 m` horizontal panel joints).
  4. **West Smoked-Bronze Stairwell Slot & `PGW1` ADA Entrance (`X = -11.95..-14.29 m`, `2.34 m` wide):** `2` panes wide × `7` warm-lit stairwell landing tiers (`S03`) above ground-floor glazed ADA lobby doors (`PGW1`, `D02`), terminating horizontally at **`+23.80 m`**.
  5. **Twin-Panel Precast Elevator Shaft & Overrun Penthouse (`X = -11.95..-16.53 m` above `+23.80 m`; West pier `v03`–`v04` `X = -14.29..-16.53 m` from `z = 0.00 m`):** Rises sheer to **`+27.83 m` (`91.3 ft`)** as a two-panel precast concrete tower (`center vertical joint at X = -14.29 m`, dark-bronze coping cap at `+27.83 m`, `S02`, `S03`, `S13`).
  6. **West Return onto Grant St (`v03` -> `v01`, `X = -16.53..-16.87 m`, `Y = +60.40..+57.34 m`):** Contains a **`~1.10 m` vertical `2`-pane smoked-bronze glass slot** (`visible at upper corner in S02 & S03`) + `0.36 m` precast pilaster return (`v01`–`v02`).

### 3.5 East Elevation Schedule (`Lot 15` Frontage, `v08` -> `v09`, `115.02 m`, Bays `E01`–`E13`)
Directly resolved end-to-end in `S11` (`2005` East off-nadir orthophoto), `S12` (`14` detected columns `G01`–`G14`), and `S13` (`3DEP` LiDAR):
- **Zero Projecting Towers & Zero Vehicular Portals:** Entire `115.02 m` line is straight (`bearing 179.35°`), bordered by parked cars in `Lot 15` (`S10`–`S12`). Ground level features a continuous `~1.10 m` precast bumper/retaining wall with open ventilation slots above (`Gap G-01` notes possible flush steel pedestrian egress door near NE/SE).
- **Bays `E01`–`E08` (`G01 = +57.58 m` -> `G09 = -10.93 m`, `1×24' + 4×32' + 3×24' = 68.28 m`):** **`6` precast spandrel tiers + `5` open upper slots**, horizontal across `E01`, sloping **upward `+3.33%`** across `E02`–`E06` (`top parapet +20.39 m -> +21.85 m` at `E07`), and gently down to `+21.55 m` at Column `G09`.
- **1-Story Step-Down at Column `G09` (`Y = -10.93 m`) -> Bays `E09`–`E13` (`G09` -> `G14 = -57.44 m`, `4×32' + 1×24' = 46.33 m`):** Top parapet drops `-2.50 m` at `G09` (`from +21.55 m to +19.05 m`), leaving **`5` precast spandrel tiers + `4` open upper slots** that slope **upward `+3.33%`** southward back to **`+20.35 m`** across `E13` (`v09`)!

---

## 4. Signature Architectural Profiles, Depths & Rooftop Elements

1. **Proud Exterior Precast Columns (`G01`–`G14` on W/E, plus Spine `T3` on N/S):**
   - Cross-section: **`~0.68 m` (`2'-3"`) face width × `~0.55 m` radial depth**, projecting **`~0.18–0.20 m` proud** in front of the recessed precast spandrel faces (`S01`–`S05`) and rising **`~0.18–0.22 m` proud above the top roof parapet coping** (`creating a crisp crenellated column-cap rhythm along every roofline in S01–S04`). Add a `0.02 m` `45°` chamfer on outer column arrises.
2. **Architectural Precast Spandrel Panels (`S01`–`S07`):**
   - Height **`1.35 m` (`4'-5"`)**, thickness **`~0.22 m`**, recessed `0.18 m` behind outer column faces, with **`0.04 m` beveled top/bottom coping edges** and `0.025 m` horizontal rustication/drip reveals along top/bottom margins (`visible in S07 close-up`). Vertical `0.04 m` caulk joints occur against every column jamb (and at the `~8.7 m` midpoints of the N & S clear-span bays).
3. **Open-Air `Deck 8` Ramp Divider Walls, Bollards, Striping & `8` Light Poles (`S06`, `S07`, `S10`, `S13`):**
   - **Central Ramp Divider Shear Wall:** Along `X ≈ +1.26 m` (sloping linearly from `+0.78 m` at N to `+1.75 m` at S), build a **`0.32 m`-thick × `1.08 m`-tall** warm-buff concrete guardwall across `Y = -45.0..-4.0 m` and `Y = +4.0..+45.0 m` (leaving the `8.0 m` central E–W crossover open at `Y = -4..+4 m` and `12.5 m` end turnarounds open at `|Y| > 45 m`), with **L-shaped transverse return walls** enclosing the `1`-story ramp drops along `Y = +11.0 m` (`X = -16.2..+1.1 m`) and `Y = -11.0 m` (`X = +1.4..+18.8 m`), capped with `0.38 m`-wide pale bevel-edged concrete coping blocks (`S06`, `S07`).
   - **Paired White Steel Pipe Bollards (`S06`, `S07`):** Pairs of white-painted vertical steel pipes (`Ø 0.11 m × 1.00 m` tall, `~0.35 m` apart) stand just in front of the central ramp wall at every stall bay (`~3.0 m` spacing).
   - **Stall Striping (`S06`, `S10`):** `4` longitudinal rows of crisp white `0.10 m`-wide painted **`~65°` angled parking stall lines** (`stall pitch ~2.90 m`, length `~5.2 m`; `~28–30` stalls per outer row, `~26` stalls per inner row = **`~112–116` total rooftop stalls**), plus longitudinal `0.18 m` black elastomeric expansion joint strips (`S06`).
   - **8 Central Spine Light Poles (`S06`, `S10`, `S13`):** Along `X ≈ +1.26 m` at **`Y = -50, -40, -30, -10, +10, +30, +40, +50 m`** (`LiDAR-measured tops +24.13 to +26.47 m`, i.e., `~5.0–5.5 m` pole height above deck on `0.60 m` cylindrical concrete bases), place tapered dark-bronze square steel poles carrying twin horizontal rectangular "shoebox" cutoff luminaires (`aimed East & West`).

---

## 5. Multi-View Facade Material & Color Comparison Map

Photographic color estimates below cross-reference overcast neutral daylight (`S01`, `S02`, `S06`, `S07`), blue-hour dusk (`S03`, `S04`, `S05`), and winter leaf-off nadir orthoimagery (`S10`):

| Material / Element | Exterior Locations | Cross-View Appearance (`Daylight S01/S02` vs `Dusk S03/S04` vs `Aerial S10`) | Procedural PBR Target Estimate (sRGB / Roughness) | Detailing Notes |
|---|---|---|---|---|
| **Warm Sand-Buff Architectural Precast Concrete** | Exterior columns, `1.35 m` spandrel panels, `T1`/`T2`/`T3` tower piers & `+27.83 m` elevator penthouse, ground retaining walls | Warm limestone-compatible sand-buff/tan in `S01` & `S02` (slightly warmer/darker than Rawls Hall honed limestone right beside it in `S02`!); shifts cool slate-taupe in blue-hour `S03` and warm amber under streetlamps in `S04`. | Base sRGB `~(196, 185, 166)` with subtle panel-to-panel tonal variation `(186, 175, 156)`..`(206, 196, 178)`; `Roughness ~0.78` | Smooth architectural acid-etched/sandblasted matte concrete (`very fine grain, NO coarse noisy procedural blotches`). |
| **Pale Precast Coping & Ramp Wall Caps** | Top coping blocks on `Deck 8` ramp guardwalls (`S06`, `S07`) & column/parapet arris highlights | Slightly lighter cream-grey than vertical wall panels in `S06` & `S07`. | sRGB `~(212, 206, 194)`, `Roughness ~0.74` | `0.38 m`-wide cap blocks jointed every `~1.8 m`. |
| **Weathered Light-Grey Broom-Finished Deck Concrete** | `Deck 8` open-air roof surface, interior `Decks 2–7` slabs, & portal aprons (`S06`–`S08`, `S10`) | Medium-light cool neutral concrete grey (`S06`, `S07`, `S10`) with subtle tire-track darkening along drive lanes (`NEVER black asphalt!`). | Base sRGB `~(162, 164, 162)` with subtle drive-lane wear `~(142, 144, 144)`; `Roughness ~0.88` | Crisp white `sRGB ~(232, 232, 228)` stall stripes + dark `~(45, 45, 48)` expansion joint strip. |
| **Smoked Dark-Bronze Tower Glazing** | Curtainwall shafts & return slots of `T1` (Mid-W), `T2` (NW Core), & `T3` (SW Stair) | Deep reflective smoked-bronze/espresso glass in daylight `S01` & `S02` (faintly revealing interior stair runs); transparent to warm `~2800K` landing glow at dusk `S03` & `S04` (**NOT cyan/teal!**). | Architectural glass: `IOR 1.51`, base tint sRGB `~(58, 48, 40)`, `Transmission ~0.38`, `Roughness ~0.05` | Must transmit enough light to show internal concrete/steel stairs without reading as opaque black plates. |
| **Dark-Bronze Anodized Aluminum & Pole Steel** | Curtainwall mullions/transoms, tower coping flashing, pedestrian doors, & `8` rooftop light poles | Matte dark architectural bronze-charcoal (`S01`–`S03`, `S06`). | `Metallic ~0.75`, sRGB `~(48, 42, 38)`, `Roughness ~0.34` | `~0.065 m` mullion face × `~0.12 m` depth. |
| **Safety Accents, Pipe Guardrails & Exit Booth** | Portal bollards (yellow), NW ramp pipe rails & roof bollards (white), South exit booth (white/bronze) | Bright safety yellow `~(228, 178, 32)` bollards (`S02`–`S04`), painted white `~(235, 235, 232)` pipe rails/bollards (`S03`, `S06`), matte white exit booth (`S10`). | Semi-gloss painted metal (`Roughness ~0.35`) | Keep portal signage clean and scaled (`7'-2" CLEARANCE` bar `~0.22 m` tall). |
| **Double-Tee Interior Ceiling Concrete & Luminaires** | Soffits & central girders of `Decks 2–7` visible through open slots (`S04`, `S05`, `S08`) | Medium-grey precast double-tee ribs catching soft warm-amber `~2800K` garage ceiling illumination (`S05`, `S08`). | Concrete sRGB `~(145, 142, 136)`, `Roughness ~0.85`; subtle fixture emission `~(1.0, 0.72, 0.38)` at low strength | Avoid over-bright interior point lights that blow out daytime exterior renders. |

---

## 6. Evidence-Led Construction Brief & `exterior_only` Interior / Backdrop Rules

1. **Footprint, Hierarchy & Ground Datum (`Gates 1–7`):**
   - Build inside `Asset_massing_wood_street_garage_pgw_2fa056e` with **100% of objects parented to `AssetRoot`** at `(0, 0, 0)` identity transform (`fixing baseline's missing AssetRoot`).
   - Preserve the exact 18-vertex GIS `FID 254` outer perimeter (`anchor [313.530608, -503.852303] m`), keeping `T1`, `T2`, and `T3` as full-height perimeter vertical cores and the `34.9 × 115.0 m` main block on its true `179.5°` azimuth. Keep **`min_z = 0.00 m`** everywhere (`sp_render.py` rule).
2. **Continuous Split-Sloped Decks & `13 × 2` Structural System:**
   - Replace the baseline's 8 flat pancake slabs, black asphalt, 28 mid-aisle columns, and floating narrow ramp plates with `Decks 2–8` following the exact `3.048 m` (`10'-0"`) story spacing and `3.33%` antisymmetric split-ramp profile (`Table 2`), supported on the `14` exterior columns (`G01`–`G14`) per long face and **one central spine column/girder/shear-wall line along `X ≈ +1.26 m`**, with ribbed precast double-tee soffits underneath `Decks 3–8` (`S08`).
   - Ensure the **`1`-band spandrel steps** occur sharply at **`G06` (`Y = +11.01 m`) on West** (`5` bands N -> `6` bands S) and **`G09` (`Y = -10.93 m`) on East** (`6` bands N -> `5` bands S).
3. **Glazed Towers & `exterior_only` Interior Status (`AGENT_BRIEF.md` §1.6):**
   - Inside `T1`, `T2`, and `T3`, place visible switchback stair flights, landing slabs at each `3.048 m` story, elevator hoistway doors in `T2` (`and T1`), and subtle warm-amber landing ceiling panels so all smoked-bronze glazing views pass inspection cleanly.
   - Record `interior_status.level = "partial"` (multi-level driveable/sloped open concrete parking decks, clear-span double-tee ceilings, central ramp walls, and visible stairwells inside glazed perimeter towers, while the below-grade `Deck 1` basement/pedestrian tunnel is excluded per the `sp_render.py` ground constraint).

---

## 7. Explicit Gap & Conflict Register

| Gap ID | Affected Face / Feature | Why Current Public Evidence Is Incomplete | Sources & Methods Exhausted | Constrained Construction Rule & Visual Impact |
|---|---|---|---|---|
| **G-01** | **East Elevation (`Lot 15` Frontage, `v08`–`v09`) Fine Ground-Level Egress/Signage Details** | `S11`–`S12` (`2005` East-leaning 10 cm orthophoto) and `S13` (`3DEP` LiDAR) resolve all `14` columns (`G01`–`G14`), all `5`- and `6`-band precast spandrels, the `G09 = -10.93 m` ramp step, and parked cars backing right up to the ground curb wall (`confirming zero vehicular portals`), but `10 cm/px` aerial obliquity cannot resolve small ground-level pedestrian exit signs or electrical panels. | Queried Purdue `e-Archives` (`all` collections), Purdue Campus Map/Events/For-Life CDNs, Wikimedia Commons geosearch (`600 m`), SlideShare `5394362` (`all 14 slides`), and IGIO `2005/2013/2018/2023` orthophotos; KartaView API failed SSL hostname verification and Lot 15 is a private permit lot. | **Very Low impact:** Model the continuous `~1.10 m` smooth precast ground bumper/curb wall with open `Deck 2` ventilation slots above across `Bays E01–E13`, matching the symmetric West non-portal bays (`W02–W05`). |
| **G-02** | **North Elevation Eastern Half (`X = +0.78..+18.07 m`) Ground-Level Base Detail** | `S02` & `S03` directly resolve the entire `NW Core` (`T2`) and western North bay (`v07` to `X = +0.78 m`), while Rawls Hall (`12.6 m` north) screens eye-level views of the eastern half from Grant St, and winter North shadow darkens the `12.6 m` alley in leaf-off nadir orthophotos (`S10`, `S11`). | Checked all Rawls Hall dossiers/photos (`rawls_hall`), Purdue `e-Archives`, `OSM` (`way 1093270461` 60-bike rack + service drive), and `2018` LiDAR (`S13`, confirming `+1.47 m` alley grade & `+20.39 m` parapet). | **Very Low impact:** Repeat the identical `2`-panel clear-span precast spandrel bay observed on `v07..+0.78 m` (`S02`) symmetrically across `+0.78..+18.07 m` above a solid precast ground retaining base (zero vehicular portals on North). |
| **G-03** | **Exact Contemporary Portal Header Typography on South (`W. Wood St`) & West (`S. Grant St`) Portals** | `S01`–`S04` and `S10` resolve the hanging clearance bars, yellow bollards, white pipe rails, and white South exit booth, while `S09` (`1995`) shows vintage permit signage; low pixel pitch at portal headers in `S01`/`S02` prevents reading exact `ENTER` / `EXIT` / `WOOD STREET GARAGE` font kerning. | Inspected full-res `events_rawls_nw_orig.jpg` (`S02`), `goodyclancy_rawls_orig.jpg` (`S03`), `PGW.jpg` (`S01`), `SlideShare` `1..14`, and Purdue Road School parking HTML (`7'-2" clearance`). | **Low impact:** Use clean, understated Purdue standard parking header plaques (`ENTER`, `EXIT`, `CLEARANCE 7'-2"`) over the verified portals rather than the baseline's oversized `0.70 m` floating wall text. |
| **G-04** | **Original 1980–1981 Structural Blueprints & Slide 10 Left Photo Exclusion** | Purdue GIS `Floorplans` references internal path `G:\GIS\web_pages\html_pages\PGW.html` (not publicly hosted), and `archives.lib.purdue.edu/agents/corporate_entities/992` returned `HTTP 403`. Additionally, the **left-hand inset photo on SlideShare Slide 10** shows a `4`-bay proud-column end elevation that conflicts with `PGW`'s `2`-bay clear-span North/South elevations (`S01`, `S02`, `S10`) and matches `PGNW`. | Probed Purdue Archives `bot` (`1968–2004`) & `debris` via CONTENTdm API, `collections.lib.purdue.edu`, and cross-checked all `15` Purdue GIS garage records (`quantify_exact_schedule.py`). | **Resolved / Zero exterior blocker:** Excluded the misattributed Slide 10 left inset (`S05` crops strictly to the verified `PGW` right-hand photo), and measured all structural dimensions directly from GIS `FID 254`, `10 cm` IGIO orthophotos, and `37,770` 3DEP LiDAR points. |
