# Discrepancy Checklist — Purdue Graduate Student Center (`massing_purdue_graduate_student_center_af9c5c7`)

Comparison of current first-pass asset (`SHA f3133fc447a1d9cc29db970dd286e417ac08b9ced6cdcb07c031bba1d878b25b`, built by `modular/buildings/build_massing_purdue_graduate_student_center_af9c5c7.py`) against second-pass verified evidence (`REF-01`–`REF-14`). Ranked by exterior visual impact and official rubric weight (`Windows & openings 3.0`, `Signature architecture 2.5`, `Proportions, massing & roof 2.0`, `Materials & colour 1.5`, `Consistency 1.0`).

---

## Priority 1 — Critical / High Visibility (Defining Massing, Arcade & Openings)

1. **Tacked-on metal cantilever canopy instead of deep collinear brick colonnade (`Signature 2.5` + `Massing 2.0`):**
   - **Current asset:** Extrudes `FID 526` as a flush brick box (`z = 0..3.65 m`) and bolts two thin gray/concrete cantilevered slabs (`depth = 1.9 m`, `thickness = 0.22 m` at `z = 3.25 m`) sticking out from the wall with a broken step at `v3-v4`.
   - **Real building (`REF-01`, `REF-02`, `REF-06`, `REF-09`, `REF-13`, `REF-14`):** Has **NO cantilevered metal canopy**. Instead, **3 square `0.914 m × 0.914 m` (`4.5 × 4.5` modular stretchers = `9` headers = `3'-0"`) masonry piers (`Piers 1–3`)** stand along a **single strictly collinear outer SW line** (`v_NE ≈ -13.56 m`, zero jog!), carrying a **deep `1.29 m` (`19`-course) brick fascia beam + `0.13 m` sheet-metal coping (`z = 2.65 .. 4.07 m`)**, with a smooth off-white soffit (`z ≈ 2.72 m`) sheltering the `~1.78 m`-deep recessed `Bay 1` entry loggia and `~0.51 m`-recessed `Bay 2` window wall, plus a `90°` NW brick fascia return (`z = 2.65 .. 4.07 m`) spanning `6.77 m` NE over a `4.80 m` wide open walkway portal to a `1.06 m` brick jamb pier at `v6`!

2. **Placed storefront & windows on the wrong edges and in the wrong counts/sizes (`Windows & openings 3.0`):**
   - **Current asset:** Puts a giant flush dark box window (`0.62..2.55 m`) + paired doors on `v2-v3` (`Bay 2`!), puts `2 + 2 = 4` wide horizontal windows (`~2.8 m × 1.10 m`) on `v4-v5` and `v5-v6`, and adds `9` narrow `0.42 m` fake pilasters across `v2-v5`.
   - **Real building (`REF-01`, `REF-02`, `REF-11`):** **Completely reversed between `Bay 1` and `Bay 2`!**
     - **`Bay 1` (`u_SE = -9.386 .. -2.39 m`, `7.00 m` clear NW bay under the sign):** NW `1.89 m` (`u_SE = -9.386 .. -7.50 m`, widening to `2.80 m` behind `Pier 1`) is an **open covered walkway** running NE into the garage; `u_SE = -7.50 .. -7.13 m` (`0.37 m`) is the lobby corner brick column; `u_SE = -7.13 .. -2.39 m` (`4.74 m`, `z = 0.00 .. 2.72 m`) is the **recessed dark-bronze storefront**: `[2×4 fixed landscape window grid (2.76 m)] + [paired glass doors (1.56 m × 2.10 m) with single wide transom above] + [1×4 narrow sidelight (0.42 m)]`, plus a `90°` `~2.0 m` 4-row glazed return on the NW inner lobby wall (`u_SE = -7.50 m`, `REF-02`) and a continuous `1.78 m` brick return wall (`u_SE = -2.39 m`, `REF-14`) on the right.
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
   - **Current asset:** Check `AssetRoot` identity parenting (`AGENT_BRIEF.md` §5: `AssetRoot` at identity transform must parent everything inside `Asset_massing_purdue_graduate_student_center_af9c5c7`; first-pass builder linked objects directly to collection without `AssetRoot`!). Also replace opaque `alpha=1, transmission=0` dark glass (`glass` / `door_glass` in first-pass builder had zero transmission) with Cycles semi-transmissive dark tinted architectural glass backed by clean interior floor, `z ≈ 2.82 m` ceiling, and partitions so no black voids or clipping show in `sp_render` close-ups.
