# Exterior Discrepancy Checklist — Ray W. Herrick Laboratories (`ray_w_herrick_laboratories`)

**Current Saved Asset:** `modular/buildings/ray_w_herrick_laboratories.blend`  
**Asset SHA-256:** `5dfe15ad317dad3661fab756b312e2d0ce2de9b64b53bb3ecb0523a93525bbbf` (`80` objects in `Asset_ray_w_herrick_laboratories`, `68` meshes, `17` materials; first-pass R2 grade `8.1/10`, authored by `audit/ray_w_herrick_refine/refine_r2.py`)  
**Baseline Renders Inspected:** `audit/ray_w_herrick_refine/preview_r2.png` & `south_r2.png` (staged in [s14_first_pass_r2_baseline_renders_and_discrepancy_map.jpg](file:///C:/Users/gotse/.t3/scratch/2026-12-07-look-at-my-github-purdue-ceb6a59b/PurdueBlender-next30/audit/ray_w_herrick_laboratories/second_pass/sources/s14_first_pass_r2_baseline_renders_and_discrepancy_map.jpg))  
**Mode:** `exterior_only` (`SESSION_2026-12-08.md` Section C & `AGENT_BRIEF.md` Section 1.6)

---

## Ranked Discrepancies (Highest Gate & Rubric Impact First)

### D01 — [GATE BLOCKER: `collection`] Missing `AssetRoot` Identity Parent & Extra Scene Preview Objects
- **Baseline asset (`independent_reopen_r2.json`):** `"root_object_count": 0, "root_objects": []` (`refine_r2.py` checked for `AssetRoot_ray_w_herrick_laboratories`, leaving no `AssetRoot` empty at identity transform parenting the `80` collection objects). Four preview objects (`Cool fill`, `Large soft key`, `Preview camera`, `Preview ground`) also sit outside `Asset_ray_w_herrick_laboratories`.
- **Required correction:** Create `AssetRoot` at identity transform `(0, 0, 0)` inside `Asset_ray_w_herrick_laboratories` as parent of all exported building geometry (`AGENT_BRIEF.md` Section 5 & Section 10 Gate `collection`), and ensure `fresh_open_check.py` passes with `0` linked libraries, `0` external images, and `0` materialless meshes.

### D02 — [CRITICAL: Proportions, Massing & Roof — `2.0 pts`] Uniform `13.32 m` 3-Story Extrusion Instead of Stepped 2-Story / 3-Story / Trellis Massing
- **Baseline asset (`S14A, S14B`):** Extrudes the entire 58-vertex ground-floor GIS loop uniformly to `Z = 13.32 m` with a single flat roof cap and floating equipment up to `Z = 18.10 m`.
- **Real building (`S01, S02, S04, S05, S07`):** Segmented into distinct stepped roof tiers measured directly in `2018-04-20` 3DEP QL2 LiDAR (`G0 = 188.708 m` NAVD88):
  1. **2-Story Base Volumes (`Z_deck = +9.50..+9.69 m`, `Z_parapet = +10.66..+10.89 m`):** North Engine & Thermal Wing (`Y = +10.5..+39.0 m`), East & West High-Bay side bays (`Y = -10.1..+10.5 m` outside central penthouse), South 2-story brick frontage (`Y = -34.7..-31.0 m`), and Southeast Dark-Zinc `PBE` Cube (`X = +13.0..+23.1 m, Y = -39.0..-24.4 m`).
  2. **T-Shaped 3rd-Floor `Living Laboratories` & Central Mechanical Penthouse (`Z_deck = +15.05 m`, `Z_parapet ≈ +15.65 m`):** Covers only the South `Living Labs` bar (`X = -20.5..+18.0 m, Y = -31.0..-11.5 m`) and the narrowed Central Mechanical Penthouse (`X = -11.8..+8.2 m, Y = -11.5..+10.5 m`).
  3. **South Solar Trellis & Double-Skin Canopy (`Z_top = +16.67 m`):** Rises `+1.62 m` above the `+15.05 m` 3rd-floor deck along the south edge (`Y = -32.8..-30.0 m`).
- **Required correction:** Rebuild the exterior shell to the exact LiDAR-verified stepped massing while preserving the ground-level GIS `FID 878` perimeter (`no_footprint_regression`).

### D03 — [CRITICAL: Signature Architecture & Windows — `2.5 / 3.0 pts`] Missing 3rd-Floor `Living Laboratories` 3-Bay Double-Skin Envelope, 1-Bay Single-Skin Setback & Cantilevered Louver Trellis
- **Baseline asset (`S14B`):** Models Story 3 as `7` flush, generic punched window panels at the main South wall line (`Y = -33.74 m`) with no setback, no double-skin cavity, and no overhead solar trellis.
- **Real building (`S04, S05, S06, S07A, S10A–B`):** Set back behind the `+10.66 m` 2nd-story brick parapet (`inner curtainwall at Y ≈ -31.2 m`), divided into `4` structural bays:
  - **West `3` Bays (`X ≈ -20.2..+4.7 m`):** Projected **Double-Skin Glass Curtainwall** (`9 columns × 4 rows`, outer glass skin `~1.25 m` south of inner curtainwall, walkable steel-grating catwalk inside cavity, glazed maintenance door on East return wall, and solid corrugated silver-metal canopy roof to `Z = +16.67 m`).
  - **East `4th` Bay (`X ≈ +4.7..+13.0 m`):** Recessed **Single-Skin Curtainwall** (`3 columns × 4 rows` at the inner plane), shaded overhead by an **open horizontal aluminum louvered brise-soleil trellis** (`Z = +16.67 m`) supported on slender steel pipe posts, with two-rail steel pipe guardrails on the 2nd-floor terrace deck in front.
- **Required correction:** Model the exact `9-col` projected double-skin envelope (with transparent outer skin, catwalk grating, inner mullions, and east door) + `3-col` recessed single-skin bay + open louvered aluminum sunshade trellis.

### D04 — [CRITICAL: Signature Architecture & Entrance — `2.5 pts`] Wrong South Main Entrance Location (`11 m` West Error), Missing Tie-Rod Canopy & Missing Tall Brick Blade Pier
- **Baseline asset (`S14B`, `refine_r2.py`):** Places a small `2.24 m` door, flat concrete slab, fictional planters, and floating `"HERRICK LABORATORIES"` text in the middle of the south wall at `local (-3.64, -33.90)`.
- **Real building (`S01 HLAB1, S02, S04, S07B, S07D, S10C`):** Official Purdue `BldgAccessibleEntry_view` (`HLAB1`) locates the main South entrance at `local (+7.41, -32.22)` inside the recessed 2-storyglazed vestibule (`E09`, `X = +5.52..+12.78 m, Y = -32.25 m`):
  - **`5-column × 5-row` clear-glazed aluminum curtainwall** (`2` rows below canopy with **paired aluminum-and-glass entrance doors in columns 1–2 on the West side** + `3` fixed sidelite columns; `3` curtainwall rows above canopy).
  - **Cantilevered flat silver-aluminum canopy** at LiDAR-measured `Z = +3.96 m` (`~2.4 m` projection), suspended by **`3` diagonal stainless-steel tie rods** anchored to the upper mullions.
  - **Tall Red-Brown Brick Blade Pier (`E11–E13`, `X = +12.97..+13.78 m, Y = -39.02..-32.34 m`):** `0.81 m` (`2'-8"`) wide × `6.68 m` deep brick fin wall with precast limestone/metal cap rising to `Z ≈ +12.2 m` (`~1.5 m` above the 2-story brick parapet), separating the recessed entry from the SE Cube.
  - **Approach walk:** Flush scored concrete plaza walk with **`2` silver L-head bollard lights** (no raised steps at the accessible `HLAB1` threshold and no planters) and a small horizontal silver building-name plaque on brick pier `E05` just west of the entry.
- **Required correction:** Move the South entrance to `E09` (`+7.41, -32.22`), model the `5×5` curtainwall, `3`-rod `+3.96 m` canopy, `0.81 m` tall brick blade pier, `E05` plaque, and `2` bollard lights, and delete the fictional `(-3.64, -33.90)` door/planters/floating sign.

### D05 — [HIGH: Signature Architecture & Materials — `2.5 / 1.5 pts`] Misrepresented Southeast `Perception-Based Engineering` Dark-Zinc Cube (`E14–E18`)
- **Baseline asset (`S14A, S14B`):** Extends the SE corner to `13.32 m` with vertical silver mullions over dark panels, `2` ground-floor windows on South, and `3` small punched windows on East.
- **Real building (`S02, S04, S05, S06`):** `2`-story sculptural corner mass (`Z_deck = +9.69 m`, `Z_parapet = +10.89 m`):
  - **Level 1 (`Z = 0..+4.2 m`):** Smooth light silver-gray Alucobond panels (`3` panel courses) wrapping a continuous corner ribbon window (**`5 cols × 2 rows` on South `E14`** wrapping **`2 cols × 2 rows` onto East `E15`**), plus a **flush white service doorway** near the north end of `E15` (`Y ≈ -28..-26 m`).
  - **Upper Overhanging Cube (`Z = +4.2..+10.89 m`):** Cantilevers `~0.30–0.35 m` proud over the Level-1 silver base on South and East, clad in **`8` staggered horizontal courses of dark charcoal/slate-zinc flat-lock rectangular panels** with **zero windows**.
- **Required correction:** Lower the SE Cube parapet to `+10.89 m` (with recessed `+9.69 m` roof deck), model the cantilevered horizontal flat-lock dark-zinc upper box (`0` windows), and build the exact `5×2` South + `2×2` East corner ribbon window + white East service door below.

### D06 — [HIGH: Windows & Openings — `3.0 pts`] Wrong South 2-Story Brick Frame (`E01–E05`) & SW Glazed Corner Bay (`E92–E97`)
- **Baseline asset (`S14B`):** Uses `7` pale-gray wall bays with small `1×2` punched windows and narrow `0.34 m` brick strips on alternate modules.
- **Real building (`S04, S06, S07C, S12`):**
  - **SW Corner (`E92–E97`, `X = -23.15..-15.88 m`):** Full 2-story silver-gray metal corner portal framing a **`3-col × 4-row` curtainwall on South (`E97`)** and **`2-col × 4-row` return curtainwall on West (`E92`)**.
  - **Main South 2-Story Brick Portal (`E01–E05`, `X = -15.88..+6.10 m, Y = -33.74 m`):** Continuous red-brown running-bond brick frame (`1.46 m` West pier, `1.42 m` East pier, and tall `~2.1 m` upper brick parapet frieze capped at `Z = +10.66 m`) enclosing a unified silver-gray Alucobond infill divided by vertical panel pilasters into **`3` wide bays**, each containing **`4 cols × 2 rows` of ribbon glazing on Level 1 AND `4 cols × 2 rows` on Level 2** (`12` window columns per floor).
- **Required correction:** Replace the generic punched bays with the exact `3×4`+`2×4` SW silver corner curtainwall and the `3`-bay (`3 × 4×2` per floor) South brick-framed metal/glass infill.

### D07 — [HIGH: Signature Architecture & Windows — `2.5 / 3.0 pts`] Missing Symmetrical East (`E37`) & West (`E78`) 2-Story High-Bay Hydraulic Bi-Fold Glazed Curtainwalls
- **Baseline asset (`S14A`):** Models the East center as 3-story brick punched windows flanking narrow dark-green panels, and West as generic brick punched windows.
- **Real building (`S05, S07A, S08A, S09A, S09B, S12`):** Both the East High-Bay recess (`E37`, `X = +12.29 m, Y = -10.08..+1.58 m`) and West High-Bay recess (`E78`, `X = -14.92 m, Y = -10.03..+1.63 m`, each `11.66 m = 38'-3"` wide) are **full-height 2-story (`Z = 0..+8.4 m`) `8-column × 6-row` clear-glazed aluminum curtainwalls** under a silver-gray metal spandrel header (`to Z = +9.55/+10.2 m`):
  - Columns `1–2`: full-height fixed lites;
  - Columns `3–6`: **`4-col × 4-row` heavy aluminum hydraulic bi-fold glazed overhead door** beneath `4-col × 2-row` transom glazing;
  - Columns `7–8`: fixed lites above a single glazed aluminum `EXIT` swing door (`north col on E37, south col on E78`).
- **Required correction:** Model both `E37` and `E78` `8×6` curtainwalls with prominent bi-fold door frames and maintain a clear 2-story interior sightline straight through the High-Bay (`S09A`).

### D08 — [HIGH: Windows & Massing — `3.0 / 2.0 pts`] Incorrect East S. Russell Street Elevation (`E19–E53`)
- **Baseline asset (`S14A`):** Uniform 3-story orange-brick wall with `2` rows of small punched windows above a gray ground floor.
- **Real building (`S05B, S06A, S06B, S12`):** Moving North from the SE Cube (`Y = -24.4 m` to `+38.95 m`):
  1. **Transition & East Stair Core (`E17–E36`, `Y = -24.4..-10.1 m`):** Two tall stepped red-brown brick fin piers (`E17`, `E27/E35`) framing silver-gray metal recesses and a **`2-col × 8-row` full-height 3-story East Stairwell curtainwall** (`Y ≈ -13.8..-10.9 m`), backed by the windowless smooth silver-gray 3rd-floor east wall (`Z = +10.7..+15.6 m`).
  2. **East High-Bay (`E37`, `Y = -10.1..+1.6 m`):** Recessed `8×6` High-Bay curtainwall at `X = +12.29 m`, with the **corrugated silver-gray Central Mechanical Penthouse** (`Z = +9.55..+15.05 m`, `3` horizontal-ribbed bays split by **`2` narrow vertical `1-col × 5-row` clerestory slot windows**) rising behind it at `X = +8.2 m`.
  3. **East Thermal Systems Brick Wing (`E42–E45`, `Y = +1.16..+24.53 m`, `X = +18.19 m`):** `2`-story red-brown brick wall (`Z_parapet = +10.69 m`) with a silver-gray vertical joint strip near its south corner, **`3` wide Level-1 ribbon windows (`each 4 cols × 2 rows`)** separated by narrow silver-gray metal mullions, and a **solid windowless brick Level-2 upper wall**.
  4. **Northeast Loading Portal (`E46–E52`, `Y = +24.53..+29.81 m`):** Full-height 2-story silver-gray metal bay containing a **`3-col × 4-row` glazed overhead sectional door** (`E51`, `2.86 m` wide) + **`1-col` glazed exit swing door** (`E49`) with transom lites.
  5. **Northeast Engine Bay (`E53`, `Y = +29.81..+38.95 m`, `9.14 m`):** Solid **windowless 2-story red-brown brick** wall.
- **Required correction:** Rebuild all five East elevation zones to match `S05B` and `S06`.

### D09 — [HIGH: Windows & Massing — `3.0 / 2.0 pts`] Incorrect West Courtyard Elevation (`E70–E92`)
- **Baseline asset:** Uniform 3-story punched-window brick/panel extrusion.
- **Real building (`S07A, S08A, S08B, S12`):** Moving North-to-South (`Y = +39.02 m` to `-34.71 m`):
  1. **NW Engine Bay (`E70`, `Y = +29.47..+39.02 m`, `9.55 m`):** Solid **windowless 2-story red-brown brick** with `1` mid-height wall-pack sconce (`S08B`).
  2. **NW Loading Portal (`E71–E75`, `Y = +25.20..+29.47 m`):** 2-story silver-gray metal portal with **`2.86 m` overhead roll-up door + `2` wide transom lites (`E72`)** and **`1.41 m` single glazed exit door + `2` stacked transom lites (`E74`)** (`S08B`).
  3. **West Thermal Systems Brick Wall (`E76`, `Y = +1.63..+25.20 m`, `23.57 m`):** **As-built solid windowless 2-story red-brown brick** (`S07A`, superseding the `2012` schematic plan!) with `2` wall sconces and a low brick basement-areaway retaining wall (`Z ≈ +0.9 m`) along its southern `~9 m`.
  4. **West High-Bay (`E78`, `Y = -10.03..+1.63 m`):** `8×6` bi-fold curtainwall at `X = -14.92 m`, with the **corrugated silver-gray Central Mechanical Penthouse** (`2` narrow vertical clerestory slots + `1` hollow-metal roof access door) rising behind it at `X = -11.8 m` (`S07A, S08A`).
  5. **West Stair Tower & Recessed West Entrance (`E79–E82`, `Y = -16.20..-10.03 m`):** Projecting `4.47 m` 3-story stair tower (`E80`, brick L1–2 + smooth silver metal L3) framing a **`2-col × 8-row` stairwell curtainwall**, paired with a recessed `1.70 m` **West Entrance slot (`E82`)** (`single/paired glass door + flat silver metal canopy + 1-col vertical glazing to L3`).
  6. **West Office / Living-Lab Wing (`E83–E92`, `Y = -33.06..-16.20 m`):** 2-story red-brown brick portal framing **`2` silver-metal curtainwall bays (`each 4 cols × 2 rows` on L1 & L2 = `8` window columns/floor)**, topped at Level 3 by a **windowless `5-col × 3-row` smooth silver-gray Alucobond wall** (`S07A`).
- **Required correction:** Rebuild all six West elevation zones to match `S07A` and `S08A/B`.

### D10 — [MEDIUM-HIGH: Windows & Materials — `3.0 / 1.5 pts`] Incorrect North Service-Apron Elevation (`E54–E69`, 4 Engine Test Cells)
- **Baseline asset:** 3-story generic brick punched windows.
- **Real building (`S01, S02, S11A, S11B, S12`):** `2`-story red-brown brick North wall (`Z_parapet = +10.69 m`) spanning `X = -15.80..+18.42 m`, organized into **`4` `27'-0"` (`8.23 m`) Engine Test Cell bays**: each bay has a `0.152 m` (`6"`) recessed **translucent white Kalwall cellular daylighting assembly (`2` left cols + `4×3` transom + `2` right cols)** surrounding a centered **beige painted hollow-metal double equipment door**, separated by wide red-brown brick piers (`E56, E61, E65, E67`).
- **Required correction:** Lower North wall to `+10.69 m` and model the `4` recessed Kalwall + double-door Engine Test Cell portals.

### D11 — [MEDIUM: Proportions, Massing & Roof — `2.0 pts`] Schematic Floating Roof Boxes vs. Verified Rooftop Skylight, Chiller Arrays, Exhaust Stacks & Guardrails
- **Baseline asset (`S14A, S14B`):** Floating white/dark boxes and stubby cylinders up to `Z = 18.10 m`.
- **Real building (`S01, S02, S03, S05`):**
  - White/light-gray TPO membrane roofs (`+9.50 m` North/High-Bay, `+9.69 m` SE Cube, `+15.05 m` 3F/Penthouse) with dark-gray walkway paver strips and prefinished aluminum parapet copings.
  - **`4×2`-pane pitched glass Atrium Skylight (`+15.81 m`)** centered at `X ≈ -4.5..+0.2 m, Y ≈ -15.2..-12.2 m`.
  - **Two `2×4` (`8`-fan) air-cooled chiller banks (`+11.18 m`)** on the North roof (`NW bank X ≈ -11.5..-4.5 m`, `NE bank X ≈ +4.5..+11.5 m`, `Y ≈ +32.0..+35.8 m`), `4` linear exhaust curbs along the North parapet (`Y ≈ +37.0 m`), `2` curved exhaust goosenecks (`Y ≈ +19 m`), `3` exhaust curbs along the South 3F parapet (`Y ≈ -28.8 m`), **`4` slender white vertical exhaust flues** (`S05`), and **galvanized pipe safety guardrails** along the 3F/Penthouse parapets.
- **Required correction:** Model grounded, accurately positioned rooftop equipment, skylight, stacks, and safety railings.

### D12 — [MEDIUM: Materials & Glazing Readability — `1.5 / 3.0 pts`] Near-Opaque Noise Glazing, Missing Cladding Material Separation & Interior Slab/Label Clipping
- **Baseline asset (`refine_r2.py`):** Uses `Transmission Weight = 0.06` noisy opaque glass, uniform dark brick, no distinction between smooth silver Alucobond, horizontal flat-lock dark zinc, corrugated penthouse metal, and milky Kalwall, AND cuts `Schematic interior floor plate 02` (`Z = 4.68 m`) and `03` (`Z = 8.88 m`) plus giant floor text objects (`HLAB schematic zone label | ...`) straight across the 2-story High-Bay and South Entry glazing.
- **Required correction (`exterior_only` Brief 1.6):**
  - Build distinct procedural materials for all `7` exterior material families (see Dossier Section 7) including physically plausible reflective/transmissive low-E glazing (`IOR ~1.52`, light blue-green tint, partial transmission).
  - **Preserve existing schematic interior objects** (worktables, monitors, partitions, test-rig frames per Brief 1.6), but **trim/open Floor 2 & Floor 3 slabs out of the double-height High-Bay (`Y = -10.0..+1.6 m`) and 2-story South Entry Vestibule**, align Floor 2 (`Z ≈ +4.57 m`) and Floor 3 (`Z ≈ +10.2..+10.5 m`) with the exterior spandrel bands, and hide/reposition floor text labels so exterior views through the curtainwalls (`S09A, S06B`) are clean and defect-free.
