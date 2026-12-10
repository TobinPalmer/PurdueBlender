# Second-Pass Interior Layout Plan — Wood Street Parking Garage (`PGW`, `massing_wood_street_garage_pgw_2fa056e`)

- **Building:** Wood Street Parking Garage (`PGW`, Purdue Building No. `1140`, `GIS_BID = BID0000793`, `FID 254`, `120 S Grant Street`, West Lafayette, IN 47907)
- **Primary Evidence Grounding:** `audit/massing_wood_street_garage_pgw_2fa056e/second_pass/sources/s01..s13` — specifically interior clear-span double-tee deck photos (`S08`), roof deck concrete/ramp wall/bollard/striping photos (`S06`, `S07`), ground vehicular gate/clearance bar (`S09`), 2023 `3-in` Esri orthophoto (`S10`), multi-epoch IGIO orthos (`S11`, `S12`), dusk stairwell lighting (`S03`, `S04`, `S05`), and `37,770`-point 2018 3DEP LiDAR elevation sections (`S13`).
- **Coordinate System & Ground Rule:** Local rotated structural frame `(u, v, z)` aligned to the exact `179.5°` GIS `FID 254` bearing (`0.55°` CCW from cardinal N–S), preserving all 18 GIS vertices (`X ∈ [-19.372, +19.372] m`, `Y ∈ [-60.413, +60.413] m`, `Z >= 0.000 m`). Below-grade `Deck 1` subterranean tunnel/basement portion (`z < 0`) is omitted to preserve the strict `z >= 0.00 m` campus ground plane rule; Ground (`Level 1` / `Deck 2` entry) through Open-Air Roof (`Level 7` / `Deck 8`) are modeled completely as a continuous, walkable, driveable multi-deck structure.

---

## 1. Structural & Double-Helix Circulation System (`Decks 2–8`, `Z = 0.00..21.85 m`)

### 1.1 Clear-Span Precast Double-Tee Bay Grid (`S08`, `S12`)
- **Zero Mid-Aisle Columns (`D-07`):** Both the **West Bay (`u ∈ [-16.20, +0.90] m`, clear span `17.10 m = 56'-1"`)** and **East Bay (`u ∈ [+1.60, +18.70] m`, clear span `17.10 m`)** are 100% column-free, matching `S08`.
- **Structural Support Lines:**
  1. **West Exterior Column Line (`G01`–`G14`, `14` columns, `13` bays `24' + 4×32' + 3×24' + 4×32' + 24'`)** along the West perimeter (`u ≈ -16.20 m`).
  2. **Central Spine Line (`u ≈ +1.25 m`):** `14` interior precast concrete columns (`0.60 × 0.60 m`, safety-yellow lower bumper paint `0.00..1.20 m` above each deck, level/zone signage plaques on East & West faces) supporting continuous **inverted-T precast ledger girders** and the **`1.08 m`-tall central concrete ramp divider shear wall** across `v ∈ [-45.0, -4.0] m` and `v ∈ [+4.0, +45.0] m`.
  3. **East Exterior Column Line (`G01`–`G14`, `14` columns)** along the East perimeter (`u ≈ +18.70 m`).
- **Precast Double-Tee Soffits (`S08`):** Every suspended ceiling carries transverse precast double-tee stem ribs spaced `1.52 m` (`5'-0"`) O.C. spanning clear from outer spandrel ledger to central inverted-T girder (`stem depth 0.56 m`, soffit clearance `>= 2.28 m` > `7'-2"` [`2.18 m`] posted clearance).

### 1.2 Antisymmetric (`180°` Point-Symmetric) Continuous Split-Ramp Helix (`S10`, `S13`)
- **Story Module:** `H_STORY = 3.048 m` (`10'-0"`). Seven suspended deck loops (`k = 0..6`, representing `Level 2` through open-air `Roof Level 8`) above the continuous level `Ground / Level 1` floor slab (`z = 0.00..0.18 m`).
- **Elevation Profile (`ramp_dz(s)` along travel coordinate `s`):**
  - **West Bay (Northbound Up-Ramp, `s = +v`):** Horizontal turnaround at South (`v ∈ [-57.5, -45.0] m`, `dz = 0.00 m`), continuous `+3.33%` ramp northward across `v ∈ [-45.0, +45.0] m` (passing through Central Crown `v = 0` at `dz = +1.524 m` and West Step `G06` `v = +11.0 m` at `dz = +1.70 m` on top deck / `-1.35 m` drop to `k-1` emerging north of `G06`), meeting horizontal North turnaround (`v ∈ [+45.0, +57.5] m`, `dz = +3.048 m`).
  - **East Bay (Southbound Up-Ramp, `s = -v`):** Exact `180°` rotational mirror — horizontal North turnaround (`dz = 0.00 m`), continuous `+3.33%` ramp southward across `v ∈ [+45.0, -45.0] m` (passing Central Crown `v = 0` flush with West Bay at `dz = +1.524 m`, terminating on top deck at East Step `G09` `v = -11.0 m` at `dz = +1.70 m` with `-1.35 m` drop to `k-1` emerging south of `G09`), meeting horizontal South turnaround (`dz = +3.048 m`).
  - **Central High Crown Crossover (`Bay 07`, `v ∈ [-4.0, +4.0] m`):** Open `8.0 m` gap in central shear wall allowing flush E–W vehicle crossover between West and East bays at every level (`S10`).

---

## 2. Floor-by-Floor Functional Program & Equipment Schedule

### 2.1 Ground Entry Level (`Level 1 / Entry Apron`, `Z = 0.18 m`)
- **South (`W. Wood St`) Inbound `ENTER` Portal (`u ∈ [-9.8, -4.6] m, v = -57.6 m`, `S09`, `S10`):**
  - Overhead hanging yellow-and-black **`MAX CLEARANCE 7'-2"`** steel clearance bar on twin hanger rods (`z = 2.22 m`) + crisp `ENTER — WOOD STREET GARAGE` portal header plaque.
  - Safety-yellow steel pipe bollards flanking jambs, concrete gate island, automated **ticket/permit dispenser kiosk** (illuminated display screen + card reader), and **red-and-white striped mechanical barrier gate arm**.
  - Gentle entry ramp (`v = -57.5 -> -45.0 m`) connecting ground apron cleanly to `Deck 2` South turnaround (`z = 0.91 m`).
- **South (`W. Wood St`) 2-Lane Outbound `EXIT` Portal & Booth (`u ∈ [+6.4, +14.9] m, v = -57.6 m`, `S10`):**
  - Dual outbound exit lanes divided by a raised `1.10 m`-wide concrete center island carrying twin pay-on-exit card/ticket kiosks, safety-yellow protective bollards, and dual red-and-white barrier gate arms.
  - Overhead `EXIT` / `CLEARANCE 7'-2"` header signage.
  - Freestanding **white rectangular cashier/attendant exit booth** (`2.2 × 1.8 × 2.55 m`) positioned on the SE apron at `(+16.5, -60.0) m` with wraparound dark-bronze glazed service window band, interior desk counter, and flat overhanging fascia roof (`S10`).
- **West (`S. Grant St`) Bay `W01` 2-Lane Portal (`v ∈ [+50.0, +57.3] m, u = -16.4 m`, `S02`, `S03`, `S10`):**
  - Full-bay ground vehicular portal immediately south of NW Core `T2`, with `7'-2" CLEARANCE` hanging bar, paired yellow steel pipe bollards at jambs, curved white steel pipe pedestrian guardrails along the north sidewalk edge, and automated permit gate arm.
- **West (`S. Grant St`) Bay `W08` Lower-Level Portal (`v ∈ [-10.9, -3.6] m, u = -16.1 m`, `S04`, `S05`, `S10`):**
  - Full-bay vehicular lower-deck entry immediately south of Mid-West Tower `T1`, with yellow steel pipe bollards, hanging `7'-2" CLEARANCE` bar, and interior drive aisle access.
- **Ground Floor Parking & ADA Zone (`Level 1`):**
  - Painted white `~65°` angled parking stalls along East & West rows, dedicated **ADA blue accessible parking stalls + diagonal hatched access aisles + upright ADA pole signs** immediately adjacent to `T2` (NW Core `PGW1` ADA Lobby) and `T1` (Mid-West Elevator Lobby).

### 2.2 Suspended Parking Decks (`Levels 2–7` / `Decks 2–7`, `S08`)
- **Parking Striping & Wayfinding:**
  - `4` rows of crisp painted white `~65°` angled parking stall lines (`2.75 m` stall width × `5.20 m` depth) along West outer, West inner, East inner, and East outer edges, plus painted white **directional drive-lane arrows** (one-way North on West Bay, one-way South on East Bay, curved turnaround arrows at N/S crossovers).
  - Precast concrete wheel stops along perimeter spandrel walls & ADA stalls.
  - **Overhead Hanging Wayfinding Signs** (`black/gold Purdue standard`: `EXIT • ELEVATORS • STAIRS`, `UP TO NEXT LEVEL ->`, `<- DOWN TO EXIT`) suspended from double-tee soffits at central crossovers and turnaround approaches.
  - **Column Level/Zone Plaques** (`LEVEL 2 / 3 / 4 / 5 / 6 / 7` color-coded packed RGBA plaques) mounted on central spine columns at eye level (`z_deck + 1.45..1.95 m`), above `1.20 m`-high safety-yellow column bumper paint.
- **Lighting & Life Safety (`S04`, `S05`, `S08`):**
  - Continuous rows of low-profile **linear LED/vapor-tight garage ceiling luminaires** (`1.50 m` brushed-aluminum housing + frosted warm-white diffuser, backed by camera-invisible Cycles AREA lights calibrated to warm `~3000K` garage illumination) centered along West & East drive aisles beneath the double-tee ribs.
  - Vertical **red fire standpipes** with Siamese/hose valves in stairwell corners and wall-mounted **red fire extinguisher cabinets** on spine columns near `T1`, `T2`, and `T3`.

### 2.3 Open-Air Roof Deck (`Deck 8` / `Level 8`, `Z = 17.85..20.90 m`, `S06`, `S07`, `S10`, `S13`)
- **Bare Light-Grey Broom-Finished Concrete Slab (`NEVER black asphalt!`):**
  - `4` longitudinal rows of crisp white `~65°` angled parking stalls (`~112` stalls total), black longitudinal elastomeric expansion joint strip, and `N/S` curved turnaround markings (`S06`, `S10`).
- **Central Ramp Divider Shear Wall & L-Shaped Step Guardwalls (`S06`, `S07`, `S10`):**
  - `0.32 m`-thick × `1.08 m`-tall warm-buff precast concrete central wall (`v ∈ [-45, -4] m` & `[+4, +45] m`) + L-shaped transverse return walls enclosing the 1-story drops at `G06` (`v = +11.0 m`, West Bay) and `G09` (`v = -11.0 m`, East Bay), capped with `0.38 m`-wide pale concrete coping blocks.
- **Paired White Steel Pipe Bollards (`S06`, `S07`):**
  - Pairs of painted white steel pipe bollards (`Ø 0.11 m × 1.00 m`) standing in front of the central concrete divider wall at every stall bay (`~3.0 m` spacing).
- **8 Central Spine Light Poles (`S06`, `S10`, `S13`):**
  - Tapered dark-bronze square steel poles on `0.60 m` cylindrical concrete bases at `v = -50, -40, -30, -10, +10, +30, +40, +50 m` along the central spine (`u ≈ +1.25 m`), rising `5.2 m` above the deck (`+24.4..+26.1 m`) with twin horizontal dark-bronze "shoebox" LED cutoff luminaires aimed East & West.

---

## 3. Three Glazed Perimeter Circulation Towers (`T1`, `T2`, `T3`)

All three perimeter towers sit on their exact GIS `FID 254` vertex projections and contain **true full-height walkable interiors visible through dark smoked-bronze curtainwalls (`S01`–`S05`)**:

1. **`T2` — Northwest Elevator & Stair Core (`v01`–`v07`, `Z = 0.00..27.83 m`, `S02`, `S03`, `S13`):**
   - **Ground Floor (`PGW1` ADA Pedestrian Lobby):** Dark-bronze glazed double entry doors on the North face (`u ≈ -13.1 m, v = +60.0 m`), smooth terrazzo/concrete lobby floor, directory plaque (`WOOD STREET PARKING GARAGE • PGW • LEVELS 1–8 • TUNNEL ACCESS`), flush LED ceiling domes.
   - **Twin Passenger Elevators (West Shaft, `u ∈ [-16.3, -12.0] m`, rising to `+27.83 m` overrun penthouse):** At every level (`Levels 1–8`), enclosed white-painted elevator vestibule facing the garage deck with **twin brushed-stainless split elevator doors**, dark-bronze door frames, wall-mounted stainless **hall call button stations**, illuminated floor position indicators above doors, and `LEVEL X — ELEVATORS` signage.
   - **Glazed Switchback Stairwell (East Shaft, `u ∈ [-11.9, -7.1] m`, rising to `+23.80 m` w/ `35°` raked east shoulder):** Full-height open concrete switchback stair flights connecting every `3.048 m` level, intermediate half-landings right behind the two smoked-bronze North curtainwall slots, tubular dark-steel guardrails/balusters/handrails, and warm `~2800K` ceiling landing luminaires (`S03`).
2. **`T1` — Mid-West Glazed Elevator/Stair Tower (`v15`–`v00`, `Z = 0.00..23.78 m`, `S01`, `S03`–`S05`, `S13`):**
   - Ground-level S. Grant St dark-bronze glazed lobby entrance door + transom (`u = -19.35 m`), enclosed lobby landings at every level (`Levels 1–8`) with clean brushed-stainless elevator door + switchback concrete stairs & steel handrails rising cleanly behind the full-height central West curtainwall and North/South glazed return slots, lit by warm landing fixtures (`S03`, `S04`, `S05`).
3. **`T3` — Southwest Glazed Stair Tower (`v10`–`v13`, `Z = 0.00..22.34 m`, `S01`, `S10`, `S13`):**
   - Ground-level SW corner dark-bronze glazed exit/entry door, continuous full-height switchback concrete stair flights (`Levels 1–8`) with intermediate half-landings wrapping the corner smoked-bronze curtainwall (`2` West panes × `2` South panes + recessed East glass slot), tubular dark-steel guardrails & handrails, red fire standpipe riser, and warm landing luminaires (`S01`).

---

## 4. Packed Procedural/RGBA Texture Plan (0 External / `/tmp` Paths)
All signage & wayfinding graphics will be generated at `2×` resolution with crisp TrueType typography (`PIL`/`ImageDraw`), saved under `audit/massing_wood_street_garage_pgw_2fa056e/second_pass/revision_r01/textures/`, packed into the `.blend` (`bpy.ops.file.pack_all()`), and stripped of temporary paths (`img.filepath = ""`):
1. `pgw_clearance_bar.png` — High-visibility yellow/black `MAX CLEARANCE 7'-2"` bar graphic.
2. `pgw_portal_enter_exit.png` — Purdue black-and-gold portal header signs (`WOOD STREET GARAGE • ENTER`, `EXIT • THANK YOU`, `PERMIT / PAY ENTRY`).
3. `pgw_wayfinding_sign.png` — Black-and-gold overhead directional wayfinding (`EXIT • ELEVATORS • STAIRS`).
4. `pgw_level_plaques.png` — Color-coded atlas for `LEVEL 1` through `LEVEL 8 ROOF` column markers + ADA Accessible Parking signage.
5. `pgw_elevator_directory.png` — Brushed-gold framed `WOOD STREET PARKING GARAGE (PGW) • ELEVATOR DIRECTORY` plaque for `T2` & `T1` elevator lobbies.
