# Independent Second-Pass Visual Review (`review_r01`): R138 Ray W. Herrick Laboratories (`HLAB`)

- **Building ID:** `ray_w_herrick_laboratories` (177 S. Russell St, Purdue GIS `FID 878`, Flad Architects / AEI / Kettelhut 2013 LEED Gold)
- **Revision Reviewed:** `revision_r01`
- **Asset Path:** `modular/buildings/ray_w_herrick_laboratories.blend` (`2,121,831` bytes)
- **Verified Asset SHA-256:** `d82819876b36be80016bff7c1890cbc7113bcff6965f162f20d46b43ef751fb3`
- **Blender Version:** `5.3.1` (fresh-open independent audit + 6 independent Cycles Metal GPU verification probes)
- **Reviewer:** `verifier-3` (Independent Gemini Reviewer)
- **Verdict:** **NOT ACCEPTED (`accepted: false`) — Exterior `8.4 / 10.0`, Interior `6.6 / 10.0`, Overall `7.5 / 10.0`**

---

## 1. Executive Assessment

The `revision_r01` exterior massing, stepped LiDAR roof tiers, East/West `8×6` High-Bay bi-fold curtainwalls, 8-course cantilevered matte slate-zinc SE cube, `+12.2 m` brick blade pier, 4 North translucent Kalwall Engine Test Cell portals, 3F Double-Skin Glass Facade, and overall 3-story laboratory floorplan represent a **very strong first-pass architectural foundation**.

However, our independent fresh-open Blender 5.3.1 technical audit and 6 independent Cycles verification probes uncovered **4 failing technical gates** (`686` strict BVH SAT coplanar overlaps at 4 mm & 6 mm, `4` detached floating East Fire Stairwell treads `> 25 mm`, and `4/4` Engine Test Cell exhaust stacks piercing straight through ceiling LED troffers) plus concrete exterior and interior fidelity/polish defects (`R01-F01`–`R01-F05`) that require a targeted `revision_r02` before reaching the 10.0/10.0 acceptance standard.

---

## 2. Independent Technical Audit Summary (`inspection_report.json`)

| Technical Gate | Measured Value | Status |
|---|---|---|
| Asset SHA-256 Match | `d82819876b36be80016bff7c1890cbc7113bcff6965f162f20d46b43ef751fb3` | **PASS** |
| Scene / Sole Collection / Root Contract | `Scene` / `Asset_ray_w_herrick_laboratories` (6 subcollections) / `AssetRoot_...` (`46.32 × 78.06 × 16.67 m`) | **PASS** |
| Stray / Unparented / Cameras / Fonts / Curves / Libs / `massing` | `0 / 0 / 0 / 0 / 0 / 0 / 0` | **PASS** |
| Camera-Visible AREA Lights | `0 / 24` | **PASS** |
| Portable Packed RGBA Images | `4 / 4` packed, `0` unpacked, `0` `/tmp/` paths | **PASS** |
| Material Node Graphs | `46` materials, `0` flat 2-node, `0` Object-coord `TexBrick`, `0` `TEX_WAVE` wood | **PASS** |
| Inverted Closed Shells | `0 / 5,312` | **PASS** |
| Mirrored Image-Textured UVs | `0 / 1,044` faces | **PASS** |
| Stair Tread Headroom (`< 2.05 m` ceiling blocks) | `0 / 123` treads blocked | **PASS** |
| **Strict 3-Category BVH SAT (`4 mm`, `>= 0.1 cm²`)** | **`468` diff-mat / `0` cross-obj / `218` same-obj (`686` total)** | **FAIL** |
| **Strict 3-Category BVH SAT (`6 mm`, `>= 0.1 cm²`)** | **`468` diff-mat / `0` cross-obj / `218` same-obj (`686` total)** | **FAIL** |
| **Symmetric Surface-to-Surface BFS Floating (`18 mm` & `25 mm`)** | **`4 / 5,312` floating (East Fire Stairwell treads)** | **FAIL** |
| **Engine Cell Exhaust Stack vs Ceiling LED Troffer Collisions** | **`4 / 4` pipes pierce ceiling LED light fixtures** | **FAIL** |

---

## 3. Actionable Findings for `revision_r02`

### `R01-F01` [CRITICAL — Exterior + Interior Geometry]: `686` Strict BVH SAT Coplanar Overlaps (`4 mm` & `6 mm`) + `4` Floating East Fire Stairwell Treads (`> 25 mm`)
- **Evidence (`inspection_report.json`):**
  - Massive `0.0 mm` coplanar same-facing overlaps across `132,212` evaluated triangles:
    - `HLAB_Ext_Foundation_Plinth`: self-overlaps up to **`78,995.7 cm²` (`7.90 m²`)** and **`37,149.3 cm²` (`3.71 m²`)**.
    - `HLAB_Int_Floor_Slabs`: `HLAB_Sealed_Lab_Concrete` vs `HLAB_Polished_Terrazzo` overlaps up to **`46,609.2 cm²` (`4.66 m²`)**, plus `HLAB_Office_Carpet_Tile` self-overlaps up to `2,478.9 cm²`.
    - `HLAB_Ext_Roof_Decks` (`1,944 cm²` at `Z = 9.65 m`), `HLAB_Ext_Silver_Alucobond` (`907 cm²` at `Z = 10.66 m`), `HLAB_Int_Walls_Partitions` (`780 cm²` Drywall vs CMU at `Z = 0.17 m`), `HLAB_Int_Penthouse_MEP` (`754 cm²` Dark Steel vs Galvanized Steel at `Z = 9.79 m`), `HLAB_Int_Ceilings_Baffles` (`200 cm²` at `Z = 13.83 m`), plus `275+` chair/desk leg-to-floor & seat-to-frame overlaps in `HLAB_Int_L3_LivingLabs`, `HLAB_Int_L2_Furnishings`, `HLAB_Int_Restrooms`, and `HLAB_Int_Stairs_Elevators`.
  - **4 detached floating treads (`> 25 mm` gap)** in `HLAB_Int_Stairs_Elevators` (East 3-Story Fire Stairwell): `(16.47, -11.375, 2.125)`, `(14.23, -13.175, 4.325)`, `(16.47, -11.375, 6.831)`, and `(14.23, -13.175, 9.371)`.
- **Required Fix:** Eliminate every coplanar overlap across all meshes so strict 3-category BVH SAT hits literal `0 / 0 / 0` at both `4 mm` and `6 mm` (`>= 0.1 cm²`), and anchor all 4 floating East Fire Stairwell treads cleanly to their stringers/landings so symmetric BFS floating hits literal `0` at both `18 mm` and `25 mm`.

### `R01-F02` [HIGH — Exterior Fidelity]: Mirrored NW Loading Portal (`E71–E75` vs `S08B`), Flat Roll-Up Door Slab & 3F Trellis-to-Double-Skin Junction
- **Evidence (`r01_probe_ext_01_nw_loading_portal.png`, `r01_probe_ext_02_3f_trellis_junction.png`, `07_ext_nw_oblique.png` vs `S08B`, `S04`, `S10A`, `S12`):**
  - On the West facade NW Loading Portal (`E71–E75`, `Y = +25.20..+29.47 m`), the narrow glazed exit door is placed on the **NORTH (left)** and the wide overhead roll-up door on the **SOUTH (right)** — directly mirrored relative to July 2014 photograph **`S08B`** and plan **`S12`**, and the overhead door is a featureless flat slab.
  - At the 3F Double-Skin canopy to Bay 4 Solar Louver Trellis junction (`X ≈ +4.7 m`, `Z ≈ +15.0..+16.67 m`), a stepped box protrudes awkwardly compared to the clean continuous fascia line in `S04`/`S10A`.
- **Required Fix:** Swap the NW Loading Portal (`E71–E75`) layout so the wide `2.86 m` overhead sectional roll-up door + `2` wide transom lites sit on the **NORTH** and the `1.41 m` single glazed exit swing door + `2` stacked transom lites sit on the **SOUTH**, articulate horizontal sectional door panels/stiles, clean up the 3F Double-Skin/Trellis fascia transition, and ensure the 2F Bay 4 terrace 2-rail galvanized pipe guardrail (`S10A`) is cleanly visible.

### `R01-F03` [CRITICAL — Interior Equipment Collisions, Unlined Exterior Brick & Daylight Leaks]: 4/4 Engine Cell Exhaust Stacks Pierce Ceiling LEDs + Exposed Exterior Brick Inside Finished Rooms
- **Evidence (`r01_probe_int_02_engine_cell_pipe_led.png`, `r01_probe_int_03_pbe_anechoic_brick.png`, `15`, `16`, `18`, `20`, `21`):**
  - In ALL 4 North Engine Test Cells (`X = -11.55, -3.55, +4.35, +12.80`, `Y = 35.0`), the vertical stainless exhaust stack (`Z = 1.41..4.30`) literally **pierces straight through the glowing ceiling linear LED troffer**.
  - Raw exterior red brick and exterior silver Alucobond panels bleed directly into finished interior rooms: **2F PBE Semi-Anechoic Chamber** (`r01_probe_int_03` — also showing bright daylight leaks at the ceiling panel seam and door bottom, only half-ceiling acoustic treatment, and sparse flat wall pillars leaving bare drywall!), **1F PBE Control Room & Simulator Chamber** (`18`), **2F South Offices** (`20`), **4 North Engine Test Cells** (`r01_probe_int_02` vs `S11A` painted CMU jambs), and **North Thermal Lab** (`15`).
- **Required Fix:** Offset/split ceiling LED troffers in all 4 Engine Test Cells so `0/4` pipes intersect lighting; line the interior face of exterior brick/Alucobond walls across all finished rooms; completely seal the 2F PBE Semi-Anechoic Chamber against daylight leaks, cover the full ceiling with acoustic panels, line all four walls with triangular/beveled acoustic wedge panels, and add an acoustic measurement rack.

### `R01-F04` [HIGH — Interior Circulation, Lighting & Trim]: Main Entry Threshold Blocked by Waiting Chairs, Dark Corridors/Mezzanine & Atrium Slab Stripe
- **Evidence (`r01_probe_ext_03_south_entry_threshold.png`, `r01_probe_int_01_atrium_stair_collision.png`, `14`, `24`, `25`):**
  - The 1F Atrium waiting chairs & coffee table sit directly inside the swing path of the paired South Main Entrance glass doors (`HLAB1`).
  - A raw grey L2 floor slab edge (`Z = 4.30..4.57`) slices visibly across the double-height Purdue Gold Atrium feature wall, and the L1 Atrium ceiling soffit has zero visible recessed/linear ceiling light fixtures.
  - The 1F E–W Loading Corridor (`Y = +25..+29.5`), West Core/Elevator Corridor, and 2F North Mezzanine render pitch-black in the cutaways (`24`, `25`), and several rooms lack visible interior connecting doors.
- **Required Fix:** Move lobby seating cleanly clear of the main entrance doors, add L1 Atrium ceiling fixtures, paint/cap the L2 slab edge along the Purdue Gold wall, add ceiling fixtures + invisible AREA lighting to the dark corridors and 2F North Mezzanine, and ensure clean interior connecting doorways (Engine Cells, Thermal Lab, PBE Control/Simulator, 3F East conference rooms).

### `R01-F05` [MODERATE — Interior Equipment & Fixture Realism]: Psychrometric Chamber Windows, Engine Rig, PBE Simulator, Penthouse AHUs, Restrooms & Screen Variety
- **Evidence (`16`, `17`, `18`, `19`, `22`, `23`):**
  - **1F Thermal Psychrometric Chambers (`17`):** Giant DAQ waveform monitors are pasted onto the stainless walls (and vertically on the end wall) in place of real recessed transparent glass observation portholes and walk-in chamber doors.
  - **1F Engine Test Cells (`16`):** Blocky grey-cube/red-slab engine rig on an unslotted grey plate (`S11A` shows a cast-iron T-slotted dynamometer bedplate + articulated manifold/dyno assembly).
  - **1F PBE Control & Simulator (`18`):** Simulator is a plain task chair facing a flat DAQ TV screen, and the Control Room console lacks task chairs & audio/control equipment.
  - **3F Mechanical Penthouse AHUs (`23`):** Plain grey boxes with flat solid-black rectangles on their fronts instead of recessed louvered intake grilles, bolted access hatches, gauges, and ductwork risers.
  - **1F/2F Restrooms (`19`) & Workstations (`22`):** Restroom stalls read as closed boxes without pilaster/door/latch articulation, under-sink P-traps, or soap/towel dispensers; every single monitor across all 3 floors repeats the identical sine-wave image (`HLAB_DAQ_Screen.png`) with zero keyboards or mice.
- **Required Fix:** Upgrade each of the above fixtures/equipment assemblies and add 2–3 varied packed screen graphics + desk keyboards/mice.

---

## 4. Scoring Breakdown

- **Exterior:** `8.4 / 10.0` (Massing `1.8`, Fenestration `1.6`, Materials `1.9`, Detail/Site `1.9`, Geometry/Contract `1.2`)
- **Interior:** `6.6 / 10.0` (Layout/Circulation `1.3`, Furnishings/Equipment `1.2`, Materials/Lighting/Trim `1.3`, Zero Clipping/Floating `1.1`, Cutaway/Room Polish `1.7`)
- **Overall:** **`7.5 / 10.0` — `accepted: false`** (needs `revision_r02` resolving `R01-F01`–`R01-F05` to reach `10.0 / 10.0`).
