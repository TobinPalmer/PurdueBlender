# Drew and Brittany Brees Student-Athlete Academic Center (`brees_student_athletic_academic_center`) — Interior Layout & Evidence Dossier

**Building:** Drew and Brittany Brees Student-Athlete Academic Center (`BRES`, Building `#1096`, `4000-WATH-1096`), including attached **Holloway Gymnasium** (`Belin Court`).
**Total Gross Area:** ~**61,085 GSF** across the two-level complex (`FID 255` ground footprint = `4,302.88 m² = 46,315.8 sq ft`; `1F` renovated academic suite = `~10,300–10,500 GSF` [`S07`, `ps_beneath_surface.txt`]; `2F` Brees Academic Performance Center = `5,350+ SF` [`ps_brees_acad.txt`]; attached Holloway Gymnasium arena, bleachers, Newell Training Room, and volleyball/wrestling locker suites occupy the remaining ~45,000 GSF).
**Architects & Contractors:**
- **1980–1982 Original Building & Holloway Gymnasium:** **Scholer Corporation**
- **2006 Holloway Gymnasium / Belin Court Renovation ($750k):** Purdue Athletics / specialty sports flooring & seating upgrade
- **2011–2012 2F Brees Expansion & Volleyball Locker Suite:** Mackey Complex project (HNTB / Scholer)
- **2018–2019 1F Academic Renovation ($2.7M, ~10,500 SF):** **Populous** (interior design & space planning; `ps_beneath_surface.txt`) with **Garmong Construction** (Construction Manager as Constructor; `S08`, `S09`).

---

## 1. Floor Count, Elevations, and `sp_render` Below-Grade Constraint

### 1.1 Verified Floor Levels (`Anchored to LiDAR S05 & West Facade Brick Courses S02`, `±0.10 m`)

| Level | Local `Z` Slab Top (m) | NAVD88 `Z` (m) | Floor-to-Floor / Clear Ceiling (m) | Coverage Across `FID 255` (`UV` Coordinates) | Primary Evidence |
| :--- | ---: | ---: | :--- | :--- | :--- |
| **Level 1 (`1F` / Ground Concourse & Court)** | **`0.00`** | `193.67` | `4.55` FTF (`2.58 m` dropped black soffits; `2.82 m` white `2×2` ACT; `11.2 m` clear under Holloway trusses) | **Entire `FID 255` footprint** (`4,302.9 m²`), except NW 2F vestibule porch `V23..V00` (which sits on hillside grade at `Z = +4.55 m`). Walk-in at grade on South, SW, East (`Weist Plaza`), and Holloway North exits; bermed into the Wooden Dr hillside on NW (`why 2019 press called unrenovated 1F "underground / a dark basement"`). | `S02`, `S05`, `S07`, `S08–S11`, `purdue_bep_bres.txt` |
| **North Vestibule Intermediate Landing (`1.5F` Entry)** | **`+1.65` -> `0.00`** | `195.32 -> 193.67` | `~2.75` clear under `+4.67 m` roof | `ENTRY / MENTOR LOCKERS` (`V02..V05`, `U=[-12.15,-2.46], V=[+31.72,+36.45]`): exterior North walk sits at `dZ ≈ +1.85 m` (`S05`), stepping down internally to `1F` (`Z = 0.00 m`) at the glazed inner vestibule doors (`S07`, `S08A`). | `S05`, `S07`, `S08A` |
| **Level 2 (`2F` — Brees Academic Performance Center)** | **`+4.55`** | `198.22` | `4.50` to `+9.05` roof deck (`~2.68 m` white `2×4` ACT ceiling) | **Brees 2-Story West Wing ONLY:** `U = [-31.93, -2.46]`, `V = [-21.00, +31.72]`, **excluding** the two 1-story roof pockets (`NE: U=[-12.15,-2.46], V=[+23.27,+31.72]` and `SE: U=[-12.15,-2.46], V=[-21.00,-6.01]`), **including** NW walk-in vestibule `V23..V00` (`U=[-35.19,-31.93], V=[+23.85,+27.52]`). Net 2F gross plate `≈ 1,245 m²` (`~13,400 GSF` incl. stairs/mechanical/offices; `5,350 SF` core academic study center). **Holloway Gymnasium (`U > -2.46 m`) has NO second floor** (open double/triple-height arena bowl). | `S02`, `S05`, `S07`, `S10B`, `ps_holloway.txt` |
| **1-Story Roofs (`M3A/B/C`)** | **`+4.62..+4.68`** | `198.32` | Parapet top `+5.02..+5.05` | Over North Vestibule/Offices, SE Classroom pocket, and South/SW Concourse apron | `S03`, `S05` |
| **2-Story Brees Roof (`M2`)** | **`+9.05`** | `202.72` | Parapet top `+9.49` | Over `2F` Brees West Wing (`sill of F2 windows = +4.83 m`, `head = +7.08/+7.22 m` — **zero slab/window conflict!**) | `S02`, `S05` |
| **Holloway Gym Roof (`M1`)** | **`+14.16`** | `207.83` | Parapet top `+14.67` (`truss bottom chord ~+11.2 m`) | Over `37.98 × 52.78 m` Holloway Gymnasium (`U = [-2.46, +35.52], V = [-20.66, +32.13]`) | `S03`, `S05`, `S11` |

### 1.2 Below Grade (Not Modelled: `sp_render` Ground Constraint)
- **Purdue GIS `FID 255` Attributes (`brees_student_athletic_academic_center_gis_feature.json`):** Explicitly records **`SB = 0` (Sub-Basement: 0)**, **`B = 0` (Basement: 0)**, **`G = 0`**, **`NUM_LEVELS = 2`**, **`CountOfFLO = 2`**.
- **Purdue BEP (`purdue_bep_bres.txt`, revised `08/25/2026`):** States *"This building is used primarily for study space on the first and second floors. Holloway Gymnasium is attached to the building..."* and directs severe-weather occupants to *"the lowest level of the building away from windows"* (`i.e., Level 1 interior windowless rooms such as Group Study Rooms, Restrooms, and Newell Training Room`). Note that Building Deputy Ben Jones's office `MACK B111` is in neighboring Mackey Arena (`MACK`), not `BRES`.
- **Conclusion:** `BRES` has **no separate sub-surface basement level below `1F` (`Z = 0.00 m`)** (`1F` itself sits below hillside grade on the NW side while at plaza grade on the S/E sides). Per Brief Section 1.5, keep all interior slabs, court floors, and partition bases at **`Z >= +0.02 m`** so `sp_render.py` never drops `SP_Ground` below `0.00 m`.

---

## 2. Public Floor Plans, Evacuation Info, and Calibrated Room-Use Zoning

### 2.1 Level 1 (`1F`, `Z = 0.00 m`) — Georegistered from Purdue BoT `Exhibit A` (`1/17/2018`, `S07`, `±0.15 m`)
`Exhibit A` (`S07`) registers directly onto `FID 255` at **`24.20 px/m`** along building-aligned `(U, V)` coordinates (`THETA = +2.735°` CCW from `+X`):

| Zone / Room Name (`Exhibit A` Label) | Documented Area (`SF` / `m²`) | Calibrated `U` Range (m) | Calibrated `V` Range (m) | Confidence | Functional & Spatial Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Entry / Mentor Lockers** | `469 SF` (`43.6 m²`) | `-12.15 .. -2.46` | `+31.72 .. +36.45` | **Plan + Photo (`S07, S08A`)** | Projecting 1-story north vestibule (`V02..V05`); exterior double doors on N (`U≈-7.3m`), side exit door on E (`V≈+33.6m`), glazed interior storefront door on S (`U≈-10.6m`) into Vanguard/Open Study spine; mentor coat/bag lockers along east/south walls (`ps_beneath_surface.txt`). |
| **Office & Learning Specialist** | `149 SF` + `170 SF` (`29.6 m²`) | `-9.80 .. -2.75` | `+27.10 .. +31.60` | **Plan + Photo (`S07, S08A`)** | Two glass-fronted advisor/specialist offices (`Sam Planz` learning specialist role cited in `ps_beneath_surface.txt`) side-by-side at north end of Vanguard Study Hall under 1-story `+4.67 m` roof. |
| **Vanguard Study Hall** | **`2,442 SF` (`226.9 m²`)** | `-12.40 .. -2.75` | `+2.85 .. +27.10` | **Plan + Photo (`S07, S08A–B`)** | Signature open collaborative study hall (`9.65 m E-W × 24.25 m N-S`) along the structural division wall with Holloway (`6 structural column pilasters @ ~4.75 m spacing`). Curved taupe lounge sofa, white round/rectangular tables, privacy study carrels along east wall. |
| **Open Study Area** | **`1,055 SF` (`98.0 m²`)** | `-21.55 .. -12.40` | `+14.90 .. +31.60` | **Plan + Photo (`S07, S08C`)** | Active collaboration lounge west of Vanguard; Old Gold TV wall with 2 white high-top parsons tables, acoustic study booths, round 4-seat study tables. |
| **iTAP Video Room** | `198 SF` (`18.4 m²`) | `-21.75 .. -16.80` | `+27.20 .. +31.60` | **Plan (`S07`)** | Enclosed technology/video room along North wall (`V01->V02`) west of Open Study. |
| **NW Enclosed Stairwell** | `~260 SF` (`24.2 m²`) | `-31.85 .. -21.75` | `+27.30 .. +31.72` | **Plan (`S07`)** | Two-flight fire stair at NW corner (`V00->V01->V02`) linking `1F`, `NW 2F Vestibule (V23..V00)`, and `2F`. |
| **Tutoring Center + Janitor** | **`813 SF`** + `27 SF` (`78.0 m²`) | `-29.25 .. -21.65` | `+16.90 .. +25.45` | **Plan (`S07`)** | `20 SPACES` modular study-cubicle grid (`2 rows × 10 carrels`) surrounded by perimeter circulation corridor on W and N; `27 SF` janitor closet at NE corner. |
| **Women's & Men's Restrooms** | `233 SF` + `209 SF` (`41.1 m²`) | `-21.55 .. -14.10` | `+9.80 .. +14.90` | **Plan (`S07`)** | Central core restrooms (`3 stalls + 2 lavs` Women; `1 stall + 2 urinals + 2 lavs` Men) + drinking fountains on north corridor wall. |
| **Group Study Suite (8 Rooms + Corridor)** | **`1,247 SF` net rooms** (`202, 130, 102, 101, 97, 97, 159, 256, 256 SF` — *see layout*) | `-29.25 .. -14.10` | `+4.35 .. +16.90` | **Plan + Photo (`S07, S09A–B`)** | West bank (`U=-29.25..-21.65`): 4 rooms north of cross-hall (`202, 130, 102, 101 SF`) + 3 rooms south (`two 97 SF SGL GROUP + one 159 SF DBL GROUP`); South-central bank (`U=-21.55..-14.10, V=+4.35..+9.80`): two large `256 SF` `DBL GROUP` boardrooms (`6-person tables`). Full-height black-framed glass storefronts (`S09`). *(Includes C.A.V.E. quiet study support.)* |
| **Dividable Flexible Classroom** | **`470 SF` + `740 SF` = `1,210 SF` (`112.4 m²`)** | `-21.55 .. -2.75` | `-4.75 .. +2.75` | **Plan + Photo (`S07, S10A`)** | `18.80 m E-W × 7.50 m N-S` seminar/classroom for up to `46–60` people (`22 @ 21 SF` West + `24 @ 31 SF` East), bisected at `U ≈ -12.3 m` by a **ceiling-hung grey folding operable partition wall** (`S10A`). |
| **Newell Training Room Suite** | **`1,091 SF`** + Hydro (`~260 SF`) + Office (`137 SF`) + Exam (`97 SF`) | `-29.25 .. -21.60` | `-12.85 .. +2.75` | **Plan (`S07`)** | Retained sports-medicine suite along West corridor (`U=-31.9..-29.3m` perimeter hall on W? Look at `S07`: `2.5 m` corridor `U=-31.85..-29.25m` runs down the entire West wall from NW Stair to SW Stair!). Hydrotherapy whirlpool tubs at north (`V=-1.0..+2.75m`), open taping/treatment area (`1,091 SF`), South Office (`137 SF`) & Exam (`97 SF`). |
| **SW Stair & Existing Unrenovated South Apron** | `~10,800 SF` (`1,005 m²`) | `-34.87 .. +22.50` | `-34.91 .. -12.85` (`-20.66` under Holloway) | **Plan edge + Text (`S07, ps_holloway.txt`)** | `SW Stair` at `U=[-31.85,-25.5], V=[-17.34,-14.8]`; 1-story South/SW apron (`V=-34.9..-17.3m`) houses the **SW Player Guest/Recruit Entry lobby**, **Volleyball Locker Suite** (added Summer 2012: locker room, living/study lounge, film breakdown room, coaches' locker room), **Wrestling Locker Suite**, and **SE Mackey Concourse / Fan Lobby**. |
| **Holloway Gymnasium (`Belin Court`)** | **~`21,550 SF` (`2,004 m²`)** | `-2.46 .. +35.52` | `-20.66 .. +32.13` | **GIS + Plan + Photo (`S03, S07, S11`)** | `37.98 m E-W × 52.78 m N-S` high-bay arena (`14.16 m` roof deck); shock-absorbing maple **Belin Court** oriented **North–South** (`court center U≈+16.5m, V≈+5.7m`), surrounded on all 4 sides by **2,288-seat** black bleachers/chairbacks (`permanent East tier + retractable W/N/S tiers`; wrestling circles on west apron when retracted, `S07`). |

### 2.2 Level 2 (`2F`, `Z = +4.55 m`) — Brees Academic Performance Center (`5,350+ SF` Academic Core; `ps_brees_acad.txt`, `ps_beneath_surface.txt`, `purdue_bep_bres.txt`, `S10B`)
No public architectural CAD plan is published for `2F` (**Gap G4**), so room geometry inside the `M2` 2-story footprint (`U = [-31.93, -2.46]`, `V = [-21.00, +31.72]`, minus the NE `[+23.27..+31.72]` and SE `[-21.00..-6.01]` 1-story roof setbacks) is constrained by the **two fixed stair cores (`NW Stair` & `SW Stair`)**, the **walk-in NW 2F Grade-Entry Vestibule (`V23..V00` off John R. Wooden Drive)**, the **West & North `F2` slit-window bays**, and **documented Purdue room records**:

| Room / Zone (`2F`) | Documented ID / Size | Plausible `UV` Assignment (`Estimate` anchored to cores & windows) | Evidence Basis |
| :--- | :--- | :--- | :--- |
| **NW 2F Walk-In Entry Lobby & Stair Landing** | `V23..V00` + `NW Stair` | `U = [-35.19, -21.75]`, `V = [+23.85, +31.72]` | **Measured shell (`S03, S05, S06A`) + `NW Stair` (`S07`)**; direct sidewalk entry off Wooden Dr (`dZ = +5.08 m`). |
| **Drew Brees `#15` Reception / Student Lounge** | Featured in `S10B` | `U = [-24.0, -13.0]`, `V = [+17.0, +27.0]` (`windowless interior lounge core`) | **Photo (`S10B`)**: full-wall Drew Brees `#15` mural, wall TV, two maple bar-height study tables with 8 black metal stools, black leather sofa, round mahogany coffee table with Motion-`P`, `2×4` ACT ceiling. |
| **Chris Ribnek Computer Technology Center** | **Room `230`** (`74-station` ITaP lab; `~2,000 SF`) | `U = [-21.5, -2.8]`, `V = [+2.0, +22.5]` (`east-central 2F zone above Vanguard/Open Study`) | **Purdue ITaP & Athletics (`ps_brees_acad.txt`, `ps_beneath_surface.txt`)**: dedicated 2005 (`60–74` desktop workstations + `bres` ITaP print release). |
| **Student-Athlete Academic Services & Advising Suite** | **Room `240`** (`Ed Howat` / Student Services) + **Room `207`** (tutor training) + advisor offices | Perimeter bays along **West `F2` slit windows** (`U = [-31.9, -24.0], V = [-20.5, +17.0]`) & **North `F2` windows** (`U = [-21.7, -12.2], V = [+26.5, +31.7]`) | **Purdue BEP (`purdue_bep_bres.txt`: `BRES 240`)**, `ps_beneath_surface.txt` (notes pre-2011 AD Morgan Burke / business staff offices converted to advising & study rooms in 2012 expansion to `5,350 SF`), aligned with West `F2` slit windows (`S01`). |
| **SW Stairwell (`2F` Landing) & Mechanical Mezzanine** | `SW Stair` + `M2-HVAC` access | `U = [-31.9, -12.2]`, `V = [-21.0, -13.5]` | **Plan (`S07` `SW Stair`)** + **LiDAR (`S05` rooftop HVAC ductwork directly overhead at `U=[-21,-12], V=[-15,-6]`)**. |

### 2.3 Building Emergency Plan (`BEP`) & Circulation Spine (`purdue_bep_bres.txt`, `S07`)
- **Revision Date:** `08/25/2026` (`Purdue Office of Emergency Preparedness`).
- **Primary Outdoor Evacuation Assembly Area (EAA):** Flagpoles **north of the building** (toward Mollenkopf plaza).
- **Secondary / Inclement Weather EAA:** **Atrium of Mackey Arena** (reached via SE concourse / Weist Plaza).
- **1F Circulation Loop (`Measured on S07`):**
  1. **West Perimeter Corridor (`2.68 m` wide, `U = -31.93..-29.25 m`, `V = -15.0..+27.3 m`):** Connects `NW Stair` straight south to `SW Stair` along the inside of the West exterior brick wall (`daylit at V = -4.35..-5.67 m` by the `F1` paired slit windows!).
  2. **North Cross-Corridor (`U = -29.25..-12.40 m, V = +25.5..+27.2 m`):** Connects `NW Stair` & West Corridor east across `Open Study Area` into `Vanguard Study Hall` and north into `Entry / Mentor Lockers` (`V02..V05`).
  3. **Group Study Central Corridor (`1.95 m` wide, `S09A`):** Runs E–W at `V ≈ +9.8..+11.7 m` and N–S at `U ≈ -21.6..-19.7 m` between glass-walled Group Study rooms.
  4. **South Classroom / Existing Concourse Spine (`V ≈ -6.5..-4.8 m`):** Runs along the south glass/drywall wall of the `Dividable Classroom` connecting the West Perimeter Corridor, `SW Stair`, and the 1-story South Locker/Spectator Concourse.

---

## 3. Interior Materials, Finishes, Colours, and Lighting (`S08`, `S09`, `S10`, `S11`)

*(Uncalibrated interior LED-lit photographic guide values — label procedural materials accordingly.)*

### 3.1 Renovated `1F` Brees Academic Suite (`2019 Populous / Garmong Palette`, `S08–S10A`)
- **Floors:** Modular linear-plank loop-pile commercial carpet (`~0.25 × 1.00 m` ashlar planks) in **multi-tone charcoal/slate grey** (`#4C4E52` medium slate, `#34363A` dark charcoal) accented with **scattered pale Purdue champagne-gold planks (`#D8CCA8`, ~6% of tiles)** (`S08A–C`, `S09A`, `S10A`); `100 mm` (`4 in`) **matte-black vinyl cove base (`#1E1F22`)** along all drywall and column bases.
- **Walls & Structural Columns:**
  - Primary partitions & 6 east structural pilasters: smooth matte **cool off-white / pale pearl-grey gypsum (`#DCDFE2`, roughness `0.78`)**.
  - Signature accent walls (`Open Study Area` TV wall `S08C`, `Office / Learning Specialist` south header/transom wall `S08A`, study-carrel lower modesty panels `S08A`): **Purdue Athletic / Old Gold satin paint (`#BA933E` / `#C49E48`, roughness `0.65`)**.
- **Interior Glazing & Storefront Systems (`S08`, `S09`):**
  - Full-height (`0.00 -> 2.75 m`) **matte-black anodized aluminum storefront mullions** (`50 mm` face × `115 mm` depth, `#1B1C1F`, roughness `0.38`, metallic `0.45`) with clear tempered glass (`transmission ~0.88`, subtle reflection) and brushed stainless-steel tubular vertical pulls (`1.0 m` tall).
- **Ceilings & Architectural Lighting (`S08`, `S09`, `S10A`):**
  - **Standard Study, Corridor & Classroom Zones (`Z = +2.82 m` AFF):** White `2 × 2 ft` (`0.61 × 0.61 m`) fine-fissured tegular **acoustic ceiling tile (ACT)** (`#EAECEF`) in white 15/16" T-bar grid.
    - *Vanguard, Open Study & Dividable Classroom:* Continuous recessed/suspended **4-inch linear LED slot luminaires** (`~2.4–4.8 m` runs, neutral-warm `3500K–4000K` white).
    - *Group Study Corridor & Rooms (`S09`):* `2 × 2 ft` recessed **volumetric architectural LED troffers**.
  - **Dropped Lounge Soffit Clouds (`Vanguard` central curved sofa & `Open Study` booth wall, `Z = +2.58 m` AFF; `S08A, S08C`):** Matte **charcoal-black painted gypsum soffit (`#282A2E`)** with suspended linear LED bars and matte-black dome pendant lights over high-top collaboration tables.
- **Key Fixed & Repeated Furniture (`S08–S10A`):**
  - *Vanguard (`S08A`):* Large S-/C-curved taupe fabric sectional sofa (`radius ~2.8 m`, `#A8A298`), white circular/rectangular laminate tables on silver bases, black molded swivel shell chairs with white tablet arms, white/grey/gold individual privacy study carrels along east wall.
  - *Group Study (`S09B`):* Built-in cantilevered white laminate perimeter workcounters (`0.74 m` high) with dual monitors and black mesh task chairs.
  - *Dividable Classroom (`S10A`):* Ceiling-hung **light-grey accordion operable partition (`#9A9EA4`)** at `U = -12.3 m`, white trapezoidal mobile tables nested into hexagonal 6-person pods, wall-mounted whiteboards and dual 75" displays (`Purdue BoilerCast` blue/black splash screen).

### 3.2 Level 2 (`2F`) Brees Academic Performance Center (`2012 Palette + 2019 Furniture Refresh`, `S10B`)
- **Floors:** Warm medium **taupe-brown textured commercial carpet (`#6D6256`)** with dark brown/black cove base.
- **Walls:** Warm cream/off-white gypsum (`#DFDBD2`) + full-height **monochrome-and-gold Drew Brees `#15` photographic vinyl wall mural** (`S10B`).
- **Ceilings & Lighting:** White `2 × 4 ft` (`0.61 × 1.22 m`) ACT grid at `Z ≈ +7.23 m` (`+2.68 m` above `2F` slab) with `2 × 4 ft` recessed lensed LED/fluorescent troffers (`3500K`).

### 3.3 Holloway Gymnasium (`Belin Court` Arena, `S11`)
- **Playing Floor (`Belin Court`, `Z = +0.02 m`):** Shock-absorbing **clear-finished natural hard maple strip flooring (`#C9965B`, roughness `0.26`)** with a wide **matte-black painted perimeter border (`#1A1B1D`)** bearing gold `BOILERMAKERS` / `BELIN COURT` baseline text and gold/black **Purdue Motion-`P`** at center court (`oriented N–S`; volleyball court `9.0 × 18.0 m` + `~4.5 m` free zone apron).
- **Bleachers (`2,288` Capacity):** Four-sided steeply raked **matte-black telescopic & permanent East bleachers (`#202124`)** with black molded polymer chairback seats (`~10–14` rows on East/West, fewer rows on North/South endlines).
- **Arena Walls:** Exposed **red-brown running-bond brick & warm buff-tan split-face CMU acoustic masonry (`#7A4638` / `#A8957C`)**, hung with horizontal rows of **black-and-gold NCAA Tournament year banners (`1981–2025`)** along the West/East upper walls and **Big Ten Conference school flags + US flag** on the North end wall (`S11`).
- **Roof Structure & Lighting (`Z = +11.20..+14.10 m`):** Exposed **deep open-web steel Warren trusses painted warm champagne-buff/tan (`#C5B08A`)** spanning `37.98 m` E–W, exposed galvanized/silver spiral round HVAC ducts (`~0.75 m` dia.), high-output `4000K` LED high-bay fixtures, and a **center-hung 4-sided black LED video/scoring gondola** (`bottom at Z ≈ +8.2 m` over center court; `S11`).

---

## 4. What Is Visible Through Exterior Glazing (`Glazing-Support Specification`)

Because BRES & Holloway were designed by Scholer Corporation as a low-fenestration brick athletic complex (`zero exterior windows in Holloway's arena bowl; narrow 0.61 m tinted slit windows on Brees`), exterior views look into **very specific, tightly bounded interior zones**:

1. **West `F1` Paired Slit Windows (`V = -4.35 m & -5.67 m`, `Z = +1.05..+2.60 m`, `S01`, `S07`):**
   - Look across the **`2.68 m`-wide West Perimeter Corridor** (`U = -31.93..-29.25 m`): from outside, faint `3500K` linear ceiling light on a **pale pearl-grey interior corridor wall (`#DCDFE2`)** at `U = -29.25 m` and dark charcoal carpet at `Z = 0.00 m` read dimly behind the `35%`-transmission bronze-tinted glass. **No slab or cross-wall may bisect `V = -4.35` or `-5.67 m`!**
2. **West `F2` Slit Windows (`V = +2.35 m`, `-4.35 m`, `-5.67 m`, and south pair `~ -11.7/-13.0 m`; `Z = +4.83..+7.08 m`, `S01`, `S02`):**
   - Look into `2F` advising offices / study rooms: the `2F` floor slab (`Z = +4.41..+4.55 m`) sits **`0.28 m` safely below** the `+4.83 m` window sill, and the `2F` ACT ceiling (`Z = +7.23 m`) sits **`0.15 m` safely above** the `+7.08 m` glass head! Behind the tinted glass, warm cream interior office walls (`#DFDBD2`) and subtle vertical blind/partition depth prevent any black-void or sky-leak artifacts.
3. **North Entry Vestibule (`V03 -> V04` double doors & `V04 -> V05` side door; `S07`, `S08A`):**
   - Clear/lightly tinted aluminum entrance doors look into the brightly lit `Entry / Mentor Lockers` vestibule (`pearl-grey walls, matte-black locker cabinetry, warm interior storefront glow from Vanguard Study Hall beyond`).
4. **NW `2F` Entry Door (`V24 -> V25`), SW Guest/Recruit Entry (`V20 -> V21`), and SE Weist Plaza Fan Entrance (`V07 -> V08`):**
   - Recessed bronze-tinted entrance doors backed by enclosed entry vestibules (`floor slab + interior drywall vestibule partition 3–4 m behind glass + subtle ceiling troffer plane`) so oblique exterior renders never see into raw backfaces or across into empty voids.

---

## 5. Explicit Interior Gaps and Modeling Assumptions

1. **Unrenovated `1F` South/Southwest Apron (`V = -34.91..-14.80 m`):** `Exhibit A` (`S07`) labels this area `EXISTING` without internal partition lines; Purdue Athletics (`ps_holloway.txt`) confirms it contains the 2012 Volleyball Locker Suite (locker room, living/study lounge, film room, coaches' locker room), Wrestling support spaces, SW Guest/Recruit Entry lobby, and SE Mackey concourse connection. Any room subdivisions inside `V < -14.8 m` are **programmatic estimates** and must be labeled `estimate`.
2. **Level 2 (`2F`) Internal Partition Lines:** While `2F` total academic area (`5,350 SF`), key room numbers (`Rm 230` 74-station Ribnek Computer Lab, `Rm 240` Student Services, `Rm 207`), stair cores (`NW` & `SW`), and `Drew Brees #15 Lounge` finishes (`S10B`) are verified, exact `2F` stud-wall coordinates are **estimates** aligned to the exterior `F2` window piers so no partition ever intersects a window opening.
3. **Newell Training Room Interior Finishes:** `Exhibit A` (`S07`) provides exact room boundaries, hydrotherapy whirlpool tubs, Office (`137 SF`), and Exam (`97 SF`), but no interior photograph of Newell was published; athletic rubber/vinyl flooring and off-white walls are standard **estimates**.
