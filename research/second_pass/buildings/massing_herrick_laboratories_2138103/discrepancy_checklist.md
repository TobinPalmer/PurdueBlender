# Exterior Discrepancy Checklist — Herrick Laboratories / Herrick Acoustics (`massing_herrick_laboratories_2138103`)

**Baseline Asset Inspected (Read-Only):** `modular/buildings/massing_herrick_laboratories_2138103.blend`  
- **Git LFS SHA-256:** `5e35c8fed51d4233970c8c168433b64c8147d2caffb09e154b57aac976e9ae9e` (`298,106` bytes; first-pass `r2` scored `8.4/10` on legacy rubric in `audit/massing_herrick_laboratories_2138103/independent_grade/r2/result.json`)  
- **Baseline Builder:** `modular/buildings/build_massing_herrick_laboratories_2138103.py`  
- **Baseline Renders:** `audit/massing_herrick_laboratories_2138103/r2/herrick_acoustics_courtyard_preview_r2.png` and `herrick_acoustics_plan_preview_r2.png` (side-by-side comparison in `S14`)  
- **Exported Collection / Object:** `Asset_massing_herrick_laboratories_2138103` containing 1 joined mesh (`Herrick Acoustics | historic barn and wings`, `10,315` verts, `7,663` faces, campus world coordinates, **no `AssetRoot` empty yet** — note `modular/AGENTS.md` / `sp_kit` second-pass gate requires `AssetRoot` at identity transform inside `Asset_massing_herrick_laboratories_2138103` while preserving campus world coordinates!).

---

## Ranked Discrepancies (Highest Visual & Rubric Impact First)

### D01 — CRITICAL (Massing, Silhouette & Signature Architecture): Central Barn Roof Rotated 90° Wrong, Single-Slope Instead of T-Shaped Gambrel, and Missing Hay-Hood Cross-Gable
- **Baseline `r2` Defect (`S14`, `build_...py` L93–106):** Models a single rectangular box (`X = [-630.8, -596.0], Y = [-519.8, -489.1]`) capped by a shallow single-pitch gable whose ridge runs **North–South** (`eave 6.90 m -> ridge 9.25 m`), presenting a flat triangular brick gable wall to the north courtyard!
- **Verified Real Building (`S01`–`S05`, `S07`–`S11`):**
  1. The 1919 Horse Barn is a **T-shaped two-slope gambrel structure**:
     - **Mass A1 (North Transverse Gambrel Headhouse):** Ridge runs **East–West** at `Y = -493.08 m`, spanning `X = [-629.8, -598.8]` (`31.0 m`), width `~16.0 m` (`Y = [-501.1, -485.0]`), so the **broad gambrel slope** faces the north courtyard! Lower steep slopes pitch at **`45.9°` (N) / `46.4°` (S)** from eave `H = 5.35 m` to gambrel knuckle `H = 8.95 m` (`Y = -489.65` N / `-496.55` S); upper slopes pitch at **`24.4°` (N) / `24.8°` (S)** to the ridge at **`H = 10.48 m`**.
     - **Mass A2 (Central-South Longitudinal Gambrel Stem):** Intersects `Mass A1` at a cruciform valley behind the cupola and runs **North–South** along centerline `X = -613.85 m` from `Y = -493.08 m` to `Y = -524.92 m` (`span ~15.3 m`, `X = [-621.5, -606.2]`), with lower steep slopes **`46.2°` (W) / `46.5°` (E)** (`eave 5.35 m -> break 8.85 m`) and upper slopes **`28.0°` (W) / `27.9°` (E)** to ridge **`H = 10.59 m`**.
  2. **Central Jerkinhead Hay-Hood Cross-Gable (`S04`, `S05`, `S09`):** Centered over the north portico at `X = [-617.1, -610.5]` (`width 6.6 m`), breaking up from the north eave to `H = 9.78 m` with a clipped/jerkinhead peak, dark-bronze raking fascia, brick tympanum, radial brick soldier arch, and a **4-light segmental-arched dark-bronze window** (`sill ~5.6 m, crown ~7.1 m`). Completely absent in `r2`.
  3. **Dormer Count & Placement (`S01`–`S05`):** `Mass A1` has **4 shed dormers** (`2` on North slope at `X = [-624.3, -618.5]` & `[-609.1, -603.2]`, and `2` symmetric on South slope, each `~5.85 m` wide with **4-unit** dark-bronze ribbon windows, `H = 8.78 -> 9.30 m`), plus **2 small gabled attic vent dormers** on `Mass A2`'s east slope (`Y ~ -499.5` & `-506.0`). `r2` had only 2 generic boxes floating on a wrong N–S roof plane.
  4. **Cupola Position, Height & Bell-Cast Profile (`S03`, `S05`, `S09`):** Real cupola sits at `X = -613.85, Y = -493.15 m` (`2.7 × 2.6 m` dark-bronze louvered base `H = 10.48–11.55 m`, concave bell-cast pyramidal shingle roof rising to **`H = 13.08 m`**, plus `~1.4 m` lightning rod spire). `r2` placed a squat brick box at `(-613.4, -504.45)` peaking at `10.95 m`.

### D02 — CRITICAL (Proportions & Massing): Uniform `5.0 m` Extrusion Across Rear/South Sub-Masses Hides the `6.995 m` 2-Story Reverberation Block, `3.9 m` Sloped EPDM Skylight Pockets, and `3.88 m` Hyphen Setbacks
- **Baseline `r2` Defect (`S14`, `build_...py` L86–87):** Extrudes the entire 66-vertex `FID 246` polygon uniformly to `Z = 5.00 m`.
- **Verified Real Building (`S01`–`S03`, `S06`, `S07`, `S13`):**
  - **West & East Courtyard Wings (`Mass D_W`, `Mass D_E`):** Flat ballasted roofs at **`H = 5.36 m`** (`RMSE 0.031–0.033 m`), parapet wall top `~5.45 m` with `0.22 m` cream cast-stone coping.
  - **West & East Hyphen Connectors (`V08..V10 / V60..V62` & `V16..V17 / V29..V31`):** Step **down** noticeably below both wings and barn eave (`S04, S08`) to **`H = 3.88 m` (W) / `3.87 m` (E)**!
  - **SW & SE 1-Story Stall/Lab Pockets (`Mass B1` `V54..V57` & `Mass B2` `V35..V45`):** Step **down** to outward-sloping `4.7°` black EPDM shed roofs (**`H = 4.31 m` at inner barn stem wall -> `H = 3.51 m` at outer brick parapet**, `RMSE 0.021–0.026 m`), each topped by a centered **gabled skylight curb (`H = 5.14 m` SW `2×3`-pane, `H = 5.22 m` SE)**.
  - **Far-South 1974 Reverberation Chamber Block (`Mass C`, `V48..V53`, `18.68 × 11.32 m`):** Rises as a **2-story (`H = 6.995 m`, `RMSE 0.024 m`) windowless red-brick high-bay enclosure** with light parapet coping and a `7.85 m` west rooftop curb!

### D03 — HIGH (Signature Architecture): Open 3-Bay Courtyard Colonnades & Planter Loggias Extruded as Solid `5.0 m` Brick Walls
- **Baseline `r2` Defect (`S14`):** Because `FID 246` includes the footprint of the two northern courtyard colonnade projections (`V03..V07` on West Wing, `V18..V22` on East Wing), `r2` extruded them as blind `5.0 m` solid brick blocks!
- **Verified Real Building (`S03`–`S05`, `S08`, `S09`):** Both `V03..V07` (`3.29 × 5.53 m`) and `V18..V22` (`3.31 × 5.48 m`) are **open-air 1-story cast-stone colonnades (`canopy top H = 3.84 m`)**, each supported by **4 square cast-stone piers (`~0.32 × 0.32 m`)** standing on a **raised cast-stone planter box (`H ~ 0.85 m`)**, sheltering a **north-facing glazed double-door entrance** (`V03->V04` and `V21->V22`)!

### D04 — HIGH (Signature Architecture & Entrances): Central `"HERRICK LABORATORIES"` Portico Misplaced at `Y = -488.7 m` with Wrong Pier Count, Wrong Height (`3.8 m`), and Oversized Wall-Mounted Text
- **Baseline `r2` Defect (`build_...py` L154–168):** Places the entrance at `Y = -488.68 m` (`6 m` too far south, inside the barn roof!) with only 4 columns, canopy at `3.8 m`, and huge `1.05 m` text floating at `Z = 4.35 m`.
- **Verified Real Building (`S01`, `S03`–`S05`, `S09`):**
  - `FID 246` vertices `V11 -> V12 -> V13 -> V14` (`X = [-621.29, -607.86]`, `Y = [-484.85, -482.56]`) ARE the exact **`13.43 m × 2.27 m` portico footprint**!
  - Canopy slab top is LiDAR-measured at **`H = 3.36 m`** (`RMSE 0.022 m`).
  - Supported along `Y = -482.56` by **6 square cast-stone piers** in a **`1 - 1 --- 1 - 1 --- 1 - 1` paired-end / center-frame rhythm** (`5` bays: narrow end bay, wide raised-planter bay, center entrance bay, wide raised-planter bay, narrow end bay).
  - Recessed wall (`Y = -484.85`) has a **clear-anodized storefront door + wide left sidelite + transom** in the center bay, **2 single limestone-trimmed windows** behind each planter bay, and **1 paired limestone-surrounded window** on the brick wall outside each end of the portico (`V10->V11` and `V14->V15`).
  - Brushed-aluminum dimensional capital letters **`HERRICK LABORATORIES`** (`cap height ~0.32 m`) stand directly on the **top front edge of the portico fascia (`Z = 3.36–3.68 m`)**.

### D05 — HIGH (Windows & Openings): Algorithmic `3.1 m` Perimeter Window Loop Violates Every Real Elevation's Opening Schedule
- **Baseline `r2` Defect (`build_...py` L124–152):** Loops blindly around every polygon edge `> 5 m`, placing dark-framed windows every `3.1 m` and vertical cream posts from ground to roof every `3.5 m` — even putting windows across the **windowless** `1974` Reverberation Chamber (`V48..V53`) and full-height exterior posts that do not exist!
- **Verified Real Building (`S04`–`S11`, `S13`):**
  - **1957 Wings (`Mass D_W`, `Mass D_E`):** Have **continuous recessed horizontal ribbon surrounds** (cream cast-stone continuous sill at `Z ~ 1.45 m`, head lintel at `Z ~ 3.25 m`, and `~0.35 m` piers **only within the window band height**, NEVER floor-to-eave posts!) with clear-anodized `2×2` sash: **4 bays** on each North end (`V02->V03`, `V22->V23`), **10 bays** on West outer wall (`V01->V02`), **8 bays** (`1 brick-infilled + 7 glazed` on East courtyard `V17->V18`; `1 narrow + 7 full glazed` on West courtyard `V07->V08`).
  - **SW 1-Story Wing (`Mass B1`, `V55->V56`):** 1919 brick wall with **5 segmental-arched openings** (`4 windows + 1 south door`), not modern ribbon strips.
  - **South Reverberation Chamber (`Mass C`, `V48..V53`):** **Zero windows** (`12-inch+` concrete acoustic shell inside brick veneer, `S07` & `S13`).

### D06 — MEDIUM (Rooftop & Site-Attached Details): Missing East Wing `7.22 m` Louvered Penthouse, 2 Secondary RTUs, Eastern Red-Roofed Vestibule, West Exhaust Vents, and SW Condensers
- **Baseline `r2` Defect:** Completely bare flat wing roofs; extrudes `V24..V27` (`East Vestibule`) to `5.0 m` as part of the main wing parapet.
- **Verified Real Building (`S01`–`S05`):**
  - East Wing roof carries **3 distinct mechanical units**, most prominently the **`6.48 × 2.06 m` (`H = 7.22 m`) off-white louvered penthouse** highly visible in courtyard views (`S04, S05`), plus north (`7.05 m`) and SE (`7.05 m`) RTUs.
  - `V24..V27` (`3.71 × 4.16 m`) is a **lower `1-story` (`eave ~3.3 m, ridge ~4.3 m`) E–W gabled red-shingle brick vestibule**, not a `5.0 m` flat block!
  - West Wing carries **5 spun-aluminum mushroom exhaust vents**, a **brown sheet-metal parapet duct crossover** (`S05`), and **2 ground HVAC condensers** at the SW recess (`V00..V01`).

### D07 — MEDIUM (Materials & Glazing): Opaque Dark-Teal Glass, Oversaturated Flat Red Roof, and Zero Glazing Backing
- **Baseline `r2` Defect:** Uses flat solid Principled BSDF colors (`glass` opaque `.025,.13,.18` with `0` transmission and `0` interior backing; `roofmat` dark maroon `.25,.045,.035`).
- **Verified Real Building (`S04`–`S06`, `S13`):** Needs procedural weathered red-brown running-bond brick with mortar variation, warm buff Indiana limestone/cast-stone trim, granular red-brown architectural asphalt-shingle texture on the T-barn, dark charcoal EPDM on `Mass B1/B2`, weathered grey gravel/ballast membrane on `Mass D_W / D_E / C`, and semi-transmissive/reflective glass backed by floor/ceiling planes and subtle off-white venetian-blind/lab backing planes (`brief 1.6`).

### D08 — PORTABILITY & CONTRACT GATE: Missing `AssetRoot` Hierarchy & Embedded Workbench Render Rig
- **Baseline `r2` Defect:** Leaves a `Render_Setup_Herrick` collection (`ground`, `cameras`, `lights`, `BLENDER_WORKBENCH` engine) in the `.blend` and lacks `AssetRoot` at identity transform inside `Asset_massing_herrick_laboratories_2138103`.
- **Required Fix (`AGENT_BRIEF.md` sections 4–5):** Parent all exported objects under `AssetRoot` at `(0,0,0)` identity transform inside `Asset_massing_herrick_laboratories_2138103`, keep coordinates in campus world space (`min_z >= 0.000 m`), remove legacy Workbench render rig objects that could drop `SP_Ground` (`z = -0.08 m` in `r2`!), and verify with `tools/fresh_open_check.py`.
