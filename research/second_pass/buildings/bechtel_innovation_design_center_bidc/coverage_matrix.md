# Exterior Evidence Coverage Matrix — `bechtel_innovation_design_center_bidc`

- **Building:** Bechtel Innovation Design Center (`BIDC`, `1090 3rd Street`, GIS `FID 912`)
- **Mode:** `exterior_only`
- **Legend:**
  - `M` = **Measured** directly (`±0.04 m` horizontal from GIS/CAD `G1`/`PLAN1..2`; `±0.05 m` vertical from 2018 3DEP QL2 LiDAR `L1` or `0.06773 m/course` brick ruler `P04`)
  - `V` = **Verified visually** (direct photographic or high-res orthophoto confirmation from distinct viewpoint)
  - `C` = **Corroborated** (oblique, threshold, or interior-through-glazing confirmation)
  - `DI` = **Design-Intent Only** (`R01` pre-completion architectural rendering — never treated as built truth where `P01..P04` or `L1` differ)
  - `E` = **Estimated** (bounded interpolation from adjacent measured floor/window datums; flagged in `README.md` §4 & §8)

## 1. Per-Face & Per-Feature Source Coverage Table

| Building Face / Sub-Assembly | `G1` FID 912 | `L1` LiDAR 2018 | `PLAN1..3` CAD | `A01` 2023 3-in | `A02` 2018 Ortho | `A03` 2025 6-in | `A04` Esri z20 | `P01` SW Hero | `P02` SSE Twil. | `P03` S Day | `P04..P06` N Ext | `P07..P13` Int | `R01` (DI) | Net Confidence & Remaining Gap |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Footprint & 24 Perimeter Edges (`e00..e23`)** | `M` | `M` | `M` | `V` | `V` | `V` | `V` | `C` | `C` | `C` | `C` | — | `DI` | **High (`±0.04 m`)** — GIS & 3 CAD plans agree across all steps & fins. |
| **South F2 Outward-Sloped Curtain Wall (`16×5`)** | — | `M` (top) | `M` (span) | `V` (lip) | `V` | `V` | `V` | `V/M` | `V` | `V` | — | `V` (`P08,P11`) | `DI` | **High** — `~9.1°` outward tilt, `16×5` grid, & `+10.42 m` eyebrow locked by 6 views + LiDAR. |
| **SW F2 Sloped Curtain-Wall West Return (`4×5`)** | `M` (`e21`) | `M` | `M` | `C` | `C` | `V` | `C` | `V/M` | `C` | — | — | `V` (`P08`) | `DI` | **High** — `4` columns × `5` rows + wrapping sunshades verified externally (`P01`) & internally (`P08`). |
| **South/SW Tubular Sunshade Louver Racks (`2` tiers)** | — | — | — | `C` | — | — | — | `V/M` | `V` | `V` | — | `C` (`P11`) | `DI` | **High** — `2` racks (`Z≈+7.70, +9.25 m`), `5` blades each, steel outriggers in `P01..P03`. |
| **South Dark Charcoal Canopy & Pier `v11..v14`** | `M` (`e11..13`) | — | `M` | `C` | — | — | — | `V/M` | `V` | `V/M` | — | `C` (`P13`) | `DI` | **High** — `Z=+3.35..+3.85 m`, South nose `y=-17.04 m`, LED soffit lights verified in `P01..P03`. |
| **`BECHTEL INNOVATION DESIGN CENTER` Signage** | — | — | — | — | — | — | — | `V/M` | `V` | `V/M` | — | — | `DI` (differs!) | **High** — Built 2-line brushed-silver pin-mounted letters on Row 1 spandrel (`P01`, `P03`). |
| **South F1 `1H02` Glass Vestibule & Dual Doors** | `M` (`e17..19`) | — | `M` | — | — | — | — | `V` | `C` | `C` | — | `C` (`P10`) | `DI` | **High** — `4` fixed South lites; double doors on BOTH West (`e19`) & East (`e17`) returns. |
| **South F1 Angled (`e14`) & SE (`e10`) Storefronts** | `M` | — | `M` | — | — | — | — | `V` | `V` | `V` | — | `V` (`P13`) | `DI` | **High** — `4` bays (`8` lites) on `e14`; `3` bays w/ **red-brick piers** on `e10` (`P01`, `P02`). |
| **East Silver Portal Fin (`v07..v10`, `+10.42 m`)** | `M` (`e07..09`) | `M` | `M` | `V` | `V` | `V` | `V` | `V/M` | `V` | — | — | — | `DI` | **High** — `0.46 m × 1.94 m × 10.42 m` silver blade confirmed in GIS, LiDAR, `P01`, `P02`. |
| **SE Recessed Red-Brick Return (`e06`) & Corner Windows** | `M` | `M` | `M` | `C` | `C` | `C` | `C` | `V` | `V` | — | — | — | `DI` | **High** — Red brick + `122`/`220` corner windows verified in `P01`, `P02`, `PLAN1/2`. |
| **West Silver Metal Wall (`e01`) & `14` F1 + `10` F2 Slots** | `M` | `M` (`+9.98`) | `M` (24 slots) | `C` | `C` | `V` (oblique!) | `C` | `V/M` | — | — | — | `V` (`P08..10,12`) | `DI` | **High** — All `24` barcode slot `y`-bounds measured in CAD & cross-checked in `P01`, `A03`, `P08..12`. |
| **NW Stepped Red-Brick Wall (`e03`) & `+10.12 m` Louvers** | `M` | `M` | `M` | `V` | `V` | `V` | `V` | `V` | — | — | — | — | `DI` (taller) | **High** — Windowless red brick (`Z=0..+7.81 m`) + `4`-bay silver louver screen (`Z=+10.12 m`). |
| **North West/Central High-Bay Brick, Coiling Doors & Canopy** | `M` (`e04`) | `M` (`+3.48`, `+7.81`) | `M` | `V` | `V` | `V` | `V` | — | — | — | `M/V` (`P04..06`) | `V` (`P07`) | — | **High** — 32-MP `P04` (`0.06773 m/course`) + `P07` upper clerestory transoms + LiDAR canopy. |
| **North East Half (`137B` Duct, `BIDC-5`, NE Canopy, `241`)** | `M` (`e04`) | `M` (`+6.95/+5.54`, `+3.47`, `+10.07`) | `M` | `V` | `V` | `V` | `V` | — | — | — | — | — | — | **Medium-High** — Plan `x`, canopy `Z`, & `137B` duct heights measured; window `Z` estimated (`E`). |
| **East Alley Red-Brick Wall (`e05`, `4` F1 + `7` F2 Windows)** | `M` (`e05`) | `M` (`+10.07`) | `M` (11 wins) | `V` (coping) | `C` | `C` | `C` | `C` (SE) | `C` (SE) | — | — | — | `DI` | **Medium** — No street-level alley photo (`GAP-1`); brick material, parapet `Z`, & all `11` window `y`-bounds locked; sill/head `Z` estimated (`E`). |
| **Main White TPO Roof (`+9.81 m`), Drains & Parapets** | — | `M` (`1,403` pts) | — | `V/M` | `V` | `V` | `V` | — | — | — | — | — | — | **High** — Bright white TPO, `3` drains, `2` East vents verified across 4 aerials + LiDAR. |
| **Central 5-Sided Atrium Clerestory Monitor (`+11.50..11.61 m`)** | — | `M` (`190` pts) | `M` (void) | `V/M` | `V` | `V` | `V` | — | — | — | — | `C` (`P09`) | — | **High** — Exact 5-sided footprint, shed slope, & South/SW clerestory lites verified. |
| **NW Sunken Mechanical Well (`+7.32 m`) & `2` RTUs** | — | `M` (`228` pts) | `M` (void) | `V` | `V` | `V` | `V` | `V` (screen) | — | — | — | — | — | **High** — Both RTU footprints & tops (`+10.11 m`, `+8.51 m`) + stepped `+7.81 m` N parapet locked. |
| **NE Mechanical Penthouse (`+10.91 m`) & Stacks (`+12.6 m`)** | — | `M` (`25` pts) | `C` (`M137`) | `V` | `V` | `V` | `V` | — | — | — | — | — | — | **High** — Footprint & stack heights directly measured in 2018 QL2 LiDAR + `A01..A04`. |

## 2. Multi-Viewpoint Independence Check (Research Standard §2)
- **Distinct Exterior Camera Positions:** `6` (`VP-01` SW corner 2-pt architectural, `VP-02` SSE 3rd St sidewalk, `VP-03` South entry plaza close-up, `VP-04` North Plaza looking SE at `e04`, `VP-05` North Door #2 looking NNE, `VP-06` North Door #1 looking NW) + `4` independent aerial sensor collects (`VP-A01` IGIO 2023 3-in, `VP-A02` IGIO 2018, `VP-A03` IGIO 2025 6-in oblique-west, `VP-A04` Esri z20 nadir) + `7` interior glazing-verification cameras (`VP-07..VP-13`).
- **Open Street-Level APIs Checked & Logged:** KartaView (`api.openstreetcam.org` SSL mismatch / `api.kartaview.org` HTTP 401) and Panoramax (`api.panoramax.xyz` `0` items within bbox) had no open street-level sequences on 3rd or Russell Streets; compensated completely via official Shive-Hattery (`P01`, `P08..P10`), Purdue Newsroom (`P03`), and high-resolution Purdue BIDC native photos (`P02`, `P04..P07`, `P11..P13`, up to `6960×4640 px`) plus IGIO 3-inch/6-inch orthophotos (`A01..A03`).
