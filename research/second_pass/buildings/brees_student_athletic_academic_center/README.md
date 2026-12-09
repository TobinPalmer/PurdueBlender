# Drew and Brittany Brees Student-Athlete Academic Center (`brees_student_athletic_academic_center`) — Second-Pass Exterior Research Dossier

**Status:** Construction-ready second-pass exterior dossier (with explicit evidence-backed gap register; paired interior dossier in [`interior_layout.md`](interior_layout.md))
**Queue Rank:** 154 (`Rossen`, `exterior_only` mode in `buildings.json`; full interior evidence also documented per user request of 2026-12-08)
**Official Building Name:** Drew and Brittany Brees Student-Athlete Academic Center (Purdue GIS `BUILDING_N`: `Drew & Brittany Brees Student Athletic Center`; athletics branding since 2016: `Brees Academic Performance Center`, sharing `FID 255` with attached **Holloway Gymnasium**)
**Abbreviation / Facility ID:** `BRES` / `4000-WATH-1096` (Building `#1096`)
**Street Address:** 1000 N. John R. Wooden Drive, West Lafayette, IN 47907-2118
**Target Reference Condition:** Present-day completed exterior & interior state (2019–2026, following the 2006 Holloway/Belin Court renovation, 2011–2012 Mackey Complex / Brees 2F naming & expansion, and 2018–2019 Populous / Garmong 1F renovation)

---

## 1. Identity, Architectural History, and Asset Boundaries

### 1.1 Chronology and Naming Reconciliation
- **1980–1982 (Original Construction — Intercollegiate Athletic Facility / MPAF):** Designed by **Scholer Corporation** (Walter Scholer & Associates) and completed in 1982 (`Purdue GIS BUILT = 336614400000` ms = Sept 1980 start; Purdue Libraries / Athletics histories confirm 1982 completion) as the **Intercollegiate Athletic Facility (IAF)** (also called the Multi-Purpose Athletic Facility in 1982–1983 NCAA tournament records), spanning approximately **61,085 GSF** across a two-story western academic/operations wing, a one-story northern/southern concourse apron, and an eastern double-height competition gymnasium.
- **Holloway Gymnasium & Belin Court (East High Bay):** Named in honor of 1948 alumnus **Bob Holloway** ($2M gift to the Mackey Complex project). Home to **Purdue Volleyball** and **Purdue Wrestling**. Renovated in 1995 (scoreboards), 1997 (floor), 1998 (permanent east bleachers & wheelchair seating), **Summer 2006** ($750,000 renovation adding shock-absorbing maple **Belin Court** and expanding seating from 1,696 to **2,288** with black bleachers and chairbacks), and **Summer 2012** (volleyball locker suite, team lounge/film room, and coaches' locker room) (`ps_holloway.txt`, `S11`).
- **Drew and Brittany Brees Student-Athlete Academic Center (West Two-Story Wing):**
  - **2004–2005:** Athletics academic learning center opened Aug 2004 on the second floor; the **74-station Chris Ribnek Computer Technology Center** (operated by ITaP, Room 230) was dedicated in 2005 (`ps_brees_acad.txt`).
  - **2011–2012:** Following a **$2.0M gift** from Purdue alumnus quarterback **Drew Brees** and **Brittany Brees**, the facility was named the **Drew and Brittany Brees Student-Athlete Academic Center** (with brushed gold 3D pin-mounted letters installed on the West fascia facing John R. Wooden Drive, `S01`), and a 2012 2F renovation expanded academic study space from 3,150 SF to **5,350 SF** (`ps_brees_acad.txt`).
  - **2018–2019 First Floor Renovation ($2.7M Gift Funds):** After football operations vacated the ground floor for the new **Kozuch Football Performance Complex** (`KFPC`, 2017) north of Mollenkopf, the Purdue Board of Trustees approved on **Feb 9, 2018** (`Exhibit A` plan dated `1/17/2018`) a **$2,700,000** renovation of **~10,300–10,500 GSF** on the first floor (retaining a portion of the **Newell Training Room** for volleyball, wrestling, and Olympic sports). Designed by **Populous** (`ps_beneath_surface.txt`) and built by CMc **Garmong Construction** (`July 2018 – Feb 2019`, operational March 2019; `garmong_brees_wp.json`, `S07–S10`).

### 1.2 Precinct Context and Neighboring Asset Boundaries (`S03`, `S04`, `S06`)
**CRITICAL BOUNDARY RULE:** Official Purdue GIS `FID 255` (`BRES`) encloses **both** the western Brees Academic Center wings **and** the attached eastern **Holloway Gymnasium** within a single 26-vertex footprint (`4,302.88 m² = 46,315.8 sq ft` ground footprint; `~61,085 GSF` total across `1F + 2F`). There is **no separate Holloway Gymnasium `.blend` asset** in `modular/manifest.json`. Therefore `Asset_brees_student_athletic_academic_center` owns the entire `FID 255` envelope (`Brees + Holloway`), bounded by:
- **West (`U = -35.19 to -31.93 m`):** **N. John R. Wooden Drive** (`sidewalk at U ≈ -38..-36 m`), across which rises the east brick arcade and light standards of **Ross-Ade Stadium** (`ross_ade`, `FID 404`).
- **Southwest Plaza (`U = -36..-24 m, V = -44..-34 m`):** Brick/concrete pedestrian plaza featuring the bronze **John R. Wooden Statue** (`dedicated Sept 24, 2016`), situated ~6 m south-southwest of `V20(-33.225, -35.284)` (`S03`, `S06B–C`). Do not model the Wooden Statue inside `Asset_brees_student_athletic_academic_center` (site precinct furniture).
- **North (`V > +36.4 m`):** Landscaped lawn, row of mature deciduous shade trees north of Holloway (`V05->V06`), curved concrete pedestrian walks, and **Mollenkopf Athletic Center** (`MOLL`, `FID 936`, ~110 m north).
- **East (`U > +35.52 m`):** A **10–12 m wide paved pedestrian concourse** separating Holloway Gymnasium's East wall (`V06->V07`) from the curved 2011 **Mackey Arena Student-Athlete Development Center (`SDAC` / Spurgeon / Kingery)** and opening southeast onto **Sally & Bob Weist Plaza** (`S03`, `S04`, `S06D`).
- **Southeast / South Interface with Mackey Arena (`V07->V08->V09->V10->V11`, `mackey_arena`, `FID 873`):** At `V08->V09->V10` (`U = +13.86..+22.50 m, V = -28.27..-20.66 m`), BRES's 1-story southeast concourse apron directly abuts Mackey Arena's curved northwest brick concourse wall (`S03`, `S04`). Keep BRES geometry strictly inside or flush with `FID 255` (`V07..V12`) so it never clips into `Asset_mackey_arena`.

---

## 2. Coordinate Frames, Rectilinear `UV` Calibration, and 26-Vertex Footprint

### 2.1 Local Asset Frame and Building-Aligned `UV` Frame (`Measured`)
- **Project Geographic Transform:** `LON0 = -86.9137`, `LAT0 = 40.4274`, `SX = 84810.6041653993 m/deg`, `SY = 111040.0 m/deg`.
- **Manifest Placement Origin (`local (0,0)`):** `world_xy = [-243.35271339058767, 745.9921385884661]` m (`bbox center of FID 255`). Preserve this exact origin and `AssetRoot` identity transform.
- **Exact Rectilinear Building Rotation (`THETA`):** Every edge of `FID 255` is orthogonal to **`±0.004 m`** along azimuth **`THETA = +2.735°` CCW from `+X` East** (`cos θ = 0.998861`, `sin θ = 0.047717`):
  - `+U` ("Building East", `E 2.735° N`): `U = X cos θ + Y sin θ`
  - `+V` ("Building North", `N 2.735° W`): `V = -X sin θ + Y cos θ`
  - Inverse to local Blender `(X, Y)`: `X = U cos θ - V sin θ`, `Y = U sin θ + V cos θ`.
- **Vertical Datum (`Z = 0.00 m`):** `Z0 = 193.673 m NAVD88` (`635.41 ft US survey`), measured from `n = 3,244` Class-2 2018 LiDAR ground returns across the level **South, Southwest, and East pedestrian concourses** (`South SE med = 193.48 m`, `South SW med = 193.70 m`, `East concourse med = 193.74 m`; `S05`). **SP_Ground Rule:** Keep all geometry in `Asset_brees_student_athletic_academic_center` at **`Z >= 0.00 m`** so `sp_render.py` places `SP_Ground` flush at `Z = 0.00 m` without creating a false plinth.

### 2.2 Complete 26-Vertex `FID 255` Perimeter Schedule (`Measured`, `S03`, `S07`)

| Edge | From -> To | Local `(X1, Y1)` -> `(X2, Y2)` (m) | Aligned `(U1, V1)` -> `(U2, V2)` (m) | Length (m) | Outward Normal | Architectural Role |
| :--- | :--- | :--- | :--- | ---: | :--- | :--- |
| **E00** | `V00 -> V01` | `(-33.122, 25.969) -> (-33.321, 30.161)` | `(-31.845, 27.520) -> (-31.844, 31.716)` | **4.20** | `-U` (West) | West wall of NW Stair (`north of 2F vestibule`) |
| **E01** | `V01 -> V02` | `(-33.321, 30.161) -> (-13.644, 31.102)` | `(-31.844, 31.716) -> (-12.145, 31.718)` | **19.70** | `+V` (North) | North 2-story Brees wall (`Stair, iTAP, Open Study`) |
| **E02** | `V02 -> V03` | `(-13.644, 31.102) -> (-13.870, 35.824)` | `(-12.145, 31.718) -> (-12.145, 36.445)` | **4.73** | `-U` (West) | West return of 1-story North Entry / Mentor Vestibule |
| **E03** | `V03 -> V04` | `(-13.870, 35.824) -> (-4.196, 36.287)` | `(-12.145, 36.445) -> (-2.460, 36.446)` | **9.69** | `+V` (North) | North face of 1-story Entry Vestibule + barrel canopy |
| **E04** | `V04 -> V05` | `(-4.196, 36.287) -> (-3.991, 31.974)` | `(-2.460, 36.446) -> (-2.460, 32.128)` | **4.32** | `+U` (East) | East return of North Vestibule (`side egress door`) |
| **E05** | `V05 -> V06` | `(-3.991, 31.974) -> (33.944, 33.786)` | `(-2.460, 32.128) -> (35.517, 32.128)` | **37.98** | `+V` (North) | Holloway Gymnasium North high-bay brick/fascia wall |
| **E06** | `V06 -> V07` | `(33.944, 33.786) -> (36.458, -18.938)` | `(35.517, 32.128) -> (35.513, -20.656)` | **52.78** | `+U` (East) | Holloway Gymnasium East high-bay wall (`Weist concourse`) |
| **E07** | `V07 -> V08` | `(36.458, -18.938) -> (23.457, -19.559)` | `(35.513, -20.656) -> (22.497, -20.656)` | **13.02** | `-V` (South) | Holloway SE corner / Main Fan Entrance bay (`Weist Plaza`) |
| **E08** | `V08 -> V09` | `(23.457, -19.559) -> (23.821, -27.165)` | `(22.497, -20.656) -> (22.497, -28.270)` | **7.61** | `+U` (East) | 1-story SE concourse east wall (`abuts Mackey NW curve`) |
| **E09** | `V09 -> V10` | `(23.821, -27.165) -> (15.198, -27.578)` | `(22.497, -28.270) -> (13.865, -28.272)` | **8.63** | `-V` (South) | 1-story SE concourse step (`abuts Mackey NW concourse`) |
| **E10** | `V10 -> V11` | `(15.198, -27.578) -> (15.420, -32.282)` | `(13.865, -28.272) -> (13.863, -32.981)` | **4.71** | `+U` (East) | 1-story South apron east step (`west of Mackey ticket wing`) |
| **E11** | `V11 -> V12` | `(15.420, -32.282) -> (-14.732, -33.724)` | `(13.863, -32.981) -> (-16.324, -32.983)` | **30.19** | `-V` (South) | Main 1-story South concourse / locker / support facade |
| **E12–E19** | `V12 .. V20` | `(-14.732, -33.724) .. (-33.225, -35.284)` | `(-16.324, -32.983) .. (-34.871, -33.658)` | **23.84** | `-V` / `±U` | Stepped 1-story SW south face (`2 projecting 4.44m & 2.56m piers`) |
| **E20** | `V20 -> V21` | `(-33.225, -35.284) -> (-34.005, -18.981)` | `(-34.871, -33.658) -> (-34.872, -17.337)` | **16.32** | `-U` (West) | 1-story SW West facade (`Recruit/Guest Entry behind Wooden Statue`) |
| **E21** | `V21 -> V22` | `(-34.005, -18.981) -> (-31.068, -18.841)` | `(-34.872, -17.337) -> (-31.931, -17.337)` | **2.94** | `+V` (North) | 1-story SW wing north step back to 2-story Brees West wall |
| **E22** | `V22 -> V23` | `(-31.068, -18.841) -> (-33.031, 22.296)` | `(-31.931, -17.337) -> (-31.930, 23.847)` | **41.18** | `-U` (West) | **Principal 2-story Brees West Facade (`Sign, Ivy, Banner, Slit Windows`)** |
| **E23–E25** | `V23->V24->V25->V00` | `(-33.03, 22.30) .. (-33.12, 25.97)` | `(-31.93, 23.85) .. (-31.85, 27.52)` | **10.27** | `-V/-U/+V` | **2F West Grade-Entry Vestibule** (`3.26m deep × 3.67m wide` off Wooden Dr) |

---

## 3. Roof, Massing, and LiDAR Dimensional Constraints (`S03`, `S05`, `S06`)

### 3.1 Three-Tier Stepped Massing (Replaces First-Pass Flat 11.5 m Extrusion!)
**CRITICAL FINDING:** The first-pass model extruded the entire 26-vertex polygon to a single uniform `11.50 m` flat block. Segmented 2018 USGS/Indiana QL2 LiDAR (`tile in2018_29951885_12`, `CRS EPSG:2966 / NAVD88 Geoid12B ftUS`, `118,446` cropped points; `S05`) and 2023 3-inch leaf-off orthophotography (`S03`) prove that `FID 255` consists of **three distinct flat-roofed architectural masses** plus rooftop mechanical penthouses:

| Mass ID | Building Zone | `UV` Plan Extent (m) | Roof Deck `Z` (m) | Parapet Coping Top `Z` (m) | Fascia / Parapet Band | Supporting Evidence |
| :--- | :--- | :--- | ---: | ---: | :--- | :--- |
| **M1 (High Bay)** | **Holloway Gymnasium** (`East Block`) | `U = [-2.46, +35.52]` (`37.98 m`), `V = [-20.66, +32.13]` (`52.78 m`) | **`+14.16`** (`p10..p90: 14.03..14.31`) | **`+14.67`** (`~48.1 ft`; GIS `R = 47.6 ft = 14.51 m`) | `~2.41 m` dark bronze ribbed fascia (`Z = +12.26..+14.67 m`) over red brick (`Z = 0..+12.26 m`) | `S03`, `S05` (`n=7,826` pts), `S06A` |
| **M1-P1 / M1-P2** | **Holloway Barrel Exhaust Penthouses (×2)** | **North:** `U=[18.2, 21.3], V=[13.7, 20.5]` (`3.1 × 6.8 m`); **South:** `U=[18.8, 21.8], V=[-8.9, -2.1]` (`3.0 × 6.8 m`) | Base curb on `+14.16` deck | **`+16.80` (N) / `+16.74` (S)** (`+2.6 m` above deck) | Dark charcoal arched/barrel metal housing + white north/south end louvers/duct caps | `S03`, `S05` (`n=108` pts), `S06A` |
| **M2 (2-Story)** | **Brees Academic Center** (`West Block + NW 2F Vestibule`) | Main: `U = [-31.93, -2.46]`, `V = [-21.00, +31.72]`, **minus** NE & SE 1-story pockets (`U = [-12.15, -2.46]`, `V = [+23.27, +31.72]` & `V = [-21.00, -6.01]`); plus NW `V23..V00` (`U=[-35.19,-31.93], V=[+23.85,+27.52]`) | **`+9.05`** (`p10..p90: 8.93..9.17`) | **`+9.49`** (`~31.1 ft`; `p90 = 9.67 m`) | `2.41 m` (`16 ribs + 0.17 m cap`) dark bronze ribbed fascia (`Z = +7.08..+9.49 m`) over red brick | `S01`, `S02`, `S03`, `S05` (`n=5,340` pts), `S06A–B` |
| **M2-HVAC** | **Brees SW Rooftop RTU & L-Ducts** | `U = [-21.1, -12.2]`, `V = [-14.8, -6.3]` (on `M2` roof just west of SE pocket) | Curbs on `+9.05` deck | **`+10.00` med / `+10.62` max** | Silver/white insulated rectangular supply/return L-ductwork & compact RTU | `S03`, `S05` (`n=166` pts) |
| **M3A (1-Story N)** | **North Entry Vestibule & Offices** | Vestibule `V02..V05` (`U=[-12.15,-2.46], V=[+31.72,+36.45]`) + recessed 1-story office roof (`U=[-12.15,-2.46], V=[+23.27,+31.72]`) | **`+4.67`** (`p10..p90: 4.62..4.76`) | **`+5.05`** (`~16.6 ft`) | `~1.25 m` dark bronze ribbed fascia (`Z = +3.80..+5.05 m`) over red brick; dark **barrel entry canopy** projects north `~3.8 m` (`V=+36.45..+40.2 m`, crown `Z≈+4.1 m` / `+2.2 m` above `+1.9 m` north walk) | `S03`, `S05` (`n=411` pts), `S07` |
| **M3B (1-Story SE Pocket)** | **Central-SE 1-Story Roof Pocket** | `U = [-12.15, -2.46]`, `V = [-21.00, -6.01]` (`9.69 × 15.0 m` low roof over eastern half of Dividable Classroom & corridor) | **`+4.68`** | **`+5.05`** | Enclosed on W/N by `M2` 2-story brick/fascia return walls and on E by `M1` Holloway West wall | `S03`, `S05` (`n=483` pts), `S07` |
| **M3C (1-Story S/SW)** | **South & SW Concourse / Guest Entry Apron** | `V08..V22` (`U = [-34.87, +22.50]`, `V = [-34.91, -20.66]`, plus `U = [-34.87, -31.93]` up to `V = -17.34`) | **`+4.62`** (`p10..p90: 4.55..4.73`) | **`+5.02`** | `~1.30 m` dark bronze ribbed fascia (`Z = +3.72..+5.02 m`) over red brick + `0.42 m` pale concrete/limestone base plinth | `S03`, `S05` (`n=3,211` pts), `S06B–C` |

### 3.2 Perimeter Grade & West Hillside Berm (`Measured`, `S01`, `S02`, `S05`)
- **Level Concourses (`Z ≈ 0.00 m`):** South Plaza (`dZ = -0.19 to +0.03 m`), East Weist Concourse (`dZ = +0.07 m`), and North of Holloway (`dZ = +0.16 m`) sit at `Z ≈ 0.00 m`.
- **John R. Wooden Drive Hillside Berm (`West & NW`):** Natural grade along `V22 -> V23` rises from `dZ = +0.83 m` at `V = [-10, -5] m` (where F1 windows are exposed at `S01` right) to `dZ = +1.56 m` at `V = [0, +5] m`, `+2.49 m` at `V = [+5, +10] m`, `+4.31 m` at `V = [+10, +15] m`, and **`+4.59 to +5.08 m`** at `V = [+15, +28] m` (`2F` walk-in level at `V23..V26`!).
- **Modeling Constraint (`sp_render`):** Do **not** model terrain/berms below `Z = 0.00 m`. Inside `Asset_brees_student_athletic_academic_center`, carry the exterior brick shell cleanly down to `Z = 0.00 m` on all faces (with a `0.40 m` concrete/limestone base plinth on level `Z = 0` faces), or if modeling the narrow attached grass berm strip strictly inside/against `U = [-34.8, -31.93], V = [-17.3, +23.8]`, keep its bottom face strictly at **`Z = +0.01 m`** (never `< 0.0 m`) and do not exceed verified `local_bounds_m`! Leaving campus terrain outside the building asset (the project standard) while omitting buried F1 windows north of `V = -4.0 m` (exactly as the real building omits them!) is cleanest and preserves exact `FID 255` bounds.

---

## 4. Per-Face and Per-Floor Exterior Opening Schedules

Every run below specifies its starting corner, direction along `U` or `V`, exact opening count, dimensions, sill/head elevations relative to `Z0 = 193.673 m NAVD88`, and supporting source IDs (`S01–S07`). Obscured or unphotographed runs are marked explicitly rather than invented by mirroring.

### 4.1 West Facade — Principal 2-Story Brees Elevation (`E22: V22 -> V23`, `U = -31.93 m`, `V = -17.34 -> +23.85 m`, `L = 41.18 m`, normal `-U` facing John R. Wooden Drive; `S01`, `S02`, `S06A–B`, `S07`)
Reading **North -> South** (`V = +23.85 m` at `V23` down to `V = -17.34 m` at `V22`):
1. **North Ivy & Banner Zone (`V = +19.5 m` down to `V = +3.2 m`, span `~16.3 m`):**
   - **Level 1 (`F1`, `Z = 0.00..+4.55 m`):** **0 openings** (`solid brick retaining/basement-grade wall`, buried externally by the Wooden Dr hillside berm rising `+2.2 -> +4.8 m`; confirmed by solid unfenestrated west wall along `Tutoring` & `Group Study Rooms` on `S07`).
   - **Level 2 (`F2`, `Z = +4.55..+7.08 m`):** Dense climbing **Boston ivy** (`Parthenocissus tricuspidata`) covers `V ≈ +3.2..+19.5 m` from berm top up onto the ribbed fascia (`up to Z ≈ +9.45 m` over the banner), surrounding the recessed/framed horizontal **`CHAMPIONS / P / SCHOLARS / CITIZENS` athlete collage banner** centered at `V ≈ +11.2 m`, `Z = +5.90..+8.30 m` (`width ~5.80 m × height ~2.40 m`; top edge `~1.15 m` below parapet cap, spanning across the brick-to-fascia transition; `S01`, `S02`). Far north end (`V = +19.5..+23.85 m`, left of the main ivy tower in `S01`) has lower ivy up to `Z ≈ +7.2 m` below exposed dark-bronze ribbed fascia (`0` visible windows).
2. **Central Signage & Single-Slit Transition Bay (`V = +3.2 m` down to `V = -4.2 m`, span `7.4 m`):**
   - **Single `F2` Slit Window (`V_center ≈ +2.35 m`, immediately south of the main ivy block, `S01`, `S02`):**
     - Clear masonry opening width **`0.61 m` (`3 bricks = 24 in`)**, height **`2.25 m`** (`sill Z = +4.83 m`, `head Z = +7.08 m` brick line + **`0.14 m` dark-bronze lintel hood notching 1 rib into the fascia to `Z = +7.22 m`**).
     - Frame: dark architectural bronze aluminum (`45 mm` sightline), single fixed tinted vision lite (no horizontal rail), **recessed `0.105 m` (`4 in`)** behind outer brick face with sloped grey precast sill (`0.07 m` thick, `0.035 m` projection) over a `0.20 m` soldier-brick apron.
     - **Level 1 (`F1`) directly below (`V = +2.35 m`):** **0 windows** (`solid brick`; `S01`, `S07` `Group Study` west wall).
   - **Solid Brick Signage Span (`V = +2.0 m` down to `V = -4.0 m`, `6.0 m = ~29.5 bricks` wide):**
     - **0 openings** on `F1` and `F2`. Above this span on the dark-bronze fascia (`V_center ≈ -0.8 m`, `Z_center ≈ +8.15 m`) sits the two-line 3D brushed satin gold lettering:
       - Line 1 (`Z = +8.15..+8.63 m`, cap height **`0.48 m`**, length `~7.2 m`): `DREW and BRITTANY BREES`
       - Line 2 (`Z = +7.72..+8.02 m`, cap height **`0.30 m`**, length `~5.9 m`): `Student-Athlete Academic Center` (`S01`, `S02`).
3. **South Paired-Slit Bays (`V = -4.2 m` down to `V = -17.34 m`, span `13.14 m`; `S01`, `S02`, `S06A–B`):**
   - **Paired Slit Group 1 (`V_centers = -4.35 m` and `-5.67 m`; `0.61 m` window + `0.71 m` [`3.5-brick`] central pier + `0.61 m` window = `1.93 m` total pair width):**
     - **`F2` Pair:** Both `0.61 m × 2.25 m` (`sill Z = +4.83 m`, notched lintel hood to `Z = +7.22 m`), `0.105 m` brick reveal, precast sills (`S01`, `S02`).
     - **`F1` Pair (directly plumbed below `F2` pair at `V = -4.35 m` & `-5.67 m`):** Both **`0.61 m × 1.55 m`** (`sill Z = +1.05 m`, flat brick lintel head `Z = +2.60 m`, leaving a `2.23 m` [`33-course`] solid brick spandrel below `F2` sill; `S01`, `S02`). *(Note: On `S07`, `V = -4.3..-5.7 m` corresponds to the hydrotherapy/north end of the Newell Training Room suite, where high/ frosted or interior-backed glass blocks direct interior sightlines.)*
   - **South-End Continuation (`V = -6.0 m` down to `V22` at `V = -17.34 m`, `11.3 m` span):**
     - Partially cropped at right margin of `S01` (`which ends at V ≈ -9.5 m` showing solid brick from `V = -6.0..-9.5 m`), and seen obliquely in `S06A` & `S06B`: **1 additional matching `F2` paired-slit group** (`estimated V_centers ≈ -11.7 m & -13.0 m` on the `7.32 m = 24 ft` structural module; `S06A` shows dark vertical window shadow near south third of `V22->V23`), with solid brick on `F1` (`confirmed by solid west wall of Newell Office 137 SF & Stair on S07`).

### 4.2 West NW 2F Grade-Entry Vestibule (`E23–E25 & E00: V23 -> V24 -> V25 -> V00 -> V01`, `U = -35.19..-31.85 m`, `V = +23.85..+31.72 m`; `S03`, `S05`, `S06A`, `S07`)
- **`V23 -> V24 -> V25 -> V00` (`3.26 m` projection × `3.67 m` width, `Z_roof = +9.05 m`, `Z_parapet = +9.49 m`):**
  - Connects directly to the `2.4 m`-wide concrete sidewalk spur off John R. Wooden Drive (`grade dZ = +5.08 m`, `S03`, `S05`).
  - **West Face (`V24 -> V25`, `L = 3.67 m`):** Walk-in **2F / split-landing dark-bronze aluminum glazed entrance door** (`single or uneven double door, ~1.8 m wide × 2.2 m tall`, `threshold Z ≈ +4.55..+5.0 m` [estimated from sidewalk alignment in `S03` & `NW Stair` landing in `S07`]), topped by solid red brick and the continuous `2.41 m` dark-bronze horizontal-ribbed fascia (`Z = +7.08..+9.49 m`, verified in `S06A`).
  - **South (`V23->V24`), North (`V25->V00`), and NW Stair West Wall (`V00->V01`, `L = 4.20 m`):** Windowless running-bond red brick below continuous `2.41 m` dark-bronze ribbed fascia (`S06A`, `S07`).

### 4.3 West 1-Story Southwest Wing (`E20–E21: V20 -> V21 -> V22`, `U = -34.87 m`, `V = -33.66 -> -17.34 m`, `L = 16.32 m`; `S03`, `S05`, `S06A–C`)
- **Massing:** 1-story (`roof deck Z = +4.62 m`, `parapet Z = +5.02 m`), red brick lower wall (`Z = +0.40..+3.72 m`) over `0.40 m` concrete/limestone plinth, capped by a `1.30 m` dark-bronze horizontal-ribbed fascia (`Z = +3.72..+5.02 m`; `S06B–C`).
- **Openings (`S06B` & Purdue Athletics venue guide):** Purdue Athletics identifies the **Southwest doors** (across from Ross-Ade / John Wooden Statue plaza) as the **Player Guest & Recruit Pass List Entrance**. `S06B` (`Mahlmann SW aerial`) confirms a **recessed dark-bronze aluminum storefront double-door bay** (`width ~3.2 m, height ~2.5 m`, recessed `~0.6 m`) centered near `V ≈ -28.5 m` (`southern third of V20->V21`, facing the paved plaza behind the John Wooden Statue), with windowless red brick north and south of the recessed entry.

### 4.4 North Elevations (`E01–E05: V01 .. V06`, `U = -31.84 -> +35.52 m`; `S03`, `S05`, `S06A`, `S07`, `S08`)
1. **Brees 2-Story North Wall (`E01: V01 -> V02`, `L = 19.70 m`, `V = +31.72 m`):**
   - **1F (`S07`):** Solid windowless wall along `NW Stair`, `iTAP Video (198 SF)`, and `Open Study Area (1,055 SF)` (grade outside is `dZ = +3.75 m` lawn berm; `S05`).
   - **2F (`S06A`):** Red brick below `2.41 m` dark-bronze fascia (`Z = +7.08..+9.49 m`); `S06A` shows **2–3 narrow/paired dark slit windows** partially screened by conifer/deciduous trees (`exact spacing partially tree-occluded — Gap G2`).
2. **1-Story North Entry / Mentor Lockers Vestibule (`E02–E04: V02 -> V03 -> V04 -> V05`, `9.69 m wide × 4.73 m deep`, `Z_parapet = +5.05 m`; `S03`, `S05`, `S07`, `S08`):**
   - **North Face (`V03 -> V04`, `L = 9.69 m`):** Centered **glazed double entrance doors** (`~2.0 m × 2.2 m`, verified on `S07` at `U ≈ -7.3 m`) sheltered by a **projecting dark-bronze/charcoal curved barrel-vaulted metal canopy** (`width ~3.0 m`, projecting `~3.8 m` north from `V = +36.45` to `+40.2 m`, crown `Z ≈ +4.1 m`; clearly visible in `S03` & `S05` LiDAR `n=278` canopy pts!).
   - **East Return (`V04 -> V05`, `L = 4.32 m`):** Single outward-swinging **egress door** (`0.95 m × 2.15 m`) near `V = +33.6 m` (`measured directly from S07`!).
   - **West Return (`V02 -> V03`, `L = 4.73 m`):** Windowless red brick + `1.25 m` dark-bronze fascia.
   - **2-Story Setback Wall South of Vestibule/Offices (`V = +23.27 m`, `U = -12.15..-2.46 m`):** Windowless 2F brick + dark-bronze fascia rising from `+4.67 m` 1-story roof to `+9.49 m` (`S03`, `S05`).
3. **Holloway Gymnasium North High-Bay Wall (`E05: V05 -> V06`, `L = 37.98 m`, `V = +32.13 m`, `Z_parapet = +14.67 m`; `S03`, `S06A`, `S07`, `S11`):**
   - **Ground Level West End (`U = -1.8 m to +2.8 m`, immediately east of `V05`):** **Two pairs of outward-swinging hollow-metal/aluminum double exit doors** (`4 leaves total`, each pair `~1.85 m wide × 2.15 m tall`, separated by a `~0.8 m` brick pier; **measured directly from `S07` Exhibit A**!).
   - **Upper Wall (`U = -2.46..+35.52 m`):** Windowless structural running-bond red brick (`Z = 0..+12.26 m`, confirmed windowless from inside in `S11` so daylight never glares onto Belin Court!) capped by the `2.41 m` dark-bronze horizontal-ribbed fascia (`Z = +12.26..+14.67 m`, `S06A`).

### 4.5 East Facade — Holloway Gymnasium & SE Concourse (`E06–E10: V06 .. V11`, `U = +35.52 m`, `L = 52.78 m` main wall; `S03`, `S04`, `S05`, `S11`, Purdue Athletics Venue Guide)
- **Holloway East High-Bay Wall (`E06: V06 -> V07`, `L = 52.78 m`, `Z_parapet = +14.67 m`):**
  - Upper arena bowl (`Z = +3.5..+12.26 m`): **Windowless running-bond red brick** (verified by interior match photo `S11`, which shows solid masonry behind the east bleachers and hanging Big Ten/NCAA banners, with zero exterior windows), topped by the continuous `2.41 m` dark-bronze horizontal-ribbed fascia (`Z = +12.26..+14.67 m`).
  - Ground level (`Z = 0..+3.2 m` along the `10 m`-wide Weist pedestrian concourse): Paved concourse sidewalk runs flush along `V06->V07` (`S03`), with **2 recessed service/exit door alcoves** indicated by paving leads near the north-east and south-east corners (`exact mullion count unverified at eye level — Gap G1`).
- **Southeast Main Spectator Entrance (`E07: V07 -> V08`, `U = +22.50..+35.51 m, V = -20.66 m`, `L = 13.02 m`, opening onto Sally & Bob Weist Plaza):**
  - Purdue Athletics' official Volleyball/Wrestling fan guide explicitly states: *"Fans and students enter Holloway Gymnasium through the main entrance located at the southeast corner off Weist Plaza."*
  - `S03` (`2023 3-in ortho`) shows wide radial concrete plaza scoring from Weist Plaza converging directly onto the `13.02 m` south-facing bay `V07 -> V08` (`between Holloway's SE corner V07 and the 1-story Mackey connector wall V08->V09`). Model a **recessed dark-bronze aluminum storefront multi-door spectator entrance bank** (`4 double doors / ~7.6 m wide × 2.8 m tall` with transom glazing, labeled `estimated detail in right verified bay — Gap G1`) along `V07 -> V08`.
- **1-Story Mackey Interface Edges (`E08–E10: V08 -> V09 -> V10 -> V11`):**
  - `V08->V09` (`7.61 m`) and `V09->V10` (`8.63 m`) abut Mackey Arena's curved northwest concourse addition (`Z_parapet = +5.02 m`; keep clean windowless brick/fascia party/connector walls). `V10->V11` (`4.71 m`) faces east across the narrow throat toward Mackey's NW triangular ticket wing (`S03`).

### 4.6 South Elevations (`E11–E19: V11 .. V20` 1-Story Apron + Setback 2-Story/High-Bay South Walls; `S03`, `S05`, `S06B–C`, `S07`)
1. **1-Story South Concourse Facade (`V11 -> V12` [`30.19 m`] + `V12 .. V20` [`23.84 m` stepped piers], `Z_parapet = +5.02 m`):**
   - `S06C` (`Wikimedia 2016 ground photo`) directly verifies the western bay `V19 -> V20` (`5.14 m`): **running-bond red brick** (`Z = +0.42..+3.72 m`) over a **`0.42 m` pale concrete/limestone base plinth**, capped by a **`1.30 m` dark-bronze horizontal-ribbed parapet fascia** (`Z = +3.72..+5.02 m`).
   - `FID 255` vertices `V12..V19` (`U = -16.32..-29.73 m`) form **two shallow projecting brick piers/pilasters**:
     - Pier 1 (`V13->V14`, `4.44 m` wide, projecting `1.87 m` south on east / `1.15 m` on west) and Pier 2 (`V17->V18`, `2.56 m` wide, projecting `1.21 m` south), framing a **`6.41 m` recessed central bay (`V15->V16`)** directly aligned with the wide plaza walk visible in `S03`! This `V15->V16` recess is a secondary south egress/concourse vestibule (`model dark-bronze double egress doors in V15->V16; exact window/door division along V11->V12 behind Mackey's ticket pavilion is occluded — Gap G3`).
2. **Upper Setback South Walls (`above +4.62 m 1-story roof`):**
   - **Brees 2-Story South Setback (`V ≈ -21.0 m`, `U = -31.93..-12.15 m`, `Z = +4.62..+9.49 m`):** Verified in `S06B` as red brick + `2.41 m` dark-bronze upper fascia wrapping continuously from `V22->V23`.
   - **Holloway High-Bay South Setback (`V = -20.66 m`, `U = -2.46..+22.50 m`, `Z = +4.62..+14.67 m`) & West Clerestory (`U = -2.46 m`, `Z = +4.68/+9.05..+14.67 m`):** Windowless red brick + `2.41 m` dark-bronze upper fascia (`S03`, `S06A`).

---

## 5. Signature Architectural Details, Depth, and Profiles (`S01`, `S02`, `S03`, `S06`)

1. **Horizontal-Ribbed Dark Architectural Bronze Fascia & Coping (`Defining 1982 Scholer Motif`):**
   - Wraps **every** roof tier at its top edge: **`2.41 m` tall** (`16 horizontal channel/batten courses @ 0.140 m pitch + 0.17 m smooth top metal coping`) on both the **2-story Brees wing (`Z = +7.08..+9.49 m`)** and the **Holloway High Bay (`Z = +12.26..+14.67 m`)**, and scaled to **`~1.25–1.30 m` tall (`8 ribs + 0.17 m coping`)** on the **1-story North & South aprons (`Z = +3.72..+5.02 m`)** (`S01`, `S02`, `S06A–C`).
   - **Cross-section / Relief:** Fascia projects **`+0.06 to +0.08 m` proud** of the brick plane over a crisp bottom drip flashing; each horizontal rib/groove has `~18–25 mm` shadow depth (`S02`).
2. **Notched Window-Head Lintel Hoods (`S02`):**
   - Above every `F2` slit window, a dark-bronze brake-metal head trim (`0.69 m` wide, projecting `+0.08 m` from brick) rises **`0.14 m` (`1 rib course`) into a rectangular cutout** at the bottom of the fascia band (`S02`). Must be modeled as real 3D geometry so raking light casts its signature notch shadow.
3. **Deep-Reveal Narrow Slit Windows & Precast Sills (`S01`, `S02`):**
   - `0.61 m` wide (`24 in`), paired with `0.71 m` (`28 in`) brick pier between siblings; glass plane recessed **`0.105 m`** behind brick face; dark-bronze perimeter sash (`45 mm` face × `50 mm` depth); sloped pale-grey precast sill (`0.65 m × 0.07 m × 0.14 m` deep, projecting `0.035 m` past brick) over a `0.20 m` vertical soldier-brick course.
4. **3D Pin-Mounted Gold Facade Lettering (`West Wall V22->V23`, `V_center ≈ -0.8 m`, `S01`, `S02`):**
   - Bold geometric sans-serif (`Futura/Gotham-like`), extruded `~25–30 mm` on `15 mm` standoffs proud of the dark-bronze fascia (`casts crisp downward drop-shadows onto the ribs in S02`):
     - Line 1: `DREW and BRITTANY BREES` (`cap height 0.48 m`, `'and'` lowercase `0.34 m`)
     - Line 2: `Student-Athlete Academic Center` (`cap height 0.30 m`, `0.20 m` vertical gap below Line 1).
5. **Framed `CHAMPIONS / P / SCHOLARS / CITIZENS` Banner & Boston Ivy (`West Wall V = +3.2..+19.5 m`, `S01`, `S02`):**
   - Tensioned vinyl graphic banner in dark-bronze perimeter frame (`~5.80 m × 2.40 m × 0.08 m` deep at `V_center ≈ +11.2 m, Z = +5.90..+8.30 m`): bold `CHAMPIONS` across top, italicized Purdue `P` at center over black-and-white/gold Boilermaker student-athlete montage, `SCHOLARS` bottom-left, vertical `CITIZENS` up right border. *(Keep a clean procedural/packed original vector graphic matching the existing compliant `brees_student_athletic_academic_center_banner_graphic.png` layout without copying copyrighted athlete photography.)*
   - Dense **3D Boston ivy** (`0.12–0.28 m` leafy relief) climbs from berm top (`Z ≈ +2.5..+4.6 m`) up to `Z ≈ +9.45 m` around the banner, with a secondary ivy tendril wrapping right to `V ≈ -0.5 m` below the single `F2` window (`S01`).
6. **Two Holloway Barrel-Vaulted Exhaust Penthouses (`S03`, `S05`, `S06A`):**
   - `3.1 m (E-W) × 6.8 m (N-S) × 2.60 m high` (`Z = +14.16..+16.80 m`) at `U_center = +19.8 m`, `V_centers = +17.1 m` and `-5.5 m`; dark-charcoal standing-seam curved barrel roof over vertical side walls, with white-painted intake/exhaust louver hoods (`~1.6 m × 1.5 m`) projecting off one end (`south end on North unit, north end on South unit`; `S03`, `S06A`).
7. **North Entrance Barrel Canopy (`S03`, `S05`):**
   - Dark-bronze/charcoal curved barrel canopy (`~3.0 m wide × 3.8 m projection`, `U_center = -7.3 m`, `V = +36.45..+40.25 m`, `Z_crown ≈ +4.1 m`) sheltering the `V03->V04` vestibule entrance.

---

## 6. Facade-Specific Material and Color Map (`Uncalibrated Daylight Reference Estimates`)

*(Per `research_standard.md`, hex/sRGB values below are photographic appearance guides sampled across sunlit [`S01`, `S06B–C`] and overcast/nadir [`S02`, `S03`] views — never physical spectrophotometer measurements.)*

| Element | Material & Pattern | Daylight Appearance / Guide sRGB | Roughness / Specular Notes | Verified Sources |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Exterior Brick** | Modular running-bond clay brick (`203 × 57 mm` face + `10 mm` mortar; `67.7 mm` course pitch), **3-tone flashed blend** | Base red-russet `#7E2F26` (70%), deep burgundy `#59211B` (18%), dark clinker/charcoal `#322423` (12%); recessed warm tan-grey mortar `#8E8378` | Matte clay (`roughness ~0.82–0.88`), crisp mortar bump | `S01`, `S02`, `S06A–C` |
| **Upper Ribbed Fascia & Window Sash** | Pre-finished **dark architectural bronze** (`Duranar/Kynar medium-dark bronze`, *not* jet-black!) horizontal-ribbed metal panels & aluminum frames | Warm dark umber-bronze `#3B322E` in diffuse daylight (`#4A3E38` sunlit, `#26201E` shadow) | Satin fluoropolymer (`roughness ~0.46, metallic ~0.25`) | `S01`, `S02`, `S06A–C` |
| **Parapet Cap Coping** | Smooth brake-formed pre-finished dark-bronze metal coping (`0.17 m` face) | Slightly lighter warm bronze-grey `#4D433E` (catches sky specular) | Satin metal (`roughness ~0.40, metallic ~0.35`) | `S02`, `S03`, `S06A` |
| **3D Facade Signage** | Brushed satin **Purdue Athletic Gold** anodized/painted cast aluminum pin letters | Warm metallic gold `#D6B162` | Brushed metal (`roughness ~0.32, metallic ~0.75`) | `S01`, `S02` |
| **Window Sills & Base Plinth** | Precast concrete / Indiana buff-grey limestone (`0.07 m` sills; `0.40–0.42 m` plinth on S/SW/E) | Medium warm limestone-grey `#8D8B86` (`plinth #B8B1A6` in `S06C`) | Fine matte stone (`roughness ~0.78`) | `S02`, `S06C` |
| **Exterior Glazing** | Insulated bronze/grey solar-tinted architectural vision glass | Dark bronze-charcoal reflection `#23272A` (`transmission ~0.35`, `IOR 1.52`) | Glossy (`roughness ~0.06`) showing subtle interior depth | `S01`, `S02` |
| **Flat Roof Membranes** | Dark weathered EPDM / ballasted dark-grey membrane across all 3 roof tiers (`not` white TPO!) | Weathered dark slate-brown `#464543` with `#6E6D6A` gravel/seam variation | Matte membrane (`roughness ~0.88`) | `S03`, `S04`, `S06A–B` |
| **Rooftop Penthouses & Ducts** | Charcoal barrel metal `#33363A` + white louver hoods/insulated L-ducts `#D8DADF` | Charcoal + off-white | Painted sheet metal (`roughness ~0.50`) | `S03`, `S06A` |

---

## 7. Evidence-Led Second-Pass Construction Brief

To bring `brees_student_athletic_academic_center` from its first-pass `8.5` schematic block to second-pass visual fidelity:
1. **Preserve Exact GIS `FID 255` Footprint & Origin (`[-243.3527, 745.9921]`), Replace Single-Height Extrusion with 3-Tier Massing:** Split the polygon along the exact rectilinear `UV` lines (`THETA = +2.735°`) into **M1 Holloway High Bay (`+14.67 m`)**, **M2 Brees 2-Story Wing + NW 2F Vestibule (`+9.49 m`)**, and **M3A/B/C 1-Story North Vestibule, SE Pocket & South/SW Concourse (`+5.02–5.05 m`)**, keeping all geometry at `Z >= 0.00 m`.
2. **Move Signage, Ivy, and Banner from East Wall to West Wall (`E22: V22->V23`):** The first-pass builder (`longest_edge`) mistakenly placed Brees's signature West facade onto `E06` (`Holloway's 52.78 m East wall`!). Move the ivy, `CHAMPIONS` banner, and 3D gold `DREW and BRITTANY BREES` signage to `E22` (`West wall facing Wooden Dr`).
3. **Replace Generic 52-Window Perimeter Grid with Facade-Specific Schedules:** Remove all false windows on Holloway's high-bay arena walls (`N, E, S, W upper`) and buried NW `1F` walls; model the exact **`0.61 m` paired & single deep-reveal slit windows with `0.14 m` fascia-notched lintel hoods** on West `E22`, plus the 4 documented entrances (`NW 2F vestibule`, `North barrel-canopy vestibule`, `SW guest/recruit recess`, `SE Weist Plaza fan entrance` + `Holloway North double exit doors`).
4. **Upgrade Cladding & Rooftop Details:** Use multi-tone flashed red/burgundy/clinker brick, warm dark-bronze `16-rib` fascia (`0.14 m` pitch + `0.17 m` coping), the **2 barrel-vaulted rooftop exhaust penthouses** on Holloway (`+16.80 m`), and the L-shaped silver/white HVAC ductwork on Brees's SW roof (`+10.0 m`).

---

## 8. Specific Gap and Conflict Register

| Gap ID | Affected Face / Feature | Why Current Evidence Is Incomplete | Sources Tried | Impact & Recommended Default |
| :--- | :--- | :--- | :--- | :--- |
| **G1** | **East Concourse (`E06: V06->V07`) ground-level doors & SE Fan Entrance (`E07: V07->V08`) exact mullion bay count** | Upper brick/fascia is verified windowless (`S03`, `S11`), and SE entrance location is verified by Purdue Athletics text + `S03` plaza radials, but no permitted eye-level close-up inside the narrow `10 m` Weist concourse exists (`Street View prohibited; purduesports360.com offline`). | Wikimedia Commons, IGIO 2023 ortho, Esri Z20, HNTB portfolio (`S06D`), Exponent drone set, `purduesports360.com` | **Low-Medium:** Model a clean dark-bronze 4-pair storefront entrance in `V07->V08` and 2 flush service/exit double doors on `V06->V07` aligned with `S03` sidewalk leads. |
| **G2** | **North 2-Story Wall (`E01: V01->V02`) & North 1-Story Vestibule (`E03: V03->V04`) eye-level window/canopy profile** | Dense evergreen/deciduous trees screen `V01..V05` in `S06A`; `S03` + `S05` + `S07` give exact plan, door positions, and `3.0×3.8 m` barrel canopy footprint/height (`+4.1 m`). | IGIO leaf-off ortho (`S03`), 2018 LiDAR (`S05`), BoT 2018 Plan (`S07`), Garmong interior looking out (`S08`) | **Low:** Door widths/positions and canopy geometry are measured (`S03/S05/S07`, plus interior view of glazed vestibule door in `S08B`); use 2 paired `F2` slit bays on `V01->V02`. |
| **G3** | **South 1-Story Concourse (`E11: V11->V12`) openings behind Mackey NW Ticket Wing** | Mackey Arena's 2011 NW triangular ticket pavilion blocks southern ground sightlines (`S06C`), while `S03` nadir view cannot see vertical mullions under the parapet. | Wikimedia 2016 (`S06C`), Mahlmann aerial (`S06B`), IGIO 2023 (`S03`), `Exhibit A` (`crops at V=-17.3m`) | **Low:** Brick + `0.42 m` plinth + `1.30 m` dark-bronze fascia are verified on adjacent `V18..V20` (`S06C`); keep `V11->V12` restrained mostly solid brick (locker/training support) with recessed double egress doors in `V15->V16`. |
| **G4** | **2011–2012 Second-Floor (`2F`) Architectural Floor Plan** | Public Purdue BoT PDF (`S07`) covers `1F` only; Purdue BEP (`purdue_bep_bres.txt`) lists rooms (`240`, `230`, `207`) without a public CAD diagram. | Purdue BoT 2011–2019 archives, Purdue OEP BEP portal, ITaP lab pages, `purduesports.com` | **Low (Exterior: None; Interior: Documented in `interior_layout.md`):** `2F` room program (`5,350 SF`: `Rm 230` 74-seat Ribnek lab, `Rm 240` Student Services, Drew Brees lounge `S10B`, advising offices) and perimeter window bays are known. |
