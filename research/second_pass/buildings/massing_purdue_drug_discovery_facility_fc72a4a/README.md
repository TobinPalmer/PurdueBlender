# Purdue Drug Discovery Facility (`massing_purdue_drug_discovery_facility_fc72a4a`) — Second-Pass Exterior Research Dossier

- **Queue rank:** `132` · **Stable ID:** `massing_purdue_drug_discovery_facility_fc72a4a` · **Second-pass owner:** Rossen
- **Mode:** `exterior_only` (`SESSION_2026-12-08.md` §C / `AGENT_BRIEF.md` §1.6)
- **Official Purdue GIS identity (`G01`):** `BuildingShapesZip4` Feature **`FID = 893`**, abbreviation **`DRUG`**, building number **`1673`** (`4000-WADM-1673`), **Drug Discovery Facility** (housing the *Purdue Institute for Drug Discovery*), **720 Clinic Drive**, West Lafayette, IN 47907-2122.
- **Dossier date:** 2026-12-09 · **Status:** Construction-ready second-pass exterior dossier (measured LiDAR/GIS/CAD/shift-lens values strictly separated from constrained estimates in Sections 5 & 8).
- **Companion files:**
  - [coverage_matrix.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/massing_purdue_drug_discovery_facility_fc72a4a/coverage_matrix.md)
  - [viewpoint_log.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/massing_purdue_drug_discovery_facility_fc72a4a/viewpoint_log.json) (`VP-01`–`VP-12`, `VP-A01`–`VP-A03`)
  - [discrepancy_checklist.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/massing_purdue_drug_discovery_facility_fc72a4a/discrepancy_checklist.md) (`DISC-01`–`DISC-10` vs. SHA `3269b18a`)
  - [research_report.md](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/research/second_pass/buildings/massing_purdue_drug_discovery_facility_fc72a4a/research_report.md)
  - [reference_index.json](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/reference_index.json) & [sources/](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/massing_purdue_drug_discovery_facility_fc72a4a/second_pass/sources/) (`25` snapshots `P01–P14`, `R01`, `PLAN1–2`, `MAP1`, `A01–A03`, `D1–D4`, plus `G01` & `L01`).

---

## 1. Identity, Construction Chronology, Coordinate Frame & Site Boundaries

### 1.1 Architectural Provenance & Reference Condition
1. **Design & Construction (`P01–P05, PLAN1–2, MAP1, R01`):** Designed by **BSA LifeStructures** (Project `03590078`; schematic design report dated **February 17, 2011**) and constructed by **F.A. Wilhelm Construction** (CMc; technology/AV engineering by **Design 27**; `$28.7M–$29.0M` project cost). Steel framing and exterior sheathing were erected in 2012–2013 (`R01`), occupancy began **April 30, 2014** (`GIS OCCUPIED = 1398902400000`), and official ribbon-cutting dedication took place on **September 5, 2014**.
2. **Gross Area & Level Reconciliation (`bsadesign.com`, `purdue.edu`, `G01`, `L01`):**
   - Official Purdue Research pages report **`3` above-grade stories** and **`>32,000` assignable sq ft (`ASF`)**; BSA LifeStructures and F.A. Wilhelm report **`65,400–65,700` gross sq ft (`GSF`)**.
   - Reconciled with `G01` (`~1,605 m² = 17,280 GSF` main footprint): **`3` full above-grade occupied lab/office floors (`F1, F2, F3` ≈ `49,500 GSF`) + `1` full subterranean basement (`~15,900 GSF`, ventilated via the West ground-level areaway `Ring 1`) = `~65,400 GSF`**, surmounted by a **central rooftop mechanical well** and **4th-level SW atrium clerestory monitor** beneath an **asymmetric V-butterfly roof canopy** (explaining legacy GIS `CountOfFLO = 5` / `NUM_LEVELS = 6`).
3. **Target Reference State (`A01` vs. `A02`):** Comparison of 2018 (`A02`) and 2023 (`A01`) leaf-off orthophotos with 2014–2020 photography (`P01–P10`) confirms **zero exterior structural, window, or rooftop modifications** since 2014 completion.
   - **Quarantine Rule (`R01`):** Early 2011 schematic renderings (`DD1.gif`, `DD2.gif`, `interior.gif` in `R01`) are superseded wherever they differ from built photography (`P01–P09`), specifically on the South `Pier 5` geometry, South Stair precast slot, and butterfly fascia detailing.

### 1.2 Coordinate Frame, Rotation & Ownership Boundaries
- **Local Coordinate Convention (`modular/manifest.json`):** Metres, `+X` East, `+Y` North, `+Z` Up above local perimeter ground median **`Z0 = 188.925 m` NAVD88** (`619.83 ftUS`); **`placement_origin_xy_m = [-325.6112823486328, -622.8134460449219]`** (`WGS84 40.421791°N, 86.917541°W`, converted from campus origin `40.4274°N, 86.9137°W` via `SX = 84763.485 m/deg`, `SY = 111040.0 m/deg`).
- **Principal Building Axis Rotation (`G01`):** Rotated **`1.34°` counter-clockwise** from cardinal (`East 3-story wall e03` runs `(17.159, 19.808) -> (16.481, -9.226)`, bearing `-91.34°` / outward normal azimuth **`88.66°` ENE**; `West 3-story wall` runs along bearing **`+88.64°`**).
- **Site Context & Strict Asset Boundaries (`MAP1`, `A03` — do NOT include outside `FID 893`):**
  - **West (`X < -20 m`):** Terminates the **Discovery Park / Russell Street elliptical green mall** (`Creighton Hall` `121 m` WSW, `P10`). Exclude pedestrian lamp posts, blue emergency stanchion (`P05`), bike racks (`P02`), and freestanding campus building sign (`P01, P02`).
  - **South (`Y < -25.2 m`):** **Clinic Drive**, facing **Harrison Street Parking Garage** (`83.5 m` S, `P01, P02, P04`) and **Lyles-Porter Hall** (`116.9 m` SE, `P06, P08`).
  - **East (`X > +19.8 m`):** Shared concrete service/loading court facing **Agricultural & Biological Engineering (`ABE`, `78.1 m` E, `P08, P09, P12`)**. **Exclude** the fenced ground chiller/utility enclosure at `X ≈ +25..+39, Y = -2..+15 m` (`A01, A03`), which lies outside `FID 893`.
  - **North (`Y > +25.2 m`):** Service drive and lawn facing **Hansen Life Sciences (`70.5 m` NE, `A03`)**.

---

## 2. Exact GIS `FID 893` Footprint Decomposition & Critical 2D-to-3D Traps

GIS `FID 893` (`G01`, outer `Ring 0` = **153 vertices**, local bounds `X = [-19.649, +19.799] m` [`39.448 m`] × `Y = [-25.105, +25.173] m` [`50.278 m`], gross area `1,650.50 m²`; inner `Ring 1` = **27 vertices**, `44.87 m²`) was exported directly from Purdue's CAD architectural wall/curtainwall plan and encodes **millimeter-accurate `6.279 m` (`20'-7.2"`) structural column bays, `1.57–1.63 m` curtainwall mullion notches, and all `5` butterfly canopy pier footprints**.

### 2.1 Two Critical Footprint-Extrusion Traps (Both Broken in First-Pass Asset)
1. **TRAP 1 — `Ring 1` + `Ring 0 e40–e42` is a Ground-Level West Basement Areaway (`Z <= +0.22 m`), NOT a 3-Story Wall or Courtyard (`DISC-02`):**
   - `Ring 0` steps `2.486 m` West at `Y = -1.96..+20.02 m` (`X = -19.157..-18.634 m`), enclosing `Ring 1` (`X = -18.775..-16.161 m`, `2.61 × 21.27 m`).
   - `PLAN1` vs. `PLAN2` (`D2`), `P01`, `A01`, and `L01` (`dZ = -3.56..-5.20 m` laser returns through open grating, `D1`) prove **100% conclusively** that the **3-story West brick facade sits along the eastern edge of `Ring 1` (`X = -16.671, Y = -2.001` to `X = -16.149, Y = +19.951`)**, while `e40–e42` is merely a **`0.38 m` wide × `0.18–0.22 m` tall precast concrete ground curb** framing dark steel ventilation bar-grating!
   - **`sp_render.py` Ground Rule (`AGENT_BRIEF.md` §1.5/1.6):** Never place pit geometry below `Z = 0.00 m`. Model the curb at `Z = 0.00..+0.20 m` and dark metallic grating at `Z = +0.05 m` (`footprint preserved without dropping SP_Ground`).
2. **TRAP 2 — SE `Receiving / B.D.` Projection (`X = +16.48..+19.80, Y = -23.50..-9.29 m`) is 1-Story (`Z = +5.09 m`), NOT 3-Story (`DISC-03`):**
   - `L01` (`316` returns, median `dZ = +5.09 m`, `D1`), `PLAN2` (`D2`), `P08` (`D4`), and `A01` (winter shadow of 3-story East wall cast across the lower roof) prove this `3.32 m × 14.21 m` SE strip terminates at **`Z = +5.09 m` (`+4.75 m` white TPO deck + `0.34 m` parapet)**. Above `Z = +5.09 m`, Floors 2–3 continue straight south along **`X = +16.64 -> +16.40 m`** to the 3-story SE corner at **`(+16.40, -23.32)`**!

### 2.2 Master Perimeter Zone & Pier Coordinate Table (`G01` Local Metres)

| Zone / Element | Local `(X, Y)` Start -> End (m) | Span (m) | Stories / Top `Z` | Structural & Architectural Role |
| :--- | :--- | ---: | :--- | :--- |
| **NW Proj — North Wall (`e48–e55, e00`)** | `(-13.919, +25.057) .. (+4.077, +24.118)` | `18.00 m` E–W | `3 st` (`+16.46 m`) | NW Conference (`X=-13.9..-8.5`), North Stair + F1 egress door (`X≈-1.5..+0.2`), `Elect.` (`X=0..+4.1`) |
| **NW Proj — East Return (`e01`)** | `(+4.077, +24.118) -> (+3.968, +19.832)` | `4.287 m` N–S | `3 st` (`+16.46 m`) | Solid brick East return of `Elect.` room |
| **North Recessed Wall (`e02 / e04–e18`)** | `(+3.968, +19.832) -> (+17.159, +19.808)` | `13.191 m` E–W | `3 st` (`+16.46 m`) | `X=+3.97..+10.58`: **`4 × 1.61 m` Corridor glazing** (`G01` notches); `X=+10.58..+17.16`: solid NE PI brick |
| **East 3-Story Main Wall (`e03 / e19–e31`)** | `(+17.159, +19.808) -> (+16.400, -23.323)` | `43.14 m` N–S | `3 st` (`+16.46 m`) | `5` F1–F3 office bays (`Y=-9.2..+19.8`, `G01` `6.279 m` notches) + F2/F3 office & SE Conf above `+5.09 m` SE roof |
| **SE 1-Story Service Wing (`e04–e07`)** | `(+16.481, -9.226) -> (+19.799, -9.293) -> (+19.471, -23.498)` | `3.32 × 14.21 m` | **`1 st` (`+5.09 m`)** | `B.D.` (`N`), East egress door (`mid`), `Receiving` double doors (`S`) |
| **South SE Wall (`e08–e09`)** | `(+19.471, -23.498) -> (+12.433, -23.323)` | `7.040 m` E–W | `1 st` (`X>+16.4`) / `3 st` | `X=+16.4..+19.5`: 1-st Receiving (`+5.09 m`); `X=+12.43..+16.40`: 3-st SE Conf (`F1` solid, `F2/F3` window) |
| **South Core Wall (`e10`)** | `(+12.434, -23.042) -> (-3.029, -22.691)` | `15.467 m` E–W | `3 st` (`+16.46 m`) | Brick utility/restroom wall w/ **high horizontal clerestory ribbon slots** on `F1, F2, F3` (`P02, P03`) |
| **South Precast Stair Tower (`e11–e13`)** | `(-3.029, -22.691) -> (-3.013, -25.105) -> (-7.698, -24.996)` | `4.686 × 2.415 m` | **`+19.47 m`** | Full-height cream precast shaft meeting Butterfly Canopy, centered **`0.75 m` vertical glazing slot** |
| **South SW Curtainwall (`e14 / e45–e54`)** | `(-7.655, -23.326) -> (-14.250, -23.173)` | `6.597 m` E–W | **`+19.2 m`** | `4 × 1.59 m` (`G01` notches) 3-story + clerestory curtainwall w/ frosted seafoam spandrels (`P02, P03`) |
| **SW Vestibule & West Entry (`e18–e26`)** | `(-14.250, -23.173) .. (-17.035, -17.614)` | `5.84 m` N–S | `3 st` (`+16.46 m`) | Recessed brick entry (`X≈-16.5`) w/ double glass doors, `+3.39 m` tie-rod glass canopy, & `F2/F3` windows |
| **West 2-Story Commons Box (`e27–e37`)** | `(-19.045, -16.926) -> (-18.761, -4.955)` | `13.38 m` N–S | **`2 st` (`+10.30 m`)** | Projecting `2 × 5.635 m` (`4-lite`) curtainwall + louvers + `+11.40 m` F3 glass terrace rail; `F3` brick at `X≈-16.7` |
| **West NW 3-Story Brick Wall (`Ring 1 E`)** | `(-16.671, -2.001) -> (-16.149, +19.951)` | `21.96 m` N–S | `3 st` (`+16.46 m`) | **`4` wide `4-lite` lab/office window bays** (`P01`); `2.49 m` areaway curb `e40–e42` in front (`Z<=+0.22 m`) |
| **NW Conference West Return (`e43–e47`)** | `(-16.149, +19.951) .. (-13.919, +25.057)` | `4.750 m` N–S (`e47`) | `3 st` (`+16.46 m`) | Brick return w/ **full-height cream precast frame + 3-story vertical slot window** (`P01`) |
| **Butterfly Precast `Pier 1..5` (`G01`)** | `P1: (-19.04, -4.58)` · `P2: (-19.19, -10.92)` · `P3: (-19.34, -17.26)` · `P4: (-16.76, -23.30)` · `P5: (-14.66, -23.75)` | `~0.82 × 0.85 m` shafts | **`+18.38..+20.1 m`** | **5 monumental cream-precast columns** (`6.34 m` O.C. on `P1–P3`) supporting L-shaped Butterfly Canopy |

---

## 3. Reconciled Vertical Datums, Butterfly Canopy & Rooftop Mechanical (`L01` + `P01/P02`)

Cross-calibrating **98,770 returns** from 2018 USGS/Indiana 3DEP QL2 LiDAR (`L01`, `D1`), zero-tilt shift-lens architectural photography (`P01` at **`33.35 px/m`** and `P02` at **`44.29 px/m`**, `D3`), and standard modular brick coursing (`2.255 px/course ÷ 0.06773 m/course = 33.29 px/m` — **`0.18%` agreement!**) locks all vertical elevations to `±0.03–0.05 m`:

### 3.1 Master Vertical Elevation Schedule (`Z` above `Z0 = 188.925 m` NAVD88)
- **Perimeter Ground Flatness (`L01` Class 2, `n = 12,922`):** Almost dead-flat across all 4 faces: West Mall `-0.08 m`, SW Entry Plaza `+0.04 m`, South Clinic Dr `+0.06 m`, East Service Drive `+0.08 m`, North Drive `-0.12 m`. **Keep `min_z = 0.00 m` strictly.**

| Feature / Architectural Datum | `Z` (m) | Imperial Equiv. | Basis & Verification (`M` = Measured) |
| :--- | ---: | :--- | :--- |
| **Exterior Grade / Threshold (`Z = 0`) & West Areaway Curb** | **`0.00 m` / `+0.20 m`** | `0'-0"` / `0'-8"` | **`M` (`L01, P01`):** Areaway bar-grating at `+0.05 m`, precast curb top `+0.20 m`. |
| **Cream Architectural-Precast Base Plinth Top (`F1` Sill)** | **`+1.15 m`** | `3'-9"` | **`M` (`P01, P02`, `±0.03 m`):** Continuous around all brick walls & piers. |
| **`F1` Clear Vision Glass / Transom Split / Frosted Head** | **`+1.15..+2.98..+3.46..+3.97 m`** | `3'-9"..9'-9"..13'-0"` | **`M` (`P01, D3`):** `1.83 m` clear vision + `2` stacked frosted transom rows (`0.48 + 0.51 m`). |
| **West Main Entrance Suspended Glass Canopy** | **`+3.30..+3.48 m`** | `10'-10"..11'-5"` | **`M` (`P02, P05`):** Projects `~2.4 m` W between `Piers 3–4`; `2` diagonal tie-rods to `+4.65 m`. |
| **`F1` Precast Window Lintel / `1-Story` SE Wing Parapet** | **`+3.97..+4.18 m` / `+5.09 m`** | `13'-0"..13'-9"` / `16'-8"` | **`M` (`P01` lintel; `L01` SE wing deck `+4.75 m`, precast coping `+5.09 m`).** |
| **`F2` Interior Slab (`GIS F02`) / Continuous Precast Belt 1** | **`+4.88 m` / `+5.03..+5.15 m`** | `16'-0"` / `16'-6"..16'-11"` | **`M` (`G01, P01, P02`):** Flush `0.12 m` cream precast band wrapping all 3-story brick walls. |
| **`F2` Precast Sill / Clear Vision / `2` Frosted Transoms / Lintel** | **`+5.83 / +6.07..+8.05..+9.04 / +9.25 m`** | `19'-1"` .. `30'-4"` | **`M` (`P01, D3`):** `0.24 m` sill block, `1.98 m` clear glass, `0.48 + 0.51 m` frosted transoms, `0.21 m` lintel. |
| **`F3` Interior Slab (`GIS F03`) / Continuous Precast Belt 2** | **`+9.75 m` / `+10.27..+10.39 m`** | `32'-0"` / `33'-8"..34'-1"` | **`M` (`G01, P01, P02`):** Matches **2-story Commons roof/terrace deck (`+10.30 m`)**! |
| **Commons `F3` Frameless Glass Terrace Guardrail** | **`+10.30..+11.40 m`** | `33'-10"..37'-5"` | **`M` (`P01, P02, D3`):** `1.10 m` tall glass balustrade between `Piers 1–3` & N return. |
| **`F3` Precast Sill / Clear Vision / `2` Frosted Transoms / Lintel** | **`+10.84 / +11.14..+13.09..+14.08 / +14.29 m`** | `35'-7"` .. `46'-11"` | **`M` (`P01, D3`):** Identical `+5.04 m` (`16'-6.5"`) floor-to-floor offset above `F2`. |
| **Main White TPO Roof Deck / Upper Precast Frieze Band** | **`+15.13 m` / `+15.31..+15.43 m`** | `49'-8"` / `50'-3"..50'-7"` | **`M` (`L01` `5,925` pts med `+15.13 m`; `P01` continuous `0.12 m` precast stringcourse).** |
| **Main 3-Story Stepped Cream Precast Parapet Coping** | **`+15.91..+16.46 m`** | `52'-2"..54'-0"` | **`M` (`L01` `729` rim pts med `+16.46 m`; `P01` lower band to `+16.27 m` + cap to `+16.46 m`).** |
| **Central White Ribbed Mechanical Penthouse Screen & `4` Stacks** | **`+18.76 m` / `+20.20 m`** | `61'-7"` / `66'-3"` | **`M` (`L01, A01, P01, P09`):** Screen `X = -8.2..+4.8, Y = -16.0..+11.2 m`; `2×2` stacks top `+20.20 m`. |
| **L-Shaped V-Butterfly Canopy (`South -> Valley -> North`)** | **`+19.83 -> +18.38 -> +20.20 m`** | `65'-1" -> 60'-4" -> 66'-3"` | **`M` (`L01` `2,761` pts, `D1`):** Valley along `Y = -18.5 m`; S wing `12.1°`, N wing `6.6°`; fascia `~0.55 m` deep. |

### 3.2 Exact L-Plan Geometry of Butterfly Canopy, F4 Clerestory & Mechanical Well (`L01` + `A01`)
1. **L-Shaped Standing-Seam Butterfly Canopy (`A01, D1, P01–P04`):**
   - **Plan Footprint:** Overhangs West to **`X = -22.2 m`** (`~2.8 m` past `Piers 1–3`), North to **`Y = -3.0 m`** (`1.4 m` north of `Pier 1`), and South to **`Y = -26.2 m`** (`~1.2 m` south of `South Stair`). On its East edge, it forms an **L-shape**: spanning `X = -22.2..-8.5 m` across the northern stem (`Y = -14.5..-3.0 m`) and stepping East across `Y = -26.2..-14.5 m` to **`X = -0.5 m`**, completely roofing the **South Precast Stair Tower (`+19.47 m`)** (`D1, A01, P02, P03`)!
   - **V-Pitch Profile (`D1`):** Creased along an East–West valley line at **`Y = -18.5 m`** (`soffit Z ≈ +17.85 m`, `top Z = +18.38 m`, drained by `3` valley scuppers in `A01`). Rises southward at **`12.1°`** to `Z = +19.83 m` at `Y = -25.8 m`, and rises northward at **`6.6°`** to `Z = +20.20 m` at `Y = -3.0 m`. Perimeter edge has a **two-stepped champagne composite fascia** (`~0.55 m` total depth, upper lip overhanging lower fascia by `~0.12 m`, `P03`) and a gridded off-white/champagne aluminum panel soffit.
2. **F4 Glazed Clerestory Monitor (`P01, P02, P03, P06`):** Rises from the `+15.13/+16.46 m` roof under the Butterfly Canopy (`X ≈ -16.7..-7.7 m`, `Y ≈ -23.3..-4.5 m`) right up to the sloped butterfly soffit (`clear aluminum-mullioned clerestory glass` on West and South; white metal panel return at its NE corner in `P01`).
3. **Central Mechanical Penthouse Well (`A01, D1, P01, P09`):** Rectangular bright-white vertically corrugated metal screen wall (`X = -8.2..+4.8 m` [`13.0 m` W] × `Y = -16.0..+11.2 m` [`27.2 m` L], top **`Z = +18.76 m`**), enclosing a North white AHU box (`Y = +4.5..+10.2 m`, `Z = +19.5 m`), a South white AHU box (`Y = -15.0..-9.5 m`, `Z = +19.5 m`), and **`4` cylindrical white high-plume exhaust fan stacks** (`Ø ~1.4 m`, top **`Z = +20.20 m`**) centered at `(X ≈ -3.5, -0.5)` × `(Y ≈ -5.5, +0.5)` (`A01`).

---

## 4. Defining Facade Modules, Window Families & Architectural Depths

1. **`WIN_4LITE_LAB` (Standard `4.70 m` Wide Lab/Office Window — West `W1–W4`, East `E1–E4`, SE Conf `F2/F3`):**
   - **Opening size & reveal (`P01, P08, P12, D3`):** **`4.70 m` (`15'-5"`)** wide masonry opening between **`1.58 m` (`5'-2"`)** flush brick piers (`4.70 + 1.58 = 6.28 m` exact `G01` column module!), recessed **`0.15 m` (`6"`)** behind the brick face.
   - **Mullion grid (`4` cols × `3` rows):** Silver-champagne clear anodized aluminum perimeter & mullions (`0.07 m` wide, with a slightly thicker `0.11 m` central structural mullion splitting the bay into two `2-lite` halves — see `P01, D3`!). Vertically divided into **`1` tall lower clear vision row** (`1.83 m` H on F1; `1.98 m` H on F2/F3; note East lab/corridor bays in `P12` also carry a `~0.75 m` frosted lower privacy lite where benches abut glass) + **`2` stacked frosted/fritted white translucent upper transom rows** (`0.48 m + 0.51 m` = `0.99 m`, hiding the interior ceiling plenum `P13`!). Framed top & bottom by projecting cream precast lintel (`0.21 m` H, `+0.04 m` proud) and sill (`0.24–0.30 m` H, `+0.06 m` proud; on F1 resting directly on the `+1.15 m` precast base plinth).
2. **`WIN_2LITE_PI` (Half-Width `2.40 m` Office Window — East `E5` at NE Corner, East `F2/F3` South Office, West Entry `F2/F3`):**
   - **`2.40 m` (`7'-10"`)** wide (`2` vertical lites), sharing the exact same sill, clear vision, 2-row frosted transom, and cream precast lintel heights as `WIN_4LITE_LAB` (`P08, P02`).
3. **`CW_COMMONS_LOUVERED` (West Projecting 2-Story Commons Curtainwall — `2` Bays between `Piers 1–3`):**
   - Each bay is **`5.635 m`** wide (`G01 e29, e34`) × **`10.30 m`** tall (`Z = 0.00..+10.30 m`), divided into **`4` equal `1.41 m` vertical glass columns × `7` horizontal transom divisions** (`P01, P02, P05, D3`), with frosted seafoam-tinted spandrel glass at the F2 slab zone (`Z ≈ +4.7..+5.8 m`) and top fascia (`+9.2..+10.3 m`).
   - **External Sunshade Rack (`P01, P02, P05`):** **`9` horizontal silver-anodized tubular/airfoil aluminum louver blades** (`projecting ~0.45 m` West on slender vertical outrigger brackets aligned with the mullions) spanning **`Z = +2.85 m` to `+9.10 m`** across all `4` columns of both bays.
4. **`PRECAST_PIER_BUTTERFLY` (`Piers 1–5`, `P01–P05, G01`):**
   - Monumental **`~0.85 × 0.85 m`** cream architectural-precast concrete shafts (`Z = 0.00..+15.8 m`) scored with crisp horizontal reveal joints aligned with the building's precast belt/sill/lintel courses and vertical champagne-metal reveal channels. Above `Z ≈ +15.8 m`, each pier steps into a **slotted twin-blade precast/champagne-metal capital** (`two parallel 0.24 m blades separated by a ~0.25 m central shadow slot`, `P03`) rising to the sloped butterfly soffit (`+18.38..+20.1 m`).
5. **`SLOT_RIBBON_CORE` (South Service Core High Clerestory Slots — `e10`, `P02, P03`):**
   - **`~4.6 m` wide × `0.51 m` tall** (`3` horizontal lites in silver aluminum frame), recessed `0.15 m` into the South Core brick wall at the upper transom datum of each floor (`F1: +3.46..+3.97 m`, `F2: +8.53..+9.04 m`, `F3: +13.57..+14.08 m`), with `0.16 m` cream precast sill and `0.21 m` cream precast lintel (`P03`).


---

## 5. Complete Per-Face, Per-Floor Opening Schedules

Every schedule specifies a reproducible starting corner, travel direction, local `(X, Y)` coordinate span, opening family, and verification class (**`M`** = Measured directly from photos + LiDAR/GIS/CAD; **`C`** = Plan width/position measured from `G01/PLAN1/PLAN2` + vertical `Z` constrained by adjacent coplanar floor bands).

### 5.1 West Elevation (North-to-South, `Y = +25.06 m -> -23.45 m`, Outward Normal `~268.7°` W)
1. **NW Projecting Return (`e47`, `X = -14.03..-13.92 m`, `Y = +25.06 -> +20.31 m`, `L = 4.75 m` — `M: P01, G01`):**
   - Centered in the `4.75 m` red-brick return is a **full-height smooth cream architectural-precast surround (`~1.85 m` W, `Z = +1.15..+15.43 m`, projecting `0.08 m`)** framing a **continuous 3-story recessed vertical slot window (`~0.85 m` W, `Z = +1.15..+14.29 m`)** divided by horizontal transoms at each floor/spandrel line (`P01`).
   - Steps `2.49 m` West (`e42`, solid brick return at `Y = +19.95..+20.02 m`) to the main NW West brick wing.
2. **NW 3-Story Office/PI Brick Wing (`Ring 1 East Wall`, `X = -16.15 -> -16.67 m`, `Y = +19.95 -> -2.00 m`, `L = 21.96 m` — `M: P01, P04, P06, G01, D3`):**
   - **Ground Areaway (`Z = 0.00..+0.20 m`):** Precast curb `e40–e42` (`X = -19.16..-18.63 m`) + dark steel bar-grating (`Z = +0.05 m`) across `Ring 1`.
   - **Floors `F1`, `F2`, `F3` (identical `4`-bay rhythm, North to South):**
     - `Pier W0` (`Y = +19.95..+19.10 m`, `0.85 m` corner brick pier)
     - **`Bay W1` (`Y = +19.10..+14.40 m`, `4.70 m`):** `WIN_4LITE_LAB` (`F1, F2, F3`)
     - `Pier W1` (`Y = +14.40..+12.82 m`, `1.58 m` brick pier)
     - **`Bay W2` (`Y = +12.82..+8.12 m`, `4.70 m`):** `WIN_4LITE_LAB` (`F1, F2, F3`)
     - `Pier W2` (`Y = +8.12..+6.54 m`, `1.58 m` brick pier)
     - **`Bay W3` (`Y = +6.54..+1.84 m`, `4.70 m`):** `WIN_4LITE_LAB` (`F1, F2, F3`)
     - `Pier W3` (`Y = +1.84..+0.26 m`, `1.58 m` brick pier — note small `0.35 m` red fire-department connection & alarm strobe on F1 plinth south of `Bay W4` in `P01`!)
     - **`Bay W4` (`Y = +0.26..-4.20 m`? Note: `Bay W4` spans `Y = +0.26..-3.95 m`, `~4.21 m` `4-lite` bay ending `~0.40 m` north of `Pier 1`, `P01, D3`)!**
3. **SW 2-Story Commons Box + Recessed F3 Terrace + F4 Clerestory (`Y = -4.23 -> -17.61 m` — `M: P01–P06, P11, G01`):**
   - **North Return (`e37`, `Y = -4.35 m`, `X = -19.34..-16.73 m`, `Z = 0..+10.30 m`):** `1` col × `8` stacked lites full-height curtainwall slot (`~1.25 m` W) + exposed red-brick pier (`P11`).
   - **West Projecting Curtainwall (`X = -18.76..-19.05 m`, `Z = 0..+10.30 m`):** Framed by **`Pier 1` (`Y = -4.58`)**, **`Pier 2` (`Y = -10.92`)**, and **`Pier 3` (`Y = -17.26`)**:
     - `0.58 m` narrow clear return glass lite north of `Pier 1` (`P01`) and south of `Pier 3` (`P02`).
     - **`Commons Bay C1` (`Y = -4.95..-10.59 m`, `5.635 m`)** & **`Commons Bay C2` (`Y = -11.29..-16.93 m`, `5.635 m`):** `CW_COMMONS_LOUVERED` (`4` vertical glass columns × `7` rows + **`9` horizontal silver sunshade louver blades** from `Z = +2.85..+9.10 m`).
   - **F3 Setback Brick Wall (`X ≈ -16.7 m`, `Z = +10.30..+16.46 m`):** Frameless glass terrace guardrail (`Z = +10.30..+11.40 m`) along outer edge; recessed brick wall carries **`2` wide `4-lite` F3 terrace glazing bays** (`Z = +10.30..+14.08 m`) + **`3` circular wall-wash downlight sconces** at `Z ≈ +14.8 m` (`P02, P06`).
   - **F4 Clerestory Monitor (`X ≈ -16.5 m`, `Z = +16.46..+19.9 m`):** Continuous clear anodized aluminum clerestory ribbon (`8` vertical lites across `C1–C2`) rising to the sloped butterfly soffit (`P01, P02`).
4. **West Main Entrance Bay (`e21–e25`, `X ≈ -16.48 m`, `Y = -17.61 -> -23.45 m`, between `Pier 3` & `Pier 4` — `M: P02, P05, G01`):**
   - **`F1` (`Z = 0.00..+3.97 m`):** Recessed silver-anodized aluminum **double glass entrance doors** + sidelights & transom (`~3.2 m` W), sheltered by the **cantilevered glass-and-steel flat canopy (`Z = +3.30..+3.48 m`, `~4.2 m` W × `2.4 m` projection)** on `2` diagonal tie-rods (`P02, P05`). Flanking brick jambs carry `2` warm vertical wall sconces (`P02`).
   - **`F2` (`+6.07..+9.04 m`) & `F3` (`+11.14..+14.08 m`):** Centered **`2-lite` (`~2.4 m` W) curtainwall windows** separated by frosted seafoam glass spandrel panels (`+3.97..+6.07 m` and `+9.04..+11.14 m`) so the bay reads as a continuous vertical glazed slot in brick (`P02, P05`)!

### 5.2 South Elevation (West-to-East, `X = -17.17 m -> +19.47 m`, Outward Normal `~178.7°` S)
1. **SW Vestibule Brick Pier & `Pier 4` / `Pier 5` Zone (`X = -17.17..-14.25 m`, `Y ≈ -23.3 m` — `M: P01, P02, G01`):**
   - `Pier 4` (`X = -16.76, Y = -23.30 m`) stands at the SW corner; `1.31 m` solid brick pier `e18` (`w/ narrow 3-story recessed glass reveal slot on its east edge`, `P02, P03`); free-standing **`Pier 5` (`X = -14.66, Y = -23.75 m`, `G01 e15–e17`)** stands `1.17 m` south of the facade!
2. **SW 3-Story + Clerestory Curtainwall (`e14 / e45–e54`, `X = -14.25 -> -7.66 m`, `L = 6.60 m` at `Y = -23.25 m` — `M: P02, P03, G01`):**
   - Full-height **`4`-column (`4 × 1.59 m`, exact `G01` mullion notches!) silver-anodized aluminum curtainwall** spanning continuously from **`Z = 0.00 m` right up to the high `+19.2 m` Butterfly Canopy soffit**! Divided horizontally by frosted seafoam glass spandrel bands at `F2` (`+4.8..+6.0 m`) and `F3` (`+9.8..+11.1 m`), with clear vision glazing on `F1, F2, F3` and angled/stepped `F4` clerestory glass at the top (`P02, P03`).
3. **South Precast Stair Tower (`e11–e13`, `X = -7.70 -> -3.01 m`, `4.686 m` W × `2.415 m` S-projection to `Y = -25.10 m` — `M: P02, P03, L01, G01`):**
   - Full-height **smooth cream architectural-precast concrete tower (`Z = 0.00..+19.47 m`)** tucked directly beneath the eastern wing of the Butterfly Canopy!
   - East & West `2.415 m` returns: solid precast panels scored with horizontal reveal joints (`P02, P03`).
   - South `4.686 m` face: centered **`~0.75 m` wide recessed vertical glazing slot (`Z = +1.15..+17.90 m`)** (`P02, P03`).
4. **South Service / Restroom Brick Core (`e10`, `X = -3.03 -> +12.43 m`, `L = 15.47 m` at `Y = -23.04..-22.69 m` — `M: P02, P03, PLAN1/2`):**
   - `3`-story red-brown brick wall (`+16.46 m` parapet) with cream precast base (`+1.15 m`) and continuous belt courses (`+5.09, +10.33, +15.37 m`).
   - Punctured on **`F1`, `F2`, and `F3`** by **`2` horizontal clerestory ribbon slot bands per floor** (`SLOT_RIBBON_CORE`: West `3-lite` band at `X ≈ -1.5..+3.2 m` and East `3-lite` band at `X ≈ +5.8..+10.5 m`, `Z = +3.46..+3.97 m` [`F1`], `+8.53..+9.04 m` [`F2`], `+13.57..+14.08 m` [`F3`] — West band directly photographed in `P02, P03`; East band constrained symmetrically across Restrooms/Chem Storage in `PLAN1/2`).
5. **South SE Corner (`e08–e09`, `X = +12.43 -> +19.47 m`, `L = 7.04 m` stepping `0.28 m` S to `Y = -23.41 m` — `M / C: P03, PLAN1, PLAN2, L01`):**
   - **`X = +12.43..+16.40 m` (`3.97 m` W, 3-story SE Conference block to `+16.46 m`):**
     - `F1` (`Receiving` interior): **Solid brick** (`PLAN1`).
     - `F2` & `F3` (`SE Conference Room`): **`1 × WIN_2LITE_PI` or `3-lite` (`~2.8 m` W, `X = +12.9..+15.7 m`)** window bay (`west jamb & 2 lites directly photographed on F3 at the lower-right edge of P03`, `D3`!).
   - **`X = +16.40..+19.47 m` (`3.07 m` W, 1-story SE Receiving projection to `Z = +5.09 m`):** Solid 1-story brick south return w/ `+1.15 m` precast plinth and `+5.09 m` precast coping (`L01, A01, PLAN1`).

### 5.3 East Elevation (South-to-North, `Y = -23.50 m -> +19.81 m`, Outward Normal `~88.7°` E)
1. **1-Story SE `Receiving & B.D.` Service Wing (`e04–e07`, `X = +19.32..+19.80 m`, `Y = -23.50 -> -9.29 m`, `L = 14.21 m`, `Z = 0.00..+5.09 m` — `C: L01, G01, PLAN1, A01, P08`):**
   - **`Receiving` (`Y = -23.50..-17.50 m`, `e07`):** Double hollow-metal/service loading doors (`~2.4 m` W × `2.6 m` H at `Y ≈ -21.5..-19.1 m`, `PLAN1`) opening onto the East concrete loading apron (`A01`).
   - **East Egress Door (`Y ≈ -16.3..-15.1 m`, `PLAN1`):** Single/paired hollow-metal corridor exit door (`~1.2 m` W × `2.2 m` H).
   - **`B.D.` Office (`Y = -14.2..-11.8 m`, `PLAN1`):** `1 × WIN_2LITE_PI` (`~2.25 m` W, `Z = +1.15..+3.97 m`) on East face; solid `3.32 m` North brick return `e04` at `Y = -9.29 m`.
2. **Upper 3-Story East Wall Above 1-Story SE Roof (`X = +16.40..+16.48 m`, `Y = -23.32 -> -9.23 m`, `Z = +5.09..+16.46 m` — `M / C: PLAN2, L01, P08, A01`):**
   - `Y = -23.32..-17.4 m` (`SE Conference` + `Elevator` shaft): `PLAN2` shows a glazing bay on `SE Conference` (`Y ≈ -21.5..-17.4 m`, `~3.8 m` W on `F2/F3`, partially behind Lyles-Porter eave in `P08`) and solid brick across the `Elevator` core (`Y = -17.4..-14.2 m`).
   - `Y = -14.2..-9.23 m` (`Southern F2/F3 Offices` in `PLAN2`): **`1 × WIN_2LITE_PI` (`~2.4 m` W, `Y ≈ -13.8..-11.4 m`)** on `F2` and `F3`.
3. **Main 3-Story East Office/PI Facade (`e03 / e19–e31`, `X = +16.48 -> +17.16 m`, `Y = -9.23 -> +19.81 m`, `L = 29.04 m`, `Z = 0.00..+16.46 m` — `M: P08, P12, G01, PLAN1/2, D4`):**
   - Directly photographed across all 3 stories in `P08` (`D4`) and locked to `±0.02 m` by `G01` CAD pier notches (`6.279 m` O.C.):
     - **`Bay E1` (`Y = -7.75..-3.05 m`, `4.70 m`):** `WIN_4LITE_LAB` (`F1, F2, F3`)
     - **`Bay E2` (`Y = -1.47..+3.23 m`, `4.70 m`):** `WIN_4LITE_LAB` (`F1, F2, F3`)
     - **`Bay E3` (`Y = +4.81..+9.51 m`, `4.70 m`):** `WIN_4LITE_LAB` (`F1, F2, F3`)
     - **`Bay E4` (`Y = +11.09..+15.79 m`, `4.70 m`):** `WIN_4LITE_LAB` (`F1, F2, F3`)
     - **`Bay E5` (`Y = +16.95..+19.25 m`, `2.30 m` at NE `PI` suite):** **`WIN_2LITE_PI`** (`half-width 2-lite bay` on `F1, F2, F3`, directly visible at right end of Drug Discovery in `P08`!).

### 5.4 North Elevation (East-to-West, `X = +17.16 m -> -13.92 m`, Outward Normal `~358.7°` N)
1. **NE Recessed Wall (`e02 / e04–e18`, `X = +17.16 -> +3.97 m` at `Y ≈ +19.81 m`, `L = 13.19 m` — `C: G01, PLAN1/2, L01, A01`):**
   - `X = +17.16..+10.58 m` (`6.58 m` behind NE `PI` office): `PLAN1/2` show two narrow `~2.2 m` office windows (`X = +13.7..+16.1 m` & `+10.8..+13.0 m`), OR solid brick east of `+10.58 m` (`note: G01 has a 0.28 m step at X = +10.58 m and +14.83 m` — model `2 × WIN_2LITE_PI` at `X = +13.8..+16.0 m` and `+10.9..+13.1 m` per `PLAN1/2`, flagged `GAP-1`).
   - **`X = +10.58 -> +3.97 m` (`6.61 m` North Corridor Glazing Band — `G01` CAD notches `e04–e13` + `PLAN1/2`):** **`4 × 1.60 m` (`6.44 m` total) 4-lite aluminum window band** on `F1, F2, F3` (`Z = +1.15..+3.97`, `+6.07..+9.04`, `+11.14..+14.08 m`) lighting the main North lab corridor!
2. **NW Projecting Block (`e01, e00, e48–e55`, `X = +4.08 -> -13.92 m` at `Y = +24.12..+25.17 m` — `C: G01, PLAN1/2, L01, A01`):**
   - `e01` East Return (`X = +4.02, Y = +19.83..+24.12 m`): Solid brick (`Elect.` room).
   - `X = +4.08..-0.69 m` (`Elect.` North wall): **Windowless solid brick** (`PLAN1/2`).
   - **`X = -0.69..-1.98 m` (`North Stair` Egress Bay `e53–e55`, angled doorway pocket in `G01`!):** Ground-floor **hollow-metal/glazed North egress door** (`~1.0 m` W × `2.2 m` H with transom, `PLAN1` + `G01` angled vestibule/stoop notch at `Y = +25.17 m` + concrete walk in `A01`). `X = -1.98..-8.50 m` (`North Stair` shaft): solid brick on North (`PLAN1/2`).
   - **`X = -10.40..-13.60 m` (`NW Conference Room` on `e50`):** **`1 × 3.20 m` (`3-lite`) window bay** on `F1, F2, F3` (`PLAN1, PLAN2`), wrapping toward the photographed `e47` West precast slot (`P01`).

---

## 6. Multi-View Material, Color & Glazing Map

Cross-checking **6 distinct lighting conditions** (`P01` crisp autumn morning/midday sun, `P02` cool blue-hour twilight, `P03` warm golden sunset, `P04` sunny late afternoon, `P07` high-noon sky, `P08` clear November 9 AM sun, `A01` leaf-off nadir) isolates true surface properties from sky/sun tint:

| Architectural Element | True Material & Finish | Calibrated Procedural PBR Target (Linear / sRGB Notes) | Supporting Sources |
| :--- | :--- | :--- | :--- |
| **Primary Facade Masonry** | Modular running-bond **warm red-brown clay face brick** (`0.0677 m` course height × `~0.203 m` brick length) with **light buff/cream mortar joints** (gives the wall its crisp warm grid in `P01, P03, P05`, NOT dark mortar!). | Procedural running-bond brick (`Row Height = 0.068 m`, `Brick Width = 0.203 m`, `Mortar Size = 0.010 m`): brick blend warm terracotta/red-brown (`sRGB #8B4A39` to `#73392B`), light buff mortar (`sRGB #C8BEB0`), `Roughness ≈ 0.80`. | `P01, P02, P03, P04, P05, P08` |
| **Base Plinth, Belts, Sills, Lintels, Piers 1–5 & Stair** | Smooth **warm cream Indiana limestone / architectural precast concrete** (`panelized w/ crisp reveal joints on Piers 1–5, South Stair & NW slot`). | Subtle fine-grain stone procedural shader: warm cream-buff (`sRGB #DDD5C5`, linear `~0.72, 0.66, 0.54`), `Roughness ≈ 0.68`, `Metallic = 0.0`. *(Note: golden orange in `P03` is sunset light; `P01/P07` show true neutral cream.)* | `P01, P02, P03, P04, P05, P07, P08` |
| **Butterfly Canopy Fascia, Soffit & Pier Channels** | **Champagne / warm silver metallic fluoropolymer aluminum composite panels (`ACM`)** (`stepped perimeter fascia + rectangular grid soffit`). | Brushed metallic composite (`sRGB #C9C2B4`, `Metallic ≈ 0.65`, `Roughness ≈ 0.36`) with crisp `0.015 m` dark panel reveal seams. | `P01, P02, P03, P05, P07, A01` |
| **Window Mullions & Commons Sunshade Louvers** | **Clear / champagne-silver anodized aluminum** (`NOT dark bronze!`). | Anodized aluminum (`sRGB #BFC3C4`, `Metallic ≈ 0.78`, `Roughness ≈ 0.30`). | `P01, P02, P05, P08, P11, P12` |
| **Clear Vision Glazing (`F1–F4` & Commons)** | Low-E neutral-cool clear insulated vision glass (shows interior acoustic ceiling grids, F2 bridge & warm lighting without mirror-blue opacity). | Physically plausible glass (`IOR = 1.48`, slight pale blue-green tint `sRGB #BFD4D6`, `Roughness = 0.06`, `Transmission ≈ 0.72` so slabs/ceilings read faintly as in `P01/P02`). | `P01, P02, P04, P06, P08, P11` |
| **Upper 2-Row Window Transoms & Spandrels** | **Frosted / white-fritted translucent glass** (`upper 2 rows of all lab/office windows`) + **frosted seafoam-green spandrel glass** (`Commons/SW floor slabs`). | Frosted transom: diffuse translucent off-white/ice-grey (`sRGB #CFD8D9`, `Roughness = 0.42`, `Transmission = 0.15`); Spandrel glass: muted seafoam (`sRGB #84A3A2`, `Roughness = 0.22`). | `P01, P02, P03, P05, P08, P12` |
| **Main Roof, 1-Story SE Roof & Mech Penthouse** | **Bright white TPO membrane** (`main +15.13 m & SE +4.75 m decks`) + **bright white vertically corrugated metal penthouse (`+18.76 m`) & white stacks (`+20.20 m`)**. | White TPO (`sRGB #E4E4E0`, `Roughness = 0.85`); White ribbed metal screen (`sRGB #ECEEEEF`, vertical wave bump `0.20 m` pitch, `Roughness = 0.45`). | `A01, A02, P01, P09` |

---

## 7. Glazing-Visibility & `exterior_only` Interior Handling (`AGENT_BRIEF.md` §1.6)

- **Preserve & Align Existing Interior Objects:** Keep the first-pass lobby objects (`reception desk`, `feature wall`, `gallery slabs`, `collaboration tables`) inside `Asset_massing_purdue_drug_discovery_facility_fc72a4a` under `AssetRoot`, repositioning them in local coordinates behind the SW Commons/Entry (`X ≈ -18.5..-10.0, Y ≈ -22.5..-5.0 m`) so nothing clips through the new `X = -16.45 m` West Entry or `X = -18.9 m` Commons curtainwall (`P11`).
- **Floor Slabs & Plenum Ceilings Behind Windows:** Place clean interior floor slabs at **`Z = 0.00, +4.88, +9.75 m`** (omitting the slab across the `Open to Below` Commons atrium `X = -19.0..-14.5, Y = -17.0..-4.5 m` at `+4.88 m`, leaving the white F2 mezzanine walkway along `X ≈ -14.5..-12.5 m` as in `P11`!) and light off-white ceiling planes at **`Z = +2.98, +8.05, +13.09 m`** (exact bottom of the frosted 2-row transoms, `P13`) plus simple interior partition/backing walls so zero empty black voids or sky leaks appear through any window in official exterior renders.

---

## 8. Explicit Evidence Gaps & Conflict Register

| ID | Affected Face / Feature | Why Unresolved & Sources Tried | Modeling Impact & Defensible Specification |
| :--- | :--- | :--- | :--- |
| **`GAP-1`** | **North Elevation Eye-Level Photography (`e02` & `e50–e55`)** | Narrow service drive between Drug Discovery and Hansen Life Sciences has zero public Wikimedia, Panoramax, Flickr, BSA, or Purdue press street-level photos. | **Low impact:** Horizontal positions & widths of the `6.44 m` `4-lite` North Corridor window (`e04–e13`), North Stair door (`X ≈ -1.3 m`), NW Conference window (`X = -13.6..-10.4 m`), and `2` NE PI windows are **measured from `G01` CAD notches + `PLAN1/2`**, and parapet `+16.46 m` is measured by `L01`. Use standard `F1/F2/F3` vertical `Z` datums (`±0.10 m`). |
| **`GAP-2`** | **East 1-Story `Receiving / B.D.` Ground-Level Close-Up (`e05–e07`)** | `P08` (`Lyles-Porter` roof view) clearly captures the 1-story roof and all 5 upper 3-story East bays, but construction fencing/equipment in `P08` obscures the lower half of the 1-story `Receiving` doors. | **Low impact:** Footprint (`3.32 × 14.21 m`) and roof height (`+5.09 m`) are measured (`G01, L01, A01`), and door/window locations (`Receiving` double service doors, corridor exit door, `B.D.` window) are taken directly from `PLAN1`. |
| **`GAP-3`** | **Exact Brick Blend & ACM Paint Manufacturer Codes** | Public Purdue/BSA web records do not publish the CSI specification manual. | **Negligible impact:** Calibrated multi-lighting procedural PBR targets in Section 6 match daylight (`P01, P04, P07, P08`) and dusk (`P02`) photography directly. |
| **`CONFLICT-1`** | **2011 Schematic Renderings (`R01`) vs. 2014 As-Built (`P01–P09`)** | `DD2.gif` (`R01`) omitted the South `Pier 5` outrigger column and showed generic gray stair brick; `PLAN2` (`2011`) drew SE Conference extending over part of Receiving before final structural alignment with the `X = +16.48 m` 3-story East wall (`L01, A01`). | **Resolved:** Always follow **2014–2023 as-built sources (`P01–P09`, `L01`, `A01`, `G01`)** over 2011 schematic `R01`/`PLAN2` wherever they differ. |
