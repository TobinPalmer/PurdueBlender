# Exterior & Interior Evidence Coverage Matrix — `bechtel_innovation_design_center_bidc`

- **Building:** Bechtel Innovation Design Center (`BIDC`, `1090 3rd Street`, GIS `FID 912`)
- **Mode:** `exterior_and_interior` (Exterior dossier in [`README.md`](README.md); Interior dossier in [`interior_layout.md`](interior_layout.md))
- **Legend:**
  - `M` = **Measured** directly (`±0.04 m` horizontal from GIS/CAD `G1`/`PLAN1..3`/`D2`/`D5`; `±0.05 m` vertical from 2018 3DEP QL2 LiDAR `L1` or `0.06773 m/course` brick ruler `P04`)
  - `V` = **Verified visually** (direct photographic or high-res orthophoto confirmation from distinct viewpoint)
  - `C` = **Corroborated** (oblique, threshold, operational BEP/policy text `H3`/`H4`, or exterior-through-glazing confirmation)
  - `DI` = **Design-Intent Only** (`R01` pre-completion architectural rendering — never treated as built truth where `P01..P04` or `L1` differ)
  - `E` = **Estimated** (bounded interpolation from adjacent measured floor/window datums or standard commercial interior fit-out; flagged explicitly)

## 1. Exterior Per-Face & Per-Feature Source Coverage Table

| Building Face / Sub-Assembly | `G1` FID 912 | `L1` LiDAR 2018 | `PLAN1..3` CAD | `A01` 2023 3-in | `A02` 2018 Ortho | `A03` 2025 6-in | `A04` Esri z20 | `P01` SW Hero | `P02` SSE Twil. | `P03` S Day | `P04..P06` N Ext | `P07..P23` Int | `R01` (DI) | Net Confidence & Remaining Gap |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Footprint & 24 Perimeter Edges (`e00..e23`)** | `M` | `M` | `M` | `V` | `V` | `V` | `V` | `C` | `C` | `C` | `C` | — | `DI` | **High (`±0.04 m`)** — GIS & 3 CAD plans agree across all steps & fins. |
| **South F2 Outward-Sloped Curtain Wall (`16×5`)** | — | `M` (top) | `M` (span) | `V` (lip) | `V` | `V` | `V` | `V/M` | `V` | `V` | — | `V` (`P08,P09,P11,P14`) | `DI` | **High** — `~9.1°` outward tilt, `16×5` grid, & `+10.42 m` eyebrow locked by 7 views + LiDAR. |
| **SW F2 Sloped Curtain-Wall West Return (`4×5`)** | `M` (`e21`) | `M` | `M` | `C` | `C` | `V` | `C` | `V/M` | `C` | — | — | `V` (`P08,P09,P11`) | `DI` | **High** — `4` columns × `5` rows + wrapping sunshades verified externally (`P01`) & internally (`P08,P09`). |
| **South/SW Tubular Sunshade Louver Racks (`2` tiers)** | — | — | — | `C` | — | — | — | `V/M` | `V` | `V` | — | `C` (`P09,P11`) | `DI` | **High** — `2` racks (`Z≈+7.70, +9.25 m`), `5` blades each, steel outriggers in `P01..P03`. |
| **South Dark Charcoal Canopy & Pier `v11..v14`** | `M` (`e11..13`) | — | `M` | `C` | — | — | — | `V/M` | `V` | `V/M` | — | `C` (`P13` ext) | `DI` | **High** — `Z=+3.35..+3.85 m`, South nose `y=-17.04 m`, LED soffit lights verified in `P01..P03`. |
| **`BECHTEL INNOVATION DESIGN CENTER` Signage** | — | — | — | — | — | — | — | `V/M` | `V` | `V/M` | — | `C` (`P13` ext) | `DI` (differs!) | **High** — Built 2-line brushed-silver pin-mounted letters on Row 1 spandrel (`P01`, `P03`). |
| **South F1 `1H02` Glass Vestibule & Dual Doors** | `M` (`e17..19`) | — | `M` | — | — | — | — | `V` | `C` | `C` | — | `V` (`P07,P15`) | `DI` | **High** — `4` fixed South lites; double doors on BOTH West (`e19`) & East (`e17`) returns. |
| **South F1 Angled (`e14`) & SE (`e10`) Storefronts** | `M` | — | `M` | — | — | — | — | `V` | `V` | `V` | — | `V` (`P15`) | `DI` | **High** — `4` bays (`8` lites) on `e14`; `3` bays w/ **red-brick piers** on `e10` (`P01`, `P02`, `P15`). |
| **East Silver Portal Fin (`v07..v10`, `+10.42 m`)** | `M` (`e07..09`) | `M` | `M` | `V` | `V` | `V` | `V` | `V/M` | `V` | — | — | — | `DI` | **High** — `0.46 m × 1.94 m × 10.42 m` silver blade confirmed in GIS, LiDAR, `P01`, `P02`. |
| **SE Recessed Red-Brick Return (`e06`) & Corner Windows** | `M` | `M` | `M` | `C` | `C` | `C` | `C` | `V` | `V` | — | — | — | `DI` | **High** — Red brick + `122`/`220` corner windows verified in `P01`, `P02`, `PLAN1/2`. |
| **West Silver Metal Wall (`e01`), `24` Slots & Upper Clerestory** | `M` | `M` (`+9.98`) | `M` (24 slots) | `C` | `C` | `V` (oblique!) | `C` | `V/M` | — | — | — | `V` (`P09..12,P20`) | `DI` | **High** — `14` F1 + `10` F2 barcode slots + Course 5 upper clerestory (`P01`, `P09`, `P11`). |
| **NW Stepped Red-Brick Wall (`e03`) & `+10.12 m` Louvers** | `M` | `M` | `M` | `V` | `V` | `V` | `V` | `V` | — | — | — | — | `DI` (taller) | **High** — Windowless red brick (`Z=0..+7.81 m`) + `4`-bay silver louver screen (`Z=+10.12 m`). |
| **North West/Central High-Bay Brick, Coiling Doors & Canopy** | `M` (`e04`) | `M` (`+3.48`, `+7.81`) | `M` | `V` | `V` | `V` | `V` | — | — | — | `M/V` (`P04..06`) | `C` (`P10`) | — | **High** — 32-MP `P04` (`0.06773 m/course`) + North overhead doors + LiDAR canopy. |
| **North East Half (`137B` Duct, `BIDC-5`, NE Canopy, `241`)** | `M` (`e04`) | `M` (`+6.95/+5.54`, `+3.47`, `+10.07`) | `M` | `V` | `V` | `V` | `V` | — | — | — | — | — | — | **Medium-High** — Plan `x`, canopy `Z`, & `137B` duct heights measured; window `Z` estimated (`E`). |
| **East Alley Red-Brick Wall (`e05`, `4` F1 + `7` F2 Windows)** | `M` (`e05`) | `M` (`+10.07`) | `M` (11 wins) | `V` (coping) | `C` | `C` | `C` | `C` (SE) | `C` (SE) | — | — | — | `DI` | **Medium** — No street-level alley photo (`GAP-1`); brick, parapet `Z`, & `11` window `y`-bounds locked; sill/head `Z` (`E`). |
| **Main White TPO Roof (`+9.81 m`), Drains & Parapets** | — | `M` (`1,403` pts) | — | `V/M` | `V` | `V` | `V` | — | — | — | — | — | — | **High** — Bright white TPO, `3` drains, `2` East vents verified across 4 aerials + LiDAR. |
| **Central 5-Sided Atrium Clerestory Monitor (`+11.50..11.61 m`)** | — | `M` (`190` pts) | `M` (void) | `V/M` | `V` | `V` | `V` | — | — | — | — | `V` (`P09,P14`) | — | **High** — Exact 5-sided footprint, shed slope, & South/SW clerestory lites verified. |
| **NW Sunken Mechanical Well (`+7.32 m`) & `2` RTUs** | — | `M` (`228` pts) | `M` (void) | `V` | `V` | `V` | `V` | `V` (screen) | — | — | — | — | — | **High** — Both RTU footprints & tops (`+10.11 m`, `+8.51 m`) + stepped `+7.81 m` N parapet locked. |
| **NE Mechanical Penthouse (`+10.91 m`) & Stacks (`+12.6 m`)** | — | `M` (`25` pts) | `C` (`M137`) | `V` | `V` | `V` | `V` | — | — | — | — | — | — | **High** — Footprint & stack heights directly measured in 2018 QL2 LiDAR + `A01..A04`. |

---

## 2. Interior Spaces, Structure & Glazing-Sightline Source Coverage Table (`interior_layout.md`)

| Interior Level / Zone / Architectural System | `PLAN1..3` & `D5` | `L1` LiDAR | `H3..H4` BEP/Docs | `P01..P03` Ext Glazing | `P07,P10,P12` F1 Shop | `P15,P17,P23` F1 Hall/Stair | `P18..P20` F1 CNC/Hot | `P08,P09,P14` F2 Atrium | `P11,P16,P21` F2 Studios | `P22` Bsmt | Net Confidence & Remaining Gap |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Floor Levels (`0.00`, `+4.65`, `+7.32`, `+9.81`, `+11.55 m`)** | `C` | `M` | `C` (3 lvls) | `V/M` (`+4.65` Row 2) | `V` | `V` (`+3.25` portals) | `V` (`+4.25` deck) | `V` (`+4.65`, `+7.95` cloud) | `V` (`+9.60` joists) | `C` (`~-4.20`) | **High (`±0.08 m`)** — F2 slab aligns flush with Row 1/Row 2 mullion (`+4.65 m`). |
| **Structural Column Grid (`7` Tilted S, `3` Raw Atrium, Ortho HSS)** | `M` (`D5`) | — | — | `V` (7 tilted cols) | `V` | `V` | `V` | `V` (`3` raw W-cols + tilted) | `V` (W/N HSS cols) | `V` (sq conc.) | **High** — Positions measured in `D5`; all 3 column finishes verified in photos. |
| **5-Sided Central Atrium Void & Clerestory Monitor Throat** | `M` (`PLAN2,D5`) | `M` (`+11.61`) | — | `C` | `V` (`P07,P10`) | `V` (`P17`) | `V` (`P19`) | `V` (`P08,P09,P14`) | `V` (`P21` glass) | — | **High** — Exact 5-sided void, glass/stainless rails, & curved grey cloud locked. |
| **Twin-Lane Angled Monumental Stair (`1S01/2S01` & `BS01` cap)** | `M` (`30°`, `3.2 m`) | — | `C` | `V` (`P01` `e14`) | `V` (`P07`) | `V` (`P17` frontal!) | — | `V` (`P09` top landing) | — | `V` (`P22` `BS01`) | **High** — `1.55 m` W up-flight (`2×13` risers) + E `BS01` opening under `203C` dark soffit. |
| **NE Enclosed Fire Stair (`1S02/2S02`) & `1E01/2E01` Elevator** | `M` (`D5`) | — | `C` | — | — | `V` (`P23` `1E01`) | — | — | — | — | **High** — `1E01` `200×200` grey block front & wide stainless doors (`P23`); `1S02` dogleg (`M`). |
| **F1 `1H02` Vestibule & `1H01` South Reclaimed-Oak Corridor** | `M` (`PLAN1,D5`) | — | `C` | `V` (`P01..P03`) | `V` (`P07,P10`) | `V` (`P15` hero!) | — | — | — | — | **High** — `5` oak inverted-U portals, Tectum ceiling, diagonal LEDs, `y=-10.78` shop glass, D-tables (`P15`). |
| **F1 `103` Gene Haas Mfg, `103A` Lime Office & `103B` Hot Work** | `M` (`PLAN1,D5`) | — | `V` (`H4`) | `V` (`P01,P03`) | `V` (`P07,P10,P12`) | `V` (`P15` glass) | `V` (`P18..P20`) | — | — | — | **High** — Glossy grey epoxy floor, grey/cyan/lime slotted CMU, `103B` white tile (`P20`). |
| **F1 `137` High Bay (`+7.32 m`), `M137`, `137B` Paint & `143` Recv.** | `M` (`PLAN1/2,D5`) | `M` (`+7.32`) | `V` (`H3,H4`) | — | `C` (`P10` door) | — | — | `C` (`P14` N glass) | `V` (`P16` 2-tier win) | — | **Medium-High** — `137` double-height void, N doors/transoms, & F2 overlook windows locked; `137B`/`143` fit-out (`E`). |
| **F1 East Support Band (`122` Conf, `124/126`, `128`, `130/132`)** | `M` (`PLAN1,D5`) | — | `V` (`H4`) | `V` (`P01,P02` `122`) | — | — | — | — | `C` (`P21` F2 match) | — | **Medium** — Exact walls/doors/glass in `D5`; `122` cyan accent in `P01/P02`; interior furniture (`E`). |
| **F2 `2H01` Lounge, `203A–C` Meeting Pods & `221` Magenta Cafe** | `M` (`PLAN2,D5`) | — | `V` (`H4`) | `V` (`P01,P02` clear!) | — | — | — | `V` (`P08,P09,P14`) | `V` (`P11`) | — | **High** — Cyan U-banquette, purple chairs, oak piers, & vivid magenta `221 Cafe` verified inside & out. |
| **F2 `203` Design Studio & `229` Printing/Prototyping Lab** | `M` (`PLAN2,D5`) | — | `V` (`H4`) | `C` (`P01`) | — | — | — | `V` (`P08,P09,P14`) | `V` (`P11,P16,P21`) | — | **High** — White 6-seat CAD islands (`P08`), `229` red-orange entry (`P16`), dark vinyl & 3D printer benches (`P21`). |
| **F2 East/North Band (`220` Conf, `222/225` Off., `230/232`, `241` PESC)** | `M` (`PLAN2,D5`) | — | `V` (`H4`) | `V` (`P01,P02` `220`) | — | — | — | — | `V` (`P21` `230/232` wall) | — | **Medium-High** — `230/232` wavy 3D white tile & water coolers (`P21`), `220` cyan wall (`P01`), `241` PESC/Fabrics (`H4`); closed office desks (`E`). |
| **Exterior-Through-Glazing Sightline Elements (South, SW, West)** | `M` (`D5`) | — | — | `V` (`P01..P03`) | `V` | `V` (`P15,P17`) | `V` | `V` (`P08,P09,P14`) | `V` (`P11`) | — | **High** — Every color, column, soffit, stair rail, & pier visible from 3rd/Russell is cross-locked. |
| **Below-Grade Basement (`B003..B041`, `BH01`, `BS01`)** | `M` (`PLAN3,D5`) | `C` (no wells) | `V` (`H3,H4`) | — | — | `C` (`P17` `BS01`) | — | — | — | `V` (`P22` `BH01`) | **High (Documented Exclusion)** — Full room map & `P22` finishes recorded; unmodeled per `sp_render.py` `Z>=0` rule. |

---

## 3. Multi-Viewpoint Independence & Provenance Audit
- **Distinct Camera Positions Logged (`viewpoint_log.json`):** `27` total (`6` exterior street/plaza + `1` exterior across-street from inside HCRN `VP-13` + `4` independent aerial sensor collects `VP-A01..A04` + `16` distinct interior camera positions `VP-07..VP-12`, `VP-14..VP-23` spanning Floor 1, Floor 2, Elevator `1E01`, and Basement `BH01`).
- **Provenance Quarantine (`P13` & `R01`):** `P13` (`BIDC-BEP-Foul-weather-gathering-spot.jpg`) is explicitly flagged as photographed inside Honors College North looking NE at BIDC (`interior_layout.md` §1.2), and `R01` remains quarantined as `design_intent_only: true`.
