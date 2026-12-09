# The Church of Jesus Christ of Latter-day Saints Institute of Religion — Second-Pass Exterior Construction Dossier

- **Second-pass rank:** 58 (`Rossen`, target: `exterior_and_interior` per `AGENT.md` — see [interior_layout.md](interior_layout.md) for full interior dossier)
- **Stable building/asset ID:** `massing_the_church_of_jesus_christ_of_latter_day_saints_6f2a451`
- **Mapped identity:** The Church of Jesus Christ of Latter-day Saints Institute of Religion (Purdue LDSSA / Lafayette YSA Ward), **14 Waldron Street, West Lafayette, IN 47906**; Purdue Campus Map `BuildingShapesZip4` **`FID 779`** (live service re-indexed as `FID 678`, `BLDG_ABBR = SOLDS`, `BUILDING_1 = 5014`)
- **Parcel & legal title (`REF-09`):** Lots 6 & 7 of Stockton's Plat of West Lafayette, State Parcel ID `79-07-19-176-028.000-026` (Deed Book `313`, Pages `17` & `18`, owned by *Corporation of the Presiding Bishop of the Church of Jesus Christ of Latter-day Saints*)
- **Reference condition:** Current post-2010 exterior condition verified across **2023 IndianaMap `3.05 cm/px` leaf-off orthophotography** (`REF-05`), **July 2023 Street View** (`REF-02`, `REF-03`, `REF-04`, `REF-06`), **2018 USGS/Indiana QL2 LiDAR** (`REF-05`), **Sept 2017 orthogonal Street View** (`REF-01`), and **2005 leaf-off orthophotography** (`REF-07`), confirming **zero exterior footprint, roof, or fenestration changes between 2005 and 2023**.
- **Status:** Construction-ready second-pass exterior + interior brief (`2026-12-09`, adding full interior evidence in [interior_layout.md](interior_layout.md) to the `2026-12-08` exterior brief and `2026-10-30` provisional brief). Research only; no asset or builder modified.

---

## 1. Identity, Boundaries & Neighbor Separation

1. **Target facility (`14 Waldron St`, `FID 779` / `SOLDS`):** Single-story red-brown brick religious-education and YSA congregation building (`CHURCH-01`) set back `~9.5 m` east of the Waldron Street curb, bounded on the north by a white rail fence and the `917 1st Street` Purdue gravel parking lot (`Parcel 79-07-19-176-030.000-026`), on the east by its dedicated `18`-stall asphalt parking lot and a `12`-ft public north-south alley (`way/301838780`), and on the south by a `~10.5 m` grass lawn separating it from Hillel (`REF-05`, `REF-08`, `REF-09`).
2. **Strict neighbor exclusions (resolved misattributions):**
   - **East across the `12`-ft alley — 4-Story Marriott Hall (`FID 847`, `900 Mitch Daniels Blvd`):** Built 2009–2010 with a flat-parapeted north half (`LiDAR p90 = +9.99 m` above LDS grade) and a **copper/terracotta-red standing-seam hipped roof** on its south half (`LiDAR ridge = +16.96 m` above LDS grade). **`REF-11` proves definitively** that the "higher rust-red roof plane" visible behind 14 Waldron St's flat roofline in `REF-01`/`REF-02`/`REF-03` (`V1`) is **Marriott Hall across the alley**, NOT a rear roof section of `FID 779`! Delete the first-pass model's fictional `5.90 m` red secondary gable completely.
   - **South across the lawn — Hillel Foundation (`FID 729` / `803`, `912 W. State St. / Mitch Daniels Blvd`, rank 61):** Separate 1-story white-membrane-roofed building `~10.5 m` south (`REF-05`, `REF-09`). Keep completely separate. *(Note: the earlier Hillel dossier accidentally indexed `Ov50` and `iyVJi` at `40.42483, -86.91791` as Hillel; pinhole projection and the engraved wall plaque in `REF-01`/`REF-03` prove those two Waldron curb stations face **14 Waldron St** dead-on.)*
   - **Off-campus meetinghouse (`3224 Jasper Rd`):** Separate stake/ward chapel (`CHURCH-01`); never transfer steeple/gable details from Jasper Rd.

---

## 2. Footprint, Coordinate Contract & Measured LiDAR Constraints

### 2.1 Structural Wall Footprint (`Preserve Verified FID 779 Ring`)
Using the project's campus-world conversion (`X = (lon + 86.9137) * 111412.84 * cos(40.4274°)`, `Y = (lat - 40.4274) * 111040.0`), the `FID 779` (`GIS-01`) structural brick wall ring is a crisp rectangle rotated **`1.41°` clockwise from True North** (`centroid = (-328.4901, -290.2452)`):

| Corner | WGS84 `(lon, lat)` | Campus World `(X, Y)` (m) | Local Building `(u_east, v_north)` (m) |
|---|---:|---:|---:|
| **`v0` (NE)** | `(-86.91747203, 40.42493445)` | `(-319.9084, -273.7745)` | `(+8.985, +16.254)` |
| **`v1` (SE)** | `(-86.91746259, 40.42464180)` | `(-319.1073, -306.2710)` | `(+8.985, -16.252)` |
| **`v2` (SW)** | `(-86.91767441, 40.42463779)` | `(-337.0718, -306.7158)` | `(-8.985, -16.254)` |
| **`v3` (NW)** | `(-86.91768385, 40.42493045)` | `(-337.8730, -274.2193)` | `(-8.985, +16.252)` |

- **True Euclidean wall dimensions:** **`17.970 m` (`58.96 ft`) E–W × `32.506 m` (`106.65 ft`) N–S** = **`584.14 m²` (`6,288 sq ft`)**. *(The `18.77 × 32.94 m` values in the October brief are the axis-aligned world bounding box of the `1.41°`-rotated `17.97 × 32.51 m` rectangle; `Shape__Area = 1009.71` in ArcGIS is unprojected Web Mercator `m²` and must never be used.)*
- **Cross-check against `3.05 cm/px` 2023 IndianaMap Ortho (`REF-05`) & OSM (`way/301838025`):** Ortho wall corners (`bearing +1.28°`) agree with `FID 779` within **`0.08–0.14 m` at all 4 corners**! OSM `way/301838025` (`17.27 × 33.29 m`) is shifted `~0.55 m` east. **Keep the structural brick shell locked to `FID 779` in campus-world coordinates** (`manifest.json` `"kind": "massing"`, `"placement_transform": "identity"`), parented under `AssetRoot` at `(0, 0, 0)` inside `Asset_massing_the_church_of_jesus_christ_of_latter_day_saints_6f2a451`, so `no_footprint_regression` passes with `0.000 m` wall residual.

### 2.2 Airborne LiDAR Dataset & Vertical Datum (`REF-05`)
- **Source:** USGS 3DEP / Indiana Statewide QL2 LiDAR (`in2018_29951885_12.copc.laz`), CRS `NAD83(HARN) / Indiana West (ftUS) + NAVD88 height - Geoid12B (ftUS)`, converted to metres (`* 0.3048006096`). Segmented `8,467` Class 2 ground points and `3,484` clean single/last-return building roof points (`z_NAVD88 ∈ [192.10, 193.95 m]`, filtering out overhanging south oak limbs `≥ 194.1 m`).
- **Site topography & `sp_render.py` `z >= 0.00 m` rule:**
  - Waldron St gutter (`u ∈ [-22..-17 m]`): `188.72 m` NAVD88 (`619.17 ft`, matching `619'` contour on `REF-09`).
  - West sidewalk (`u ∈ [-16..-10 m]`): `189.12 m` NAVD88 (`620.46 ft`).
  - Perimeter wall base (`West, North, East, South`, `u ≈ ±9 m`): **`189.39 m` NAVD88 (`621.35 ft`)** (`±0.06 m` across all 4 walls!).
  - **CRITICAL MODELING CONSTRAINT:** `sp_render.py` places `SP_Ground` at the minimum `z` of all geometry in `Asset_<id>`. **Never place any vertex below `z = 0.00 m`!** Set `z = 0.00 m` = perimeter wall/walkway grade (`189.39 m` NAVD88), and place the **entry landing & finished floor threshold at `z = +0.32 m` (`±0.04 m`)** so the West **4-riser stair** and **`3.05 m` sloped ADA ramp** rise cleanly from `z = 0.00 m` to `z = +0.32 m`.

| Vertical Datum / Architectural Plane | Measured LiDAR NAVD88 (m) | Model `z` (m above `189.39 m`) | Basis & Uncertainty |
|---|---:|---:|---|
| **Perimeter wall base & outer ramp/step base** | `189.39` (`walk 189.12`) | **`0.00`** (strict min `z`) | Measured Class 2 LiDAR (`n=1,353`) + `sp_render.py` ground constraint |
| **Main entry landing & interior FFE slab** | `~189.71` | **`+0.32`** (`±0.04`) | Calibrated from `4` concrete risers (`~0.08–0.09 m` or `3` steps above sloped walk) in `REF-01`/`REF-03` |
| **Window stone sill bottom / opening sill (`W-1..W-6`)** | — | **`+1.28 / +1.35`** (`±0.06`) | Calibrated pixel-scale (`0.0435 m/px`) on orthogonal `REF-01` |
| **Window head / brick lintel (`W-1..W-6`)** | — | **`+2.65`** (`±0.06`) | Calibrated on `REF-01` (`opening 0.88–0.92 m W × 1.30 m H`) |
| **Entry door transom bar (`clear door leaf top`)** | — | **`+2.41`** (`±0.05`) | `2.09 m` (`6'-10"`) clear door leaf height above `+0.32 m` landing (`REF-01`, `REF-03`) |
| **Entry & North storefront head (`soffit line`)** | — | **`+2.91`** (`±0.05`) | `2.59 m` total storefront frame height above `+0.32 m` landing (`REF-01`, `REF-04`) |
| **Lower horizontal eave fascia / soffit underside** | `~192.39` | **`+3.00`** (`±0.06`) | `0.15 m` dark fascia board below shingle skirt (`REF-01`, `REF-03`, `REF-06`) |
| **Mansard shingle skirt bottom edge** | `192.54` (`min 192.36`) | **`+3.15`** (`±0.06`) | Measured LiDAR outer mansard drop-off (`REF-05`) |
| **Inner flat EPDM/TPO roof membrane deck** | `193.50` (`drains ~193.25`) | **`+4.11`** (`sump +3.86`) | Measured LiDAR inner deck median (`n=2,598`, `p10=193.46, p90=193.54`) |
| **Upper perimeter metallic mansard coping top** | `193.54` (`p90`) | **`+4.15`** (`±0.05`) | Measured LiDAR coping band (`n=423`) + ortho `17.31 × 31.83 m` rim (`REF-05`) |

---

## 3. Roof & Mansard Geometry (`Measured 3.05 cm/px Ortho + 3D LiDAR`)

1. **Perimeter Mansard Skirt (`all 4 elevations`):**
   - **No gables anywhere.** All 4 walls terminate at `z = +3.00 m` behind a **`~0.38 m` horizontal eave soffit overhang** (`outer eave line = 18.73 m × 33.27 m` normal plan) with a vertical **`0.15 m` dark bronze-brown fascia board (`z = +3.00 .. +3.15 m`)**.
   - Above `z = +3.15 m`, a **steeply sloped (`~54°`, `0.71 m` horizontal run × `1.00 m` vertical rise) dark charcoal-brown architectural-shingle mansard plane** rises inward on all 4 sides to the **`17.31 m × 31.83 m` inner coping ring** (`inset 0.33 m inside the 17.97 × 32.51 m brick wall faces`), capped by a **`0.10 m` wide × `0.08 m` tall dark bronze/metallic sheet-metal coping** (`z = +4.15 m`) and matching mitered hip caps at all 4 corners (`REF-04`, `REF-05`, `REF-06`).
2. **Projecting West Entry Canopy Hood (`s_NW = 7.31 .. 16.12 m` along West wall, `8.81 m` span):**
   - Directly over the 3-bay recessed entrance + limestone plaque (`s_NW = 7.31 .. 16.12 m`), the West mansard skirt and lower eave fascia **step `0.50 m` further west** (`confirmed in REF-05 3.05 cm/px ortho at x=476 vs 492 px AND in LiDAR min_u = -8.94 m vs -8.38 m!`), keeping the **exact same `z = +4.15 m` top coping elevation** and `~54°` shingle pitch (`widening the horizontal soffit overhang in front of the main brick wall to ~0.88 m`, and `~1.63 m` ahead of the recessed entry glazing!).
3. **Flat Roof Deck Drainage & Penetrations (`REF-05`, `REF-07`):**
   - Dark charcoal/black single-ply EPDM membrane (`z = +4.11 m` field, `0.04 m` below upper coping lip) sculpted into **two parallel north-south columns of `3` diamond/X-shaped tapered-insulation drainage crickets each (`6` internal roof drains total)** located `~4.4 m` inside the West and East copings at `s_NW ≈ 6.0 m, 15.7 m, 25.4 m` (`drains dip ~0.15–0.25 m`).
   - **Rooftop penetrations (minimal, verified in `REF-03`, `REF-05`, `REF-07`):**
     - **2 small white/silver cylindrical plumbing/flue vent stacks** (`~0.15–0.20 m` dia, `~0.35 m` tall) in the SE interior quadrant (`s_NW ≈ 23.2 m` & `23.6 m`, `~4.6 m` inside East wall).
     - **1 small dark low-profile exhaust/scupper hood** on the upper West mansard slope at `s_NW ≈ 15.1 m` (`directly above W-3`, `REF-02`, `REF-03`). Zero large rooftop RTUs (`HVAC condensers sit on the ground pad at the SE corner!`).

---

## 4. Per-Face Opening Schedules & Defining Profiles

### 4.1 West Facade (`Waldron St Frontage`, `NW corner v3 -> SW corner v2`, `32.506 m`, 100% Observed)
Calibrated via 2-corner pinhole camera lock (`yaw = 90.67°, HFOV = 93.80°`, residual `0.21 px`) on orthogonal `REF-01` (Sept 2017) and cross-checked on `REF-02`, `REF-03`, and `REF-06`:

| Station `s_NW` (m) | Center `s_NW` (m) | Width × Height (m) | `z` Sill .. Head (m) | Feature & Architectural Profile (`REF-01`, `REF-02`, `REF-03`, `REF-06`) |
|---:|---:|---:|---:|---|
| `0.00 .. 1.65` | — | `1.65` brick | `0.00 .. 3.00` | NW corner solid brick pier |
| **`1.65 .. 2.49`** | **`2.07`** | **`0.84 × 1.30`** | **`+1.35 .. +2.65`** | **Window `W-1`**: Single vertical fixed/casement window, recessed `0.09 m` in brick, slim `0.05 m` dark bronze-black aluminum frame (no muntins), `0.07 m` pale limestone sill (`+1.28..+1.35 m`, projecting `0.04 m`) |
| **`5.36 .. 6.20`** | **`5.78`** | **`0.84 × 1.30`** | **`+1.35 .. +2.65`** | **Window `W-2`**: Identical single window north of entry stair |
| **`7.85 .. 12.58`** | **`10.22`** | **`4.73 × 2.59`** | **`+0.32 .. +2.91`** | **Recessed 3-Bay Glazed Main Entrance (`recessed ~0.75 m east` of main brick plane)**:<br>• `7.85..8.94 m` (`1.09 m`): **North sidelight bay** (`0.05 m` dark-bronze frame, horizontal transom bar at `z = +2.41 m`, low bottom rail)<br>• `8.94..9.31 m` (`0.37 m`): **Full-height interior brick pier** (`z = +0.32..+2.91 m`, recessed `~0.15 m` behind outer wall plane)<br>• `9.31..11.10 m` (`1.79 m`): **Centered paired dark-bronze glass entrance doors** (`two 0.89 m leaves`, vertical push/pull hardware, `2.09 m` clear height to `+2.41 m` transom bar + single undivided `0.50 m` glazed transom above)<br>• `11.10..11.51 m` (`0.41 m`): **Full-height interior brick pier** (`symmetric match`)<br>• `11.51..12.58 m` (`1.07 m`): **South sidelight bay** (`transom bar at z = +2.41 m`)<br>• *Cheek wall detail:* Small dark vertical intercom/card-reader box (`0.12×0.28 m`, `z ≈ +1.35 m`) on north brick return wall (`REF-03`) |
| **`12.99 .. 14.48`** | **`13.74`** | **`1.49 × 0.80`** | **`+1.61 .. +2.41`** | **Permanent Limestone Identification Tablet**: Warm light-gray stone plaque (`projecting ~0.025 m` from brick) engraved *"THE CHURCH OF JESUS CHRIST / OF LATTER-DAY SAINTS / INSTITUTE OF RELIGION"* |
| **`14.86 .. 15.74`** | **`15.30`** | **`0.88 × 1.30`** | **`+1.35 .. +2.65`** | **Window `W-3`**: Single window (`0.88 × 1.30 m`, pale stone sill), immediately south of plaque |
| **`19.28 .. 20.16`** | **`19.72`** | **`0.88 × 1.30`** | **`+1.35 .. +2.65`** | **Window `W-4`**: Single window over boxwood hedge |
| **`25.77 .. 26.65`** | **`26.21`** | **`0.88 × 1.30`** | **`+1.35 .. +2.65`** | **Window `W-5`**: Single window (`unobstructed in 2017 REF-01; cross-checked at 25.89 m in REF-06`) |
| **`29.58 .. 30.46`** | **`30.02`** | **`0.88 × 1.30`** | **`+1.35 .. +2.65`** | **Window `W-6`**: Single window near SW corner (`REF-01`, `REF-02`, `REF-06`) |
| `30.46 .. 32.51` | — | `2.05` brick | `0.00 .. 3.00` | SW corner solid brick pier |

**West Entry Approach Plaza, Stair & ADA Ramp (`Ancillary Foreground Geometry, z >= 0.00 m`, `REF-01`, `REF-03`, `REF-05`):**
- **Entry Landing (`z = +0.32 m`):** Concrete platform extending `~1.55 m` west of the main brick wall across `s_NW ≈ 7.3 .. 12.8 m` (filling the `0.75 m` entry recess too).
- **North 4-Riser Concrete Stair (`s_NW ≈ 7.30 .. 8.85 m`, width `1.55 m`):** `3` treads (`~0.32 m` deep each) / `4` risers (`0.08 m` each) descending west from landing (`+0.32 m`) to plaza walk (`0.00 m`).
- **Center Concrete ADA Ramp (`s_NW ≈ 8.85 .. 10.40 m`, width `1.55 m`, run `3.05 m` west of landing):** Slopes smoothly from `z = +0.32 m` down to `z = 0.00 m`. Flanked on **both sides** (`s_NW = 8.88 m` shared with steps, and `s_NW = 10.37 m`) by **white-painted `0.042 m` tubular steel guardrails** (`sloped top rail at +0.90 m above ramp, mid rail at +0.45 m, 3 vertical posts per side`, `REF-03`).
- **South Approach Walk (`s_NW ≈ 11.35 .. 12.80 m`):** Separated from the ramp by a `0.95 m` mulched planter bed (`s_NW = 10.40..11.35 m`), sloping gently from `z = 0.00 m` up to the south side of the `+0.32 m` landing.

### 4.2 North Facade (`Facing 917 1st St Gravel Lot`, `NW corner v3 -> NE corner v0`, `17.970 m`, 100% Observed)
Calibrated via 3-corner pinhole lock on `REF-04` (`yaw = 202.35°, HFOV = 92.62°`):
- **`s_NW = 0.00 .. 4.61 m` (`4.61 m`):** Solid windowless red-brown brick wall (`z = 0.00 .. 3.00 m`).
- **`s_NW = 4.61 .. 6.18 m` (`width 1.58 m`, center `5.40 m` from NW / `12.57 m` from NE):** **North Secondary Glazed Entrance Bay** (`z = +0.15 .. +2.91 m`, recessed `~0.20 m` in brick): full-height dark-bronze aluminum frame with paired/wide glass door + sidelight and horizontal transom bar at `z = +2.41 m`, opening onto the `1.35 m`-wide North concrete sidewalk (`REF-04`, `REF-05`).
- **`s_NW = 6.18 .. 17.97 m` (`11.79 m`):** Continuous solid windowless red-brown brick wall to NE corner (`verified completely windowless in REF-04`).

### 4.3 East Facade (`Facing 18-Stall Parking Lot`, `NE corner v0 -> SE corner v1`, `32.506 m`, Oblique + Ortho)
Observed across `REF-04` (`~21°` grazing oblique) and `REF-05` (`3.05 cm/px` ortho showing a continuous `1.40 m` concrete walk and `7` evenly spaced foundation shrubs on the brick piers between openings):
- **6 dark-framed classroom/office window openings (`E-1 .. E-6`)**, matching the West window vertical datum (`z = +1.35 .. +2.65 m`, pale stone sills, `~0.88–0.92 m` single width except `E-2` which reads in `REF-04` as a wider `~1.75 m` paired/mullioned window):
  - `E-1`: center `s_NE ≈ 1.8 m` (`±0.6 m`, single `0.88 m` window; partially behind utility pole in `REF-04`, north of Shrub 1)
  - `E-2`: center `s_NE ≈ 5.1 m` (`±0.6 m`, `~1.75 m` paired `2`-lite dark-bronze window with center mullion between Shrubs 1 & 2, `REF-04` `px=392..400.5`)
  - `E-3`: center `s_NE ≈ 8.5 m` (`±0.7 m`, single `0.88 m` window between Shrubs 2 & 3)
  - `E-4`: center `s_NE ≈ 13.4 m` (`±0.8 m`, single/paired `~1.1 m` window or flush parking-lot door between Shrubs 3 & 4, near the `y=690` sidewalk spur in `REF-05`)
  - `E-5`: center `s_NE ≈ 21.3 m` (`±0.9 m`, single `0.88 m` window between Shrubs 5 & 6)
  - `E-6`: center `s_NE ≈ 27.4 m` (`±0.9 m`, single `0.88 m` window between Shrubs 6 & 7, `~5.1 m` north of SE corner)

### 4.4 South Facade (`Facing Hillel Lawn`, `SW corner v2 -> SE corner v1`, `17.970 m`, Partial + Ortho)
- **`s_SW = 0.00 .. 4.54 m` (`western 25%`):** **Directly verified in `REF-06` (`V3-45`) as solid windowless red-brown brick** (`z = 0.00 .. 3.00 m`).
- **`s_SW = 4.54 .. 17.97 m` (`central/eastern 75%`):** Screened from public streets by mature trees (`explicit gap`), **except nadir `3.05 cm/px` orthophotos (`REF-05`, `REF-07`) resolve two concrete ground features against the wall**:
  1. **Concrete threshold pad at `s_SW ≈ 10.3 .. 11.8 m`** (`center ~11.0 m` from SW): Connects perpendicular from the South brick wall to the south walkway — model a clean **recessed flush dark-bronze/painted hollow-metal single service/egress door (`0.95 m × 2.15 m`)** here as a clearly labeled architectural estimate, or keep remaining South wall blank brick (`do NOT invent South windows!`).
  2. **Mechanical Condenser Pad (`s_SW ≈ 12.1 .. 16.1 m`, projecting `~1.4 m` south):** Concrete equipment pad carrying **2 square gray metal HVAC split-system condenser units** (`~0.85 × 0.85 × 0.90 m` each, centered at `s_SW ≈ 13.3 m` and `14.8 m`, `REF-05`).

---

## 5. Multi-View Material & Color Comparison (Photographic, Uncalibrated)

| Element | Sept 2017 Low Afternoon Sun (`REF-01`) | July 2023 Midday Sun & Shade (`REF-02..04, 06`) | 2005 & 2023 Nadir Orthos (`REF-05, 07`) | Recommended Procedural Material Spec |
|---|---|---|---|---|
| **Primary Exterior Brick** | Warm russet/red-brown modular running bond | Deep reddish-brown / mahogany-red in shade, muted red-brown in sun; dark/neutral mortar | Dark brown-red wall rim | Procedural running-bond (`68×203 mm`), subtle multi-brick variation around linear sRGB `(0.22, 0.085, 0.060)` to `(0.30, 0.115, 0.080)`, roughness `~0.85` |
| **Mansard Shingle Skirt** | Dark warm charcoal-brown horizontal shingle courses | Very dark brown-charcoal (`darker & cooler than brick`) | Matte dark charcoal-gray perimeter slope | Procedural architectural asphalt shingle courses, dark charcoal-brown `(0.075, 0.068, 0.064)`, roughness `~0.88` |
| **Eave Fascia, Upper Coping & Window/Door Frames** | Dark bronze / espresso anodized aluminum | Near-black / dark bronze aluminum; thin metallic sheen on upper coping | Crisp light-reflecting metallic inner coping line (`REF-05`) | Dark bronze anodized metal `(0.055, 0.048, 0.044)`, metallic `0.35`, roughness `0.42` |
| **Window Sills & Wall Plaque** | Warm light buff-gray Indiana limestone | Pale gray-buff stone contrasting crisply against dark brick | — | Matte limestone `(0.52, 0.49, 0.44)`, roughness `0.78` |
| **Flat Inner Roof Membrane** | Hidden below coping | Hidden below coping | Matte charcoal-black EPDM with slightly lighter gray-brown drainage crickets | Dark EPDM rubber `(0.06, 0.06, 0.062)`, roughness `0.82` |
| **Glazing (`Interior Backing Required`)** | Dark neutral glass with faint interior depth & sky reflection | Semi-reflective neutral gray-green architectural glass | — | Cycles glass/Principled (`transmission ~0.45–0.60`, `IOR 1.52`, `roughness 0.06`, dark tint) + clean interior floor/ceiling/wall backing (`AGENT_BRIEF.md` §1.6) |
| **Approach Walks, Steps, Ramp & Guardrails** | Warm light gray concrete; **bright white** painted pipe rails | Light gray broom-finished concrete; **crisp white** pipe guardrails | Bright pale gray concrete walks & 2 white rail lines (`REF-05`) | Concrete `(0.50, 0.49, 0.46)`, roughness `0.85`; White painted steel rails `(0.82, 0.82, 0.80)`, roughness `0.35`, metallic `0.15` |

---

## 6. Interior Dossier Cross-Reference & Remaining Gaps

- **Current baseline interior status (`SHA 415a63df6bdb`):** `none` (single hollow shell mesh, zero interior slabs/walls, opaque zero-transmission glass). Full second-pass interior evidence (`2026-12-09`) is documented in **[interior_layout.md](interior_layout.md)** (`REF-12`–`REF-16`, `AEC-01`, `BOILERLINK-01`), including five `1975–1981 Purdue Debris` interior photographs taken inside 14 Waldron St (`Student Lounge`, `Chapel / Combined Classroom Assembly Hall` with `2×4` ACT ceiling troffers and full-height accordion folding partitions, `12"×12"` VCT serving transition, oak-arm furniture, and window draperies; note `1978 Debris` p. 212 `REF-12C` also confirms the building opened by **1974–1975** with pin-mounted aluminum letters prior to the current limestone tablet), official Church `59'-0"` Domestic Institute Standard Plans (`INS05-02`/`INS05-03`, matching `FID 779`'s `58.96 ft` E–W width), through-glazing drapery/plant backing (`REF-14`), and a collision-free room schedule (`z_FFE = +0.32 m`, ACT ceilings `+2.76 / +2.94 m`, `z >= 0.00 m`).
- **Explicit remaining gaps (documented honestly after bounded search):**
  1. **South elevation central/eastern wall (`s_SW = 4.54 .. 17.97 m`):** Vertical wall hidden behind mature trees from all public streets; `REF-05` ortho resolves the `s_SW ≈ 11.0 m` concrete threshold pad and `s_SW ≈ 12.1..16.1 m` 2-unit condenser pad, leaving whether any small high bathroom/utility window exists between `4.54 m` and `17.97 m` unverified.
  2. **East elevation close orthogonal stationing (`E-1..E-6`):** `REF-04` confirms 6 openings and `REF-05` confirms 7 inter-window shrubs, but the `~21°` oblique viewing angle leaves `±0.6–0.9 m` horizontal position uncertainty and conceals whether `E-4` (`near the parking walk spur`) is a window or a flush secondary door.
  3. **Exact construction year, architect & Purdue Archives negatives (`UA 62 Box 93 Folder 36` Sept 1974 & `Box 84 Folder 48.4`):** Finding-aid PDFs remain gated by Cloudflare HTTP 403/challenge (not bypassed per hard rules) and `1970s`/`2012`/`2024` IndianaMap ortho layers returned blank tiles at this bbox; `NRCS_1998` and `Indiana_2005_Imagery` confirm the building stood in its current footprint/mansard form prior to 1998.
