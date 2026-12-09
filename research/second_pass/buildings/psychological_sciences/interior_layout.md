# Psychological Sciences Building (`psychological_sciences`) — Second-Pass Interior Layout & Evidence

**Queue rank:** 24 · **Building code:** `PSYC` · **Address:** 703 Third Street, West Lafayette, IN 47907
**Architect / Completion:** Walter Scholer & Associates, Inc. (plans dated 1978-06-12; general contractor Kettelhut Construction, Inc.; constructed 1978–1980, Peirce Hall connector completed through 1983; `BOT-1978`, `BOT-1980`, `ARCH-707`)
**Gross Building Area:** **84,878 GSF** (`7,885.4 m²` gross across 5 total levels = 1 basement + 4 above-grade stories; `BOT-2012` `bot/46235` p. 62)

### Confidence & Evidence Tag Key
- **`[E]` Photo / Official Text Verified:** Directly observed in permitted interior/exterior photographs or stated in official Purdue operational, directory, or archival documents.
- **`[M]` Measured:** Quantitatively derived from 2018 USGS 3DEP QL2 LiDAR (`LIDAR-2018`), 2-D projective facade fits (`EVENTS-PSYC-2022` RMS `0.42 px`), brick-course calibration (`PSYC-V1`), or Purdue GIS coordinate rings (`PSYC-GIS-1`, `GIS-ADA-ENTRIES`).
- **`[Est]` Bounded Architectural Estimate:** Inferred from structural bay geometry (`3.26 m` / `10'-8"` precast module), standard Walter Scholer late-1970s institutional practice, and room-number topology where public CAD plans do not exist.
- **`[Gap]` Unresolved / Non-Public:** Information held only behind campus intranet/authentication (`G:\GIS\web_pages\html_pages\PSYC.html`, `3dcartor` Space Management) or undigitised physical archives.

All local coordinates `(x, y, z)` are in **PSYC asset-local metres** (`+X` east, `+Y` north, `z = 0.00 m` = local ground median `189.804 m` NAVD88; `manifest.json` placement origin, GIS FID 239 ring `x = -38.86..+38.86 m`, `y = -24.35..+24.36 m`).

---

## 1. Floor Count, Vertical Levels & Slab-to-Glazing Discipline

### 1.1 Verified Level Count & Resolution of GIS `FID 239` Partial Level Fields
1. **Four above-grade stories + one full basement (`5` levels total) `[E][M]`:**
   - Purdue Office of Emergency Preparedness Building Emergency Plan (`OEP-2026`, rev. 2026-04-06) explicitly states: *"Psychological Sciences Building consists of **4 stories and a basement**. The 1st floor has two wings, the 2nd and 3rd floors consist of one wing, and the 4th floor is a locked animal research facility."*
   - Purdue GIS `BuildingShapesZip4` `FID 239` (`PSYC-GIS-1`) reports `NUM_LEVELS = 5` and `CountOfFLO = 5`, which includes the full basement (`1 + 4 = 5`). Gross area across all five levels is `84,878 GSF` (`7,885 m²`, `BOT-2012`), matching the sum of level footprints (`Basement ~1,580 m² [Est]` + `F1 2,161 m² [M]` + `F2 1,505 m² [M]` + `F3 1,505 m² [M]` + `F4 955 m² [M]` + `Penthouse 41 m² [M]` ≈ `7,747–7,885 m²`).
   - **Deferred lecture-hall wing (`BOT-1978`) `[E]`:** Board of Trustees contract minutes (`bot/3595-3597`, 1978-07-24) prove PSYC was built as *"Building A"* while an alternate *"Building B"* large lecture-hall wing was deferred (later fulfilled nearby by Class of 1950 Lecture Hall). Consequently, PSYC contains **no multi-tier lecture auditorium** — its largest instructional spaces are flat-floor seminar and teaching-lab classrooms of ~20–45 seats (`PSYC 1160, 2102, 2115, 2176, 3102, 3187`).
2. **Resolution of anomalous GIS `F02/F03/R` numbers (`PSYC-GIS-1` vs. `PRCE` GIS) `[M]`:**
   - `FID 239` stores partial attributes `F01 = 0, F02 = 9.3, F03 = 26.2, F04 = 0, F05 = 0, R = 36.7` (in feet). Cross-checking adjacent **Peirce Hall** (`PRCE` GIS record: `F02 = 26.1 ft [7.96 m]`, `F03 = 36.6 ft [11.16 m]`, `R = 37.0 ft [11.28 m]`) proves `26.2` and `36.7` are corrupted/inherited Peirce Hall elevation values in feet, **not** PSYC's `12.58 m` (`41.3 ft`) 3-storey or `17.00 m` (`55.8 ft`) 4-storey roofs.
3. **Floor-to-floor module from exterior glazing & LiDAR (`EVENTS-PSYC-2022`, `LIDAR-2018`) `[M]`:**
   - Projective registration of `EVENTS-PSYC-2022` (RMS `0.42 px`, `discrepancy_checklist.md` `D4`/`D14`) locks the F2 outer window recess to `z = 4.70..6.42 m` (clear glass `z = 4.92..6.40 m`) and the F3 outer window recess to `z = 8.86..10.60 m` (clear glass `z = 9.10..10.56 m`).
   - Vertical pitch between F2 and F3 sills/heads is **`4.16–4.18 m` (`13 ft 8 in` = `4.166 m`)** `[M]`. Three `4.166 m` stories reach `z = 12.50 m`, matching the 3-storey Main Block / Stem LiDAR roof deck at **`z = 12.58 m`** (`LIDAR-2018`).
   - Floor 4 rises from `z = 12.60 m` to the LiDAR F4 roof deck at **`z = 17.00 m`** (`4.40 m` / `14'-5"` high-bay laboratory/vivarium storey housing deep overhead exhaust ductwork).

### 1.2 Master Vertical Level, Slab & Ceiling Schedule
The table below establishes the evidence-locked vertical schedule. Every slab and suspended ceiling clears all exterior window openings on every face (`F1 slots z = 0.95..2.23 m`, `F2 glass z = 4.92..6.40 m`, `F3 glass z = 9.10..10.56 m`).

| Level | Room Prefix | Plan Zones Covered | Finished Floor `z` (m) | Structural Slab `z` (m) | Suspended Ceiling `z` (m) | Clear Ceiling Ht | Glazing Sill / Head `z` (m) | Basis |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| **Basement** *(not modelled)* | `B1xx` | Main Block + Stem (+ partial W Wing `[Est]`) | `-4.00` `[Est]` | `-4.30..-4.00` `[Est]` | `-1.35` `[Est]` | `~2.65 m` `[Est]` | None above `z = 0` (`-4.2 m` areaway pit at `(-22, 20)`) | `OEP-2026`, `LIDAR-2018` (`D11`) |
| **Floor 1 (Ground)** | `11xx`, `12xx` | Main Block, South Stem + W/E Vestibules, NE Strip, 1-storey West Wing + SW Bump | **`+0.15`** `[Est]` | `-0.15..+0.15` | **`+2.89`** (`+2.80` in W/E Vestibules) | `2.74 m` (`9'-0"`) `[Est]` | F1 brick slots `0.95..2.23` `[M]`; storefronts `0.15..2.55` `[M]` | `PSYC-V1`, `CAPS-BANNER-2024`, `EVENTS-PSYC-2022` |
| **Floor 2** | `21xx` | Main Block, South Stem (to Peirce `y = -24.35`), NE Stair Strip | **`+4.16`** `[M/Est]` | `+3.86..+4.16` | **`+6.80`** | `2.64 m` (`8'-8"`) `[Est]` | F2 glass `4.92..6.40` (`0.76 m` / `30"` sill above FFL) `[M]` | `EVENTS-PSYC-2022` `4.166 m` pitch; `OEP-AED-2F` |
| **Floor 3** | `31xx` | Main Block, South Stem (to Peirce `y = -24.35`), NE Stair Strip | **`+8.33`** `[M/Est]` | `+8.03..+8.33` | **`+10.97`** | `2.64 m` (`8'-8"`) `[Est]` | F3 glass `9.10..10.56` (`0.77 m` / `30"` sill above FFL) `[M]` | `EVENTS-PSYC-2022` `4.166 m` pitch; `LIDAR-2018` `12.58 m` deck |
| **Floor 4 (Vivarium)** | `41xx` | F4 West Brick Bar (`x -12.22..-3.50, y -7.6..20.88`), F4 East Precast Wing (`x -3.50..28.50, y 0.4..19.25`), NE Neck (`x 28.5..31.5, y 16.53..19.12`) | **`+12.60`** `[M]` | `+12.30..+12.60` | **`+15.35`** `[Est]` | `2.75 m` (`9'-0"`) `[Est]` | Windowless animal facility; S roof/mech doors only `[E]` | `OEP-2026`, `EARCH-2617/2621`, `LIDAR-2018` `17.00 m` deck |
| **Penthouse** | Mech / Elev | Central brick penthouse (`x -7.75..-2.95, y -1.0..+7.6`) | **`+17.00`** `[M]` | `+16.70..+17.00` | Exposed deck `~19.85` | `~2.85 m` `[M]` | Windowless brick mechanical / elevator machine room `[E]` | `EARCH-2617/2621`, `LIDAR-2018` `20.0–20.4 m` |

> **Peirce Hall F2/F3 threshold note `[M/Est]`:** At the `y = -24.35 m` southern Stem party wall, Peirce Hall's 3-storey roof deck sits at `~11.3–11.5 m` (`PRCE` F2 `~4.0 m`, F3 `~7.96 m`). Thus PSYC F2 (`+4.16 m`) aligns nearly flush with Peirce F2 (`~0.15 m` ramp/threshold), while PSYC F3 (`+8.33 m`) meets Peirce F3 (`~7.96 m`) across a short `~0.37 m` (2-riser or `1:12` ramp) transition inside the fire-door vestibule (`OEP-2026`).

### 1.3 Audit of Existing First-Pass Interior Asset (`r01` / `r02` Discrepancies)
Inspection of `audit/psychological_sciences/second_pass/r01/builder_report.json` and `cache/psychological_sciences/scratch/inspect_baseline.json` shows that the kept first-pass interior objects are **geometrically incompatible** with the real building:
1. **Wrong floor count & elevations (`PSYC_Interior_Floor_S0..S4`):** First pass placed **five** slabs inside the `12.58 m` 3-storey volume at `z = 0.28, 3.24, 6.20, 9.16, 12.12 m` (`2.96 m` pitch):
   - `S1` (`z = 3.24 m`) creates a fictitious upper floor inside the 1-storey West Wing (`4.38 m` roof deck).
   - `S2` (`z = 6.20 m`) cuts straight across every F2 window (`z = 4.92..6.40 m`), causing the bright horizontal slab line visible through `r02` glazing (`D14`).
   - `S3` (`z = 9.16 m`) sits above the F3 window sill (`z = 9.10 m`), and `S4` (`z = 12.12 m`) sits `0.46 m` below the 3-storey roof deck while **Floor 4 (`z = 12.60..17.00 m`) has zero floor slab**.
2. **Floating text primitives:** First pass left 40 `Schematic_Room_Label_*` Blender `FONT` objects and schematic partitions titled `"terrazzo and carpet"` that contradict photo-verified VCT corridors (`OEP-AED-2F`). All `S0..S4` elevations and schematic labels should be replaced or re-leveled to the Section 1.2 schedule.

---

## 2. Below grade (not modelled: sp_render ground constraint)

Per `AGENT_BRIEF.md` §1.5, no geometry may extend below `z = 0.00 m` because `sp_render` places an infinite opaque ground plane at `z = 0` that clips underground geometry. The full basement is documented here for completeness and vertical accounting:

1. **Existence, Shelter Role & Depth `[E][M][Est]`:**
   - `OEP-2026` designates the **PSYC Basement** (`B1xx`) as the primary **tornado/severe-weather shelter** for all PSYC occupants (*"Proceed to the basement… Avoid auditoriums, gymnasiums and other wide-span roofs; Move to interior hallways or rooms"*).
   - No basement windows exist above `z = 0` on any facade (`EVENTS-PSYC-2022`, `CAPS-BANNER-2024`, `CAPS-NW-2024`). LiDAR (`LIDAR-2018`, `D11`) records a single **`z = -4.2 m` depressed mechanical/egress areaway pit** at local `(-22, +20)` along the North wall of the 1-storey West Wing, corroborating a basement finished floor near **`z ≈ -4.00 m` (`~13'-1"` below F1)** `[M/Est]`.
   - `BOT-2012` (`bot/46166` p. 6, 2012-07-19) documents a campus **underground utility tunnel** running south-to-north along the plaza between PSYC and Felix Haas Hall up to the PSYC–Peirce connection (waterproofed in 2012 by Arsee Engineers, Inc.).
2. **Verified Basement Room Zoning (`OEP-2026`, `wb_shared_labs_2017.html`, `wb_elec_shop_2016.html`) `[E]`:**
   - **Physical Facilities Maintenance (`PSYC B110`):** Zone 2 Maintenance Office (`OEP-2026`: Building Deputy / Zone 2 Maintenance contact Zachary R. Wilson, `B110`).
   - **Shared Computer Lab & IT / Electronics Support (`PSYC B121–B123`):** `OEP-2026` states the basement *"houses offices, a computer lab, and an IT/electronics shop."* Departmental computing pages (`wb_shared_labs_2017.html`) identify **`PSYC B121–B123`** as a 24/7 card-access Shared Computer Lab equipped with **8 Dell Optiplex workstations** (SPSS, SAS, R, MATLAB, Office). *(Note: main Electronics Shop office is `PRCE 250` per `wb_grad_handbook_2018.pdf` p. 42, with PSYC basement bench/server support room adjacent to `B121–B123`.)*
   - **Behavioral Neuroscience Animal Research Laboratories (`PSYC B118–B182`):** `OEP-2026` lists critical basement animal rooms and chemical fume-hood alarm labs:
     - **`B118`**, **`B130, B130A, B130B`**, **`B140`**: Animal holding/procedure rooms.
     - **`B141–B149A`** (including fume-hood alarm room **`B146`**): Ingestive Behavior / Vagal Neurobiology Lab (Dr. Edward Fox, `OEP-2026`).
     - **`B151–B156A`** (including Animal Caretaker office **`B156`**, Tina M.ridgeway, and fume-hood alarm room **`B156A`**): Behavioral Neuroscience / Energy Balance Lab (Dr. Susie Swithers, `OEP-2026`).
     - **`B170–B182`** (including fume-hood alarm rooms **`B171`** and **`B173`**): Behavioral Neuroscience / Stress & Feeding Lab (Dr. Kimberly Kinzig, `OEP-2026`).

---

## 3. Public Floor Plan Status & Evidence-Constrained Circulation Skeleton

### 3.1 Public Floor Plan & Evacuation Map Availability (`[Gap]`)
- **No public CAD, PDF, or raster floor/evacuation plan is published online `[Gap]`:**
  - Purdue GIS `FID 239` (`PSYC-GIS-1`) lists `FloorPlan = G:\GIS\web_pages\html_pages\PSYC.html`, an internal campus Windows network path not exposed on the public web.
  - Purdue Space Management / 3DCartor portals require Purdue CareerAccount SSO authentication (not accessed per project rules).
  - Neither `purdue_oep_psyc_2026.html` nor Walter Scholer & Associates archival finding aids publish graphic floor plans (the OEP WordPress media attachment embedded in `purdue_oep_psyc_2026.html` is a corridor photograph, `OEP-AED-2F`, rather than a wall-mounted evacuation diagram).
- **Geometric locking from exterior & GIS/LiDAR anchors:** Despite the absence of a published floor plan, **seven independent physical anchors** lock PSYC's primary interior circulation, stairwells, elevator core, and lobby vestibules to within `±0.5–1.0 m`.

### 3.2 Seven Evidence-Locked Circulation & Core Anchors (`[M][E]`)
1. **North Main Entrance & Vestibule (`PSYC11`, `x ≈ -8.0 m, y = 24.12 m`) `[M][E]`:**
   - Registered in `PSYC-V1` (`D8`, `D18`), `CAPS-FRONT-2013`, `OSM` (`(-8.0, 24.07)`), and Purdue GIS `BldgAccessibleEntry_view` (`FID 59 / PSYC11`, local `(-5.61, 21.30)`).
   - Outer dark-bronze storefront (`~3.60 m` wide, recessed `~0.75 m` south of `y = 24.12 m` to `y ≈ 23.37 m`) comprises **east double doors (`2 × ~0.95 m`) + west clear signage sidelight (`~1.65 m`)** (`PSYC-V1`).
   - `CAPS-FRONT-2013` looks straight south through the outer storefront and shows **a second interior dark-bronze double-door airlock screen `~2.0–2.5 m` south inside** (`y ≈ 21.0–21.4 m`), opening into a warm-lit cream drywall lobby (`x ≈ -11.5..-4.5 m, y ≈ 16.5..21.2 m`).
2. **Primary North–South Circulation Axis (`x ≈ -8.0 m`) `[M][E]`:**
   - The North Main Entrance (`x = -8.0 m`), the **Central Brick Penthouse** (`x = -7.75..-2.95 m, y = -1.0..+7.6 m`), the `16.27 m` **Stem Exhaust/Service Shaft** (`x = -9.0..-7.5 m, y = -8.6..-7.55 m`), and the **3-storey South Stem** (`x = -12.24..-3.06 m`, center `x = -7.65 m`, running south to Peirce Hall at `y = -24.35 m`) all align along **`x ≈ -8.0 m`**.
   - On Floors 1–3, a continuous **North–South Stem & Spine Corridor** (`x ≈ -8.8..-6.6 m`, `~2.1–2.4 m` / `7–8 ft` clear width `[Est]`, flanked by `~3.0–3.5 m` deep offices/seminars along Stem W and Stem E on F2/F3) links the North Main Entrance directly to the Central Core and south into Peirce Hall.
3. **Primary North East–West Corridor Line (`y ≈ 16.53..19.12 m`) `[M][E]`:**
   - Locked at its east end by **`NENeck`** (`x = 28.5..31.48 m, y = 16.53..19.12 m`, `2.59 m` exterior width = `~2.0–2.1 m` interior clear corridor `[M]`, `LIDAR-2018`, `EARCH-2622`), which connects both the 3-storey Main Block (`x = -12.2..35.38 m`) and the 4th-floor East Wing (`x = -3.5..28.5 m, y = 0.4..19.25 m`) directly into the **Eastern Stairwell** (`x = 31.48..38.86 m, y = 16.53..20.75 m`).
   - Note the structural precision: a corridor running east–west at **`y ≈ 16.8..18.9 m`** leaves an exact **`5.2 m` (`17 ft`)** north perimeter room zone (`y = 18.9..24.12 m`) along the entire `43.0 m` Main Block North facade for standard perimeter faculty offices and labs!
4. **Main Block Racetrack / Double-Loaded Loop (`x = -12.2..35.38 m, y = -3.32..24.12 m`) `[Est]`:**
   - Because the Main Block is **`27.4 m` (`90 ft`) deep N–S** by **`47.6 m` (`156 ft`) wide E–W**, a single central corridor would make perimeter rooms `12.6 m` (`41 ft`) deep. In standard Walter Scholer institutional lab planning (matching `OEP-AED-2F` showing a windowless interior restroom/AED core bounded by 90° corridor corners), Floors 1–3 of the Main Block use a **double-corridor ("racetrack") loop** `[Est]`:
     - **North E–W corridor:** `y ≈ 16.8..18.9 m` (`5.2 m` north perimeter office/lab band `y = 18.9..24.1 m`).
     - **South E–W corridor:** `y ≈ 1.9..4.0 m` (`5.2 m` south courtyard office/seminar band `y = -3.3..+1.9 m`).
     - **West N–S cross-corridor:** `x ≈ -8.8..-6.6 m` (linking North Entrance, Central Core, and South Stem).
     - **East N–S cross-corridor:** `x ≈ 27.8..29.9 m` (`5.4 m` east perimeter office/lab band `x = 29.9..35.38 m`, feeding `NENeck` into the East Stairwell).
     - **Windowless central core island (`x ≈ -6.6..27.8 m, y ≈ 4.0..16.8 m`, `~12.8 m` N–S):** Houses the Central Stairwell, Passenger Elevator(s), stacked Men's/Women's Restrooms + drinking fountains + AED alcove (`OEP-AED-2F`), mechanical risers, darkrooms/sound-attenuated human-subject testing booths, and interior computer labs (`PSYC 3132`).
5. **Central Stairwell & Passenger Elevator Core (`x ≈ -7.75..-2.95 m, y ≈ -1.0..+7.6 m`) `[M][E]`:**
   - Directly beneath the `20.4 m` brick **Penthouse** (`LIDAR-2018`, `EARCH-2617/2621`). Serves **all 5 levels** (`Basement` through `Floor 4`). `OEP-2026` confirms at least one hydraulic/traction passenger/service elevator equipped with an emergency stuck-elevator alarm bell, paired with the **Central Stairwell** (`OEP-2026`: *"There are two stairwells, one to the east and one central"*).
6. **Eastern Stairwell & "Fire Chimney" (`x = 31.48..38.86 m, y = 16.53..20.75 m`) `[M][E]`:**
   - Enclosed fire-rated masonry stair tower inside the `16.4 m` **NE Brick Strip** (`OEP-2026`, `EARCH-2621`, `EARCH-2622`).
   - Daylit on upper landings by **2 recessed stair windows on the North face (`y = 20.75 m`)** (`EARCH-2621`, `k7_005`), topped by the OEP-noted **"fire chimney"** — verified in `EARCH-2622` and `LIDAR-2018` as a `1.2 × 1.2 × 0.53 m` sloped galvanized smoke-relief exhaust hood at `(35.2, 19.0)`, `z = 16.53 m` — and discharging to grade through the recessed **NE pocket exit door** (`x = 32.38 m, y ≈ 21.5 m`, `OSM`) plus roof access door `(29.8, 16.6)` onto the `12.58 m` Main roof deck.
7. **Southern Stem Ground Pass-Through Concourse (`PSYC1`–`PSYC5`) & F2/F3 Peirce Fire Doors `[M][E]`:**
   - **Ground Floor (`y = -21.9..-16.1 m`):** Symmetric 1-storey glazed West (`PSYC1`, `x = -15.8..-13.0 m`, GIS ADA `(-13.44, -19.24)`) and East (`PSYC5`, `x = -3.06..-0.2 m`, GIS ADA `(-2.62, -19.33)`) vestibules flank the Stem just north of Peirce Hall. `CAPS-BANNER-2024` proves `PSYC1` has **two adjacent recessed dark-bronze double-door bays** separated by a central red-brick pier — the **north bay** signed `"Psychological Sciences Building"` and the **south bay** signed `"Peirce Hall"` — with **unobstructed interior glass sightlines straight across the Stem lobby (`x = -15.8..-0.2 m`) to `PSYC5` daylight on the east plaza**!
   - **Floors 2 & 3 (`y = -24.35 m`):** Internal fire-rated cross-corridor double doors (`OEP-2026`: *"Fire doors connect to Peirce Hall on the 2nd and 3rd floors"*) connect the south end of the PSYC Stem corridor (`x ≈ -8.8..-6.6 m`) into Peirce Hall's north corridor, giving interior access to the Department Main Office (`PRCE 385/389`), Business Office (`PRCE 367–371`), Copy Center (`PRCE 360/385`), and Electronics Shop (`PRCE 250`) (`wb_grad_handbook_2018.pdf` pp. 41–42; `wb_copy_center_2016.html`).

---

## 4. Signature Interior Spaces & Room-Use Zoning Per Floor

### 4.1 Floor 1 (`z = +0.15 m`) — Lobbies, Two-Wing Split (`11xx` vs. `12xx`), Clinics & Labs
`OEP-2026` explicitly distinguishes Floor 1 from the upper stories: *"The 1st floor has **two wings**, the 2nd and 3rd floors consist of one wing."* Departmental network printer provisioning (`PSY-PRINTERS-2017`, `wb_printer_setup_2017.html`) independently confirms two distinct Floor 1 wing printer hubs (**`PSYC 1135`** and **`PSYC 1220`**), compared with a single hub on Floor 2 (`PSYC 2197`) and a single hub on Floor 3 (`PSYC 3119`).

1. **North Main Entrance Airlock & Reception/Waiting Lobby (`x ≈ -11.5..-4.5 m, y ≈ 16.8..24.1 m`) `[E][M]`:**
   - Entering south from Third Street through the recessed `PSYC11` dark-bronze outer doors (`x ≈ -8.0, y = 23.37 m`) and inner airlock double doors (`y ≈ 21.2 m`, visible through the glass in `CAPS-FRONT-2013`), visitors step into the F1 North Main Lobby (`FFL +0.15 m`, `2×4` acoustic ceiling `+2.89 m`, warm cream drywall, `12"×12"` cream VCT + dark walk-off mat).
   - **CAPS / Clinic Orientation (`CAPS-HOURS-2022`, `wb_caps_hours_2022.html` & `wb_caps_hours_2016.html`) `[E]`:** Official Purdue CAPS visitor instructions state: *"Walk in the front doors of the Psychological Sciences Building (PSYC) located off of Third Street, **check in at reception to the left [east]**, and **have a seat in the waiting area to the right [west]**."*
   - **`DEBRIS-2003` (`debris/65081` p. 29) `[E]`:** Shows the wall-mounted directional plaque outside **`PSYC 1120`** (*`"Purdue Psychology Treatment & Research Clinics — PPTRC / Counseling & Psychological Services — CAPS"`* with directional arrow, oak wall-mounted brochure rack, flush wood doors in dark-bronze frames, and a glazed clinic entry sidelight with horizontal mini-blinds). *(Historical note: PPTRC relocated from `PSYC 1120` to Lyles-Porter Hall Floor 2 in 2014 per `CLIN-HB-2022` p. 12, leaving CAPS clinical/counseling services and staff in `PSYC 1120`, verified current in `OEP-2026`.)*
2. **Southern Stem Pass-Through Concourse (`PSYC1`–`PSYC5`, `x = -15.8..-0.2 m, y = -21.9..-16.1 m`) `[E][M]`:**
   - A bright, high-transparency ground-floor concourse spanning `~15.6 m` east–west between the West (`PSYC1`) and East (`PSYC5`) 1-storey dark-bronze storefront vestibules (`deck 3.33 m`, `ceiling ~2.80 m`), serving both PSYC's southern spine and ground-level entry into the north end of **Peirce Hall** (`CAPS-BANNER-2024`).
   - Interior exposed red-brown brick piers/returns at the outer vestibule jambs transition to cream painted drywall, cream VCT / dark walk-off carpet mats, and recessed ceiling troffers inside the Stem.
3. **Wing `11xx` — Clinical Psychological Sciences Suite, CAPS Clinic & Practicum Classroom `[E]`:**
   - Verified rooms (`OEP-2026`, `CLIN-HB-2022`, `CLINIC-70TH-2018`, `PSY-SCHED-2019-2021`, `PSY-DIR-2026`):
     - **`1120`**: CAPS Satellite Counseling Clinic reception, waiting room & therapy/intake offices (Debra E. Jordan, Emergency Evacuation Coordinator in `OEP-2026`).
     - **`1124`**: Clinical faculty office (Dr. Jennika Noll, `PSY-DIR-2026`).
     - **`1130A`, `1130B`**: Clinical faculty offices (`1130A` Dr. Heather Ciesielski, PPTRC Director; `1130B` Dr. David Rollock — pictured in the `1130` corridor in `CLINIC-70TH-2018`).
     - **`1135`**: Wing `11xx` shared network printer / mail / workroom (`1364-1135-m602`, `PSY-PRINTERS-2017`).
     - **`1138`, `1138A`, `1138B`**: Clinical Area administrative office (`1138` Samantha Ostheimer, `CLIN-HB-2022` p. 5) and senior clinical faculty offices (`1138A` Dr. Christopher Eckhardt; `1138B` Dr. Donald Lynam).
     - **`1142`, `1148`, `1150`**: Clinical faculty offices (`1142` Dr. Dan Foti; `1148` Dr. Douglas Samuel, Director of Clinical Training; `1150` Dr. Susan South).
     - **`1160`**: Clinical Assessment & Practicum Seminar Classroom (`PSY 67900B/D/F/K` Practicum in Clinical Psychology, ~15–25 seats, flat seminar/conference table layout `[Est]`; `PSY-SCHED-2019-2021`).
4. **Wing `12xx` — Developmental / Infant Language & Behavioral Neuroscience Wing `[E]`:**
   - Verified rooms (`PSY-PRINTERS-2017`, `PSY-DIR-2026`):
     - **`1220`**: Wing `12xx` shared network printer / copy alcove (`1364-1220`, `PSY-PRINTERS-2017`).
     - **`1226`**: Infant Language Project / Developmental faculty office & observation lab suite (Dr. George Hollich — Ground-floor Third Street accessible family/infant testing access).
     - **`1230`**: Behavioral Neuroscience faculty office (Dr. Kimberly Kinzig, paired with basement lab `B170–B182`).
     - **`1242`**: Clinical/Behavioral faculty office (Dr. Jeremiah Brown).
   - **Wing assignment note (`[Est]` / `[Gap]`):** `1120` starts at the North Main Entrance (`x = -8.0`), right at the junction between the **1-storey West Wing** (`x = -38.86..-12.22 m, y = -6.67..20.93 m`, `~705 m²`, plus full-brick SW Bump `x = -38.86..-31.80, y = -3.21..0.97 m`) and the **Main Block F1** (`x = -12.22..35.38 m, y = -3.32..24.12 m`, `~1,300 m²`). Because CAPS directions place the `1120` waiting room to the **west (right)** when entering south from Third Street (`CAPS-HOURS-2022`), `1120` occupies the NW Main/West-Wing threshold while `1124–1160` and `1220–1242` occupy the two F1 wings (Main Block F1 vs. 1-storey West Wing; exact assignment of which wing carries `1130–1160` vs. `1220–1242` beyond `1120` is marked **`[Gap]`** — both wings contain perimeter offices, small testing rooms, and double-loaded `~1.8–2.1 m` VCT corridors). Inside the 1-storey West Wing (`23.1 m` E–W × `27.6 m` N–S), an `N–S` or `L`-shaped corridor loop (`x ≈ -25.0..-23.0 m` linked east at `y ≈ 16.8 m` to the North Lobby `[Est]`) serves perimeter rooms along the N/W/S brick slot windows and interior sound-attenuated testing rooms under the `4.38 m` roof deck (`FFL +0.15 m`, ceiling `+2.89 m`).

### 4.2 Floor 2 (`z = +4.16 m`) — Single Wing (`21xx`): Social & I/O Psychology, Seminar Classrooms & Restroom/AED Core
Covers the Main Block + South Stem (`~1,505 m²`, connected at `y = -24.35 m` via fire doors to Peirce Hall Floor 2; `OEP-2026`).
- **Graduate Seminar & Assessment Classrooms (`PSY-SCHED-2019-2021`) `[E]`:**
  - **`PSYC 2102`**: Primary departmental graduate seminar & instructional room (`PSY 59100FC, 60100, 60600, 62400, 63300, 64200, 66700, 66800, 68100, 68800`; ~25–35 seats, seminar/classroom tables, projector/whiteboard `[Est]`; low room number `2102` sits near the Main Core / Stem entry `[Est]`).
  - **`PSYC 2115`**: Industrial-Organizational (I/O) Psychology Seminar Room (`PSY 68000, 68200B/D`).
  - **`PSYC 2176`**: Social Psychology Seminar Room (`PSY 50600`).
- **Faculty Offices, Human-Subject Labs & Shared Support (`PSY-DIR-2026`, `PSY-PRINTERS-2017`) `[E]`:**
  - **`2120`** (Dr. Louis Tay — Well-Being & Measurement Lab), **`2124`** (Dr. Sang Eun Woo), **`2140`** (Dr. Margo Monteith — Intergroup Relations & Inclusion Lab), **`2150`** (Dr. Xinyue Zhou / Dr. Franki Kung), **`2160`** (Dr. Kipling Williams / Social lab suite), **`2197`** (Floor 2 shared network printer room `1364-2197-M600`).
- **Restroom Core & AED Alcove (`OEP-2026`, `OEP-AED-2F`) `[E]`:**
  - Located on the windowless interior core side of the 2nd-floor corridor (`OEP-2026`: *"2nd floor, in the hallway next to the restrooms"*). Directly photographed in `OEP-AED-2F`: shallow drywalled alcove with white surface-mounted Cardiac Science AED cabinet + red top strobe, perpendicular dark-umber corner guard (`~75 mm` wide, floor-to-ceiling), overhead green-lettered `EXIT` sign, semi-recessed red fire-extinguisher cabinet, wall fire-alarm horn/strobe, grey corridor waste bin, and dark/stainless bi-level wall drinking fountain outside the restroom entrances.

### 4.3 Floor 3 (`z = +8.33 m`) — Single Wing (`31xx`): Cognitive & Quantitative Psychology, Teaching Labs & Computer Lab
Covers the Main Block + South Stem (`~1,505 m²`, connected at `y = -24.35 m` via fire doors to Peirce Hall Floor 3 near the `PRCE 385` Department Main Office; `OEP-2026`, `GRAD-HB-2018`).
- **Undergraduate Research Methods Labs & Honors Classrooms (`PSY-SCHED-2019-2021`) `[E]`:**
  - **`PSYC 3102`**: Research Methods Teaching Lab & Quantitative Classroom (`PSY 20300 Intro to Research Methods` 6 lab sections/term + `PSY 40500, 50700, 60500, 60601, 63100, 63700, 64000, 64600, 69200`; ~24–32 student seats/workstations `[Est]`).
  - **`PSYC 3187`**: Undergraduate Honors Lecture & Research Methods Lab Classroom (`PSY 20300` 6 lab sections/term + `PSY 20000HONO, 22200H, 30600, 36700, 37600, 39200, 44300, 52200`; ~30–40 seats `[Est]`).
- **Shared Computer Lab (`wb_shared_labs_2017.html`) `[E]`:**
  - **`PSYC 3132`**: Departmental Shared Computer Lab housing **12 Dell Optiplex workstations** (flat-panel monitors on computer tables, 24/7 card-key access).
- **Cognitive / Mathematical Faculty Offices, Labs & Support (`GRAD-HB-2018`, `PSY-PRINTERS-2017`, `PSY-DIR-2026`) `[E]`:**
  - **`3117`** (Thesis Format Advisor Julie Smith, `GRAD-HB-2018` p. 31), **`3119`** (Floor 3 shared network printer hub `1364-psyc3119-M600`), **`3120`** (Dr. Thomas Redick — Working Memory & Attention Lab), **`3138`** (Dr. Sebastien Helie), **`3156`** (Dr. Stephen Broomell — GRID Lab), **`3166`** (Dr. Yu-Chin Chiu), **`3170`** (Dr. Anne Sereno), **`3174`** (Dr. Gregory Francis), **`3186`** (Dr. Robert Proctor — Human Performance Lab).

### 4.4 Floor 4 (`z = +12.60 m`) & Penthouse (`z = +17.00 m`) — Locked Animal Research Facility (Vivarium) & Mechanical
- **Floor 4 (`PSYC 41xx`, `~955 m²`, set back on Main Block + over northern Stem) `[E][M]`:**
  - `OEP-2026` confirms Floor 4 is a **card-restricted locked animal research facility (vivarium)** reached via the Central Elevator/Stair core (`x ≈ -7.75..-2.95, y ≈ -1.0..+7.6 m`) and Eastern Stairwell neck (`NENeck`, `x = 28.5..31.5, y = 16.53..19.12 m`).
  - Verified rooms in `OEP-2026`: **`PSYC 4121`** (Central Animal Caretaker office, Mary Alice Louise Niehaus) and **`PSYC 4149D`** (monitored chemical fume-hood laboratory). Remaining `41xx` space comprises windowless climate-controlled animal holding rooms, surgical/procedure rooms, cage-wash/autoclave support, and heavy overhead exhaust plenums feeding the 8 LiDAR-verified F4 rooftop exhaust fans/curbs (`D17`). Exterior openings are strictly solid metal service/roof doors (`x ≈ -10.8 m` orange metal door on F4 West Brick Bar S wall; `x ≈ +6.5 m` dark double-door/louver on F4 East Precast Wing S wall; `EARCH-2617`).
- **Central Brick Penthouse (`z = +17.00..20.00 m`, `x = -7.75..-2.95, y = -1.0..+7.6 m`, `~41 m²`) `[M][Est]`:**
  - Windowless brick mechanical enclosure housing elevator machine/overrun equipment and central building supply/exhaust fans (`LIDAR-2018`, `EARCH-2617/2621`).

---

## 5. Interior Materials, Colours, Lighting & Hardware Schedule

Every material below is anchored to direct interior/entrance photography (`OEP-AED-2F` [2026], `CLINIC-70TH-2018` [2018], `DEBRIS-2003` [2003], `CAPS-BANNER-2024` [2024], `CAPS-FRONT-2013` [2013], `PSYC-V1` [2014]), with pixel-sampled sRGB and recommended Blender linear albedo values (de-lighting fluorescent warm cast where noted).

| Interior Element | Photo-Verified Material & Construction | Sampled Photo sRGB | Recommended Linear RGB & Roughness | Source(s) |
| --- | --- | --- | --- | --- |
| **Corridor & Lobby Floors** | `12" × 12"` (`0.305 × 0.305 m`) **light warm cream / ivory speckled waxed VCT** (vinyl composition tile), laid orthogonal to corridor walls; dark charcoal/brown walk-off carpet mats at exterior & suite thresholds *(NOT dark charcoal terrazzo)* | Lit fluorescent `(201, 182, 151)` | **Linear `(0.58, 0.52, 0.42)`**, `roughness = 0.22` (polished wax sheen visible in `OEP-AED-2F` reflections); walk-off mats `(0.05, 0.045, 0.04)`, `roughness = 0.85` | `OEP-AED-2F`, `CLINIC-70TH-2018` `[E]` |
| **Office / Seminar / Clinic Floors** | Commercial low-pile loop carpet tile (warm taupe-grey or muted blue-grey) in faculty offices, clinic rooms, and seminar classrooms; seamless sheet vinyl / sealed epoxy in F4 vivarium `[Est]` | — | Carpet **linear `(0.16, 0.15, 0.14)`**, `roughness = 0.90` `[Est]`; F4 epoxy `(0.48, 0.48, 0.46)`, `roughness = 0.30` `[Est]` | Institutional standard `[Est]` |
| **Corridor Partitions** | Smooth painted gypsum drywall in **warm eggshell / cream-beige** throughout F1–F3 corridors and offices | Lit `(241, 231, 215)`, shaded alcove `(162, 149, 133)` | **Linear `(0.68, 0.62, 0.52)`**, `roughness = 0.65` | `OEP-AED-2F`, `CLINIC-70TH-2018` `[E]` |
| **Vestibule Masonry Returns** | Exposed modular **subdued brown-red face brick** on outer vestibule side jambs/piers (`PSYC11`, `PSYC1`, `PSYC5`), matching exterior F1 brick | — | **Linear `(0.15, 0.062, 0.054)`**, `roughness = 0.82` | `PSYC-V1`, `CAPS-BANNER-2024` `[E]` |
| **Wall Base (Cove Base)** | `4 in` (`0.10 m`) continuous **dark charcoal-brown vinyl cove base** along all VCT corridor walls | Oblique `(70–95, 58–80, 50–68)` | **Linear `(0.045, 0.035, 0.030)`**, `roughness = 0.45` | `OEP-AED-2F` `[E]` |
| **Corridor Corner Guards** | Full-height (`FFL` to ceiling grid, `~2.64 m`) **`~3 in` (`0.075 m`) dark umber-brown vinyl/metal 90° corner guards** on salient corridor corners | Direct `(51, 37, 34)` | **Linear `(0.033, 0.019, 0.016)`**, `roughness = 0.40` | `OEP-AED-2F` `[E]` |
| **Interior Doors & Frames** | **Flush medium-oak / walnut stained wood veneer doors** (`0.91 × 2.13 m` / `3'-0" × 7'-0"`) in **warm umber-brown / dark-bronze painted hollow-metal frames** (`~0.05 m` face); clinic entry `1120` adds narrow glazed sidelight with horizontal blinds; brushed chrome lever/push hardware | Frame/wood `(147, 109, 80)` | Wood leaf **linear `(0.24, 0.13, 0.07)`**, `roughness = 0.45`; hollow-metal frame **linear `(0.06, 0.04, 0.03)`**, `roughness = 0.38` | `CLINIC-70TH-2018`, `DEBRIS-2003` `[E]` |
| **Corridor Tackboards & Signage** | Large framed **dark taupe-brown fabric/cork bulletin boards** (`~1.2 m` tall) in brown wood/bronze trim; white/silver tactile ADA room plaques + blue ADA push plates; semi-recessed red fire-extinguisher cabinets; white AED box + red strobe | Tackboard `(101, 74, 48)` | Tackboard **linear `(0.13, 0.068, 0.029)`**, `roughness = 0.88` | `CLINIC-70TH-2018`, `OEP-AED-2F` `[E]` |
| **Ceilings & Lighting** | Suspended **`2 ft × 4 ft` (`0.61 × 1.22 m`) white fissured acoustic tile** in white exposed `15/16"` T-bar grid at `FFL + 2.64–2.74 m`, with flush **`2 × 4 ft` recessed flat-lens fluorescent/LED troffers** (`~3500–4000 K` neutral-warm white, spaced `~2.4–3.6 m` o.c. along corridors) and ceiling-mounted white/green **`EXIT`** signs | Shaded tile `(196, 179, 159)` | Tile **linear `(0.76, 0.75, 0.72)`**, `roughness = 0.85`; troffer lens `emission ~3500–4000 K` (moderate interior bounce so exterior daytime views are not blown out) | `OEP-AED-2F`, `CLINIC-70TH-2018` `[E]` |
| **Stairwells & Handrails** | Painted CMU / concrete pan stairs inside enclosed Central and East stair towers; painted dark-bronze / charcoal tubular steel handrails (`~0.04 m` dia. at `0.90 m` height) `[Est]` | — | Rail **linear `(0.05, 0.04, 0.035)`**, `roughness = 0.35` `[Est]` | Late-1970s Walter Scholer standard `[Est]` |

---

## 6. What Is Visible Through Exterior Glazing From Outside

Matching exterior daytime photographs (`EVENTS-PSYC-2022`, `PEIRCE-P1`, `PSYC-V1`, `CAPS-BANNER-2024`, `CAPS-FRONT-2013`, `CAPS-NW-2024`) requires distinguishing **three glazing regimes**:

1. **Southern Stem West (`PSYC1`) & East (`PSYC5`) Ground-Floor Storefront Vestibules (`y = -21.9..-16.1 m`) — HIGH PASS-THROUGH TRANSPARENCY `[E]`:**
   - `CAPS-BANNER-2024` proves that from outside `PSYC1` (looking ENE), a viewer sees **cleanly through the West storefront glass, across the `~15.6 m` Stem ground-floor concourse, and straight out the East `PSYC5` storefront glass to sunlit trees and pavement on the east plaza**.
   - **Modeling rule:** Do **not** place opaque blackout planes behind `PSYC1` or `PSYC5` storefronts, and do **not** block the `y = -21.9..-16.1 m` ground-floor Stem pass-through with solid N–S walls. Use clear architectural low-iron/tinted storefront glass (`transmission ~0.75–0.85`, `IOR ~1.50`, `roughness ~0.03`), model the dual dark-bronze double-door bays (`"Psychological Sciences Building"` north bay + `"Peirce Hall"` south bay separated by the central red-brick pier), and keep the east–west interior concourse open.
2. **North Main Entrance Storefront (`PSYC11`, `x ≈ -8.0 m, y = 23.37 m`) — SEMI-TRANSPARENT VESTIBULE DEPTH `[E]`:**
   - `PSYC-V1` (oblique daylight) shows strong sky/Hovde Hall specular reflection overlaid on the recessed west red-brick reveal jamb and white `"Psychological / Sciences / Building"` + gold slash decal; `CAPS-FRONT-2013` (head-on shaded N view) sees **through the outer glass** to the **inner dark-bronze airlock double doors (`y ≈ 21.2 m`)** and **warm-lit cream lobby wall** beyond.
   - **Modeling rule:** Use physically reflective clear/light-grey architectural glass on `PSYC11` (`roughness ~0.03`), remove any opaque backing plane at `y = 23.2 m`, and model the `~2.2 m` deep vestibule with exposed brick side returns, inner bronze airlock doors at `y ≈ 21.2 m`, and warm cream lobby partitions behind (`z = +0.15..+2.89 m`).
3. **Upper Precast Narrow Windows (F2 `z = 4.92..6.40 m`, F3 `z = 9.10..10.56 m`, `0.54 m` glass width) & F1 Brick Slot Windows (`0.48 × 1.28 m`) — DARK REFLECTIVE DAYTIME READ, ZERO SLAB INTRUSION `[E]`:**
   - Across `EVENTS-PSYC-2022`, `PEIRCE-P1`, `CAPS-BANNER-2024`, `CAPS-FRONT-2013`, and `CAPS-NW-2024`, every `0.54 m` upper window and `0.48 m` F1 brick slot reads from outside in daylight as **deep neutral-grey/bronze reflective insulated glass** (`roughness ~0.04`, low interior luminance relative to sky), with occasional light vertical blinds inside F1/F2 perimeter offices (visible in the West Wing right-hand F1 slot of `CAPS-FRONT-2013` and `CAPS-BANNER-2024`), and **never** shows a floor slab or bright horizontal band cutting across the pane.
   - **Modeling rule:** Setting F2 FFL to **`z = +4.16 m`** (ceiling `+6.80 m`) and F3 FFL to **`z = +8.33 m`** (ceiling `+10.97 m`) naturally puts all slabs in the solid precast spandrels (`2.50..4.70 m`, `6.42..8.86 m`, `10.60..12.60 m`), completely eliminating `D14` even with transmissive tinted glass! Keep perimeter room lighting modest in daytime exterior renders (or use dark neutral-grey tinted IGU glass, `transmission ~0.25–0.35`, linear tint `(0.22, 0.24, 0.25)`) so exterior views preserve the crisp dark-recess read while interior cameras see daylight through every window.

---

## 7. Summary of Explicit Gaps & Assumptions (`[Gap]` / `[Est]`)

1. **No Public As-Built Floor Plan (`[Gap]`):** Campus GIS floorplan `G:\GIS\web_pages\html_pages\PSYC.html` and Space Management portals are non-public. Exact interior partition coordinates beyond the 7 exterior/LiDAR/GIS-locked anchors (Main N Entrance `x = -8.0`, Stem South Concourse `y = -21.9..-16.1`, North E–W corridor `y ≈ 16.8..18.9` via `NENeck`, Central Core under Penthouse `x = -7.75..-2.95, y = -1.0..+7.6`, East Stairwell `x = 31.48..38.86, y = 16.53..20.75`, Stem N–S corridor `x ≈ -8.8..-6.6`, and Peirce F2/F3 fire doors at `y = -24.35`) are bounded architectural estimates (`[Est]`) aligned to the `3.26 m` (`10'-8"`) facade mullion/coffer grid.
2. **Exact Room-by-Room Coordinates & F1 Wing Numbering Polarity (`[Gap]`):** Room numbers, functions, and course/faculty assignments per floor (`B110–B182`, `1120–1160`, `1220–1242`, `2102–2197`, `3102–3187`, `4121–4149D`) are verified from official Purdue records, and `1120` (CAPS) is verified at the North Main Entrance (`x = -8.0`, reception east / waiting west). Whether the remaining `1130–1160` Clinical rooms run east into Main Block F1 while `1220–1242` occupy the 1-storey West Wing (or vice versa) is not stated in public text (`[Gap]`).
3. **Interior Views Inside Sealed Classrooms, Labs & F4 Vivarium (`[Gap]`):** Direct interior photos were recovered for the **2nd-floor corridor/restroom/AED core** (`OEP-AED-2F`), **1st-floor `1130` Clinical corridor & open office doorway** (`CLINIC-70TH-2018`), **1st-floor `1120` CAPS/PPTRC clinic entrance corridor** (`DEBRIS-2003`), **North Main Entrance vestibule** (`CAPS-FRONT-2013`, `PSYC-V1`), and **Stem South `PSYC1`–`PSYC5` pass-through concourse** (`CAPS-BANNER-2024`). No public interior photos were found inside seminar classrooms (`2102`, `3102`, `3187`), Central/East stairwell flights, or the card-locked 4th-floor animal research facility (`41xx`, restricted security/biohazard area); finishes in those rooms are marked `[Est]` from the verified PSYC corridor/office palette.

### Primary Interior Sources Consulted
- **`OEP-2026`:** Purdue Office of Emergency Preparedness, *Building Emergency Plan — PSYC* (rev. 2026-04-06), `sources/purdue_oep_psyc_2026.html`.
- **`OEP-AED-2F`:** Purdue OEP embedded 2nd-floor corridor/restroom AED photo (`AED-Location.jpg`, 2026-04), saved downscaled at `audit/psychological_sciences/second_pass/sources/OEP-2026_psyc_2f_corridor_aed_1600.jpg`.
- **`CLINIC-70TH-2018`:** Purdue Dept. of Psychological Sciences, *Clinical Psychology 70th Anniversary* flyer (`Clinic 70th Anniversary.pdf`, Wayback `20180502044230`), native embedded 1st-floor corridor photos saved at `audit/psychological_sciences/second_pass/sources/CLINIC-70TH-2018_psyc_1f_corridor_doors.jpg`.
- **`DEBRIS-2003`:** *2003 Purdue Debris Yearbook*, p. 29 (`earchives.lib.purdue.edu/digital/collection/debris/id/65081`, photos by Chris Lantz), Room 1120 interior sign & corridor doors saved at `audit/psychological_sciences/second_pass/sources/DEBRIS-2003_psyc_1120_sign_and_corridor.jpg`.
- **`CAPS-BANNER-2024` / `CAPS-FRONT-2013` / `CAPS-NW-2024` / `CAPS-HOURS-2022`:** Purdue Counseling & Psychological Services (`purdue.edu/caps`, Wayback `20130125025809`, `20220527002153`, `20240206015947`), saved in `audit/psychological_sciences/second_pass/sources/`.
- **`GIS-ADA-ENTRIES`:** Purdue Campus GIS `BldgAccessibleEntry_view` (`FeatureServer/0`, `FID 57 [PSYC1], 58 [PSYC5], 59 [PSYC11]`).
- **`CLIN-HB-2022` / `GRAD-HB-2018` / `PSY-SCHED-2019-2021` / `PSY-PRINTERS-2017` / `PSY-DIR-2026`:** Official Purdue Psychological Sciences Clinical Handbook (2022–23), Graduate Student Handbook (2018–19), Fall 2021 & Spring 2019 Course Schedules, IT Shared Labs & Area Printer Setup pages (Wayback 2016–2017), and live 2026 HHS Faculty Directory (`hhs.purdue.edu/psy/directory/`).
