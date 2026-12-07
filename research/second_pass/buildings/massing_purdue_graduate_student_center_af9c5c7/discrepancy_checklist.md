# Discrepancy Checklist — Purdue Graduate Student Center (`massing_purdue_graduate_student_center_af9c5c7`)

Comparison of current first-pass asset (`SHA f3133fc447a1d9cc29db970dd286e417ac08b9ced6cdcb07c031bba1d878b25b`, built by `modular/buildings/build_massing_purdue_graduate_student_center_af9c5c7.py`) against second-pass verified evidence (`REF-01`–`REF-11`). Ranked by exterior visual impact and official rubric weight (`Windows & openings 3.0`, `Signature architecture 2.5`, `Proportions, massing & roof 2.0`, `Materials & colour 1.5`, `Consistency 1.0`).

---

## Priority 1 — Critical / High Visibility (Defining Massing, Arcade & Openings)

1. **Tacked-on metal cantilever canopy instead of deep collinear brick colonnade (`Signature 2.5` + `Massing 2.0`):**
   - **Current asset:** Extrudes `FID 526` as a flush brick box (`z = 0..3.65 m`) and bolts two thin gray/concrete cantilevered slabs (`depth = 1.9 m`, `thickness = 0.22 m` at `z = 3.25 m`) sticking out from the wall with a broken step at `v3-v4`.
   - **Real building (`REF-01`, `REF-02`, `REF-06`, `REF-09`, `REF-11`):** Has **NO cantilevered metal canopy**. Instead, **3 square `0.813 m × 0.813 m` (`4×4` brick) masonry piers (`Piers 1–3`)** stand along a **single strictly collinear outer SW line** (`v_NE ≈ -13.60 .. -13.78 m`, zero jog!), carrying a **deep `1.43 m` (`18`-course) brick fascia beam + `0.14 m` sheet-metal coping (`z = 2.75 .. 4.32 m`)**, with a smooth off-white soffit (`z ≈ 2.82 m`) sheltering the `~2.00 m`-deep recessed `Bay 1` entry loggia and `~0.55 m`-recessed `Bay 2` window wall, plus a `90°` NW brick fascia return (`z = 2.75 .. 4.32 m`) back to `v6` over an open walk-through portal!

2. **Placed storefront & windows on the wrong edges and in the wrong counts/sizes (`Windows & openings 3.0`):**
   - **Current asset:** Puts a giant flush dark box window (`0.62..2.55 m`) + paired doors on `v2-v3` (`Bay 2`!), puts `2 + 2 = 4` wide horizontal windows (`~2.8 m × 1.10 m`) on `v4-v5` and `v5-v6`, and adds `9` narrow `0.42 m` fake pilasters across `v2-v5`.
   - **Real building (`REF-01`, `REF-02`, `REF-11`):** **Completely reversed between `Bay 1` and `Bay 2`!**
     - **`Bay 1` (`v5-v4`, NW bay under the sign):** Left `~1.19 m` is an **open walk-through breezeway** to the NW portal; right `~3.85 m` is the **full-height recessed dark-bronze storefront (`z = 0.00 .. 2.82 m`)**: `[2×4 fixed window grid (~1.85 m)] + [paired glass doors (~1.56 m × 2.13 m) with single wide transom above] + [1×4 narrow sidelight (~0.42 m)]`, plus a `90°` `~1.55 m` glazed return on the NW inner lobby wall (`REF-02`) and a `1.19 m` brick step wall (`v4-v3`) on the right.
     - **`Bay 2` (`v3-v2`, SE bay, `9.76 m` clear span between `Pier 2` and `Pier 3`):** Solid `7:1` common-bond brick wall recessed `~0.55 m` behind `Piers 2–3`, containing **ONLY 2 narrow vertical dark-bronze fixed windows** (`0.61 m` wide × `1.24 m` tall, `z = 0.85 .. 2.09 m`), located `1.14 m` SE of `Pier 2` and `~1.45 m` NW of `Pier 3`!

3. **Wrong overall height (`3.65 m` flat top vs. `4.32 m` LiDAR-measured parapet + recessed `4.01 m` sloped flat roof) (`Massing & roof 2.0`):**
   - **Current asset:** Flat concrete top face at `z = 3.65 m` with zero parapet kerb.
   - **Real building (`REF-09` USGS 3DEP LiDAR, `n = 144` roof + `n = 39` coping returns):** Outer brick parapet + metal coping top is **`z = 4.32 m ± 0.05 m`** (`54` courses × `77.4 mm` = `4.18 m` brick + `0.14 m` dark metal coping), while the projecting 1-story flat tan membrane roof (`v_NE < -6.79 m`) sits inside a **`0.31–0.40 m` parapet kerb**, sloping gently from `z = 4.18 m` (against garage wall) down to `z = 3.92 m` (`median = 4.01 m`). (`4.32 m` stays safely below master's `z = 4.50 m` garage cutout.)

---

## Priority 2 — Important Signature & Material Corrections

4. **Clipped, misplaced, undersized fascia signage (`Signature 2.5`):**
   - **Current asset:** Places `0.28 m` text on `v2-v3` at `z = 3.47 m` where the fake canopy clips the bottom of `PURDUE GRADUAT STUDENT CENTER` (`preview_three_quarter.png`).
   - **Real building (`REF-01`, `REF-02`, `REF-11`):** Centered cleanly over **`Bay 1` (`NW` bay between `Pier 1` and `Pier 2`)** on the unobstructed brick fascia (`z ≈ 3.14 .. 3.45 m`, height **`0.31 m`**, `~0.03 m` relief, pale off-white/silver sans-serif capitals).

5. **Missing masonry articulation — soldier lintel/cornice bands, central header stripe, and window soldier spandrels (`Signature 2.5` + `Materials 1.5`):**
   - **Current asset:** Uniform monochrome procedural running bond everywhere.
   - **Real building (`REF-11`):**
     - Fascia has a **`0.24 m` upright soldier-course lintel** at the bottom (`z = 2.75 .. 2.99 m`), a **`1`-course continuous header/rowlock stripe** at mid-height (`z = 3.46 .. 3.54 m`), and a **`0.24 m` upright soldier-course cornice** at the top (`z = 3.94 .. 4.18 m`) beneath the `0.14 m` dark bronze-gray sheet-metal coping.
     - Both `Bay 2` narrow windows have **3 stacked upright soldier courses above the head (`z = 2.09 .. 2.80 m`)** and **2 stacked soldier courses below the sill (`z = 0.37 .. 0.85 m`)**.
     - Brick blend is **mottled terracotta-red (`~65%`), deep maroon (`~25%`), and dark ironspot/charcoal (`~10%`)** in `7:1` common bond with bright cream-buff mortar (`REF-01`, `REF-11`).

6. **Collection root & glazing transparency (`Gates` + `Windows 3.0` + `Consistency 1.0`):**
   - **Current asset:** Check `AssetRoot` identity parenting (`AGENT_BRIEF.md` §5: `AssetRoot` at identity transform must parent everything inside `Asset_massing_purdue_graduate_student_center_af9c5c7`; first-pass builder linked objects directly to collection without `AssetRoot`!). Also replace opaque `alpha=1, transmission=0` dark glass (`glass` / `door_glass` in first-pass builder had zero transmission) with Cycles semi-transmissive dark tinted architectural glass backed by clean interior floor, `z ≈ 2.82 m` ceiling, and partitions so no black voids or clipping show in `sp_render` close-ups.
