# Exterior Discrepancy Checklist — Acacia (`massing_house_301841251_8a9a05b`)

**Baseline Asset:** `modular/buildings/massing_house_301841251_8a9a05b.blend`  
**Baseline Git LFS SHA-256:** `ab95fa4f704d7955f49ea355d79b7497b61f2fbbda8132f7882edeaeb12a04b9` (`306,628` bytes; `509` objects in `manifest.json`: `502` meshes + curves/font + `AssetRoot_massing_house_301841251_8a9a05b`)  
**First-Pass Builder:** `modular/buildings/build_massing_house_301841251_8a9a05b.py` (first-pass score `8.35/10` in `audit/acacia/independent_grade_r2/result.json`)  
**Known Baseline Renders Inspected:** `audit/acacia/exterior.png` (West elevation) and `audit/acacia/interior.png` (1F plan cutaway); side-by-side comparison saved in `audit/massing_house_301841251_8a9a05b/second_pass/sources/s15_baseline_vs_evidence_discrepancy_sheet.jpg` (`S15`)  
**Mode:** `exterior_and_interior` (`AGENT.md` target `10/10` on both exterior and interior rubrics, minimum acceptance `≥ 9.5/10` with all 7 gates passing)

---

## 1. Baseline Gate & Structural Contract Issues (Fix First)

| Gate | Baseline Status | Concrete Defect in Baseline (`ab95fa4f...`) | Required Second-Pass Fix |
|---|---|---|---|
| **`collection` (`AssetRoot` at identity)** | **AT RISK / FAIL** | `manifest.json` lists root object as `AssetRoot_massing_house_301841251_8a9a05b` (whereas `build_massing_house_301841251_8a9a05b.py` had no `AssetRoot` at all and wrote campus coordinates before localization). Reviewer Gate 9 (`AGENT_BRIEF.md` §5, §10) requires exact **`AssetRoot`** at `(0, 0, 0)` identity transform inside `Asset_massing_house_301841251_8a9a05b` in local metres around `placement_origin_xy_m = [-325.729233, 363.031082]`. | Use `sp_kit.py`'s `Asset` helper (or explicitly create `AssetRoot` at `(0,0,0)` identity in local coordinates) and verify via `tools/fresh_open_check.py`. |
| **`no_footprint_regression`** | **PARTIAL (`IoU 0.933`)** | Baseline extruded only the 10-vertex `OSM way/301841251` ring (`Y_min = -20.895 m`), cutting off the southernmost `3.15 m` of **Purdue GIS `FID 791/703`** (`Y_min = -24.042 m`), which omits both the **SE Crenellated Castle Stair Tower (`V02–V05`)** and the **1-story SW Quoined Sun Room + 2F Rooftop Deck**! | Model the full verified 5-subvolume footprint (`Vol. A–E`) matching Purdue GIS `FID 791` (`X ∈ [-8.90, +10.45] m, Y ∈ [-24.04, +7.55] m`, plus West portico steps/patios inside `X >= -10.15 m`), and document the GIS `FID 791` southern bounds in `TODO_handoff.md`. |
| **`no_unresolved_material_discrepancy`** | **FAIL** | Baseline (`S15` top-left) models an invented `4.2 × 6.0 m` solid windowless NW brick box instead of the `19.15 × 6.10 m` 3-story crenellated North Tower, extrudes a uniform `9.45 m` 3-story box instead of the `12:12` asymmetric catslide roof (`+6.60 m` W eave / `+3.45 m` E eave / `+12.27 m` ridge), puts 0 dormers on the East (`vs. 11`), 3 boxy dormers on the West (`vs. 2`), a 4-post white pergola (`vs. brick/stone ACACIA portico + 4 patio piers`), fake diagonal braces, and zero South/SE architecture. | Rebuild all 5 exterior subvolumes, roofs, dormers, entrances, trim, and materials from scratch to the dossier specifications while preserving/aligning interior glazing support (`AGENT_BRIEF.md` §1.6). |

---

## 2. Prioritized Exterior Discrepancies Ranked by Rubric Impact

### Priority 1 — Proportions, Subvolumes, Asymmetric Catslide Roof, and Dormer Count (`2.0 pts`)

1. **D-01: Missing Full-Width `19.15 × 6.10 m` 3-Story Flat-Roofed Crenellated North Tower (`Vol. A`) vs. Fake `4.2 × 6.0 m` Windowless NW Cube.**
   - *Baseline (`S15`):* Placed a `4.2 × 6.0 × 13.3 m` completely windowless brick cube (`Northwest brick tower`) at the NW corner while extending the pitched gable roof across the rest of the North end!
   - *Evidence (`S01`–`S03`, `S05`, `S07`, `S09`–`S12`, `D01`–`D03`):* The entire northern `6.10 m` (`Y ∈ [+1.45, +7.55] m`) across the **full `19.15 m` E–W building width (`X ∈ [-8.90, +10.25] m`)** is a **3-story flat-roofed red-brick wing** (`white TPO deck at Z = +9.70 m`, stone-coped **crenellated parapet at `Z = +10.45 m`** — `2.85 m` *lower* than baseline's `13.6 m` tower!) with two continuous limestone belt courses (`+3.44 m`, `+9.75 m`), `2×3` West windows, `6×3` North windows, `3` South return windows, and `1×3` East windows.
2. **D-02: Wrong Main Wall Story Height (`9.45 m` Symmetric 3-Story Box vs. Asymmetric `12:12` Tudor Catslide Roof: `+6.60 m` West 2-Story Eave, `+12.27 m` Ridge, `+3.45 m` East 1-Story Eave).**
   - *Baseline:* Extruded `House_301841251` uniformly to `Z = 9.45 m` with 3 stacked wall window rows on West, East, and North, topped by a shallow symmetric gable to `14.25 m`.
   - *Evidence (`S01`–`S05`, `S09`–`S12` LiDAR `RMSE = 0.069–0.084 m`):*
     - **Main Roof Pitch:** Exact **`45.0° / 45.2°` (`12:12`)** slopes meeting at **`X_ridge = +1.52 m, Z_ridge = +12.27 m`** (northern `3.65 m` sub-bay `Y ∈ [-2.20, +1.45] m` steps down to **`Z_ridge = +11.30 m`** behind a white-coped stepped firewall at `Y = -2.20 m`, `S02`, `S03`, `S10`, `S12`).
     - **West Wall (`X = -4.15 m`):** Has **ONLY TWO FULL WALL STORIES** (`1F` brick + `2F` half-timber) up to **`Z_west_eave = +6.60 m`**; the 3rd floor is wholly inside the `12:12` roof lit by dormers!
     - **East Wall (`X = +10.45 m`):** Sweeps down as an **asymmetric `12:12` catslide roof** all the way to **`Z_east_eave = +3.45 m`** above a **1-story brick `STUDY HALL` wall** (`Assessor FID 160617`)!
3. **D-03: Completely Wrong Dormer Counts (`3` West / `0` East Modeled vs. `2` West + `4` Upper East + `7` Lower East = `13` Gabled Dormers).**
   - *Baseline:* Modeled `3` flat white stucco boxes on the West slope and **`0` dormers** on the East slope.
   - *Evidence (`S01`–`S05`, `S09`, `S10`, `S12`):*
     - **West Slope:** Exactly **`2` steep gabled clay-tile dormers** (`WD1` at `Y = -10.00 m`, `WD2` at `Y = -16.00 m`, `Z_ridge = +9.55 m`).
     - **East Catslide Slope:** **`11` steep gabled clay-tile dormers in two staggered tiers** — **`4` upper 3F dormers** (`Y = -6.75, -11.00, -15.25, -19.50 m`, `Z_ridge = +9.52 m`) and **`7` lower 2F eave dormers** (`Y = 0.00, -3.75, -6.50, -9.00, -12.25, -15.50, -18.50 m`, `Z_ridge = +7.10 m` / `+6.36 m` at `Y=0`).
4. **D-04: Completely Missing SW 1-Story Quoined Sun Room + 2F Walkout Rooftop Deck (`Vol. D`) and SE Crenellated Castle Stair Tower (`Vol. E`).**
   - *Baseline:* South elevation is a flat, featureless vertical brick cliff at `Y = -20.89 m`.
   - *Evidence (`S01`, `S09`, `S10`, `S12`–`S14`, `D01`):*
     - **SW (`Vol. D`, `X ∈ [-4.15, +4.13], Y ∈ [-24.04, -20.60] m`):** `1-story` brick & quoined-limestone Sun Room (`1` West + `2` South segmental-arch bays) topped by a **`+3.88 m` 2nd-floor walkout deck** with stone-coped brick parapet (`+4.56 m`), corner limestone ball finials, and black iron railing in front of the `12:12` South brick gable end (which has white raking coping + stepped stone corbel kneelers!).
     - **SE (`Vol. E`, `X ∈ [+4.13, +8.64], Y ∈ [-24.04, -20.54] m`):** `3-story` brick castle stair tower (`deck +9.64 m`) with **4-merlon stone-coped battlements (`+10.45 m`)**, `+9.45 m` limestone stringcourse, **3 diagonal ascending stair-landing slit windows** on South, and base quoined arch.
5. **D-05: Wrong Chimney Count & Placement (`2` Plain Stacks vs. `1` Corbeled Ridge Stack with Twin Terra-Cotta Flue Pots).**
   - *Baseline:* Placed `2` plain square brick stacks near the north half (`ymax - 6` and `ymax - 9`).
   - *Evidence (`S01`, `S02`, `S04`, `S09`, `S12`):* Only **`1` rectangular corbeled brick ridge chimney** at **`X ∈ [+1.95, +3.05] m, Y ∈ [-14.50, -13.10] m`** (`Z = +14.08 m`) crowned with **2 orange-buff cylindrical terra-cotta chimney pots** (`Z = +14.33 m`).

---

### Priority 2 — Signature Architecture: Fall 2024 Portico, Patio Piers, Tudor Portal, Half-Timbering & Signage (`2.5 pts`)

6. **D-06: Wrong Fall 2024 Entry Portico & Patio Geometry.**
   - *Baseline (`S15`):* Modeled `4` thin white posts across `8.8 m` with a floating yellow curve tube in front of an oversize `6.4 m` wide giant triangle starting at `Z = 4.95 m`.
   - *Evidence (`S01`, `S02`, `S04`):* The Fall 2024 portico is a **`1-bay` (`6.0 m` wide, `3.0 m` deep) masonry pavilion** supported on **brick piers framed by wide buff Indiana limestone pilasters**, warm up/down cylindrical wall sconces, a **flat limestone entablature (`Z = +4.05..+4.55 m`)**, and a **recessed glowing warm-amber segmental arch bearing dark halo-lit `A C A C I A` serif letters**. Flanking it north and south are **open raised brick-and-stone patios (`+0.65 m`) with black wrought-iron picket guardrails and `4` square stone-capped red-brick piers (`+1.75 m`) along the south patio**!
7. **D-07: Missing 1927 Stepped Indiana Limestone Tudor Portal & Invented Diagonal Half-Timber Braces.**
   - *Baseline:* Plain flat wood rectangle for entry door; `2` stacked stories of half-timbering across the whole facade with `5` fake diagonal braces.
   - *Evidence (`S01`–`S06`):* Behind the portico sits the **carved Indiana limestone stepped/cruciform Tudor surround** + `2` narrow lancet windows; half-timbering exists **only on Floor 2** (`south of Y = -2.45 m`, NOT on the recessed brick Founders' bay `Y ∈ [-2.45, +1.45] m`!), uses **vertical studs + 2 square under-window apron panels**, and has **ZERO diagonal braces**.
8. **D-08: Wrong Orientation & Placement of `ACACIA` Wall Lettering.**
   - *Baseline:* Stacked vertical `A\nC\nA\nC\nI\nA` centered on the *West* face of a windowless NW cube.
   - *Evidence (`S01`–`S03`):* Six raised white/brushed-silver serif letters **`A C A C I A`** step **diagonally downward from NW (`Z ≈ +8.6 m`) to SE (`Z ≈ +4.2 m`)** on the **South return wall (`Y = +1.45 m`)** of the 3-story North Tower!

---

### Priority 3 — Per-Face Window Placement, Arched Brick Lintels, Reveals, and Glazing (`3.0 pts`)

9. **D-09: Pasted Outward Window Boxes Without Wall Cutouts, Wrong Counts, and Missing Segmental Brick Relieving Arches.**
   - *Baseline:* Pasted `6 × 3` identical square cross-mullion blue boxes onto West, `6 × 3` onto East, and `5 × 3` onto North of an uncut solid brick prism (`0` windows on South and `0` on the NW tower!).
   - *Evidence (`S01`–`S07`, `S13`, `S14` — follow §4 Schedules):*
     - Cut real recessed openings (`0.10–0.14 m` brick reveals) with **transmissive/reflective dark architectural glass** backed by aligned floor slabs (`+0.65, +3.44/+3.88, +6.31/+6.70 m`) and warm interior blinds/walls.
     - Model **white `6-over-6` sash + limestone slip sills** on North Tower (`2×3` W, `6×3` N, `3` S return, `1×3` E); **3-light & wide 4-light 1F West windows under 3-course segmental brick relieving arches**; **4 paired multi-light 2F West casements**; **2+2 paired casements in West entry gable & West dormers**; **quoined limestone segmental arches** on SW Sun Room (`1` W French door + `2` S picture windows + `1` SE base slit); and **3 diagonal ascending stair slits** on SE Castle Tower.

---

### Priority 4 — Multi-View Material & Color Fidelity (`1.5 pts`)

10. **D-10: Blue-Slate Roof, Washed-Out Purple-Brown Noise Brick, and Teal Opaque Windows.**
    - *Baseline (`S15`):* Uniform cool blue-grey roof (`0.055, 0.05, 0.045` rendered slate-blue under blue sky), streaky vertical noise brick, grey-white porch, opaque blue windows.
    - *Evidence (`S03` bright noon sunlight vs. `S01`/`S02` twilight, §6):* Model **variegated polychrome clay shingle tiles** (`terra-cotta red, weathered slate-brown, muted olive-green`) on the `12:12` main roof, cross-gable, and all 13 dormers; **bright white TPO membrane** on the North Tower flat deck; **multi-tone warm red-brown running-bond brick** with pale mortar joints; **warm cream-buff Indiana limestone** trim/quoins/copings; **deep espresso-brown (`#342824`)** half-timber framing over **warm ivory (`#ECE8DF`)** stucco; and **warm `2700 K` amber illumination** inside the `ACACIA` porch arch and sconces.

---

### Priority 5 — Interior Split-Level Floor Slabs, Double-Height Entry Atrium & Signature Tudor Spaces (`10.0 pts` Interior Rubric)

11. **D-11: Flat Unsplit Interior Slabs (`+0.12, +3.25, +6.45, +9.52 m`), Missing Double-Height Entry Atrium, Wrong Staircase, and Unaligned Partitions.**
    - *Baseline (`build_massing_house_301841251_8a9a05b.py` lines 251–295):* Placed `4` uniform flat slabs across the truncated 10-vertex polygon (`missing split-levels, cutting straight behind the 2F Entry Cross-Gable windows, and missing Vol. D Sun Room & Vol. E Stair Tower`), rotated `1F` bedrooms along the West wall instead of the North Tower (`101–105`), floated `30` stair treads in a windowless NW cube, and omitted the `Library` ceiling beams/fireplace, `Heritage` arches/trophy cases, `NE Stair`, and `SE Castle Stair`.
    - *Evidence (`interior_layout.md`, `S16`–`S25`):*
      - **Floor Slabs & `sp_render` Rule (`3.0 pts`):** Keep `Z >= 0.00 m` (exclude Basement `FF 90'-3" / 89'-3"` under `interior.scope_exclusions`; place dark shadow-boxes behind `+0.02..+0.50 m` basement hoppers). Model **`1F` flush at `+0.65 m`** (`SW Sun Room +0.50 m`, `SE Stair +0.60 m`), **`2F` split at `Y = -2.25 m` firewall** (`+3.50 m` North Wing/Sub-Bay vs. `+3.88 m` Main Tudor & SW Deck, with **`OPEN TO BELOW` Atrium cutout** at `X ∈ [-5.60, -1.85], Y ∈ [-8.35, -2.48] m`!), and **`3F` split at `Y = -2.25 m`** (`+6.31 m` North Tower vs. `+6.70 m` Main Attic clipped inside `45°` rafters).
      - **Evidence-Backed Layout & Signature Spaces (`5.0 pts`):** Build the **Fall 2024 Double-Height Entry Atrium & N→S Grand Mahogany Staircase** (`S20`), **`1F` `Library`** (`4` E–W dark ceiling box beams, central Tudor fireplace + sconces + triangle emblem, grand piano, sofas, `S21, S22`), **`Heritage Room`** (flanking segmental plaster arches, `12`-seat table, N/S glass trophy cases, `S17, S21`), **`Study Hall`** (`3` 8-seat tables), **`Founders' Room`**, **`SW Sun Room`** (interior limestone quoins, `S24a`), **`1F–3F` Baths**, **`NE Dogleg Stair`**, **`SE Castle Stair`** (aligned to `3` stepped slits), and pier-aligned **`Rooms 101–105, 201–215, 301–305` + Attic Dormer Rooms**.
      - **Interior Materials & Glazing Clarity (`2.0 pts`):** Apply `#C6B5A8` porcelain Lobby tile, `#8E562E` oak strip floors, `#DFD8CB` ivory plaster, `#462B24` mahogany beams/stairs, `#5A5E62` bedroom carpet, and warm `2700–3000 K` interior lighting with zero voids or slab intersections visible through any exterior window.
