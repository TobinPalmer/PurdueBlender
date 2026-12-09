# Purdue Lutheran Ministry ("The Little Yellow House", `massing_purdue_lutheran_ministry_5425b3c`) — Interior Layout & Evidence Brief

**Queue rank:** 56 · **Stable asset ID:** `massing_purdue_lutheran_ministry_5425b3c` · **Address:** 330 West Fowler Avenue, West Lafayette, IN 47906 · **Updated:** `2026-12-09`  
**Source index:** [reference_index.json](../../../../audit/massing_purdue_lutheran_ministry_5425b3c/second_pass/reference_index.json) (`V1–V3, P1–P3, A1–A2, D1–D2, IN1–IN12, G1–G4_sketch, I1–I5_live2025`) · **Metric plan & section diagram:** [IN12_plm_interior_floorplans_and_section_diagram.jpg](../../../../audit/massing_purdue_lutheran_ministry_5425b3c/second_pass/sources/IN12_plm_interior_floorplans_and_section_diagram.jpg) (`IN12`)

Every claim carries an explicit provenance tag:
- **`[E]`** — Direct documentary or photographic evidence (`IN1`–`IN11`, `V1`–`V3`, `P1`–`P2`, `I3_report2024`, `I4_moving2007`, `I5_live2025`).
- **`[M]`** — Measured from 2018 USGS 3DEP / Indiana QL2 LiDAR (`D1`), Tippecanoe County Assessor Building Sketch GIS polygons (`G4_sketch`), georeferenced 3-inch orthophotos (`A1, A2`), or `2×2 ft` (`0.610 m`) interior ceiling-tile photogrammetry (`IN3, IN4, IN8`).
- **`[Est]`** — Bounded architectural estimate for unphotographed closed-door room partitions (`1F` South offices/stair/restroom fixtures and `2F` `"330 1/2"` room splits), locked to verified exterior openings, plumbing stacks, chimney core, and `Moving.htm` room inventories.

---

## 1. Coordinate Frame, Wall Thickness & Area Reconciliation (`G1, G3, G4_sketch, D1`)

- **Local Asset Frame:** Origin `(0.0, 0.0, 0.0)` at `ANCHOR_XY = [345.768593, 45.942800] m` (centroid of OSM `way/860901812`); `+X` East, `+Y` North, `+Z` Up in metres; `Z = 0.00 m` at South front concrete patio / sidewalk grade (`186.538 m NAVD88`) `[M: G1, D1]`.
- **Exterior Shell & Stud-Wall Thickness (`T ≈ 0.24 m`):**
  - **Vol. 1 — Main 2-Story American Foursquare Block:** Outer walls `x ∈ [-4.16, +4.16] m, y ∈ [-5.85, +3.65] m`; clear interior faces `x_in ∈ [-3.92, +3.92] m` (`7.84 m` E–W), `y_in ∈ [-5.61, +3.41] m` (`9.02 m` N–S) `[M: D1, A1, A2]`.
  - **Vol. 2 — 1-Story South Enclosed Sunporch / Vestibule:** Outer walls `x ∈ [-4.16, +4.16] m, y ∈ [-7.75, -5.85] m`; clear interior `x_in ∈ [-3.92, +3.92] m, y_in ∈ [-7.51, -5.85] m` (`1.66 m` N–S clear) `[M: V1, V2, D1, IN1, IN2]`.
  - **Vol. 3 — 1-Story North Rear Wing:** Outer walls `x ∈ [-3.95, +3.75] m, y ∈ [+3.65, +6.06] m`; clear interior `x_in ∈ [-3.71, +3.51] m, y_in ∈ [+3.65, +5.82] m` (`2.17 m` N–S clear) `[M: V2, A1, D1, IN6, IN7]`.
  - **Structural Brick Chimney Stack (`Vol. 1` West-Central):** `x ∈ [-2.55, -1.75] m` (`0.80 m` E–W), `y ∈ [-0.65, -0.10] m` (`0.55 m` N–S), rising continuously through `1F`, `2F`, attic, and West hip roof to `Z = +9.91 m` `[M: D1, A1, V1, V2]`.
- **Exact Assessor Sketch Reconciliation (`G3` + `G4_sketch`, Tippecanoe Layer 37 `Record 1964662019`):**
  - Tippecanoe County Assessor GIS decomposes `330 W Fowler Ave` into three `"MATCH"` sketch polygons:
    1. `FID 159937` (Main 2-Story Block): nominal `24 ft × 26 ft = 624 sq ft/floor × 2 floors = 1,248 sq ft` `[M: G4_sketch]`.
    2. `FID 159938` (1-Story South Enclosed Porch): nominal `22 ft × 8 ft = 176 sq ft` `[M: G4_sketch]`.
    3. `FID 159939` (1-Story North Rear Wing): nominal `24 ft × 8 ft = 192 sq ft` `[M: G4_sketch]`.
  - **Exact Sum:** `1,248 + 176 + 192 = 1,616 sq ft`, matching Assessor `FinishLivingArea = 1,616 sq ft` (`G3`) with **zero square feet of discrepancy** — proving that **all three above-grade volumes are conditioned finished interior rooms** (`992 sq ft` nominal on `1F` + `624 sq ft` nominal on `2F`) and that the below-grade cellar has **`0 sq ft` of finished living area** `[E/M]`.

---

## 2. Floor Count, Vertical Levels & Slab Constraints (`D1, V1, V2, P1, IN1–IN10`)

The building comprises **two (2) conditioned above-grade storeys**, **one (1) unconditioned attic void**, and **one (1) unfinished below-grade cellar/basement**, with **zero elevators** `[E/M: D1, G4_sketch, I4_moving2007, I5_live2025]`.

| Level / Vertical Datum | Asset `Z` (m) | Height AFF | Evidence & Window / Balcony Clearance Proof |
| --- | ---: | ---: | --- |
| **Exterior Grade (`SP_Ground`)** | `0.00` | — | `[M: D1]` South patio/sidewalk LiDAR bare-earth median (`186.538 m NAVD88`). **Hard constraint: zero vertices in `Asset_<id>` below `Z = 0.00 m`.** |
| **Enclosed Masonry Foundation Stemwall** | `0.00 .. +0.80` | — | `[M: V1, V2, V3]` Matte dark-charcoal painted foundation around all 3 volumes; West basement vent at `Z = +0.28..+0.60 m`. |
| **First Floor (`1F`) Structural Slab & Finished Floor** | `+0.82 .. +1.08` | `0.00 m` (`1F`) | `[M/E: V1, P2, IN2, IN4, IN10]` Matches 6-riser front entry threshold `S1_D1` (`+1.08 m`); `IN2, IN4, IN10` prove `Vol. 2` LVP, `Vol. 1` carpet/LVP, and `Vol. 3` LVP are **flush across all `1F` doorways**. |
| **`1F` Exterior Window Sills & Heads** | `+1.48 .. +3.24` | `0.40 .. 2.16 m` | `[M: V1, V2, P1, IN3]` `S1_D1`: `+1.08..+3.24 m`; `S1_W1`: `+1.48..+3.08 m`; `WP_W1`: `+1.95..+2.57 m`; `W1_W1/W1_W2`: `+1.50..+2.95 m` (`0.42..1.87 m` AFF, matching bench/casing in `IN3`). |
| **`1F` South Porch Ceiling (`Vol. 2`)** | `+3.32` | `2.24 m` (`7'-4"`) | `[M/E: V1, P1, IN1]` Clears `S1_D1` door head (`+3.24 m`) by `+0.08 m` and `S1_W1` head (`+3.08 m`) by `+0.24 m`; carries `2×4 ft` surface fluorescent fixture (`IN1`). |
| **`1F` Suspended `2×2 ft` Acoustic Ceiling (`Vol. 1 & 3`)** | `+3.50` | `2.42 m` (`7'-11"`) | `[M/E: IN3, IN4, IN8, IN10]` `~0.46 m` wall frieze above `W1_W1` casing (`+3.04 m`) and `~0.34 m` above `2.08 m` interior door casings (`+3.16 m`); **clears all `1F` openings by `≥ 0.46 m`**. |
| **`1F` Ceiling Plenum & `2F` Joist Structure** | `+3.50 .. +3.92` | — | `[M: D1, IN8]` `0.42 m` plenum + `2×10` wood joist depth housing recessed `2×4 ft` LED troffers (`IN8`) and HVAC runs. |
| **Second Floor (`2F`) Finished Floor & North Balcony Deck** | `+3.68 .. +3.92` (slab) | `0.00 m` (`2F`) | `[M: D1]` **Matches `Z = +3.91 m` LiDAR-measured North Rear Wing rooftop balcony deck** (`< 2 cm` scatter across `14` LiDAR hits) and `2.84 m` (`9'-4"`) `1F→2F` rise (`16 risers × 0.1775 m`). |
| **`2F` Exterior Window Sills & Heads** | `+4.48 .. +5.97` | `0.56 .. 2.05 m` | `[M: V1, V2, P1, D1]` `S2_W1/S2_W2` (`+4.50..+5.97 m`) & `W2_W1/W2_W2` (`+4.48..+5.95 m`) sit **`0.56–0.58 m` (`22.5"`) above `2F` floor** — **zero slab-across-window overlap**. |
| **`2F` Flat Plaster/Drywall Ceiling** | `+6.18 .. +6.23` | `2.26 m` (`7'-5"`) | `[M/E: D1, V1, I4_moving2007]` Clears `2F` window heads (`+5.97 m`) by `+0.21 m` inside `+6.25 m` boxed eave soffit; contains upper hall ceiling return-air grille (`I4_moving2007`). |
| **Unconditioned Hipped Attic Void** | `+6.23 .. +9.30` | — | `[M: D1, A1]` Enclosed beneath `34.4°` (`8.2:12`) 4-sided hipped shingle roof (`ridge +9.30 m`), ventilated by `4` static slant-back attic louver vents (`A1`). |

---

## 3. Below Grade (Not Modelled: `sp_render` Ground Constraint)

Per `AGENT_BRIEF.md` §1.5, `scripts/second_pass/sp_render.py` places `SP_Ground` at the minimum `Z` of all geometry in `Asset_massing_purdue_lutheran_ministry_5425b3c`. **Do not create any below-grade mesh (`Z < 0.00 m`).** Documented below-grade evidence:
1. **Unfinished Basement & Furnace Room (`Z ≈ -1.55 .. +0.82 m` under `Vol. 1`):** PLM's move-in room checklist (`I4_moving2007`, `FileCabinet/Moving.htm`) explicitly lists **`"At 330 - Basement"`** and **`"furnace room"`** `[E]`.
2. **Above-Grade Stemwall Evidence (`Modelled as Exterior Shell Only`):** `V2` shows a **`0.54 × 0.32 m` light-grey rectangular masonry/metal basement vent infill** centered at `y = +1.45 m, Z = +0.28..+0.60 m` in the West foundation under `W1_W1` (`zero deep window areaways or walk-out stairs on visible faces`) `[E/M: V1, V2, V3]`.
3. **Unfinished Status:** `G4_sketch` + `G3` (`1,248 + 176 + 192 = 1,616 sq ft` exact match above grade) confirms `0 sq ft` of finished basement space `[M]`.

---

## 4. Public Plans, Archival Inventories & Disambiguation of Non-330 Photos

### 4.1 Documentary & Plan Sources Consulted
- **Purdue University GIS & OEP Building Emergency Plans (`G2`):** Returns `0` features/plans because `330 W Fowler Ave` is an independent non-university ELCA campus ministry parcel; no public fire-evacuation placard is posted online `[E]`.
- **Tippecanoe County Assessor Sketch Polygons (`G4_sketch`, Layer 37 `Record 1964662019`):** Establishes exact conditioned floor-plate areas across all 3 volumes (`1,616 sq ft` total) `[M]`.
- **Archived PLM Move-In Inventory (`I4_moving2007`, `Moving.htm`, 2007-02-07):** Lists every functional room across all three levels upon PLM's move into `330 W Fowler Ave`:
  - *Main Floor (`1F`):* `Pastor's office`, `Secretary's office`, `Couch room`, `the big room`, `demolished receptionist's desk / front room`, `bathroom`, `back door`, and `furnace room` access `[E]`.
  - *Upstairs (`2F`, historic `"330 1/2"` flat):* `Kitchen (plus refrigerator & oven)`, `bathroom`, `hall ceiling air intake vent`, and `bedrooms` with `closet shelves` `[E]`.
  - *Basement:* Unfinished storage/mechanical cellar `[E]`.
- **2024 PLM Annual Report (`I3_report2024`, pp. 1–5) & Live Subpages (`I5_live2025`):** Documents the **Summer 2024 kitchenette remodel** (*"installed two new kitchen cabinets and added counter space in the kitchenette"*, p. 4), **keypad after-hours student lounge access** (`/students`), **non-wheelchair-accessible main-floor restroom** (`/directions`), and supplies **eleven (11) current 2024–2025 interior photographs (`IN1`–`IN11`)** `[E]`.

### 4.2 Critical Source Disambiguation (Excluded Non-330 Interior Photos)
1. **Our Saviour Lutheran Church Fellowship Hall (`300 W Fowler Ave` — EXCLUDE):** Live homepage photo `img_4056_2.jpg` (round beige laminate table with wooden sand candle boxes over speckled grey-beige vinyl tile and navy stacking chairs), `img_3579.jpg` (`2024 PLM Thanksgiving Feast`), and `2024_Annual_Report.pdf` `dct_07, dct_23, dct_26` were all photographed inside **Our Saviour Lutheran Church's lower-level Fellowship Hall (`300 W Fowler Ave`)**, where Wednesday *"Breaking Bread"* dinner-church is held (`confirmed by breaking_bread_2026_website.png caption: "in the lower-level Fellowship Hall at Our Saviour Lutheran Church"`, quilted church banners, and church double exit doors) `[E]`. *(Corrects the provisional note in earlier exterior-only `README.md` §7.)*
2. **Pre-2006 Former PLM House (`412 N Russell St` — EXCLUDE):** All 2001–2004 Wayback photos under `plm.org/images/412Russell/*` (`front_room.JPG`, `kitchen.JPG`, `upper_room1.JPG`, etc.) depict PLM's former house at `412 Russell St` (`DirectionsPLMHouse.html`) and must not be used `[E]`.

---

## 5. Camera Registration & Room-Use Zoning per Floor (`IN1`–`IN12`)

### 5.1 Multi-Room Sightline Lock (`1F` Photogrammetric Proof)
Cross-referencing exterior buildings, windows, and shared doorway sightlines across `IN1`–`IN11` fixes the `1F` plan unambiguously (`see IN12`):
- **`IN3` (`dct_08`, looking West `-X`):** Shows white-cased `1/1` window **`W1_W1` (`y ∈ [+0.90, +2.00] m`)** with 1-inch mini-blinds and the **red-brick facade of `400 Northwestern Ave` outside**, bounded `~1.4 m` to the right (`North`) by the NW room corner (`y_in = +3.41 m`) with a dark-framed copper amphora relief `[E/M]`.
- **`IN4` (`dct_02`, rotated 90° CW looking North `+Y` in the same room):** Left wall shows the **same copper amphora relief & pine bench**; front bearing wall (`y_in = +3.41 m`) displays the **`"United by Faith"` student signature wall + `"Coffee Station"`** (`IN5`); right side (`x ∈ [-0.95, -0.05] m`) has an **open cased doorway into `Vol. 3`** showing continuous grey wood-plank LVP flooring, the **East sink counter**, North-wall clock, `"choose faith over worry"` whiteboard, and red fire extinguisher (`matching IN6 & IN7!`) `[E/M]`.
- **`IN10` (`dct_27`, inside East Student Lounge looking West `-X` at spine wall `x ≈ +0.08 m`):** Right side (`y ∈ [+2.35, +3.25] m`) shows an **open honey-oak doorway looking due West (`-X`) straight across `Room 103`'s grey LVP floor at the West-wall copper amphora relief**, proving `Room 104` occupies the **East half of `Vol. 1` (`x ∈ [+0.08, +3.92] m`)**! Rotating 90° CCW (`looking South -Y`, **`IN8`** & **`IN9`**) confirms **zero exterior windows along the entire `1F` East exterior wall (`x_in = +3.92 m`)**, resolving exterior gap `G-1` on Floor 1 from the inside `[E/M]`.

### 5.2 First Floor (`1F`, Finished `Z = +1.08 m`, `992 sq ft` Assessor / `6` Functional Zones)
1. **`Room 101` — South Enclosed Sunporch / Entry Vestibule (`Vol. 2`, `x ∈ [-3.92, +3.92] m, y ∈ [-7.51, -5.85] m`, `~13.0 m²`) `[E/M: V1, V2, P1, P2, IN1, IN2]`:**
   - Enters on West via glazed white stile-and-rail door + clear sidelight `S1_D1` (`x ∈ [-3.68, -1.80] m`) onto **cool grey striated wood-plank LVP flooring** (`planks N–S`) with a **dark-charcoal ribbed walk-off mat** (`~0.9 × 1.8 m`, `IN2`).
   - West end lit by `WP_W1` (`0.68 × 0.62 m` 2-light window at `y = -6.75 m`); East sitting/waiting bay lit by the `2.80 m` projecting 4-pane white box window `S1_W1` (`x ∈ [+0.25, +3.05] m`, closed cream blinds/shades) with a small bench/coat rack `[Est]`.
   - Ceiling (`Z = +3.32 m`) carries a **`2×4 ft` (`0.61 × 1.22 m`) surface fluorescent wraparound light** (`visible through glass in IN1`). At `y = -5.85 m` (`x ≈ [-2.85, -1.95] m`), a **white-cased doorway with open honey-oak flush door** transitions flush onto dark-grey carpet (`IN2`).
2. **`Room 102` — Front Foyer, Staff Offices & Interior Stair Core (`South Half of Vol. 1`, `y ∈ [-5.61, -1.65] m`) `[E: I4_moving2007, I5_live2025, IN2, IN11; partition bounds Est]`:**
   - **`102` Front Foyer Hall (`x ∈ [-1.10, +0.05] m, y ∈ [-5.61, -0.10] m`):** Dark-grey carpet spine linking `Room 101` Porch entry northward to `Room 103` & `Room 104` `[E/Est]`.
   - **`102A` Office Manager / Staff Room (`x ∈ [-3.92, -1.10] m, y ∈ [-5.61, -0.65] m`, `~13.9 m²`):** Daylit by West `1/1` window `W1_W2` (`y ∈ [-3.50, -2.40] m`). North wall wraps the **brick chimney stack (`x ∈ [-2.55, -1.75] m, y ∈ [-0.65, -0.10] m`)**, forming the stepped drywall chimney-breast alcove with **white 4-shelf bookcase, white storage ottoman, grey upholstered chair, and dark-grey carpet** (`IN11`), plus office desk `[E/Est]`.
   - **`1S1` Enclosed Interior Stairway (`x ∈ [+0.05, +0.95] m, y ∈ [-5.61, -1.65] m`) `[Est]`:** Straight enclosed residential wood stair (`width 0.90 m`, **`16 risers × 0.1775 m` × `0.25 m` tread** ascending South-to-North from `Z = +1.08 m` at `y = -5.45 m` to `Z = +3.92 m` at `y = -1.45 m`), painted wood wall handrail (`+0.90 m`), and under-stair closet. Sits entirely in the windowless central core with zero facade conflict.
   - **`102B` Campus Pastor's Office (`x ∈ [+0.95, +3.92] m, y ∈ [-5.61, -1.65] m`, `~11.8 m²`):** Windowless East exterior wall (`verified by V1, V3`), cream vertical-grooved paneling, pink wall calendar & front-door chime box (`pastor_kristin.jpg` in cache), desk, bookcase, and two counseling chairs `[E/Est]`.
3. **`Room 103` — North-West Fellowship Dining & Coffee Room (`NW Vol. 1`, `x ∈ [-3.92, +0.05] m, y ∈ [-0.10, +3.41] m`, `~13.9 m²`) `[E/M: IN3, IN4, IN5]`:**
   - **Floor & Ceiling:** Cool grey wood-plank LVP (`Z = +1.08 m`); `2×2 ft` white acoustic drop ceiling (`Z = +3.50 m`) with `2×4 ft` recessed LED troffers `[E/M: IN3, IN4]`.
   - **Furnishings & Walls:** West wall (`x_in = -3.92 m`) has `W1_W1` (`y ∈ [+0.90, +2.00] m`, white 1-inch mini-blinds), corkboard (`south`), dark-framed copper amphora relief (`north`), and a **light natural pine dining table (`~1.80 × 0.85 × 0.75 m`) with two matching wood benches** (`IN3, IN4`). North wall (`y_in = +3.41 m`) features the white **`"United by Faith"` student-signed wall**, `"Coffee Station"` & `"EAT"` plaques, **natural birch Coffee Station hutch (`~1.35 × 0.48 × 0.90 m`, stainless microwave + coffee maker, `IN5`)**, and open cased doorway (`x ∈ [-0.95, -0.05] m`) into `Room 105` (`IN4`).
4. **`Room 104` — East Main Student Lounge / "The Big Room" (`NE/E Vol. 1`, `x ∈ [+0.08, +3.92] m, y ∈ [-1.65, +3.41] m`, `~19.4 m²`, `3.84 × 5.06 m`) `[E/M: IN8, IN9, IN10]`:**
   - **Measured by `2×2 ft` (`0.610 m`) Ceiling Grid (`IN8`):** `~6` tiles E–W × `~8` tiles N–S at `Z = +3.50 m`, containing **four (4) `2×4 ft` (`0.61 × 1.22 m`) recessed flat LED troffers** (`2 × 2` array).
   - **Walls & Doors:** Cream vertical V-groove wood paneling (`~0.20 m` spacing) on all 4 walls; **zero East exterior windows** (`IN8, IN9`). West spine wall (`x = +0.08 m`) holds **three `1.22 × 0.91 m` dry-erase whiteboards**, open **honey-oak flush door** (`y ∈ [+2.35, +3.25] m`, brass knob) to `Room 103`, and black **Beverage mini-fridge** on wood drum stand (`IN10`). Near NE corner (`y ≈ +2.55..+3.35 m`): **second honey-oak flush door** (`IN9`) to rear restroom hall.
   - **Seating & Media:** Medium-grey 3-seat fabric track-arm sofa (`~2.20 × 0.92 × 0.86 m`) + charcoal round beanbag (`~1.25 m` dia) along East wall; two `1.50 × 0.75 m` folding study/game tables + 8–10 grey upholstered club/task chairs in center; wall-mounted `~43"` black TV over media cart, black/gold **Purdue `"P"` banner**, wall clock, and brass **torchiere floor lamp** along South wall (`IN8, IN9`).
5. **`Room 105` & `106` — North Rear Wing Student Pantry, 2024 Kitchenette & Non-ADA Restroom (`Vol. 3`, `x ∈ [-3.71, +3.51] m, y ∈ [+3.65, +5.82] m`, `~15.7 m²`) `[E/M: IN4, IN6, IN7, I3_report2024 p.4, I5_live2025]`:**
   - **`105` Pantry & Kitchenette (`x ∈ [-3.71, +1.05] m`):** Continuous grey LVP floor (`Z = +1.08 m`), white ceiling (`Z = +3.52 m`). West half (`windowless per V2 & IN6`) holds the **Summer 2024 honey-oak lower base cabinets (`~1.85 × 0.62 × 0.91 m`, grey-speckled counter)** and **3 tiers of white wire pantry shelves** (`IN6`). North wall (`y_in = +5.82 m`) has the **grey-curtained upright white refrigerator alcove / rear egress bay** (`x ∈ [-0.95, 0.00] m`, `IN6, IN7`) + whiteboard & red fire extinguisher (`x ∈ [+0.10, +0.90] m`). East counter (`x ∈ [+0.15, +0.78] m`) holds honey-oak base cabinets with **double-bowl stainless sink** (`IN7`).
   - **`106` Non-ADA Main-Floor Restroom & Utility (`x ∈ [+1.05, +3.51] m`):** Accessed through the closed **honey-oak flush door w/ brass knob** on the East side of `IN7` (`and NE Lounge door`); compact residential toilet + sink + utility closet (`not wheelchair-accessible` per `I5_live2025`) `[E/Est]`.

### 5.3 Second Floor (`2F`, Finished `Z = +3.92 m`, `624 sq ft` Assessor — Historic `"330 1/2"` Upper Flat)
Documented in `I4_moving2007` (`Kitchen w/ fridge & oven, bathroom, central hall w/ ceiling air-return vent, bedrooms w/ closets`), `P1` (`"330 1/2"` mailbox), and `D1/A1` (`+3.91 m` balcony deck & exterior rear stair); internal partition coordinates are **`[Est]`** locked to exterior windows and `1F` plumbing/chimney cores (`IN12`):
1. **`201` Upper Central Hall (`x ∈ [-1.65, +0.95] m, y ∈ [-1.65, +3.41] m`):** Receives interior stair `1S1` with wood guardrail (`+0.92 m`), ceiling return-air grille (`Z = +6.18 m`), and North balcony egress door `N2_D1` (`x ∈ [-1.55, -0.65] m, y = +3.65 m`) onto the West deck & rear stair landing `[E/Est]`.
2. **`202` SW Study / Bedroom 1 (`x ∈ [-3.92, -0.35] m, y ∈ [-5.61, -0.65] m`):** Lit by **`S2_W1` (`South`)** and **`W2_W2` (`West`)**; wraps South side of brick chimney stack `[E/Est]`.
3. **`203` SE Study / Bedroom 2 (`x ∈ [-0.35, +3.92] m, y ∈ [-5.61, -1.65] m`):** Lit by **`S2_W2` (`South`, `x = +1.85 m`)** `[E/Est]`.
4. **`204` NW Upstairs Kitchen (`x ∈ [-3.92, -1.65] m, y ∈ [-0.10, +3.41] m`):** Lit by **`W2_W1` (`West`, `y = +1.45 m`)**; range/oven, refrigerator, and sink counter stacked above `1F` plumbing `[E/Est]`.
5. **`205A` NE Upstairs Bathroom (`y ∈ [+1.20, +3.41] m`) & `205B` Study/Storage Room 3 (`y ∈ [-1.65, +1.20] m`, `x ∈ [+0.95, +3.92] m`):** Stacked directly above `1F` `Room 106` plumbing along windowless East wall `[E/Est]`.

---

## 6. Interior Materials, Colours, Ceilings & Lighting (`IN1`–`IN11`)

*(Uncalibrated linear-RGB targets for procedural Cycles/AgX shaders; keep interior emitters subtle (`strength 1.2–2.2`) so windows never blow out in exterior renders.)*

| Interior Element | Observed Material & Finish (`IN1`–`IN11`) | Procedural Linear RGB & Roughness Target |
| --- | --- | --- |
| **Cool grey wood-plank LVP floor** (`Rm 101, 103, 105`) | Striated grey/greige luxury vinyl planks (`~0.18 m` wide, laid N–S, `IN2, IN4, IN7`); dark charcoal ribbed walk-off mat at `S1_D1` (`IN2`). | LVP `[0.22, 0.22, 0.21]` ± `0.05` N–S grain, `rough ~0.48`; mat `[0.035, 0.035, 0.038]`, `rough ~0.94`. |
| **Medium-dark grey striated carpet** (`Rm 102, 104` & `2F`) | Low-pile cool charcoal-grey commercial broadloom/tile carpet (`IN2, IN8, IN9, IN11`). | Linear RGB `[0.095, 0.098, 0.105]`, fine directional noise bump, `rough ~0.92`. |
| **Cream vertical V-groove paneling** (`Rm 102–105` walls) | Painted warm butter-cream / ivory vertical grooved wood paneling (`~0.20 m` groove spacing, `IN3, IN7, IN8, IN10`) + crisp white `0.10 m` wood baseboards & window casings (`IN2, IN3, IN11`). | Paneling `[0.62, 0.57, 0.44]`, `rough ~0.68`; white trim/casings `[0.78, 0.78, 0.76]`, `rough ~0.42`; `Rm 101` sage accent `[0.38, 0.46, 0.34]`; `"United by Faith"` wall `[0.74, 0.73, 0.70]`. |
| **`1F` `2×2 ft` acoustic ceiling & `2×4` LED troffers** | White fissured `0.61 × 0.61 m` T-bar drop ceiling (`Z = +3.50 m`) with recessed flat `0.61 × 1.22 m` neutral-white (`4000 K`) LED troffer panels (`IN3, IN4, IN8`) + `2×4` surface wraparound in `Rm 101` (`IN1`). | Tile `[0.72, 0.72, 0.70]`, `rough ~0.88`; T-grid `[0.65, 0.65, 0.65]`; LED diffuser `[0.85, 0.84, 0.80]`, **emission strength `1.5–2.2`**. |
| **Honey-oak doors & kitchen cabinetry** | Flush honey-oak interior doors w/ brass knobs (`IN7, IN8, IN9, IN10`), honey-oak pantry/sink base cabinets (`IN6, IN7`) w/ speckled grey laminate counters, and natural pine/birch dining benches & Coffee Station hutch (`IN3, IN4, IN5`). | Honey oak `[0.36, 0.19, 0.07]`, `rough ~0.46`; natural pine `[0.54, 0.37, 0.16]`, `rough ~0.52`; speckled grey counter `[0.30, 0.30, 0.29]`, `rough ~0.40`; brass `[0.65, 0.48, 0.16]`, `metal 0.9`. |
| **Lounge upholstery, whiteboards & Purdue decor** | Medium-grey textured fabric sofa & club chairs (`[0.14, 0.14, 0.15]`, `rough ~0.88`), glossy white dry-erase boards (`[0.82, 0.83, 0.84]`, `rough ~0.18`) in satin aluminium frames, black TV/fridge (`[0.02, 0.02, 0.025]`), royal-blue bulletin board (`[0.04, 0.06, 0.24]`), and black/gold Purdue `"P"` banner (`IN8, IN9`). | Calibrated directly on `IN8–IN11`. |

---

## 7. What Is Visible Through Exterior Glazing (`V1, V2, P1, P2, IN1, IN3`)

| Exterior Opening | Real Daylight Appearance from Outside | Required Interior Geometry & Backing |
| --- | --- | --- |
| **`S1_D1` (South Porch Entry Door + Sidelight)** | Clear reflective glass (`clean unlettered sidelight in 2025–2026 V1/P2/IN1`) showing sky reflection over **`Rm 101` grey LVP floor, charcoal walk-off mat, white/sage vestibule walls, `2×4` ceiling fixture (`IN1`), and `y = -5.85 m` inner doorway** (`V1`). | Transparent glass (`IOR 1.48`, low roughness) opening directly into `Rm 101` vestibule (`no blind on door/sidelight!`). |
| **`S1_W1` (South 4-Pane Projecting Box Window)** | Clear outer glass backed across all 4 vertical panes by **closed (`~80–90%`) pale cream/white horizontal `1-inch` mini-blinds / shades** (`P1, P2, V1`). | Clear glass + inset (`0.05 m`) pale cream louvered blind planes `[0.62, 0.60, 0.55]` in front of `Rm 101` East sitting bay. |
| **`WP_W1` (West Porch Small 2-Light Window)** | Clear glass reading dark recessed `Rm 101` vestibule interior (`V2`). | Open `Rm 101` West interior behind glass (`zero wall clash`). |
| **`W1_W1` & `W1_W2` (West `1F` `1/1` Windows)** | Clear `1/1` sash glass backed by **closed/parted pale cream `1-inch` horizontal mini-blinds (`IN3` proves `W1_W1` has full white mini-blinds!)** & light side curtains (`V2`). | Clear glass + inset (`0.05 m`) partially/mostly closed cream blind planes (`75–85%`) opening into `Rm 103` (`W1_W1`) and `Rm 102A` (`W1_W2`). |
| **`S2_W1, S2_W2, W2_W1, W2_W2` (`2F` `1/1` Windows)** | Clear `1/1` sash glass over **pale cream/off-white horizontal mini-blinds / shades** (`P1, V1, V2`), with `2F` slab (`Z = +3.92 m`) safely `0.56 m` below sills and `2F` ceiling (`+6.18 m`) `0.21 m` above heads. | Clear glass + inset (`0.05 m`) cream blind planes in front of `2F` rooms `202, 203, 204` (`zero black voids or sky leaks`). |

---

## 8. Discrepancies vs Baseline Interior (`SHA 7af28c9b8afe`) & Explicit Remaining Gaps

### 8.1 Baseline `PLM | illustrative interior` Discrepancies (`26` First-Pass Objects)
1. **Wrong `1F` Slab Elevation & Footprint Overrun:** Baseline places `PLM | continuous interior floor` (`1` mesh) at `Z = +0.22 m` across the entire unsplit OSM rectangle (`y ∈ [-5.86, +5.86] m`), sitting **`0.86 m` below** the real `Z = +1.08 m` threshold and poking outside the `y = -5.85 m` / `+3.65 m` main-block step transitions. Raise `1F` finished floor to **`Z = +1.08 m`** across the 3-volume interior footprint (`with dark charcoal exterior foundation covering Z = 0.00..+0.80 m`).
2. **Missing `2F` Slab, `1F` `2×2` Drop Ceiling & `2F` Ceiling:** Baseline has **zero** 2nd-floor slab and **zero** interior ceilings (`hollow 5.7 m shell`). Add `1F` ceilings (`+3.32 m` Porch, `+3.50 m` `2×2` drop grid w/ `2×4` LED troffers in `Vol. 1/3`), `2F` slab (`+3.68..+3.92 m`), and `2F` ceiling (`+6.18 m`).
3. **Zero Interior Partitions, Doors, Chimney Breast, Kitchenette or Stair:** Baseline is a single unpartitioned hall with floating oak/teal lounge meshes (`25` objects). Reposition/adapt the preserved furniture into **`Room 104` East Student Lounge** (`grey fabric sofa, chairs, study tables`) and **`Room 103` NW Dining/Coffee Room** (`pine table/benches + Coffee Station hutch`), and add the full partition walls, honey-oak doors, `Room 105` 2024 Kitchenette/Pantry, `Room 106` Restroom, `Room 102A/B` Offices, `1S1` Interior Stair, chimney stack, `2F` `"330 1/2"` room partitions, and inset window blinds.

### 8.2 Explicit Remaining Interior Gaps & Assumptions
1. **Unphotographed Closed-Door `1F` South Office / Interior Stair / Restroom Interiors (`Rm 102A/B, 1S1, 106`):** Room existence is verified by `Moving.htm` (`I4_moving2007`), `www.plm.org/leaders` & `/directions` (`I5_live2025`), and doorway/alcove views (`IN2, IN7, IN9, IN11`), but exact stud-wall `X/Y` offsets (`±0.35 m`), interior stair run position (`1S1`), and restroom fixture orientation are **explicit architectural estimates (`[Est]`)** constrained so zero partitions intersect exterior windows.
2. **Unphotographed `2F` (`"330 1/2"`) Upstairs Rooms (`Rm 201–205`):** Program (`hallway w/ return vent, kitchen w/ fridge & oven, bathroom, 3 bedrooms/study rooms w/ closets`) and floor area (`624 sq ft` nominal, `G4_sketch`) are verified by `I4_moving2007` and `P1`, and slab elevation (`Z = +3.92 m`) is fixed by `D1` (`+3.91 m` balcony deck) and `+4.48 m` `2F` sills, but current 2026 interior finishes and exact room partition lines on `2F` are unphotographed publicly (`[Est]`).
3. **Below-Grade Unfinished Basement (`Z < 0.00 m`):** Confirmed by `I4_moving2007` and `V2` foundation vent, intentionally **omitted from 3D mesh geometry** per the batch `sp_render` ground-plane rule (`Section 3`).
