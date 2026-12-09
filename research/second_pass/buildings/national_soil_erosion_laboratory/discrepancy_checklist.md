# Exterior Discrepancy Checklist — National Soil Erosion Research Laboratory (`national_soil_erosion_laboratory`)

**Baseline Asset:** [national_soil_erosion_laboratory.blend](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/modular/buildings/national_soil_erosion_laboratory.blend)  
**Baseline LFS SHA-256:** `a6d3b84af0c5c3efd0ddab6d20f223eca7723a7f3736c5330021d3b2956f6a02` (`336,159` bytes; Blender `5.2.3 LTS`; `560` objects / `556` meshes in `Asset_national_soil_erosion_laboratory`)  
**First-Pass Reports & Renders Inspected:** `audit/batchC_national_soil_erosion/NSEL_R1_REPORT.md` through `NSEL_R5_REPORT.md`, `nsel_revision_r5_validation.json`, `nsel_revision_r5_street_distance.png`, `nsel_revision_r3_exterior.png`, `nsel_revision_r3_roof_outline.png`, and `nsel_revision_r4_enclosed_high_bay_cutaway.png` (`S11`)  
**Mode:** `exterior_only` (`AGENT_BRIEF.md` §1.6 — target 10/10, acceptance ≥ 9.5/10 on official exterior rubric, all 7 gates passing)

---

## 1. Critical Gate & Render-Harness Blockers in Baseline Asset (`a6d3b84af0c5...`)

| Gate / Constraint | Baseline Status | Concrete Defect in Current Asset | Required Second-Pass Fix |
|---|---|---|---|
| **`collection` (`AssetRoot` at identity)** | **FAIL** | `manifest.json` object list (`560` objects) confirms `Asset_national_soil_erosion_laboratory` has **no `AssetRoot` object** at `(0,0,0)` parenting the hierarchy. | Create `AssetRoot` (`EMPTY` at `(0,0,0)`, identity transform) inside `Asset_national_soil_erosion_laboratory` and parent all exported exterior and preserved interior objects to `AssetRoot`. |
| **`sp_render.py` Below-Grade Ground Offset (`Z_min < 0`)** | **DEFECT** | `local_bounds_m` has `Z_min = -0.160 m` (from ground/threshold slab thickness below `Z = 0.00 m`), causing `sp_render.py`'s `add_ground()` to drop `SP_Ground` `0.16 m` below `Z = 0.00 m` and expose slab edges around the perimeter. | Clamp all foundation/floor/apron undersides strictly to **`Z >= 0.000 m`** (`Z_min = 0.000 m`) so `SP_Ground` meets the brick base cleanly on all 10 walls. |
| **`no_unresolved_material_discrepancy`** | **FAIL** | Places the `275 SOUTH RUSSELL STREET` Main Entrance & USDA-ARS lettering on the **South parking lot wall** instead of the **East Pavilion (`V08–V09`)**, fabricates **58 fictional 2-story & 3-story windows/recessed grey panels**, omits the **`+12.02 m` brick Rainfall Drop Tower (`M3`)**, and uses a straight `X = -6.49 m` roof split instead of the real **L-shaped `V05–S1–S2–S3` step**. | Rebuild the exterior masonry shell, L-shaped `M1`/`M2` step parapet, `M3` brick Drop Tower, East Entrance Pavilion (`V08–V09`), service doors, and rooftop equipment to the measured schedules in `README.md`. |
| **`no_footprint_regression`** | **PASS (Preserve!)** | Roof outline matches the 10-vertex Purdue GIS `FID 242` / live `FID 557` polygon (`64.868 × 51.121 m`, `2,453.31 m²`) to `6 µm`; minor south receiving apron (`Y = -29.26 m`) extended `3.70 m` south of `V01`. | Keep structural walls/parapets strictly on the verified 10-vertex `FID 242` ring (`X = [-32.434, +32.434] m, Y = [-25.561, +25.561] m`), trim the oversized R2 receiving apron flush to the building threshold so world bounds do not balloon 3.7 m south, and exclude out-of-ring yards/planters (`README.md` §1.2). |

---

## 2. Prioritized Architectural & Visual Discrepancies (Ranked by Rubric Impact)

### Priority 1 — Wrong Facade for Main Entrance & Signage + Fictional Multi-Story Fenestration (*Windows & openings* 3.0 pts + *Signature architecture* 2.5 pts)

1. **D-01: Catastrophic Orientation Error — Main Entrance Alcove & 4-Line USDA-ARS Signage Placed on the SOUTH Parking-Lot Wall (`V01–V02`) Instead of the EAST Russell-Street Entrance Pavilion (`V08–V09`).**
   - *Baseline (`nsel_revision_r5_street_distance.png`, `nsel_revision_r3_exterior.png` in `S11`):* Models the recessed double glass entrance, concrete steps, `NATIONAL SOIL EROSION RESEARCH LABORATORY / AGRICULTURAL RESEARCH SERVICE / U.S. DEPARTMENT OF AGRICULTURE` title, and `275 SOUTH RUSSELL STREET` address on the eastern half of the **South Elevation (`V01–V02`)**, facing the rear gravel/asphalt parking lot (`Lots 51/52`).
   - *Evidence (`S01`, `S02`, `S03` `lab2.jpg`, `S05` 2013 3-in ortho, `S06` 2023 3-in S-lean ortho, `S08`):*
     - **South Russell Street runs N-S along the EAST side of NSERL (`X ≈ +46 m`)!**
     - Official USDA photo `lab2.jpg` (`S03`) and `S01`/`S05` prove unequivocally that the recessed Main Entrance and all USDA-ARS / `275 SOUTH RUSSELL STREET` lettering sit on the **`12.882 m` wide East Main Entrance Pavilion (`V08 -> V09`, `X = +32.0 to +32.4 m`)**, facing East (`92.0°`) onto the V-forked concrete plaza, circular flower planter, and 2003 ASAE USLE plaque along South Russell Street!
     - Even on the wrong wall, the baseline's sign scale (`11.8 m` wide × `0.50 m` tall letters) and centered alignment were distorted: measured on `S02` (`188.2 px/m`), Line 1 is **`9.40 m` wide × `0.255 m` (`10 in`) tall** at `Z_base = +4.29 m` (`Y = [+0.80, +10.20] m`, extending asymmetrically `4.10 m` south/left of the left jamb `+4.90 m` and `2.60 m` north/right of the right jamb `+7.60 m`), Lines 2–3 (`0.154 m` tall at `Z_base = +3.96 / +3.66 m`) are centered **south/left of the doorway** (`Y_center = +3.35 m`, under `SOIL EROSION RESEARCH`), and Line 4 (`275 SOUTH RUSSELL STREET`, `2.41 m` wide × `0.106 m` tall at `Z_base = +2.77 m`) is centered directly above the **`2.70 m` W × `2.26 m` H × `1.80 m` D** recessed alcove (`Y = [+4.90, +7.60] m`, `Y_center = +6.25 m`).

2. **D-02: 58 Fictional 2-Story & 3-Story Punched Windows, Projecting Sills, Horizontal Datum Bands, and Grey Spandrel Panels Across North, West, East, and SW Walls.**
   - *Baseline (`nsel_revision_r3_exterior.png` in `S11`, `manifest.json` objects `facade bay 0..9` + `R2 window frame and sill 000..057` + `level 1/2 horizontal datum`):* Extruded a generic 2-story (East) and 3-story (West) grid of alternating blue-tinted windows with projecting sills, recessed light-grey spandrel squares, and continuous horizontal concrete datum bands on **every elevation except part of the South wall** (including 3 stacked rows of windows on the SW High-Bay wall and 2 stacked rows of windows right across the `275 S. Russell St` East Pavilion!).
   - *Evidence (`D03` 1980-01-17 Purdue BOT Redesign Record in `S10` + `S01`–`S07`):*
     - **Purdue BOT Minutes (`1980-01-17`, `S10`):** Explicitly record that federal plans were revised from a 2-story building into a **ONE-STORY building of ~35,000 sq ft**!
     - **Real Exterior Envelope (`S01`–`S07`):** Built during the 1980–1981 federal energy-conservation laboratory era, NSERL is a **windowless solid red-brown brick environmental-control research facility** with **ZERO exterior wall windows** and **ZERO horizontal stone/concrete datum bands** on ANY facade:
       - `V08–V09` (East Pavilion), `V07–V08` (N return), and `V10–V01` (SE Setback): proven 100% windowless brick by `S01` + `S03` + `S05`–`S07`.
       - `V09–V10` (S return) and `V01–V02` (entire `52.73 m` South wall): proven 100% windowless brick by `S06` (`2023` sunlit S-slant 3-in ortho) + `S04`.
       - `V03–V04` (North High-Bay) and `V02–V03` (West High-Bay): proven windowless brick by `S04` (`sv_05` & `sv_07` March 2026 leaf-off) + `S05`/`S07`.
     - Delete **all** 58 fictional window units, recessed grey panels, and horizontal datum strips; model only the real recessed glazed entrances (`E-D1` on `V08–V09`, `N-D1` at `V05`) and service/overhead doors (`S-D1` on South; `W-D1..W-D3` on West).

---

### Priority 2 — Missing Rainfall Drop Tower, Wrong L-Shaped Roof Step Seam, & Parapet Heights (*Proportions, massing and roof* — 2.0 pts)

3. **D-03: Completely Missing `M3` Square Red-Brown Brick Rainfall Simulator Drop Tower (`4.30 × 4.40 m`, Top `Z = +12.02 m`).**
   - *Baseline (`nsel_revision_r3_exterior.png`, `nsel_revision_r3_roof_outline.png` in `S11`):* Models only two flat slabs (`5.20 m` and `7.32 m`), omitting the tallest signature architectural mass on the building!
   - *Evidence (`S03` `lab2.jpg` upper-right, `S04` `sv_05` & `sv_09`, `S05` 2013 3-in ortho, `S09` 2018 QL2 LiDAR `n=51` pts):* Rising **`+4.72 m` above the High-Bay deck (`+6.67 m` above the Lower East deck)** at **`X = [-14.00, -9.70] m, Y = [-1.55, +2.85] m`** (`flush with the V05->S1 High-Bay east step wall`) is a **`4.30 m × 4.40 m` windowless red-brown brick tower** with a white TPO flat deck at **`Z = +11.76 m`** and a dark-bronze sheet-metal parapet coping cap at **`Z = +12.02 m`** (plus a vertical lightning rod/conduit at its east corner in `S03`). It is prominently visible from South Russell Street (`S03`), Harrison Street (`S04`), and the west service drive (`S04`).

4. **D-04: Wrong Straight Roof Split (`X = -6.49 m`) Instead of Real L-Shaped Step Seam (`V05 -> S1 -> S2 -> S3`).**
   - *Baseline (`nsel_revision_r3_roof_outline.png` in `S11`):* Splits the high and low roofs along an arbitrary straight N-S line at `X = -6.49 m` (`3.7 m` too far east in the north, and `14.3 m` too far east in the south!).
   - *Evidence (`S05` calibrated 3-in ortho, `S06` 2023 S-lean ortho, `S09` QL2 LiDAR):*
     - From re-entrant corner **`V05 (-9.221, +15.782) m`**, the High-Bay east parapet runs collinearly south (`-1.99°` axis) to **`S1 (-10.30, -15.38) m`**, turns **90° west** for `10.51 m` to **`S2 (-20.80, -15.02) m`**, and turns **90° south** for `8.87 m` to meet the South wall at **`S3 (-21.11, -23.88) m`**!
     - Consequently, on the South facade (`V01–V02`), the `+7.65 m` High-Bay brick wall spans only **`11.33 m`** at the west end (`V02` to `S3`), while the `+5.68 m` Lower Wing spans **`41.40 m`** (`S3` to `V01`) — NOT `25.9 m` each!

5. **D-05: Refined Deck vs. Parapet Coping Heights (`S02` Brick Gauge + `S09` QL2 Point Cloud).**
   - *Baseline:* Flat slabs topped at `5.20 m` and `7.32 m` with thick light-grey concrete/stone ledges projecting outward.
   - *Evidence (`S01`–`S05`, `S09`):*
     - **`M2` Lower Wing & East Pavilion:** White TPO roof deck at **`Z = +5.35 m`**, surrounded by a **`0.33–0.39 m` parapet wall** capped by a flush/drip-lip **dark-bronze sheet-metal coping (`0.15 m` fascia height, `0.40 m` width)** at **`Z = +5.68 to +5.74 m`**.
     - **`M1` West High-Bay Wing:** White TPO roof deck at **`Z = +7.30 m`**, surrounded by a parapet capped by matching **dark-bronze sheet-metal coping** at **`Z = +7.65 m`** (with a silver steel crossover ladder at `(-20.8, -16.2) m` and walkpad mats).

---

### Priority 3 — Materials, Coping Color, Service Doors, & Rooftop Mechanical Fidelity (*Materials & colour* 1.5 pts + *Consistency* 1.0 pt)

6. **D-06: Wrong Brick Color, Wrong Coping Color, and Missing Rooftop Mechanical Equipment Schedule.**
   - *Baseline (`S11`):* Uniform orange-salmon procedural brick; thick pale-grey parapet coping on West and stark black strip on South; 4 arbitrary square boxes lined up at the north end of `M1` plus 3 generic rings.
   - *Evidence (`S01`, `S03`–`S07`, `S09`):*
     - **Brick (`S01`, `S03`, `S04`):** Deep variegated **Purdue dark red-brown / russet-plum wire-cut brick** in standard modular running bond (`194 × 57 mm` face, `59.5 mm` course pitch) with **pale buff-grey mortar** and vertical sealant expansion joints every ~7.5–9.0 m.
     - **Parapet Coping (`S01`, `S03`–`S07`):** **Dark-bronze / espresso-brown prefinished sheet metal** (`~0.15 m` vertical fascia) consistently on ALL parapets (`M1`, `M2`, and `M3` — NOT light grey stone!).
     - **Rooftop Equipment (`S05`, `S06`, `S09`):** Bright white TPO membrane (`with subtle 3-diamond tapered drainage crickets on M2`), 37 small grey square vent/drain curbs in structural rows (`3 N-S columns on M1`, `3×4 grid + 6 pavilion curbs on M2`), `M1` twin blower skid `(-13.4, -12.4)`, round dome fan `(-15.7, -2.8)`, `+10.04 m` tall vent flue `(-21.6, -18.5)`, 3 SW mushroom fans, and `M2` central packaged HVAC unit `(-5.8, -2.2)` + exhaust clusters `(-3.8, +3.5)` & `(-0.7, -5.4)`.
