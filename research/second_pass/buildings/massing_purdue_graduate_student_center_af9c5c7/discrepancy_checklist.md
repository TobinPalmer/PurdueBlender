# Discrepancy Checklist — Purdue Graduate Student Center (`massing_purdue_graduate_student_center_af9c5c7`)

Comparison of current saved first-pass asset (`SHA f3133fc447a1d9cc29db970dd286e417ac08b9ced6cdcb07c031bba1d878b25b`, built by `modular/buildings/build_massing_purdue_graduate_student_center_af9c5c7.py`) — plus pre-build verification notes for the prepared `r01` builder (`modular/buildings/build_massing_purdue_graduate_student_center_af9c5c7_second_pass.py`) — against second-pass verified evidence (`REF-01`–`REF-20`). Ranked by exterior visual impact and official rubric weight (`Windows & openings 3.0`, `Signature architecture 2.5`, `Proportions, massing & roof 2.0`, `Materials & colour 1.5`, `Consistency 1.0`).

---

## Priority 1 — Critical / High Visibility (Defining Massing, Arcade & Openings)

1. **Tacked-on metal cantilever canopy instead of deep collinear brick colonnade (`Signature 2.5` + `Massing 2.0`):**
   - **Current asset:** Extrudes `FID 526` as a flush brick box (`z = 0..3.65 m`) and bolts two thin gray/concrete cantilevered slabs (`depth = 1.9 m`, `thickness = 0.22 m` at `z = 3.25 m`) sticking out from the wall with a broken step at `v3-v4`.
   - **Real building (`REF-01`, `REF-02`, `REF-06`, `REF-09`, `REF-13`, `REF-14`):** Has **NO cantilevered metal canopy**. Instead, **3 square `0.914 m × 0.914 m` (`4.5 × 4.5` modular stretchers = `9` headers = `3'-0"`) masonry piers (`Piers 1–3`)** stand along a **single strictly collinear outer SW line** (`v_NE ≈ -13.56 m`, zero jog!), carrying a **deep `1.29 m` (`19`-course) brick fascia beam + `0.13 m` sheet-metal coping (`z = 2.65 .. 4.07 m`)**, with a smooth off-white soffit (`z ≈ 2.72 m`) sheltering the `~1.78 m`-deep recessed `Bay 1` entry loggia and `~0.51 m`-recessed `Bay 2` window wall, plus a `90°` NW brick fascia return (`z = 2.65 .. 4.07 m`) spanning `6.77 m` NE over a `4.80 m` wide open walkway portal to a `1.06 m` brick jamb pier at `v6`!

2. **Placed storefront & windows on the wrong edges and in the wrong counts/sizes (`Windows & openings 3.0`):**
   - **Current asset:** Puts a giant flush dark box window (`0.62..2.55 m`) + paired doors on `v2-v3` (`Bay 2`!), puts `2 + 2 = 4` wide horizontal windows (`~2.8 m × 1.10 m`) on `v4-v5` and `v5-v6`, and adds `9` narrow `0.42 m` fake pilasters across `v2-v5`.
   - **Real building (`REF-01`, `REF-02`, `REF-11`):** **Completely reversed between `Bay 1` and `Bay 2`!**
     - **`Bay 1` (`u_SE = -9.386 .. -2.39 m`, `7.00 m` clear NW bay under the sign):** NW `2.12 m` (`u_SE = -9.386 .. -7.27 m`, widening to `3.03 m` behind `Pier 1`) is an **open covered walkway** running NE to a `~1.05 m`-tall precast concrete garage knee wall at `v_NE = -6.79 m`; `u_SE = -7.27 .. -7.13 m` is a **`~0.14 m × 0.14 m` `90°` dark-bronze aluminum corner post** (NOT a brick column; `REF-02`, `REF-15`, `REF-18`); `u_SE = -7.13 .. -2.39 m` (`4.74 m`, `z = 0.00 .. 2.72 m`) is the **recessed dark-bronze storefront**: `[2×4 fixed landscape window grid (2.76 m) with PURDUE / GRADUATE / STUDENT / CENTER graphic checkerboard] + [paired glass doors (1.56 m × 2.08 m) with single wide transom above bearing '504 / NORTHWESTERN AVE.' lettering] + [1×4 narrow sidelight (0.42 m)]`, plus a `90°` `~2.58 m` (`2×4` / 4-row) glazed return on the NW inner lobby wall (`u_SE = -7.27 m`, `REF-02`, `REF-15`) and a continuous `1.77 m` brick return wall (`u_SE = -2.39 m`, `REF-14`) on the right.
     - **`Bay 2` (`u_SE = -1.476 .. +5.856 m`, `7.33 m` clear span between `Pier 2` and `Pier 3`):** Solid `8:1` common-bond brick wall recessed `0.51 m` (`2.5` stretchers) behind `Piers 2–3`, containing **ONLY 2 narrow vertical dark-bronze fixed windows** (`0.61 m` wide × `1.22 m` tall, `z = 0.82 .. 2.04 m`), at `u_SE = -0.69 .. -0.08 m` and `u_SE = +4.21 .. +4.82 m`!

3. **Wrong overall height & flat un-parapeted top (`3.65 m` flat top vs. `4.07 m` 58-course modular brick + coping parapet & recessed sloped flat roof) (`Massing & roof 2.0`):**
   - **Current asset:** Flat concrete top face at `z = 3.65 m` with zero parapet kerb.
   - **Real building (`REF-09` USGS 3DEP LiDAR + `REF-13` 58-course modular recount):** Outer brick parapet + metal coping top is **`z = 4.07 m ± 0.08 m`** above the `190.30 m` pier-base sidewalk (`58` modular courses × `68.0 mm` = `3.94 m` brick + `0.13 m` dark metal coping; LiDAR coping median `194.32 m - 190.30 m = 4.02 m`), while the projecting 1-story flat tan membrane roof (`v_NE < -6.79 m`) sits inside a **`~0.35 m` parapet kerb**, sloping gently from `z ≈ 3.98 m` (against garage wall) down to `z ≈ 3.72 m`. (`4.07 m` stays safely below master's `z = 4.50 m` garage cutout.)

---

## Priority 2 — Important Signature & Material Corrections

4. **Clipped, misplaced, undersized fascia signage (`Signature 2.5`):**
   - **Current asset:** Places `0.28 m` text on `v2-v3` at `z = 3.47 m` where the fake canopy clips the bottom of `PURDUE GRADUAT STUDENT CENTER` (`preview_three_quarter.png`).
   - **Real building (`REF-01`, `REF-02`, `REF-13`):** Centered cleanly over **`Bay 1` (`NW` bay between `Pier 1` and `Pier 2`)** on the unobstructed brick fascia (`z ≈ 2.99 .. 3.27 m`, height **`0.28 m`** = `4` modular courses, `~0.03 m` relief, pale off-white/silver sans-serif capitals).

5. **Missing masonry articulation — soldier lintel/cornice bands, central header stripe, and window soldier spandrels (`Signature 2.5` + `Materials 1.5`):**
   - **Current asset:** Uniform monochrome procedural running bond everywhere.
   - **Real building (`REF-11`, `REF-13`):**
     - Fascia (`19` modular course-heights = `1.29 m`) has a **`0.203 m` (`8.0 in`) upright soldier-course lintel** at the bottom (`z = 2.65 .. 2.85 m`), `6` stretchers (`0.408 m`), a **`1`-course continuous header/rowlock stripe** (`z = 3.26 .. 3.33 m`), `6` stretchers (`0.408 m`), and a **`0.203 m` (`8.0 in`) upright soldier-course cornice** at the top (`z = 3.74 .. 3.94 m`) beneath the `0.13 m` dark bronze-gray sheet-metal coping.
     - Both `Bay 2` narrow windows have **3 stacked upright soldier courses above the head (`z = 2.04 .. 2.65 m`, `0.61 m`)** and **2 stacked soldier courses below the sill (`z = 0.41 .. 0.82 m`, `0.41 m`)**.
     - Brick blend is **mottled terracotta-red (`~65%`), deep maroon (`~25%`), and dark ironspot/charcoal (`~10%`)** in `8:1` common bond with bright cream-buff mortar (`REF-01`, `REF-13`).

6. **Collection root & glazing transparency (`Gates` + `Windows 3.0` + `Consistency 1.0`):**
   - **Current asset:** Check `AssetRoot` identity parenting (`AGENT_BRIEF.md` §5: `AssetRoot` at identity transform must parent everything inside `Asset_massing_purdue_graduate_student_center_af9c5c7`; first-pass builder linked objects directly to collection without `AssetRoot`!). Also replace opaque `alpha=1, transmission=0` dark glass (`glass` / `door_glass` in first-pass builder had zero transmission) with Cycles semi-transmissive dark tinted architectural glass backed by clean interior floor, `z ≈ 2.71–2.72 m` ceiling, and partitions so no black voids or clipping show in `sp_render` close-ups.

---

## Pre-Build Verification Notes Against Queued `r01` Draft Builder (`build_..._second_pass.py`)

Before or immediately after `r01` runs, note three evidence-backed items discovered in the 2026-12-09 pass (`REF-15`, `REF-18`, `REF-01`, `REF-02`) that differ from the drafted `r01` builder (`commit 7044e82e`):
1. **Spurious `0.37 m` brick column at the lobby `SW-NW` storefront corner (`build_storefront` `U_C = -7.50 .. -7.13 m`):** `REF-02` (3× shadow-lifted) and opposing `REF-15` (`DSC01135.jpg`) prove there is **NO brick column** at `(u_SE = -7.50..-7.13, v_NE = -11.785)`; `REF-01`'s `15 px` brick strip at `x = 952..967` is the **background `1.06 m` `NW` return jamb pier** at `(-10.30, -7.85..-6.79)` (`x_proj = 964.8..986.1 px, y_top = 552.0 px`, `REF-18`). Replace the `0.37 m` corner brick column with a **`~0.14 m × 0.14 m` `90°` dark-bronze aluminum corner mullion post** at `u_SE ≈ -7.27 .. -7.13 m`.
2. **Full-height brick wall closing the NE end of the `Bay 1` walkway (`build_walls` line 644 at `V_G = -6.79 m`, `z = 0..2.71 m`):** Both `REF-01` and `REF-15` (`REF-18` Panels B & C) show open daylight above a **`~1.05 m`-tall (`z = 0.00 .. 1.05 m`) 3-panel scored pale precast concrete garage guard/knee wall** at the NE end of the walkway (`v_NE ≈ -6.79 m`). Replacing the `z = 0..2.71 m` solid red-brick closure wall with the `z = 0..1.05 m` pale precast concrete knee wall restores the sunny open breezeway through-view in `REF-01` and `REF-15`.
3. **Door transom street-address lettering (`REF-01`, `REF-18` Panel B):** The undivided glass transom over the paired entrance doors (`u_SE = -4.37 .. -2.81 m, z = 2.07 .. 2.70 m`) carries two left-aligned lines of gold/cream vinyl text in its upper-left corner reading **`504` / `NORTHWESTERN AVE.`** (absent in the drafted `r01` builder).
