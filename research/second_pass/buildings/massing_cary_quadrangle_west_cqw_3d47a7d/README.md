# Rank 122: Franklin Levering Cary Quadrangle West (`CQW`) — Second-Pass Exterior Research Dossier

- **Building ID:** `massing_cary_quadrangle_west_cqw_3d47a7d`
- **Official Name & Codes:** Franklin Levering Cary Quadrangle (West) (`CQW`, Purdue Building Number `1315`, Purdue GIS `FID 60`, Historic Database Record `10`)
- **Street Address:** 1012 W. Stadium Avenue (physically fronting the east side of **N. Russell Street** between W. Stadium Ave and Tower Dr, opposite Fred and Mary Ford Dining Court), West Lafayette, IN 47906-4236
- **Mode & Scope:** `exterior_only` (Rossen Second-Pass Batch, Rank 122; acceptance threshold `9.5/10`, target `10.0/10`)
- **Companion Files:** [coverage_matrix.md](coverage_matrix.md) · [viewpoint_log.json](viewpoint_log.json) · [discrepancy_checklist.md](discrepancy_checklist.md) · [research_report.md](research_report.md) · [reference_index.json](../../../../audit/massing_cary_quadrangle_west_cqw_3d47a7d/second_pass/reference_index.json)

---

## 1. Identity, Construction Timeline, Reference Date & Critical Archival Correction

### 1.1 Historical & Renovation Timeline
- **Original Construction (`1937–1938`):** Built as the **third unit** of the five-building Franklin Levering Cary Quadrangle (`Men's Residence Hall West` -> `Franklin Levering Cary Quadrangle (West)`), designed in the **Collegiate / Tudor Gothic** style by **Walter Scholer / Scholer Corporation** and constructed by **Kemmer Construction Co., Inc.** (`S11`: `$294,480`, `59,036` gross sq. ft., originally housing `155` students plus dining/kitchen and reception lounges).
- **Complex Sequence:** Cary East (`CQE`, `1927–1928`, east flank) -> Cary Northeast (`CQNE`, `1930–1931`, NE flank) -> **Cary West (`CQW`, `1937–1938`, west flank along N. Russell St)** -> Cary Northwest (`CQNW`, `1938`, NW flank along Tower Dr) -> Cary South (`CQS`, `1939–1940`, southern Stadium Ave U-shaped gatehouse block).
- **Modern Renovation (`2002–2003`, Target Reference Condition `2018–2026`):** Remodeled as Phase 3 of the Cary Quadrangle master renovation by **Scholer Corporation** and **Rowland Design** with general contractor **Kettelhut Construction, Inc.** (`S10, S11`: `$8.90M–$9.95M`, completed August 2003; honored in *American School & University* 2005). The renovation strictly **preserved the 1938 Collegiate Gothic brick, Indiana limestone, steep variegated slate roof, dormers, and triple-pot chimneys** (`S01–S06`), while gut-remodeling the interior into air-conditioned double suites sharing semi-private baths (`Purdue Housing`) plus renovated basement lounge/laundry facilities (`S10`) and adding **two recessed rooftop mechanical exhaust wells** on the East (courtyard) roof slope (`S01, S03, S04`). Multi-year aerials (`2018` `S04` vs. `2023` `S03` vs. `c.2023` `S02`) confirm zero exterior structural changes between 2018 and the present.

### 1.2 CRITICAL CORRECTION — First-Pass Mistagged Archive Photographs (`CQS` vs. `CQW`)
> [!WARNING]
> **Do NOT use `purdue_earchives_image_180..182` (`pbuildings:159, 1102, 1103`) in `audit/massing_cary_quadrangle_west_cqw_3d47a7d/sources/` as evidence for CQW.**
> Purdue's Historic Buildings Database record `10` (`S11`) attached those three generic complex-tagged photos, which actually show **Cary Quadrangle South (`CQS`, `FID 653`, 1016 W. Stadium Ave)** looking north from W. Stadium Avenue across Spitzer Court (quadruple crenellated octagonal gatehouse towers + 2F–3F stone oriel + flanking pointed portals). Misled by those mistagged images, the first-pass builder (`build_massing_cary_quadrangle_west_cqw_3d47a7d.py`) modeled a **5-story flat-roofed block with twin `19.77 m` crenellated towers protruding `+5.86 m` east of the `FID 60` footprint**. Actual `CQW` (`S01–S06, S08, S09`) has **no towers, no battlements, no oriel, and no flat main roof** — it is the steep slate-roofed N–S west-flank counterpart to Cary East (`CQE`, `S12`).

### 1.3 Site Boundaries & Neighbor Clearances
`CQW` is **100% freestanding** with no skybridges or above-grade structural links to adjacent buildings (`S01–S05, S08`):
- **Northeast:** `7.58 m` minimum GIS clearance across an open paved/stepped courtyard passage to **Cary Quadrangle Northwest (`CQNW`, `FID 647`)**.
- **South / Southeast:** `18.32 m` minimum GIS clearance across the paved service/loading-dock court to **Cary Quadrangle South (`CQS`, `FID 653`)** West Wing. (Note: a dark metal loading-dock canopy extends along the SE retaining wall edge in `S01b`; keep any modeled dock step/canopy strictly inside `CQW`'s local zone without encroaching on `CQS` or site roads.)
- **West:** Fronts **N. Russell Street** (`~11.5 m` grassy tree-lined setback to Russell St east curb; `29.08 m` GIS clearance across N. Russell St to **Fred and Mary Ford Dining Court, `FID 81`**).
- **East:** Fronts the **Cary Quadrangle Central Courtyard** (`154.70 m` across the oval lawn to **Cary Quadrangle East, `FID 639`**).

---

## 2. Coordinate Contract & Precision `FID 60` Footprint Decomposition

### 2.1 Asset & Campus World Coordinate Contract
- **Export Scene:** `Building_massing_cary_quadrangle_west_cqw_3d47a7d`
- **Export Collection:** `Asset_massing_cary_quadrangle_west_cqw_3d47a7d`
- **Required Root Parent:** `AssetRoot` at `(0.0, 0.0, 0.0)` with identity rotation/scale (missing in first-pass asset; required by second-pass `collection` gate).
- **Coordinate System:** Direct campus world meters (`+X` East, `+Y` North, `+Z` Up; origin `40.4274° N, -86.9137° W`, `X = (lon + 86.9137) * 111412.84 * cos(40.4274°)`, `Y = (lat - 40.4274) * 111040.0`).
- **Official Purdue GIS `FID 60` Projected Bounds (`129` unique vertices, `S08`):**
  - `X ∈ [-455.1949, -439.4228] m` (span `15.7722 m`), `Y ∈ [514.5656, 599.0194] m` (span `84.4538 m`), projected polygon area `1,151.83 m²` (note: raw service `Shape__Area = 1991.20` is unprojected EPSG:3857 Web Mercator square meters, `1151.83 / cos²(40.432°) ≈ 1986 m²`).
- **Building-Aligned Symmetric Local Frame `(u_c = East, v = North)`:**
  - Weighted regression across all `25` primary wall segments (`L > 2.0 m`) of `FID 60` yields exact rotation **`THETA = -0.106566°` CCW** (`0.1066°` clockwise of true North).
  - Structural Masonry Core Center: **`CX_CORE = -447.2145 m`, `CY_CORE = +556.7925 m`**.
  - Exact transform between `(u_c, v)` and Campus World `(X, Y)`:
    - `X = -447.2145 + u_c * cos(-0.106566°) - v * sin(-0.106566°)`
    - `Y = +556.7925 + u_c * sin(-0.106566°) + v * cos(-0.106566°)`

### 2.2 Structural Masonry Planes vs. Grade-Level Window Areaway Curbs in `FID 60` (`S08`)
Vertex-by-vertex decomposition of `FID 60` overlaid on `S03` (`src_08_cqw_gis_fid60_2023_ortho_overlay.jpg`) proves that `FID 60` encodes **both** the exact imperial structural masonry planes **and** ground-level concrete basement window lightwell curbs where visible to the photogrammetrist:

| Plan Element | Symmetric `u_c` Plane(s) | `v` Extent(s) | Exact Metric / Imperial Dimension | Modeling Rule |
|---|---|---|---|---|
| **Core Recessed Masonry Walls** | `u_c = ±6.398 m` | `\|v\| ∈ [7.137, 14.808], [20.854, 28.524], [37.313, 42.215] m` | Width **`12.796 m` (`42 ft 0 in`)** × Length **`84.430 m` (`277 ft 0 in`)** | Extrude plinth (`0..1.38 m`) + brick (`1.38..10.74 m`) to main eave. |
| **Mid-Wing Coupled-Window Bays (`N2, S2`)** | `u_c = ±6.715 m` (`+0.317 m` proj.) | `\|v\| ∈ [14.808, 20.854] m` | Width `6.045 m` (`19 ft 10 in`), step **`0.317 m` (`12.5 in`)** | Extrude to main eave (`Z = 10.74 m`) with corner quoins. |
| **North & South Cross-Gable Pavilions (`N4, S4`)** | `u_c = ±6.817 m` (`+0.419 m` proj.) | `\|v\| ∈ [28.524, 37.313] m` | Width `8.788 m` (`28 ft 10 in`), step **`0.419 m` (`16.5 in`)** | Extrude into intersecting cross-gable (`ridge Z = 14.60 m`). |
| **Central Cross-Gable Pavilion (`C0`)** | `u_c = ±6.817 m` (`+0.419 m` proj.) | `v ∈ [-7.137, +7.137] m` | Width `14.275 m` (`46 ft 10 in`), step **`0.419 m` (`16.5 in`)** | Extrude into central cross-gable (`ridge Z = 15.95 m`). |
| **West Main Portal Recess (`N. Russell St`)** | `u_c = -6.817 -> -6.461 m` | `v ∈ [-1.295, +1.295] m` (inner door `[-0.737, +0.737] m`) | `2.591 m` (`8 ft 6 in`) splayed Gothic opening, `0.356 m` jamb splay | Recessed carved Indiana limestone street portal on West `1F`. |
| **North Gable Portal Recess (`Tower Dr`)** | `u_c ∈ [-0.559, +0.559] m` | `v = +42.215 -> +41.898 m` | `1.117 m` (`3 ft 8 in`) wide × `0.317 m` (`12.5 in`) deep | Recessed carved limestone pedestrian portal on North `1F`. |
| **Basement Window Areaway Curbs (`FID 60` Cyan Tabs)** | `u_c = ±7.363 m`, `±7.680 m`, `+7.782 m`, `-7.782 m`, `-8.036 m` | `1.626 m` single wells (`±21.895, ±24.689, ±27.483, +8.179, ±10.973, ±13.767 m`), `2.845 m` coupled wells (`±17.831, -4.115, 0, +4.115 m`), `1.829 m` NW wells (`+30.480, +32.919 m`) | Project `0.965 m` (`3 ft 2 in`) or `1.219 m` (`4 ft 0 in`) beyond wall | **Model ONLY as low grade-level limestone/concrete window-well curbs (`Z = 0.00..0.32 m`) with dark recessed grates (`Z = 0.05 m`)** — preserves `0.000 m` `FID 60` footprint bounds while eliminating first-pass 5-story brick fin artifacts! |

---

## 3. Vertical Datum, 2018 3DEP LiDAR Calibration & Level Constraints

### 3.1 Indiana 2018 3DEP 5-ft NDHM Measurements (`S09`, `in2018_29951885_12_ndhm.tif`)
- **Dataset & Method:** Statewide 2018 LiDAR-derived Normalized Digital Height Model (`EPSG:2968` NAD83(HARN) / Indiana West `ftUS`, `5.0 ftUS` pixel grid, origin `(2,995,000, 1,890,000) ftUS`, converted via exact survey foot `1200/3937 m/ftUS`). `N = 495` pixel centers strictly inside `FID 60` (`src_09_cqw_lidar_2018_ndhm_profile.jpg`).
- **Whole-Footprint Distribution (`N = 495`):** `p05 = 11.55 m`, `p10 = 12.04 m`, `p25 = 13.10 m`, `median = 14.15 m`, `p75 = 15.48 m`, `p90 = 16.07 m`, `p95 = 16.36 m`, `p99 = 18.10 m`, `max = 19.80 m`.
- **Segmented Roof-Zone Heights & Terrain Slope Reconciliation:**
  - **Adjacent Courtyard / N. Russell St Ground Ring (`2–8 m` outside footprint, `N=379`):** `median = +0.04 m` (`p25..p75 = 0.02..0.11 m`), establishing **`Z = 0.00 m`** as the Courtyard / N. Russell Street / Tower Drive datum.
  - **South Service / Loading-Dock Court Terrain Drop:** Notice that LiDAR chimney/ridge heights above local ground increase by `~1.0–1.5 m` at the South end (`North apex chimney max = 17.72 m`, `North-Central chimney max = 17.86 m` vs. `South-Central chimney max = 18.96 m`, `South apex chimney max = 19.80 m`), because the paved South loading-dock court sits `~1.2–1.5 m` below Courtyard grade (`S01b`). Because `scripts/second_pass/sp_render.py` places flat `SP_Ground` at the minimum `Z` of `Asset_<id>`, **all modeled geometry MUST satisfy `Z >= 0.00 m`** (do not drop the South court below `Z = 0.00 m`; instead express the South walk-out service door within the `Z = 0.00..1.55 m` limestone plinth on the South Gable wall).

| Vertical Level / Roof Element | 2018 LiDAR NDHM (`S09`) | Recommended Construction `Z` (m) | Basis & Notes (`NUM_LEVELS = 5` = `B + 1F + 2F + 3F + Attic`) |
|---|---|---|---|
| **Model Base / Grade Datum** | `0.04 m` med. | **`0.00 m`** | Exact `sp_render.py` ground contact (`Z_min = 0.000 m`). |
| **Limestone Ashlar Basement Plinth & Water Table** | — | **`0.00 .. 1.38 m`** | Coursed Indiana limestone ashlar (`0.00..1.30 m`) + beveled water-table cap (`1.30..1.42 m`); basement windows `Z = 0.22..1.08 m` (`S01b, S06, S10, S12`). |
| **Floor 1 (`1F` Brick Story)** | — | **`1.38 .. 4.50 m`** | `3.12 m` (`10 ft 3 in`) floor-to-floor; `1F` window sill `Z = 2.08 m`, head `Z = 3.88 m` (`height = 1.80 m`). |
| **Floor 2 (`2F` Brick Story)** | — | **`4.50 .. 7.62 m`** | `3.12 m` floor-to-floor; `2F` window sill `Z = 5.20 m`, head `Z = 7.00 m`; Central Cross-Gable limestone frieze `Z = 7.12..7.62 m` (`S01b`). |
| **Floor 3 (`3F` Brick Story) & Main Roof Eave** | Outer eave band `min = 11.45 m` (inboard of overhang) | **`7.62 .. 10.74 m`** (Eave **`10.74 m`**) | `3F` window sill `Z = 8.32 m`, head `Z = 10.12 m`; molded cornice/gutter at `Z = 10.60..10.82 m` (`~0.55 m` horizontal eave projection). |
| **12 Compact Hipped Slate Dormers (`Attic` / `4F`)** | — | **`11.45 .. 13.25 m`** | Dormer sill `Z = 11.55 m`, window `11.65..12.65 m`, hipped eave `12.75 m`, hip ridge `13.25 m` (`S01b, S02b, S06, S12`). |
| **North & South Cross-Gable Ridges (`\|v\| = 32.92 m`)** | `med = 13.86–14.03 m`, `max = 15.07–15.16 m` | **`14.60 m`** | `~39°` cross-gable pitch (`(14.60 - 10.74) / 4.394 = 0.878 -> 41.3°`), attic slit window `Z = 11.65..13.05 m` (`S01b`). |
| **Main N–S Slate Ridge & Central Cross-Gable Ridge** | Main wing ridge `med = 16.02 m` (`p25..p75 = 15.55..16.28 m`); Central cross-ridge `med = 15.97 m` | **`15.95 m`** | Flush 4-way ridge intersection at `(u_c = 0, v = 0)`; main roof slope `(15.95 - 10.74) / 6.398 = 0.814 -> 39.16°` (`S01–S04, S09`). |
| **4 Stepped Brick/Limestone Chimneys + 3 Pots** | North/N-Central `17.72–17.86 m`; S-Central/South `18.96–19.80 m` (terrain drop) | **Crown `17.85 m` / Pots `18.45 m`** | Horizontal skyline across all 4 chimneys (`S01, S02`); `3` red-terracotta cylindrical pots (`0.60 m` tall) per chimney (`S01b, S03, S07`). |

---

## 4. Complete Per-Face & Per-Floor Opening Schedules

**Window Typology Definitions (`S01b, S02b, S06, S07, S12`):**
- **`W_PLAIN` (Single Plain Window — Recessed Bays `S5, S3, S1, N1, N3, N5`):** Clear masonry opening `1.12 m` wide × `1.80 m` tall (`1F–3F`), `0.18 m` brick reveal depth, projecting buff Indiana limestone sill (`1.30 m × 0.14 m × 0.08 m` projection) and flat rectangular Indiana limestone lintel (`1.34 m × 0.22 m`, flush/+`0.03 m` proud), **no side quoins**; dark-bronze 1-over-1 double-hung sash frame (`0.06 m` perimeter + horizontal meeting rail at mid-height).
- **`W_QUOIN_1` (Single Quoined Window — Cross-Gables `S4, N4` & Gable Ends):** Same `1.12 m × 1.80 m` glazed opening, framed by **bold alternating long-and-short buff Indiana limestone jamb quoins** (`0.22 m` / `0.38 m` wide × `0.28 m` courses, `+0.035 m` relief), heavy limestone lintel & sill (`S01b, S06, S07`).
- **`W_COUPLED` (Coupled Double Quoined Window — Mid-Wing `S2, N2`, Central `C0`, & Gable Ends):** Overall clear masonry span `2.36 m` wide × `1.80 m` tall (`two 1.04 m` sashes separated by a `0.28 m` full-height buff Indiana limestone mullion), full alternating limestone quoined surround, lintel & sill (`S01b, S02b`).
- **`W_BSM` (Basement Plinth Window):** `1.05 m` wide × `0.82 m` tall (`Z = 0.24..1.06 m`) punched cleanly into the coursed Indiana limestone ashlar plinth (paired `2 × 0.95 m` in `2.845 m` coupled bays), dark bronze sash/louver (`S01b, S06, S10`).

### 4.1 East Elevation (Cary Quadrangle Courtyard Face, South `v = -42.215 m` -> North `v = +42.215 m`)

| Zone (`S -> N`) | `v` Span (m) | Wall `u_c` (m) | Bay Centerlines `v` (m) | Basement (`0..1.38m`) | Floor 1 (`1.38..4.50m`) | Floor 2 (`4.50..7.62m`) | Floor 3 (`7.62..10.74m`) | Attic / Roof (`>10.74m`) | Source Basis |
|---|---|---|---|---|---|---|---|---|---|
| **`S5` South End Recessed** | `[-42.215, -37.313]` | `+6.398` | `-40.78, -38.75` | Solid ashlar plinth | `2 × W_PLAIN` | `2 × W_PLAIN` | `2 × W_PLAIN` | Main slate slope | Observed (`S01b`), Measured (`S08`) |
| **`S4` South Cross-Gable** | `[-37.313, -28.524]` | `+6.817` | `-35.358, -32.919, -30.480` | `3 × W_BSM` | `3 × W_QUOIN_1` | `3 × W_QUOIN_1` | `3 × W_QUOIN_1` | `1` arched quoined attic slit (`0.68×1.35m` at `v=-32.92m`) | Observed (`S01b`), Measured (`S08`) |
| **`S3` South-Outer Recessed** | `[-28.524, -20.854]` | `+6.398` | `-27.483, -24.689, -21.895` | `3 × W_BSM` | `3 × W_PLAIN` | `3 × W_PLAIN` | `3 × W_PLAIN` | `1` hipped dormer (`v=-24.69m`) + **SE Roof Mech Well** (`v≈-26.8m`) | Observed (`S01b, S03, S04`) |
| **`S2` South Mid-Wing Bay** | `[-20.854, -14.808]` | `+6.715` | `-17.831` | Paired `W_BSM` | `1 × W_COUPLED` | `1 × W_COUPLED` | `1 × W_COUPLED` | `1` hipped dormer (`v=-17.83m`) | Observed (`S01b`), Measured (`S08`) |
| **`S1` South-Inner Recessed** | `[-14.808, -7.137]` | `+6.398` | `-13.767, -10.973, -8.179` | `2 × W_BSM` (`-13.77, -10.97`) + entry step at `-8.18` | `2 × W_PLAIN` (`-13.77, -10.97`) + **South Courtyard Limestone Portal (`v=-8.18m`)** | `3 × W_PLAIN` | `3 × W_PLAIN` | `1` hipped dormer (`v=-10.97m`) + **S-Central 3-Pot Chimney** (`v=-6.05m`) | `2F–3F` observed (`S01b`); `1F` portal from `S03` walk + `S08` `seg 047` + mirror of `N1` |
| **`C0` Central Cross-Gable** | `[-7.137, +7.137]` | `+6.817` | `-4.115, 0.000, +4.115` | `3` paired `W_BSM` + `FID 60` curbs | **`3 × W_COUPLED` (`2\|2\|2`, NO door at `v=0`!)** | **`3 × W_COUPLED` (`2\|2\|2`)** + limestone frieze above | **`3 × W_COUPLED` (`2\|2\|2`)** | **Triple stepped/arched limestone attic window** (`v=0, Z=11.6..13.4m`) | Observed (`S01b`), Measured (`S08` `seg 033..045`) |
| **`N1` North-Inner Recessed** | `[+7.137, +14.808]` | `+6.398` | `+8.179, +10.973, +13.767` | Entry step at `+8.18` + `2 × W_BSM` | **North Courtyard Limestone Portal (`v=+8.18m`)** + `2 × W_PLAIN` | `3 × W_PLAIN` | `3 × W_PLAIN` | `1` hipped dormer (`v=+10.97m`) + **N-Central 3-Pot Chimney** (`v=+6.05m`) | Observed (`S01b`, `S03`), Measured (`S08`) |
| **`N2` North Mid-Wing Bay** | `[+14.808, +20.854]` | `+6.715` | `+17.831` | Paired `W_BSM` + curb | `1 × W_COUPLED` | `1 × W_COUPLED` | `1 × W_COUPLED` | `1` hipped dormer (`v=+17.83m`) | Observed (`S01b, S03`), Measured (`S08`) |
| **`N3` North-Outer Recessed** | `[+20.854, +28.524]` | `+6.398` | `+21.895, +24.689, +27.483` | `3 × W_BSM` + curbs | `3 × W_PLAIN` | `3 × W_PLAIN` | `3 × W_PLAIN` | `1` hipped dormer (`v=+24.69m`) + **NE Roof Mech Well** (`v≈+26.8m`) | Roof/curbs measured (`S03, S08`); wall mirrored from `S3` |
| **`N4` North Cross-Gable** | `[+28.524, +37.313]` | `+6.817` | `+30.480, +32.919, +35.358` | `3 × W_BSM` | `3 × W_QUOIN_1` | `3 × W_QUOIN_1` | `3 × W_QUOIN_1` | `1` arched quoined attic slit (`v=+32.92m`) | Observed (`S01b, S02b`), Measured (`S08`) |
| **`N5` North End Recessed** | `[+37.313, +42.215]` | `+6.398` | `+38.75, +40.78` | Solid ashlar plinth | `2 × W_PLAIN` | `2 × W_PLAIN` | `2 × W_PLAIN` | Main slate slope | Measured (`S08` `4.902m`), mirrored from observed `S5` (tree-screened in `S01`) |

**East Elevation Totals:** `25` structural window/portal bays per floor (`1F`: `2` courtyard portals + `16` single windows + `5` coupled pairs = `26` sashes; `2F` & `3F` each: `18` single windows + `5` coupled pairs = `28` sashes/floor; Attic: `6` single dormer windows + `2` cross-gable slits + `1` central 3-light = `11` sashes).

### 4.2 West Elevation (N. Russell Street Face, North `v = +42.215 m` -> South `v = -42.215 m`)
The West facade mirrors the East structural bays (`u_c = -6.398 / -6.715 / -6.817 m`), with **one decisive entrance reversal** proven by `FID 60` (`S08`) and the `2018/2023` orthophotos (`S03, S04`): the **Main Ceremonial Street Portal sits at the exact center (`v = 0.000 m`) of the West Central Cross-Gable (`C0`)**, while all `6` inner-wing `1F` bays (`N1, S1`) carry regular windows (`FID 60` `seg 086, 090, 094` shows all `3` basement window areaways intact on `N1` West, including `v = +8.179 m`!).

| Zone (`N -> S`) | `v` Span (m) | Wall `u_c` (m) | Bay Centerlines `v` (m) | Basement (`0..1.38m`) | Floor 1 (`1.38..4.50m`) | Floor 2 (`4.50..7.62m`) | Floor 3 (`7.62..10.74m`) | Attic / Roof (`>10.74m`) | Source Basis |
|---|---|---|---|---|---|---|---|---|---|
| **`N5` North End Recessed** | `[+37.313, +42.215]` | `-6.398` | `+40.78, +38.75` | Solid ashlar plinth | `2 × W_PLAIN` | `2 × W_PLAIN` | `2 × W_PLAIN` | Main slate slope | `S08` `4.902m` + `S02` + `S5` mirror |
| **`N4` North Cross-Gable** | `[+28.524, +37.313]` | `-6.817` | `+35.358, +32.919, +30.480` | `3 × W_BSM` + `1.22m` NW curbs (`+32.92, +30.48`) | `3 × W_QUOIN_1` | `3 × W_QUOIN_1` | `3 × W_QUOIN_1` | `1` arched quoined attic slit (`v=+32.92m`) | `S08` `seg 119..125` (`8.00 ft` exact spacing!) + `S02, S03` |
| **`N3` North-Outer Recessed** | `[+20.854, +28.524]` | `-6.398` | `+27.483, +24.689, +21.895` | `3 × W_BSM` + `0.97m` curbs | `3 × W_PLAIN` | `3 × W_PLAIN` | `3 × W_PLAIN` | `1` hipped dormer (`v=+24.69m`; **no** roof well on West) | `S08` `seg 105..115` + `S02, S03, S04` |
| **`N2` North Mid-Wing Bay** | `[+14.808, +20.854]` | `-6.715` | `+17.831` | Paired `W_BSM` + curb | `1 × W_COUPLED` | `1 × W_COUPLED` | `1 × W_COUPLED` | `1` hipped dormer (`v=+17.83m`) | `S08` `seg 097..103` + `S02, S03` |
| **`N1` North-Inner Recessed** | `[+7.137, +14.808]` | `-6.398` | `+13.767, +10.973, +8.179` | `3 × W_BSM` + `0.97m` curbs | **`3 × W_PLAIN` (all 3 windows; no door)** | `3 × W_PLAIN` | `3 × W_PLAIN` | `1` hipped dormer (`v=+10.97m`) | `S08` `seg 085..095` proves window at `+8.18m` + `S03` (no walk) |
| **`C0` Central Cross-Gable** | `[-7.137, +7.137]` | `-6.817` | `+4.115, 0.000, -4.115` | `2` flanking paired `W_BSM` + **Central Russell St Entry Steps (`v∈[-2.1,+2.1]m`)** | **`W_COUPLED` (`+4.12m`) \| Splayed Limestone Tudor/Gothic Portal (`v∈[-1.295,+1.295]m`, `u_c=-6.817->-6.461m`) \| `W_COUPLED` (`-4.12m`)** | **`3 × W_COUPLED` (`2\|2\|2`)** + limestone frieze above | **`3 × W_COUPLED` (`2\|2\|2`)** | **Triple stepped/arched limestone attic window** (`v=0`) | Portal splay & walk measured (`S08` `seg 075..077`, `S03, S04`); upper bays corroborated (`S12`) |
| **`S1` South-Inner Recessed** | `[-14.808, -7.137]` | `-6.398` | `-8.179, -10.973, -13.767` | `3 × W_BSM` | `3 × W_PLAIN` | `3 × W_PLAIN` | `3 × W_PLAIN` | `1` hipped dormer (`v=-10.97m`) | Mirror of `N1` (`S03, S04, S08`) |
| **`S2` South Mid-Wing Bay** | `[-20.854, -14.808]` | `-6.715` | `-17.831` | Paired `W_BSM` | `1 × W_COUPLED` | `1 × W_COUPLED` | `1 × W_COUPLED` | `1` hipped dormer (`v=-17.83m`) | Mirror of `N2` (`S03, S04, S08`) |
| **`S3` South-Outer Recessed** | `[-28.524, -20.854]` | `-6.398` | `-21.895, -24.689, -27.483` | `3 × W_BSM` | `3 × W_PLAIN` | `3 × W_PLAIN` | `3 × W_PLAIN` | `1` hipped dormer (`v=-24.69m`) | **Observed (`S06`)** + `S03, S04` |
| **`S4` South Cross-Gable** | `[-37.313, -28.524]` | `-6.817` | `-30.480, -32.919, -35.358` | `3 × W_BSM` | `3 × W_QUOIN_1` | `3 × W_QUOIN_1` | `3 × W_QUOIN_1` | `1` arched quoined attic slit (`v=-32.92m`) | Corner quoins observed (`S06`); mirror of `N4` (`S03, S08`) |
| **`S5` South End Recessed** | `[-42.215, -37.313]` | `-6.398` | `-38.75, -40.78` | Solid ashlar plinth | `2 × W_PLAIN` | `2 × W_PLAIN` | `2 × W_PLAIN` | Main slate slope | Mirror of `S5` East (`S08`) |

**West Elevation Totals:** `1F`: `1` central street portal + `18` single windows + `4` coupled pairs = `26` sashes; `2F` & `3F` each: `18` single windows + `5` coupled pairs = `28` sashes/floor; Attic: `6` dormer windows + `2` cross-gable slits + `1` central 3-light = `11` sashes.

### 4.3 North & South Gable End Schedules (`v = ±42.215 m`, Width `12.796 m`, `u_c ∈ [-6.398, +6.398] m`)

| Elevation | Column Left -> Right (`u_c`) | Basement / Plinth (`0..1.38m`) | Floor 1 (`1.38..4.50m`) | Floor 2 (`4.50..7.62m`) | Floor 3 (`7.62..10.74m`) | Attic Gable Peak (`10.74..15.95m`) | Source Basis |
|---|---|---|---|---|---|---|---|
| **North Gable End (`v = +42.215 m`, facing Tower Dr)** | `u_c = -3.65 m` \| `0.00 m` \| `+3.65 m` | Solid ashlar plinth + **6–8 step limestone entry stair w/ cheek walls** at `u_c ∈ [-1.1, +1.1] m` | `W_QUOIN_1` (`-3.65m`) \| **Carved Limestone Portal (`u_c ∈ [-0.559, +0.559] m`, recessed `0.317 m` to `v = +41.898 m`)** \| `W_QUOIN_1` (`+3.65m`) | `W_QUOIN_1` (`-3.65m`) \| **`W_COUPLED` (`0.00m`)** \| `W_QUOIN_1` (`+3.65m`) | `W_QUOIN_1` (`-3.65m`) \| **`W_COUPLED` (`0.00m`)** \| `W_QUOIN_1` (`+3.65m`) | **1 arched-top quoined attic window** (`0.95×1.55m`, `Z=11.7..13.25m`) beneath **North Apex 3-Pot Chimney** | `3F`, attic & chimney observed (`S02b`); 3-col alignment & recessed portal measured (`S03, S08` `seg 002..004`, `S12`) |
| **South Gable End (`v = -42.215 m`, facing Service Court)** | `u_c = +3.65 m` \| `0.00 m` \| `-3.65 m` (looking North) | Exposed ashlar plinth w/ **flush centered dark service door (`u_c = 0.00 m`, `1.05×1.28m`)** + SE loading-dock canopy | `W_QUOIN_1` (`+3.65m`) \| **`W_COUPLED` (`0.00m`, window NOT door!)** \| `W_QUOIN_1` (`-3.65m`) | `W_QUOIN_1` (`+3.65m`) \| **`W_COUPLED` (`0.00m`)** \| `W_QUOIN_1` (`-3.65m`) | `W_QUOIN_1` (`+3.65m`) \| **`W_COUPLED` (`0.00m`)** \| `W_QUOIN_1` (`-3.65m`) | **1 arched-top quoined attic window** (`0.95×1.55m`, `Z=11.7..13.25m`) beneath **South Apex 3-Pot Chimney** | **100% Directly Observed (`S01b`)** + `S08` `seg 063` flush wall |

---

## 5. Signature Architectural Details, Profiles & Projections

1. **Indiana Limestone Ashlar Plinth & Water Table (`Z = 0.00 .. 1.42 m`):** Smooth-faced coursed buff limestone base (`~0.32 m` course height, `+0.04 m` proud of brick plane above), capped by a `0.12 m`-tall beveled drip water-table molding at `Z = 1.30..1.42 m` (`S01b, S06, S07`).
2. **Alternating Long-and-Short Limestone Corner Quoins (`Z = 1.42 .. 10.74 m`):** Present on **all 4 outer building corners (`v = ±42.215, u_c = ±6.398 m`)**, **all 12 outer corners of the 3 Cross-Gable Pavilions (`u_c = ±6.817 m`)**, and **all 8 outer corners of the 2 Mid-Wing Coupled Bays (`u_c = ±6.715 m`)**. Courses alternate `~0.62 m` long × `0.34 m` short × `0.30 m` vertical height, projecting `+0.035 m` from the brick face (`S01b, S02b, S06, S07`).
3. **West Main Street Portal (`v = 0.00 m`, `u_c = -6.817 -> -6.461 m`):** `2.591 m` outer carved Indiana limestone Tudor-arch surround with stepped alternating jamb quoins, concentric molded four-centered Tudor architrave, `0.356 m` splayed stone jambs (`FID 60` `seg 075..077`) leading to `1.473 m` dark-bronze double glazed doors with Gothic transom, black wrought-iron hanging lantern, and concrete/limestone entrance steps (`~4.0 m` wide, black pipe handrails) descending west toward N. Russell Street (`S03, S04, S08, S12`).
4. **Twin East Courtyard Portals (`v = ±8.179 m`, `u_c = +6.398 m`):** Carved buff Indiana limestone Tudor-arch / quoined doorway surrounds (`~1.75 m` outer stone width, `~3.25 m` apex height) with recessed dark-bronze glazed single/1.5-leaf doors and courtyard landing steps (`S01b, S03`).
5. **Central Cross-Gable Carved Limestone Frieze (`Z = 7.12 .. 7.62 m`):** Continuous `0.48 m`-tall flush/slightly proud carved Indiana limestone band spanning `v ∈ [-6.4, +6.4] m` between `2F` heads and `3F` sills on the Central Cross-Gable (`S01b`; mirrors `CQE`'s `Franklin Levering Cary Memorial Hall` spandrel frieze `S12`).
6. **Gable Verge Coping & Kneelers:** All `8` steep gable rakes (`North & South End Gables` + `East & West faces of North, Central & South Cross-Gables`) carry `0.32 m`-wide stepped/beveled buff Indiana limestone raking coping stones terminating in horizontal stone eave kneelers at `Z = 10.74 m` (`S01b, S02b, S07`).

---

## 6. Roof Geometry, 12 Hipped Dormers, 2 Mechanical Wells & 4 Triple-Pot Chimneys

- **Main Gable & Cross-Gable Slopes (`~39.2°`):** Continuous steep gable roof (`eave Z = 10.74 m` with `0.55 m` boxed cornice/copper-brown gutter overhang to `u_c = ±6.95 m`; main N–S ridge `Z = 15.95 m` along `u_c = 0.00 m`). Central Cross-Gable (`14.275 m` span) intersects flush at `Z = 15.95 m`; North & South Cross-Gables (`8.788 m` span) intersect at `Z = 14.60 m` (`S01–S05, S09`).
- **12 Compact Hipped Slate Dormers (`6` East + `6` West):** Centered at **`v = -24.689, -17.831, -10.973, +10.973, +17.831, +24.689 m`**, `|u_c| ≈ 4.35 m`; width `1.65 m`, dark slate cheek walls, dark-bronze casement/double sash (`1.05 m × 1.00 m`), low hipped slate cap (`Z = 11.45..13.25 m`) (`S01b, S02b, S03, S04, S06`).
- **2 Recessed Rooftop Mechanical Wells (EAST Courtyard Slope ONLY, `S01b, S03, S04`):** Rectangular dark-grey membrane/louvre recessed pockets cut into the East slate slope immediately inboard of the North & South Cross-Gables: **`u_c ∈ [+1.55, +4.35] m`**, **`v ∈ [+25.6, +28.2] m`** (North-East well) and **`v ∈ [-28.2, -25.6] m`** (South-East well), housing low dark exhaust fans below the ridge skyline (`do NOT place wells on the West slope`).
- **4 Tall Stepped Brick-and-Limestone Chimneys (`Z = 17.85 m` masonry / `18.45 m` pots):**
  1. **North Gable Apex Chimney:** `u_c = 0.00 m, v = +41.65 m` (`~2.35 m` E–W × `1.15 m` N–S shaft straddling apex).
  2. **North-Central Ridge Chimney:** `u_c = 0.00 m, v = +6.05 m` (at north valley of Central Cross-Gable).
  3. **South-Central Ridge Chimney:** `u_c = 0.00 m, v = -6.05 m` (at south valley of Central Cross-Gable).
  4. **South Gable Apex Chimney:** `u_c = 0.00 m, v = -41.65 m`.
  - Each chimney has red-brick shaft, stepped buff Indiana limestone weatherings/quoined shoulders, molded limestone cornice cap (`Z = 17.55..17.85 m`), and **3 cylindrical red-terracotta chimney pots** (`Ø 0.34 m × 0.60 m` tall to `Z = 18.45 m`) (`S01b, S02b, S03, S07, S09`).

---

## 7. Multi-View Material & Neutral-Daylight Color Calibration

| Material Zone | Visual Evidence Across Views (`S01, S02, S03, S04, S06, S07`) | Recommended Cycles Linear Base Color Range (Photographic Estimate, Uncalibrated) | Surface Scale, Roughness & Shader Guidance |
|---|---|---|---|
| **Collegiate Gothic Red-Brown Brick** | Warm variegated red-brown in low autumn sun (`S01`), deep russet-red in neutral summer daylight (`S06, S07`). Never bright salmon-orange (`first-pass defect`). | Linear RGB `~(0.15–0.24, 0.055–0.092, 0.042–0.066)` + warm buff-tan mortar `(0.40, 0.36, 0.30)` | Standard modular running bond (`0.203 m × 0.057 m` course), Roughness `0.84`, subtle per-brick value/hue variation + mortar bump. |
| **Indiana Buff Ashlar & Quoin Limestone** | Crisp warm cream-buff in sun (`S01, S07`), cool pale grey-buff in north shade (`S02b, S06`), slight dark weathering near grade (`S06`). | Linear RGB `~(0.50–0.56, 0.46–0.51, 0.38–0.43)` | Ashlar block coursing (`0.60 m × 0.30 m`), Roughness `0.78`, subtle grain noise. |
| **Variegated Slate Roof Shingles** | Warm weathered brown-olive-charcoal variegated slate in `S01, S03, S04, S06, S07` (distinctive Scholer multi-tone slate: dark charcoal, muted russet-brown, and subtle olive-grey tiles — **zero blue cast**). | Tile mix across Linear RGB `(0.048, 0.040, 0.036)`, `(0.082, 0.058, 0.042)`, `(0.062, 0.060, 0.050)` | Horizontal shingle course bands (`~0.23 m` exposure) + per-shingle random tone, Roughness `0.88`, Specular `0.15`. |
| **Window Frames, Mullions & Gutters** | Dark anodized bronze / olive-charcoal aluminum replacement sashes (`2003` renovation, `S01b, S06, S07`). | Linear RGB `~(0.032, 0.030, 0.028)` | Roughness `0.42`, Metallic `0.35`. |
| **Architectural Glazing + Interior Backing** | Faintly reflective dark neutral glass in daylight (`S01b, S06, S07`) with subtle curtain/room variation behind. | Tint `(0.04, 0.05, 0.055)`, Roughness `0.08`, IOR `1.50` (or `sp_kit` architectural glass) | Backed by floor slabs (`Z = 1.38, 4.50, 7.62, 10.74 m`) and recessed dark warm-grey room/blind planes (`0.6–1.2 m` behind glass). |
| **Terracotta Chimney Pots (×12)** | Warm muted orange-terracotta clay (`S01b, S07`). | Linear RGB `~(0.34, 0.11, 0.055)` | Roughness `0.76`. |

---

## 8. Exterior-Only Interior Note & Explicit Gap / Conflict Register

### 8.1 Interior Evidence Summary (`exterior_only` Mode, Brief §1.6)
- **Current Baseline Asset Interior Status:** `none` (`0` interior objects; hollow outer shell).
- **Documented Public Interior Sources Found (`Not Modeled — Exterior-Only Rule`):**
  1. **SchoolDesigns / *AS&U* Portfolio (`S10`, Aug 2003 Rowland Design / Scholer Corp.):** Documents `56,322 sq. ft.` renovation featuring a Basement Lounge separated from Kitchen & Laundry by a curved dropped ceiling soffit and translucent patterned glass wall, cylindrical columns, patterned lounge carpet + tile walkway, and exposed 3-bay basement plinth windows (`src_10_schooldesigns_2003_cqw_interiors.jpg`).
  2. **Purdue University Residences Room Layouts (`housing.purdue.edu`):** Vector diagrams `cary_rmlayout_1-01.svg` through `4-01.svg` (cached in `cache/.../refs/`) show renovated double-suite configurations (`~16 × 18 ft` bedrooms sharing semi-private connecting baths). Full building corridor/evacuation floor plans (`G:\GIS\web_pages\html_pages\CQW.html` in `FID 60`) are internal Purdue intranet paths and are not publicly posted.

### 8.2 Explicit Gap & Source-Conflict Register

| ID | Affected Face / Feature | Why Current Public Evidence Is Incomplete | Sources Tried | Impact & Recommended Builder Resolution |
|---|---|---|---|---|
| **G01** | **West (`N. Russell St`) Central Entrance Portal (`v = 0.0 m`) & Mid/North `1F–2F` Bays** | Ford Dining Court (`S06`) and street trees (`S02`) screen eye-level views of the West central portal; unofficial Google Street View endpoints are prohibited by project rules. | Purdue e-Archives (`207` Cary items + `1938–1940` *Debris*), Wikimedia Commons, Purdue News, Flickr, SchoolDesigns, IndianaMap `2018/2023`, `FID 60`. | **Low-to-Moderate.** Plan width (`2.591 m`), `0.356 m` splayed jambs, inner door width (`1.473 m`), and wide Russell St stair are **measured directly in `FID 60` (`seg 075..077`) & `S03/S04`**, and `S06` confirms identical brick/limestone/quoin detailing on West. Detail the splayed Tudor-arch portal to match sibling `CQE`'s street portal (`S12`). |
| **G02** | **North Gable End `1F–2F` & Portal (`v = +42.215 m`)** | Tower Drive trees obscure `1F–2F` in `S02`; `S03` shows `1F–3F` window columns only at steep near-nadir obliquity. | `S02`, `S03`, `S04`, `S05`, `S08`, `pbuildings` archive search. | **Low.** `S02b` verifies `3F` (`1\|2\|1`), attic arch window & chimney; `S03` verifies 3-column vertical alignment; `FID 60` (`seg 002..004`) measures the `1.117 m × 0.317 m` recessed `1F` portal (`100%` match to sibling `CQE` North Gable `S12`). |
| **G03** | **East Courtyard South Portal (`v = -8.18 m`) Lower Jambs** | Partially screened by a small evergreen courtyard shrub in `S01b`. | `S01/S01b`, `S03`, `S04`, `S08`. | **Minimal.** `S03/S04` show the paved concrete entry walk/steps at `v ≈ -8.2 m`, `FID 60` (`seg 047`) omits the basement window well there, and its symmetric twin at `v = +8.18 m` is clearly visible in `S01b`. Mirror the `v = +8.18 m` portal. |
| **G04** | **SE Loading-Dock Canopy Underside (`v ≈ -42.2 m` SE corner)** | Deep shadow beneath the dark metal canopy along the SE service-court retaining wall in `S01b` and `S03`. | `S01b`, `S03`, `S04`, `S05`. | **Minimal.** Keep CQW's South Gable flush at `Z >= 0.00 m` with the observed centered basement service door; treat exterior retaining-wall canopy outside `FID 60` as site infrastructure (do not extend below `Z = 0.00 m` or outside `FID 60` bounds). |
| **G05** | **Central Cross-Gable Limestone Frieze Inscription Text (`Z = 7.12..7.62 m`)** | Carved lettering on the `2F–3F` limestone band is sub-pixel in `S01b`. | `S01b`, `S11`, `S12`, Purdue Archives catalog (`Office of the Architect Folder 8` not digitized, HTTP 403). | **Minimal.** Model the recessed/paneled carved limestone frieze band with subtle relief; do not invent unverified lettering unless kept as subtle low-contrast stone carving consistent with `Franklin Levering Cary Hall`. |
