# Gerald D. and Edna E. Mann Hall (`massing_mann_hall_2b4ebda`) — Second-Pass Exterior Architectural Dossier

- **Building ID:** `massing_mann_hall_2b4ebda`
- **Queue Rank / Mode:** Rank `156` (Rossen) · Mode `exterior_only` (exterior shell, multi-tier roofscape, cylindrical rotunda drum, canopies, and glazing-visible atrium/rotunda backing; `interior_layout.md` omitted per Brief §1.6)
- **Official Name & Abbreviation:** Gerald D. and Edna E. Mann Hall (`MANN`, Building `#1414`, SMAS `BID0000958`)
- **Street Address:** 203 S. Martin Jischke Drive (originally dedicated as `203 S. Intramural Drive`), Discovery Park, West Lafayette, IN 47907-1971
- **Authoritative Identifiers:** Purdue `BuildingShapesZip4` `FID = 635` (`GlobalID = {67D42315-A1CC-4931-93F9-DE4F1DF90CFE}`) · Purdue SMAS `universitybuildings_purdue` `FID = 687` · Purdue ADA `BldgAccessibleEntry_view` `FID = 188` (`MANN6`) & `FID = 189` (`MANN8`) · OpenStreetMap `Way 159752223`
- **Coordinate Frame (`CRITICAL BUILDER RULE`):** **`Campus World Meters`** (`kind = "massing"`, `placement_origin_xy_m = null`, `placement_transform = "identity; object coordinates retained in campus world space"`). All geometry sits under `AssetRoot` at `(0, 0, 0)` identity with vertices directly in **`X ∈ [-779.712, -746.266] m, Y ∈ [-517.957, -457.557] m`** (relative to `40.4274° N, -86.9137° E`; `111,040.0 m/deg` lat, `84,743.51 m/deg` lon). **Do NOT center or shift geometry toward `(0, 0)`!**
- **Local Vertical Datum (`Z = 0.00 m`):** **`191.52 m NAVD88`** (`628.34 ftUS`, 2018 Indiana 3DEP QL2 LiDAR median finished walk/lawn datum along West, North, and East sides; all modeled geometry must satisfy **`Z >= 0.00 m`** per `sp_render.py` ground-plane rule)
- **Reference Index & Snapshots:** [`audit/massing_mann_hall_2b4ebda/second_pass/reference_index.json`](../../../../audit/massing_mann_hall_2b4ebda/second_pass/reference_index.json) (`17` committed non-AI snapshots `P01..P08`, `PLAN1`, `MAP1`, `A01..A03`, `D1..D4` + `8` GIS/LiDAR/OSM/HTML datasets)

---

## 1. Executive Summary, Provenance & Forensic Source Quarantine

### 1.1 Architectural Identity, Chronology & Area Reconciliation
**Gerald D. and Edna E. Mann Hall (`MANN`)** was completed in early 2007 as the fourth research building in Purdue University's **Discovery Park** (`H1`), consolidating interdisciplinary centers in healthcare engineering, advanced manufacturing, systems analysis, homeland security, and defense research (currently operated 24/7 as a secured research facility by the **Purdue Applied Research Institute / PARI**, **AFRL Regional Network – Midwest**, **Applied Hypersonics**, **DCTC**, and **Peraton Labs**, `H2`).

| Attribute | Verified Value | Primary Sources |
| :--- | :--- | :--- |
| **Architect & Interior Designer** | **Brenner Design Incorporated** (Indianapolis, IN; Principal Architect **Diana M.H. Brenner**, AIA — first woman-owned architecture firm to design a Purdue facility; later affiliated with Fortune Architecture & Design) | `H1`, `H3`, `P02`, `PLAN1` |
| **Design Recognition** | *American School & University* Architectural Portfolio / Educational Interiors Showcase — **Outstanding Design Award** | `H3` |
| **Construction, Occupancy & Dedication** | Construction start ~Nov 2005 (`BUILT = 2005-11-01`) · Occupied **February 2007** (`SMAS = 2007-02-01`) · Official Dedication **May 15, 2007** | `G1`, `G2`, `H1` |
| **Project Cost & Donors** | **`$12.4M` total project cost** (`~$9.4M` construction contract), anchored by a `$3M` lead gift from civil engineering alumnus **Gerald "Jerry" Mann** (`MSCE '56`) & **Edna E. Mann** + `$2M` Lilly Endowment grant | `H1`, `H3` |
| **Exact SMAS Areas & Story Count** | **`49,942 GSF`** gross / **`45,337 NSF`** net / **`24,890 ASF`** assignable across **2 above-grade floors + 1 full subterranean basement** (`1,696.03 m²` = `18,256 sq ft` ground footprint). *(Reconciles first-pass discrepancy between Fortune's `49,000 SF` gross, UNS's `50,000 SF` gross, and Purdue Research's `25,000 ASF` assignable!)* | `G1`, `G2`, `H1`, `H2`, `H3` |
| **Resolution of GIS Elevation Fields** | `FID 635` reports `NUM_LEVELS = 3`, `B = -14 ft` (`-4.27 m`), `F01 = 0`, `F02 = 15 ft` (`+4.572 m`), `F03 = 28.8 ft` (`+8.778 m`), and `R = 37 ft` (`+11.278 m`). Cross-checking `L1` (`55,097` LiDAR pts) + `P01` brick courses + `H2` BEP proves: `NUM_LEVELS = 3` counts `Basement + F1 + F2`; `F02 = +4.57 m` is the **exact Floor 2 slab & 1-story brick top**; `F03 = +8.78 m` is the **Floor 2 ceiling / upper spandrel datum** below the `+9.46 m` 2-story roof deck; and `R = +11.28 m` (`37.00 ft`) is the **exact median elevation of the sloped clerestory monitor spine** (`+10.52 → +11.88 m`), above which the **`14.33 m` cylindrical glass rotunda drum** rises to **`+13.62 → +15.43 m`**! | `G1`, `L1`, `P01`, `P02`, `D1..D3` |

### 1.2 Critical Forensic Quarantine of Misidentified & AI-Upscaled Web Images (`[TRAP-01]` & `[TRAP-02]`)
> [!CAUTION]
> **DO NOT USE `audit/massing_mann_hall_2b4ebda/sources/purdue_official_mann_hall_photo.jpg` OR ANY `.webp` IMAGE FROM `fortunearchitecture.com`:**
> 1. **`purdue_official_mann_hall_photo.jpg` (`About-InstitutesCenters-GeraldEdnaMannHall.jpg` on `research.purdue.edu`) & `Mann-Building-Night.webp` (`fortunearchitecture.com`):** **PROVEN WRONG BUILDING!** Native sign inspection shows dimensional letters reading **`"... LECTURE CENTER"`**; it lacks Mann Hall's continuous `0.86 m` buff limestone plinth, has a `7 × 7` glass corner abutting an outward-stepping `3`-row vertical metal wall (instead of Mann Hall's `8`-bay NW curtain wall + `3.05 m` recessed entry + `4`-row horizontal metal wall), and shows a white 4-column barrel canopy absent from Mann Hall (`D3`). **This misidentified image caused the first-pass model's facade failure.**
> 2. **`Mann-Building-Purdue-University.webp` (`fortunearchitecture.com`):** **PROVEN WRONG BUILDING!** Wall sign explicitly reads **`"Community Health Network"`** (an Indianapolis medical facility where Brenner Design reused a similar cylindrical drum motif, with `4` 1-story brick bays instead of Mann Hall's `3` and hospital buildings on both sides).
> 3. **`Mann-Building-PU.webp` (`fortunearchitecture.com`):** Depicts the real Mann Hall West facade, but Fortune Architecture's July 2026 web upload applied AI super-resolution smoothing. Excluded per `AGENT_BRIEF.md` §6 (*"Never use AI-generated or AI-edited images used as evidence"*); superseded by un-edited `P02`, `P03`, `P04`, `A01`, and `L1`.

### 1.3 Discovery Park Urban Context & Asset Boundaries
- **North (`Y > -457.6 m`):** **J. Timothy McGinley Plaza & Fountain** (`completed Spring 2008`, `P03, P04`) and concrete walkway leading north to **Burton D. Morgan Center for Entrepreneurship (`MRGN`, `FID 80`)**.
- **West (`X < -779.7 m`):** Landscaped Discovery Park pedestrian mall (`~32 m` wide) opposite **Bindley Bioscience Center (`BIND`, `FID 605`)**; an underground utility/pedestrian tunnel (`dashed blue lines` in `PLAN1`) connects `MANN` basement to `BIND` below grade (`not modeled`).
- **East (`X > -746.3 m`):** Open turf lawn (`~45 m` wide) extending east to **South Martin Jischke Drive** (opposite **Martin C. Jischke Hall of Biomedical Engineering**, `206 S. Martin Jischke Dr`).
- **South (`Y < -518.0 m`):** Sunken concrete basement loading dock / service court (`apron Z = -2.27 m` below `Z0`, `A01, L1`) shared with **Oliver Perkins Terry House / Purdue Police (`TERY`, `205 S. Martin Jischke Dr`)**. Per Brief §1.5–1.6 (`sp_render.py` places `SP_Ground` at `min(Z)`), **do NOT model the sunken truck ramp, retaining walls, or basement doors below `Z = 0.00 m`**.

---

## 2. 40-Vertex Campus-World Footprint (`FID 635`) & Wedge Geometry

Mann Hall is organized as a **trapezoidal wedge** widening toward the North (`26.36 m` E–W at South `Y = -517.3` → `33.45 m` E–W at North `Y = -459.2`):
- **East Perimeter (`V38 → V11`, `X ≈ -746.3 m`):** Runs **true North–South** (`azimuth 180.1°`, outward normal `+East`), articulated into **four major blocks** separated by **one `1.52 m × 3.05 m` (`5 × 10 ft`) recess** (`V39..V02`) and **two deep `4.57 m × 3.05 m` (`15 × 10 ft`) recesses** (`V03..V06`, `V07..V10`).
- **West Perimeter (`V20 → V33`, `X = -772.7 → -779.7 m`):** Splays **`6.9°` West of North** (`azimuth 96.9°` in math degrees = `353.1°` compass bearing, outward normal `-0.993, -0.120`), articulated on a strict **`5.00 ft` (`1.524 m`) structural grid** into **four `12.19 m` (`40.0 ft`) primary bays** separated by **three `~1.35 m × 3.048 m` (`4.4 × 10.0 ft`) recessed entry/window slots** (`V21..V24`, `V25..V28`, `V29..V32`).
- **North Perimeter (`V33 → V38`, `Y = -460.5 → -457.6 m`):** Runs **perpendicular to the West spine** (`+6.9°` North of East, outward normal `-0.120, +0.993`), stepping **`3.07 m` (`10.1 ft`) South** at `V36 → V37` (`X = -758.16 m`) where the 2-story North brick tower drops down to the 1-story NE brick wing (`D2`).

| Edge Group | Vertices `(Start → End)` | Campus World `(X1, Y1) → (X2, Y2)` (m) | Length (m) | Outward Normal | Stories & Architectural Role (`D2`) |
| :--- | :--- | :--- | ---: | :---: | :--- |
| **North CW** | `V33 → V34` | `(-779.712, -460.505) → (-765.522, -458.753)` | `14.298` | `NNW (+97.0°)` | **2-Story (`+10.00 m`) `7`-Bay North Curtain Wall** + `MANN-6` double doors + post-2007 canopy |
| **North Jog** | `V34 → V35` | `(-765.522, -458.753) → (-765.558, -458.450)` | `0.305` | `WSW (-173.1°)` | `0.305 m` (`1.0 ft`) outward brick pilaster step at Curtain-Wall-to-Brick junction (`P01`) |
| **North Tower** | `V35 → V36` | `(-765.558, -458.450) → (-758.161, -457.557)` | `7.451` | `NNW (+96.9°)` | **2-Story (`+10.08 m`) Solid Red-Brick North Tower Wall** (`windowless`, `0.86 m` plinth) |
| **NE Step** | `V36 → V37` | `(-758.161, -457.557) → (-758.167, -460.628)` | `3.071` | `East (-0.1°)` | East return cheek of 2-story brick tower (`rises above +5.02 m NE roof w/ F2 4-lite window!`) |
| **NE North** | `V37 → V38` | `(-758.167, -460.628) → (-746.266, -459.190)` | `11.988` | `NNW (+96.9°)` | **1-Story (`+5.89 m` + `+6.25 m` rail) NE Red-Brick North Face** (`6 × 3` ribbon window) |
| **East Bay 1** | `V38 → V39` | `(-746.266, -459.190) → (-746.289, -470.553)` | `11.362` | `East (-0.1°)` | **1-Story (`+5.89 m`) NE Red-Brick East Face** (`4 × 3` ribbon window) |
| **East Notch 1** | `V39 → V00 → V01 → V02` | `X = -746.29 → -747.81` (`1.523 m` deep × `3.048 m` N–S) | `1.52/3.05/1.52` | `S / E / N` | Shallow `5 × 10 ft` 1-story brick/glass transition notch between NE wing & East Bay 2 |
| **East Bay 2** | `V02 → V03` | `(-746.295, -473.601) → (-746.320, -485.793)` | `12.192` | `East (-0.1°)` | **1-Story (`+5.89 m`) Mid-North Brick Projection** (`4 × 3` window; 2-story brick rises at `X=-750.9`) |
| **East Notch 2** | `V03 → V04 → V05 → V06` | `X = -746.32 → -750.89` (`4.569 m` deep × `3.048 m` N–S) | `4.57/3.05/4.57` | `S / E / N` | Deep `15 × 10 ft` courtyard pocket exposing 2-story East-Central wall `V04→V05` (`X=-750.90`) |
| **East Bay 3** | `V06 → V07` | `(-746.327, -488.841) → (-746.352, -501.033)` | `12.192` | `East (-0.1°)` | **1-Story (`+5.89 m`) Mid-South Brick Projection** (`4 × 3` window; 2-story brick rises at `X=-750.9`) |
| **East Notch 3** | `V07 → V08 → V09 → V10` | `X = -746.35 → -750.92` (`4.550 m` deep × `3.042 m` N–S) | `4.57/3.04/4.53` | `S / E / N` | Deep `15 × 10 ft` courtyard pocket between Mid-South brick bay & SE wing |
| **East Bay 4** | `V10 → V11` | `(-746.396, -504.081) → (-746.385, -517.302)` | `13.221` | `East (0.0°)` | **1-Story (`+5.89 m`) SE Wing East Face** (brick N shoulder + multi-bay green-tinted curtain wall, `P01`) |
| **South Straight** | `V11 → V19` (`8` collinear CAD steps) | `(-746.385, -517.302) → (-767.272, -517.297)` | `20.887` | `South (-90.0°)` | **1-Story (`+5.89 m`) `14`-Column South Curtain Wall** above sunken dock (`1.524 m` module, `A01`) |
| **South Angled** | `V19 → V20` | `(-767.272, -517.297) → (-772.743, -517.957)` | `5.511` | `SSE (-83.1°)` | **1-Story (`+5.89 m`) `4`-Column Angled SW Curtain Wall** containing **`MANN-8` ADA Door** |
| **West Bay 4 (SW)** | `V20 → V21` | `(-772.743, -517.957) → (-774.237, -505.896)` | `12.154` | `WSW (-172.9°)` | **`8`-Col SW Curtain Wall:** South `4` cols (`Y<-512.0`) = **1-story (`+5.89 m`)**; North `4` cols = **2-story (`+10.00 m`)**! |
| **West Slot 3** | `V21 → V22 → V23 → V24` | Recessed `1.32 m` E × `3.048 m` long | `1.32/3.05/1.32` | `N / WSW / S` | **2-Story Recessed Glass Stair/Door Slot** (`concrete steps + pipe rails` to F1 double doors, `P03`) |
| **West Metal 2** | `V24 → V25` | `(-774.606, -502.832) → (-776.066, -490.728)` | `12.192` | `WSW (-173.1°)` | **2-Story (`+10.00 m`) `5 × 4` Flat Silver-Grey Composite Metal Panel Wall** (`windowless`) |
| **West Slot 2** | `V25 → V26 → V27 → V28` | Recessed `1.40 m` E × `3.048 m` long | `1.40/3.05/1.40` | `N / WSW / S` | **2-Story Recessed `2`-Column Curtain-Wall Window Slot** (`no exterior door`, `P03`) |
| **West Metal 1** | `V28 → V29` | `(-776.431, -487.701) → (-777.891, -475.597)` | `12.192` | `WSW (-173.1°)` | **2-Story (`+10.00 m`) `5 × 4` Silver-Grey Metal Panel Wall** (`flush silver door` in North Col 1, `P02,P04`) |
| **West Slot 1** | `V29 → V30 → V31 → V32` | Recessed `1.30 m` E × `3.048 m` long | `1.32/3.05/1.29` | `N / WSW / S` | **2-Story Recessed `2`-Column West Entrance Slot** (`at-grade glass door` + walkway to `BIND`, `P02`) |
| **West Bay 1 (NW)** | `V32 → V33` | `(-778.219, -472.567) → (-779.712, -460.505)` | `12.154` | `WSW (-172.9°)` | **2-Story (`+10.00 m`) `8`-Column NW Curtain Wall** (`1.520 m` module wrapping atrium, `P02..P04`) |

---

## 3. 2018 3DEP QL2 LiDAR Roofscape, Sloped Clerestory & Cylindrical Drum (`L1`, `D1`, `D2`)

Merging `55,097` returns across `in2018_29951880_12.copc.laz` (`45,736` pts) and `in2018_29951885_12.copc.laz` (`9,361` pts, `EPSG:2968` / `NAVD88 ftUS`) establishes **`Z0 = 191.52 m NAVD88`** (`West Walk +0.02 m`, `NE Lawn 0.00 m`, `East Lawn -0.13 m`, `North Plaza +0.29 m`) and locks every roof plane to **`±0.05 m`**:

| Roof Tier / Feature | Campus World Plan Bounds `(X, Y)` (m) | Measured `Z` Above `191.52 m` | LiDAR Pts | Roof Material, Slope & Parapet Profile (`A01, A02, P01, P02`) |
| :--- | :--- | :--- | ---: | :--- |
| **1. NE 1-Story Brick Terrace** | `X ∈ [-758.17, -746.27]`, `Y ∈ [-473.60, -459.19]` (`V37..V01`) | Deck **`+5.02 m`** · Silver Parapet **`+5.89 m`** · Pipe Rail **`+6.25 m`** | `375` | **White TPO** deck (`+5.02 m`); `0.83 m` tall brushed-silver composite fascia over `+4.57 m` (`15.0 ft`) brick top; **white 2-rail painted steel pipe guardrail** (`+6.25 m`) inset `~0.35 m` along N & E edges (`P01`). |
| **2. East Mid-N & Mid-S 1-Story Bays** | `X ∈ [-750.90, -746.30]`, `Y ∈ [-485.79, -473.60]` & `[-501.03, -488.83]` | Deck **`+5.16 m`** · Silver Parapet **`+5.89 m`** (`no pipe rail`) | `185` | **White TPO** decks (`+5.16 m`) surrounded on N/E/S by `0.83 m` tall brushed-silver composite parapet fascias (`P01`). |
| **3. South & SE 1-Story Wing** | East half: `X ∈ [-760.50, -746.39], Y ∈ [-517.30, -504.08]`; SW leg: `X ∈ [-773.3, -760.5], Y ∈ [-517.96, -512.00]` | Deck **`+5.17 m`** (`p10=+5.14, p90=+5.21`) · Silver Parapet **`+5.89 m`** | `528` | Continuous L-shaped **bright white TPO** low roof (`A01`, `D1`) with `~0.55–0.72 m` silver metal parapet coping and plumbing vents. |
| **4. 2-Story Main Roof Decks** | West outer strip (`3.5 m` wide inside `V33..V21` north of `Y=-512.0`) + East-Central brick mass (`X ∈ [-760.5, -750.9], Y ∈ [-504.08, -473.60]`) + North tower (`V34..V36`) | Deck **`+9.46 m`** (`31.04 ft`) · Silver Parapet **`+10.00 m`** (`North brick tower +10.08 m`) | `1,268` | **Bright white TPO** membrane (`A01`); East-Central roof features **two triangular tapered drainage crickets** pitching west to `2` internal roof drains at `X ≈ -760.0 m` (`A01, A02`); `0.42–0.54 m` brushed-silver parapet coping. |
| **5. Sloped Clerestory Monitor Spine** | Tapered quadrilateral: NW `(-776.2, -461.8)`, NE `(-760.5, -460.0)`, SE `(-760.5, -513.5)`, SW `(-770.2, -513.5) m` | **`+10.52 m` (South) → `+11.28 m` median (`37.00 ft` GIS `R`!) → `+11.88 m` (North)** (`1.8°` N-rising shed) | `1,172` | **White TPO** shed roof sloping gently **uphill from South to North (`+1.8°`)**, trimmed by a `0.48 m` brushed-silver fascia above continuous `1.524 m`-module clerestory ribbon lites along West, North, and East walls (`P01, P02, P07`). |
| **6. Cylindrical Glass Rotunda Drum** | Circle centered at **`(-764.48, -473.48) m`**, outer **`R = 7.163 m`** (`Diam = 14.33 m = 47.0 ft`) | **`+13.62 m` (North rim) → `+14.52 m` (center) → `+15.43 m` (South rim)** (`7.28°` S-rising tilt!) | `372` | **`24`-facet (`15°` / `1.875 m` chord) × `4`-ring** curved/faceted blue-green aluminum curtain-wall cylinder (`P01, P02, P05`), crowned by a `0.45 m` brushed-silver fascia ring **tilted `7.28°` uphill toward `-83.9°` (SSE)** with a flat light-grey membrane cap inside (`A01`). |
| **7. Post-2007 North Entrance Canopy** | `X ∈ [-766.50, -760.50] m` (`6.0 m` E–W), `Y ∈ [-458.75, -455.80] m` (`2.95 m` N proj) | **`+4.11 m` (eaves) → `+4.83 m` median / `+5.24 m` crown** | `29` | Rectangular/low-arch **dark charcoal-grey metal canopy** added ~2008 over `MANN-6` North entrance (`A01, A02, A03, L1`; absent in May 2007 `P01`). |

---

## 4. Per-Face, Per-Floor Opening & Cladding Schedules

### 4.1 North Elevation (`McGinley Plaza Frontage`, `V38 → V33`, East-to-West — `P01, A01, G3, D3`)
1. **NE 1-Story Red-Brick Wing (`V38 → V37`, `11.988 m` wide, `Z = 0.00..+5.89 m` + `+6.25 m` rail):**
   - **Base (`Z = 0.00..+0.86 m`):** `2`-course buff Indiana limestone plinth (`0.43 m` per course).
   - **Window (`6 × 3` Horizontal Ribbon Grid, `Z = +0.86..+3.04 m` — `M: P01, D3`):** Centered/west-biased horizontal aluminum window `9.14 m` (`30.0 ft`) wide (`starts ~1.95 m` west of NE corner `V38`), divided into **`6` equal vertical columns (`1.524 m` each) × `3` equal horizontal vision rows (`0.73 m` each)** in clear-anodized silver aluminum frames (`~0.12 m` recessed into brick reveal).
   - **Upper Brick & Coping:** `22` courses of running-bond red brick (`Z = +3.04..+4.57 m`), `0.83 m` silver composite fascia (`+4.57..+5.40/+5.89 m`), and white `2`-rail pipe terrace guardrail (`Z = +5.89..+6.25 m`).
2. **North 2-Story Solid Red-Brick Tower (`V36 → V35 → V34`, `7.451 m` wide + `0.305 m` step, `Z = 0.00..+10.08 m`):**
   - **North Face (`V36 → V35`):** **100% windowless** running-bond red brick (`130` courses, `Z = +0.86..+9.66 m`) over the `0.86 m` buff limestone plinth, capped by a `0.42 m` brushed-silver fascia (`Z = +9.66..+10.08 m`).
   - **East Return Cheek (`V36 → V37`, `3.071 m` deep above `+5.02 m` NE terrace — `M: P01, D3`):** Contains a `4`-lite (`1`-row + narrow transom) clear-anodized aluminum Floor 2 window (`Z ≈ +6.10..+7.65 m`) overlooking the NE roof terrace.
3. **North 2-Story `7`-Bay Curtain Wall (`V34 → V33`, `14.298 m` wide, `Z = 0.00..+10.00 m`) & `MANN-6` Canopy:**
   - **Horizontal Bay Sequence (East `V34` to West `V33` = `14.30 m` — `M: P01, D3`):**
     - **Bay 1 (`s = 0.00..1.83 m`, `MANN-6` Main Entrance):** Double clear-anodized aluminum-and-glass entrance doors (`Z = 0.00..+2.20 m`, limestone plinth omitted across threshold + card-reader bollard at right jamb) below F1 transom (`+2.20..+3.02 m`), F1 upper lite (`+3.02..+4.18 m`), silver spandrel (`+4.18..+5.02 m`), F2 vision lites (`+5.02..+8.34 m`), and top blue-green spandrel (`+8.34..+9.46 m`).
     - **Bay 2 (`s = 1.83..2.48 m`, `0.65 m` wide):** Narrow full-height vertical accent glass column (`1` pane wide × `6` tiers).
     - **Bays 3–7 (`s = 2.48..14.30 m`, `5` wide bays × `2.36 m` = `11.82 m`):** Each structural bay is subdivided by a slender intermediate mullion into **`2` equal vertical panes (`1.18 m` wide each = `10` panes across Bays 3–7)** over the `0.86 m` buff limestone plinth, sharing the exact vertical rail heights (`+0.86, +3.02, +4.18, +5.02, +7.18, +8.34, +9.46, +10.00 m`).
   - **Post-2007 North Entrance Canopy (`X ∈ [-766.5, -760.5], Y ∈ [-458.75, -455.80] m` — `M: A01, A02, L1`):** Shelters `MANN-6` (`Bay 1–2` + west edge of brick tower), projecting `2.95 m` north with a dark charcoal-grey low-arch/flat metal roof at `Z = +4.11..+4.83 m` (`support posts estimated as 2 slender painted steel columns at outer corners, GAP-2`).
   - **Set-Back North Clerestory Ribbon (`Z = +10.00..+11.88 m`):** Set back `~1.8 m` south behind the North parapet across `X ∈ [-776.2, -760.5] m`: **`10` equal rectangular clerestory vision lites** (`~1.52 m` module, `Z = +10.45..+11.40 m`) beneath the `+11.88 m` silver fascia (`P01, D3`).

### 4.2 East Elevation (`S. Martin Jischke Drive Lawn Frontage`, `V38 → V11`, North-to-South — `P01, A01, L1, D3`)
1. **Three Stepped 1-Story Red-Brick Projections (`V38→V39` `11.36 m`, `V02→V03` `12.19 m`, `V06→V07` `12.19 m`):**
   - All three sit on the continuous `0.86 m` (`2`-course) buff limestone plinth and carry an **identical centered `4`-column × `3`-row (`6.10 m × 2.18 m`, `1.524 m` col × `0.73 m` row) clear-anodized silver aluminum window** (`Z = +0.86..+3.04 m`), flanked by `~2.6–3.0 m` solid running-bond red-brick piers, `22` courses of brick above (`to +4.57 m`), and the `0.83 m` brushed-silver parapet fascia (`to +5.89 m`; `V38→V39` adds the `+6.25 m` white 2-rail pipe terrace guardrail).
2. **Three Recessed East Courtyard Notches (`V39..V02` `1.52×3.05 m`, `V03..V06` `4.57×3.05 m`, `V07..V10` `4.55×3.04 m`):**
   - North/South `1.52 m` & `4.57 m` side cheeks of the 1-story brick bays are windowless red brick (`P01`). The inner `3.05 m` (`10.0 ft`) east-facing back walls (`V00→V01`, `V04→V05`, `V08→V09`) form recessed vertical daylit stairwell/corridor slots (`2-story curtain-wall slots on V04→V05 and V08→V09 rising to +10.00 m, matching the West 3.05 m slots; [ESTIMATED from PLAN1/P01 symmetry, GAP-4]`).
3. **Set-Back 2-Story East-Central Brick Mass (`X = -750.90 m`, `Y ∈ [-504.08, -473.60] m`, `Z = +5.16..+10.00 m`):**
   - Rises in running-bond red brick behind East Bays 2 & 3 up to a `0.48 m` brushed-silver parapet coping (`+10.00 m`), punctuated by Floor 2 horizontal `4`-lite aluminum ribbon windows (`Z ≈ +6.10..+7.65 m`, `P01`).
4. **SE 1-Story Wing (`V10 → V11`, `13.221 m` N–S, `Z = 0.00..+5.89 m` — `M/V: P01, A01, L1`):**
   - Northern `~3.0 m` (`V10` corner) transitions from red brick into a **`6`-column (`~9.15 m` wide, `1.524 m` module) 1-story full-height green-tinted aluminum curtain wall** (`Z = +0.86..+5.17 m` vision + spandrel glass under the `+5.89 m` silver fascia, `P01` far-left zoom in `D3`), wrapping cleanly around `V11` into the South curtain wall!

### 4.3 West Elevation (`Discovery Park Mall Frontage`, `V33 → V20`, North-to-South — `P02..P04, A01, L1, D4`)
Laid out along the `6.9°`-splayed West spine (`total length 57.99 m` from `V33` to `V20`) in **seven strict architectural modules** (`4 × 12.19 m` outer planes alternating with `3 × 3.048 m` recessed glass slots):

1. **Module W1 — NW `8`-Column 2-Story Curtain Wall (`V33 → V32`, `12.154 m`, `Z = 0.00..+10.00 m` — `M/V: P02, P03, P04`):**
   - **`8` equal vertical columns (`1.519 m = 5.0 ft` module)** over the `0.86 m` (`2`-course) buff limestone plinth: F1 lower vision glass (`+0.86..+3.02 m`), F1 upper vision glass (`+3.02..+4.18 m`), brushed-silver composite inter-story spandrel (`+4.18..+5.02 m`), F2 vision glass (`+5.02..+7.18 m`), F2 upper **opaque teal/blue-green spandrel glass** (`+7.18..+9.46 m`), and `0.54 m` silver parapet fascia (`+9.46..+10.00 m`).
2. **Module W2 — North-West Recessed Entrance Slot (`V32 → V31 → V30 → V29`, `1.30 m` E recess × `3.048 m` wide — `M/V: P02, P04`):**
   - `1.30 m` north/south side cheeks clad in silver composite panels; inner `3.048 m` (`2`-column × `1.524 m`) 2-story curtain wall with **single/asymmetric clear-anodized glass entrance door (`Z = 0.00..+2.20 m`) in the North column** meeting the E–W concrete walkway from Bindley (`A01, P02`).
3. **Module W3 — North `5 × 4` Silver Metal Panel Bay (`V29 → V28`, `12.192 m`, `Z = 0.00..+10.00 m` — `M/V: P02, P03, P04`):**
   - Sits on the `0.86 m` buff limestone plinth (`interrupted at Col 1 door`). Above `+0.86 m`, **zero windows**—clad in **`5` equal columns (`2.438 m = 8.0 ft` wide) × `4` equal courses (`2.150 m` tall, `Z = +0.86..+9.46 m`)** of flat warm silver-grey insulated aluminum composite panels (`~0.025 m` dark reveal joints) below a `5`-panel `0.54 m` parapet fascia (`+9.46..+10.00 m`). **Column 1 (northernmost panel, `s = 0.25..1.20 m` south of `V29`)** contains a **flush silver-painted hollow-metal service/egress door** (`Z = 0.00..+2.15 m`, `P02, P04`).
4. **Module W4 — Center-West Recessed Window Slot (`V28 → V27 → V26 → V25`, `1.40 m` E recess × `3.048 m` wide — `M/V: P03, A01`):**
   - `2`-column (`2 × 1.524 m`) 2-story curtain-wall window slot over the `0.86 m` buff limestone plinth (`no exterior door`).
5. **Module W5 — South `5 × 4` Silver Metal Panel Bay (`V25 → V24`, `12.192 m`, `Z = 0.00..+10.00 m` — `M/V: P03, A01`):**
   - Identical **`5` columns (`2.438 m`) × `4` courses (`2.150 m`)** of windowless flat silver-grey composite panels + `0.54 m` parapet fascia above a buff limestone plinth (`plinth base remains at Z = 0.00 m under sp_render rule`).
6. **Module W6 — South-West Recessed Stair/Entrance Slot (`V24 → V23 → V22 → V21`, `1.32 m` E recess × `3.048 m` wide — `M/V: P03, A01`):**
   - `2`-column (`2 × 1.524 m`) 2-story curtain wall with **Floor 1 aluminum glass entrance door** (`threshold Z ≈ +0.45 m`, approached from West walk via `3–4` concrete steps with brushed stainless pipe handrails inside the `1.32 m` recess, `P03`).
7. **Module W7 — SW Stepped `8`-Column Curtain Wall (`V21 → V20`, `12.154 m` — `M/V: L1, P03, A01, D2, D4`):**
   - Divided into **`8` equal columns (`1.519 m` module)** over the `0.86 m` buff limestone plinth (with an auxiliary single glass egress door in Column 1 right next to `V21`):
     - **Northern `4` Columns (`Y = -505.90 → -511.98 m`, `6.08 m`):** Full **2-story height (`Z = 0.00..+10.00 m`)**, returning `~3.8 m` East along the step-down line (`Y = -512.0 m`) as a glazed 2nd-floor south cheek (`3` columns wide) overlooking the 1-story SW roof!
     - **Southern `4` Columns (`Y = -511.98 → -517.96 m`, `6.08 m` to `V20`):** Steps cleanly **down to 1 story (`Z = 0.00..+5.89 m` parapet / `+5.17 m` white TPO deck)**!
8. **Set-Back West Clerestory Ribbon (`Z = +10.00 → +10.52..+11.88 m` — `M/V: L1, P02, P07`):**
   - Recessed `~3.5 m` East behind the West parapet across `Y ∈ [-513.5, -461.8] m` (`51.7 m` long): **`34` continuous clerestory lites (`1.52 m` mullion spacing)** tapering gently in height from `~0.40 m` at the South end (`+10.52 m` fascia) to `~1.35 m` at the North end (`+11.88 m` fascia).

### 4.4 South Elevation (`Service Court & TERY Frontage`, `V20 → V19 → V11`, West-to-East — `A01, A02, L1, G1, G3`)
- **Above-Grade `1`-Story `18`-Column Curtain Wall (`Z = 0.00..+5.89 m` parapet / `+5.17 m` white TPO roof — `M/V: A01, L1, G3`):**
  - **Angled SW Segment (`V20 → V19`, `5.511 m` at `-83.1°` normal):** **`4` curtain-wall columns (`1.378 m` module)** over the `0.86 m` limestone plinth, containing **ADA Entrance `MANN-8`** (`G3` at `(-769.98, -517.50) m`, double/single aluminum glass door in Columns 2–3 at `Z = 0.00..+2.20 m`).
  - **Straight South Segment (`V19 → V11`, `20.887 m` due East–West):** **`14` equal curtain-wall columns (`1.492 m ≈ 5.0 ft` module)** clearly resolved in `A01` (`zoom_igio23_south_east.jpg` in `D1`), carrying F1 vision glass (`+0.86..+3.02 m`), upper spandrel/transom glass (`+3.02..+5.17 m`), and `0.72 m` brushed-silver parapet fascia (`+5.17..+5.89 m`). **Zero canopy exists on the South facade.**
- **Below-Grade Sunken Basement Dock (`Z = -2.27 m`, NOT Modeled):** In reality, a sunken concrete truck apron and retaining wall sit south of `Y = -518.0 m` (`A01, P03`), providing basement service access under `V19..V11`. Excluded from `Asset_massing_mann_hall_2b4ebda` so `min(Z) = 0.00 m` for `sp_render.py`.

---

## 5. Signature Cylindrical Glass Rotunda Drum & Architectural Profiles (`P01, P02, P05..P08, L1, A01`)

1. **Cylindrical Glass Rotunda Drum (`Center = (-764.480, -473.480) m`, `R_outer = 7.163 m` / `D = 14.33 m`):**
   - **Faceted Curtain-Wall Cylinder:** Modeled as a **`24`-sided (`15°` per bay, `1.872 m` chord)** clear-anodized silver aluminum curtain-wall drum emerging through the sloped clerestory roof (`base intersection Z ≈ +11.45..+11.75 m`) and rising to an **inclined planar top circle** tilted **`7.28°` upward toward SSE (`dz = +0.0135*(X + 764.48) - 0.1264*(Y + 473.48) + 14.521 m`)** (`North rim +13.62 m`, `South rim +15.43 m`).
   - **Horizontal Mullion Rings (`P01, P02, P05`):** **`4` horizontal glazing rings** (`~0.80 m` vertical spacing at `Z ≈ +12.10, +12.90, +13.70, +14.50 m` clipped cleanly below the `0.45 m`-tall tilted silver fascia band; top ring under the fascia is opaque teal/blue-green spandrel glass, lower rings are translucent blue-green vision glass). Mullion projection: `0.06 m` wide × `0.10 m` deep exterior aluminum caps.
   - **Vertical Exhaust Flue (`P01`):** A slender `~0.25 m` diameter brushed stainless/silver vertical boiler/lab flue rises on the East-Southeast exterior flank of the drum (`~(-757.1, -475.5) m`, `Z = +9.50..+13.90 m`, `D3`).
2. **Defining Depth & Reveal Profiles:**
   - **Limestone Plinth (`Z = 0.00..+0.86 m`):** Flush/proud `+0.03 m` proud of brick & metal cladding above (`0.015 m` V-grooves every `0.43 m` vertically × `0.81 m` horizontally).
   - **Brick Window Reveals (`East & NE`):** Window frames set **`0.12 m` (`4.7 in`) inward** from outer brick face (`P01` `D3`), giving crisp shadow lines in oblique views.
   - **Silver Composite Fascias & Metal Panels:** `0.025 m` recessed dark shadow-gap reveal joints on the `2.44 × 2.15 m` West panel grid and `2.44 m` parapet fascia joints; parapet fascias project `+0.04 m` proud of brick/curtain-wall planes with a drip edge.

---

## 6. Multi-View Material & Color Calibration (`P01..P08, A01`)

All RGB/roughness targets below are **photographic daylight estimates** cross-checked across diffuse overcast (`P01`), direct WSW sun (`P02`), summer midday (`P03, P04`), and nadir leaf-off (`A01`)—never uncalibrated raw pixel samples:

| Material Zone | Visual & Physical Surface Description | Procedural PBR Target (Linear / sRGB Guide) | Supporting Sources |
| :--- | :--- | :--- | :--- |
| **1. East & North Red-Orange Face Brick** | Modular running-bond clay face brick (`0.203 m × 0.0677 m`), warm terracotta/red-orange blend with ~15% darker flashed headers and light buff-grey mortar joints | sRGB `#A44B37` (`var #883928..#B85B43`), `Roughness 0.82`, `Metallic 0.0` | `P01` (overcast), `D3` |
| **2. Buff Indiana Limestone Plinth** | Smooth sawn `2`-course ashlar limestone base (`0.81 × 0.43 m` blocks) | sRGB `#DDD0B8` (`warm cream-buff`), `Roughness 0.72`, `Metallic 0.0` | `P01`, `P02`, `P03`, `P04` |
| **3. West Silver-Grey Composite Metal Panels & All Parapet Fascias** | Flat architectural fluoropolymer-coated aluminum composite panels (`Alucobond`-type warm champagne/pewter silver-grey, slightly darker/warmer than bright mullions) | sRGB `#9BA09E`, `Roughness 0.34`, `Metallic 0.55` | `P01`, `P02`, `P03`, `P04` |
| **4. Curtain-Wall & Window Mullions / Doors** | Clear-anodized satin silver aluminum extrusions (`0.06 m` face × `0.10 m` depth) — **NEVER dark charcoal!** | sRGB `#C4C9CC`, `Roughness 0.26`, `Metallic 0.78` | `P01..P06`, `D3`, `D4` |
| **5. Vision Glazing (`Curtain Walls, Ribbons, Clerestory & Drum`)** | Green/blue-green tinted low-E insulated architectural glass (semi-transparent in daylight showing atrium stair/slabs; reflective at grazing angles) | Tint sRGB `#5E8E8A` / `#2A5856`, `Roughness 0.06`, `IOR 1.52`, `Transmission 0.65–0.75` | `P01..P07`, `A01` |
| **6. Upper Spandrel Glazing (`Curtain Wall & Drum Top Ring`)** | Opaque back-painted / shadow-box deep teal-green spandrel glass matching vision tint | sRGB `#1E4B4C`, `Roughness 0.08`, `Metallic 0.10` (`opaque`) | `P01`, `P02`, `P03`, `D3`, `D4` |
| **7. Post-2007 North Entrance Canopy** | Matte dark charcoal-slate painted metal canopy fascia & roof | sRGB `#384044`, `Roughness 0.48`, `Metallic 0.40` | `A01`, `A02`, `A03` |
| **8. Main, 1-Story & Clerestory Roof Membranes** | Bright **white single-ply TPO membrane** (`drum cap = light grey #B8BCBE`) — **NEVER dark grey!** | sRGB `#EAECE8` (`White TPO`), `Roughness 0.78`, `Metallic 0.0` | `A01`, `A02`, `D1` |

---

## 7. Interior Evidence Inventory & Glazing-Backing Spec (`exterior_only` Mode, Brief §1.6)

- **Baseline Interior Status:** `none` (the current asset `massing_mann_hall_2b4ebda.blend` is a single hollow/solid exterior shell mesh with `0` interior objects).
- **Available Public Interior Evidence (`Not Modeled as Full Rooms per Brief §1.6, Used Only for Glazing Backing`):**
  - No public CAD floor plans exist online because `MANN` is a 24/7 locked-down PARI/defense research facility (`H2`; legacy GIS `Floorplans` points to internal `G:\GIS\web_pages\html_pages\MANN.html`).
  - Four high-value interior photographs are archived (`P05` rotunda drum atrium, `P06` NW atrium stair, `P07` Floor 2 collaborative bridge & sloped clerestory, `P08` Floor 1 elevator & curved cherry-wood conference room), alongside BEP room records (`B066`, `120`, `153`, `154`, `160`, `166`, `225/225H`, `266`, `H2`).
- **Minimum Exterior-Only Glazing Support Required (`Brief §1.6`):**
  1. **Floor Slabs & Ceilings:** Floor 1 slab at `Z = +0.02 m` (`warm buff terrazzo/carpet`), Floor 2 slab at **`Z = +4.57 m`** (`cut back behind the NW atrium stair void X ∈ [-779.5, -766.0], Y ∈ [-472.5, -459.0] m and under the 14.33 m rotunda drum!`), 1-story ceilings at `Z = +4.45 m`, and 2-story ceilings at `Z = +8.65 m` (`white acoustic tile`), ensuring **zero floor slabs cut across vision glass**.
  2. **Visible NW Atrium Stair & Rotunda Drum Shaft (`P01, P04, P05..P07`):** Place a simple diagonal steel-stringer open stair (`rising from F1 near (-774, -464) to F2 landing`) with silver railings inside the NW corner curtain wall (`clearly visible through glass in P01 & P04`), an open cylindrical shaft beneath the `14.33 m` glass drum down to F2/F1, and opaque interior partition backing walls (`~3.5–4.5 m` inset from perimeter glass) so no see-through voids or black boxes occur.

---

## 8. Explicit Evidence Gaps, Conflicts & Builder Watchlist

| ID | Affected Face / Feature | Why Unresolved & Sources Tried | Modeling Impact & Recommended Builder Treatment |
| :--- | :--- | :--- | :--- |
| **`GAP-1`** | **South Basement Dock Wall (`Z < 0.00 m`) & Ground-Level Detail on `V20→V11`** | Panoramax, Wikimedia, Purdue UNS, and ECN webcams have zero eye-level views inside the gated South PUPD/PARI loading court. `A01` (`3-in` ortho) + `L1` + `G3` (`MANN-8`) resolve the `18` curtain-wall mullions and `+5.17/+5.89 m` 1-story height. | **Low:** Exclude `< 0.00 m` dock ramp/retaining walls per `sp_render.py` rule; model `V20→V19→V11` (`Z = 0.00..+5.89 m`) as the verified `4 + 14`-column green-tinted aluminum curtain wall on the `0.86 m` limestone plinth with `MANN-8` doors at `(-769.98, -517.50) m`. |
| **`GAP-2`** | **Post-2007 North Entrance Canopy Underside Framing (`X ∈ [-766.5, -760.5] m`)** | Installed after May 2007 (`absent in P01`); plan (`6.0 × 2.95 m`), roof color (`#384044`), and height (`+4.11..+4.83 m`) are measured in `A01..A03` & `L1`, whileMcGinley trees screen its underside in `P03/P04`. | **Low:** Model the `6.0 × 2.95 m` dark-charcoal shallow-arch/flat metal canopy at `Z = +4.15..+4.65 m` over `MANN-6` supported by `2` slender painted-steel round columns at its outer north corners (`label columns as estimate`). |
| **`GAP-3`** | **Exterior Building Name Signage (`"GERALD D. AND EDNA E. MANN HALL"`)** | Not yet mounted in May 2007 `P01`, and the quarantined `research.purdue.edu` / Fortune `.webp` photos show *other* buildings (`"... LECTURE CENTER"` / `"Community Health Network"`). | **Low:** Either omit unverified wall text rather than inventing placement, or note in `change_log.md`; **never** copy text from quarantined photos. |
| **`GAP-4`** | **Inner `3.05 m` Back Walls of East Recesses (`V00→V01`, `V04→V05`, `V08→V09`)** | Deep `4.57 m` recesses are self-occluded in oblique `P01` and shaded in `A01`. | **Low:** Model `V04→V05` and `V08→V09` as `2`-column (`2 × 1.524 m`) 2-story recessed curtain-wall slots (`matching West slots W2/W4/W6` and `PLAN1`), and `V00→V01` as a 1-story `2`-column window slot. |
| **`WATCH-1`** | **Campus-World Coordinates (`CRITICAL`)** | `manifest.json` defines `massing_mann_hall_2b4ebda` with `kind: "massing"`, `placement_origin_xy_m: null`, and world bounds `X ∈ [-779.71, -746.22], Y ∈ [-518.70, -457.56]`. | Keep `AssetRoot` at `(0, 0, 0)` identity and keep mesh vertices directly in **Campus World `(X, Y)`** (`sp_kit` works seamlessly with world coordinates when no local origin offset is subtracted). |
