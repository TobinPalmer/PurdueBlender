# Exterior Discrepancy Checklist — Von's Shops (`massing_von_s_d207e41`)

**Baseline Asset Inspected:** `modular/buildings/massing_von_s_d207e41.blend`  
- **Baseline SHA-256:** `4c2715c05d93ec977e878a231355fe465268d7ab32be798ff12262cfb92a0f76` (`audit/von_s/build_evidence.json`, `audit/von_s/independent_grade_r1/grade_report.md`)  
- **Baseline Builder:** `modular/buildings/build_massing_von_s_d207e41.py`  
- **Baseline Renders Compared:** `origin/master:audit/von_s/previews/von_s_three_quarter.png`, `von_s_state_street_facade.png`, `von_s_mural_detail.png`, `von_s_roof_footprint.png`  
- **First-Pass Grade:** `8.35/10` (first-pass rubric; schematic heights, flat roof, window grid, and mural placement were unverified estimates)

---

## Ranked Exterior Discrepancies (Highest Rubric & Visual Impact First)

### D01 — CRITICAL (Proportions, Massing & Roof — 2.0 pts): Single uniform `8.45 m` flat-topped box instead of three distinct historic buildings (`13.4 m` gabled West, `13.0 m` 3-story Central + rear steps, `4.7 m` 1-story East)
- **Baseline asset:** Extrudes the entire 8-vertex OSM polygon (`975.21 m²`) to one uniform `7.65 m` flat slab with a `8.45 m` perimeter parapet (`build_massing_von_s_d207e41.py` L25–28, L337–347; `von_s_three_quarter.png`).
- **Real building (`S01, S02, S03, S04, S06, S10, S11`):** `OSM way 116427236` comprises **three distinct connected early-20th-century commercial structures**:
  1. **Mass A (`319–329 W. State St.`, `X = 390.01..410.0 m`, `Y = -408.1..-389.3 m`):** 2.5-story corner block with an E-W brown asphalt-shingle **gabled roof** (`18.41°` N slope, `18.05°` S slope, ridge `H = 13.38–13.44 m`, eaves `H = 10.23–10.53 m`), `9` round roof vents, a `16.51 m` guyed TV mast, and low rear walk-in cooler/HVAC enclosures (`Y = -409.97..-408.1 m`).
  2. **Central Lightwell Slot (`X = 409.7..411.3 m`, `Y = -408.1..-395.3 m`):** `~1.3–1.6 m` wide recessed slot dropping to a `H ≈ 4.3 m` 1-story roof behind a `5.3 m` front bridge.
  3. **Mass B (`317 W. State St.`, `X = 410.0/411.3..423.3 m`):** **3-story commercial block** with a `4.80°` south-sloping black EPDM roof (`H = 13.00 m` N to `11.48 m` S behind a `~13.35 m` north cornice/parapet), stepping down at the south rear to a **2-story intermediate roof (`Y = -411.2..-408.3 m`, `H = 7.19 m`)** and a **1-story rear loading wing (`Edges E2–E4`, `Y = -416.03..-411.2 m`, `H = 3.99 m`)**.
  4. **Mass C (`315 W. State St.`, `X = 423.3..433.61 m`, `Y = -416.93..-390.45 m`):** **1-story historic 1926 Post Office / Von's Books** (`1.96°` south-sloping white TPO roof, `H = 4.71 m` N behind `~5.05 m` front parapet to `3.81 m` S), topped by a **`2×4`-pane gabled skylight (`H = 5.23 m`)** and west exhaust hood (`H = 5.96 m`).
- **Required fix:** Subdivide the massing along `X = 410.0 / 411.3 m` and `X = 423.3 m` and `Y = -408.1 / -408.3 / -411.2 m` while keeping the ground-level perimeter strictly registered to all 8 OSM vertices `V0..V7` (`no_footprint_regression`).

### D02 — CRITICAL (Signature Architecture — 2.5 pts): Iconic Von's murals placed on the WRONG facade (West `E0` instead of East `E6` + Mass B East upper wall) and missing 6th bar & ghost signs
- **Baseline asset:** Places one flat pastel 5-bar text box (`add_sign(west[1], ...)`, L384; `von_s_three_quarter.png`, `von_s_mural_detail.png`) on the **West Pierce Street wall (`Edge E0`)**, omits the upper `Von's • Shops •` mural, omits the 6th bottom bar (`POSTERS • VIDEO`), and omits both historic ghost signs (`UNIVERSITY CLEANERS` on `E6` and `Harry's CHOCOLATE SHOP / Coca-Cola` on `E0`).
- **Real building (`S04, S05, S06, S07, S10, S11, S14`):**
  - **Lower 6-bar stacked mural** (`Von's` script over `BOOKS` [green], `RECORDS` [plum], `GIFTS • CARDS` [slate blue], `BEADS • JEWELRY` [blue-gray], `T-SHIRTS • COMICS` [maroon-brown], `POSTERS • VIDEO` [red-orange], painted over red `ERS!` Cleaners ghost lettering) is on the **northern `~4.8 m` of East `Edge E6` (`315 W. State St.`)**, facing **EAST**!
  - **Upper cartouche mural** (`• Von's • / • Shops •` cream script on black arched/pill panel with white border) is on the **East upper brick wall of Mass B (`X = 423.3 m`, `Z ≈ 9.2..11.8 m`)**, facing **EAST**!
  - **`UNIVERSITY CLEANERS` ghost sign** (cream rectangle with faded red-orange 2-line block text) is on **East `Edge E6` (`Y ≈ -412..-407 m`)** above window `E6-8` (`S07, S11`).
  - **West `Edge E0` (Pierce St.)** is cream-painted brick with **`Harry's CHOCOLATE SHOP / Since 1919 / HOT WINGS / COLD BEER / SANDWICHES / CHILI`** + red round **`Coca-Cola`** medallions (`S04, S05, S15`).

### D03 — CRITICAL (Signature Architecture — 2.5 pts): Missing continuous `45 m` brown asphalt-shingle mansard storefront canopy, custom shaped department signs, gooseneck lamps, and Classical pilasters/cornices
- **Baseline asset:** Completely bare flat brick North wall (`von_s_state_street_facade.png`) with zero awning/canopy, zero pilasters, zero quoins, zero cornices, and zero storefront signage.
- **Real building (`S04, S05, S06, S08, S09, S13, S14`):**
  - **Continuous dark-brown asphalt-shingle mansard awning** spans the entire `43.49 m` North State Street frontage (`E7`) and wraps `~5.5 m` south around the NW Pierce St. corner (`E0`) and `~0.8 m` around the NE corner (`E6`), projecting `~1.45 m` with a paneled flat soffit (`Z ≈ 2.75 m`) and recessed round downlights (`S13`), sloped shingle face (`Z ≈ 2.75..4.15 m`), **6 shaped painted Von's department signs + 1 oval Harry's sign**, and paired gooseneck lamps above each sign.
  - **Classical upper facade articulation (`E7` on Mass A & Mass B):** Dark chocolate-brown Classical pilasters (`2` rusticated quoined end pilasters + `1` smooth center pilaster on Mass B; `1` rusticated quoined NW corner pilaster + `5` smooth pilasters on Mass A), architrave frieze band, star tie-rod anchor plates, and projecting bracketed/dentil cornices (`Z ≈ 10.1 m` on Mass A; `Z ≈ 12.6 m` + stepped parapet on Mass B).

### D04 — MAJOR (Windows & Openings — 3.0 pts): Wrong floor count, bay counts, window proportions, and sash types on ALL four elevations
- **Baseline asset:**
  - North `E7`: 4 giant blue boxes + 1 centered door on `F1`, and 6 evenly spaced square (`1.55 × 1.62 m`) windows on `F2`.
  - East `E6`: 5 floating `F2` square windows at `Z = 4.72 m` (above the real 1-story roof!) and zero `F1` windows.
  - West `E0` & South `E1–E5`: **zero** windows or doors anywhere!
- **Real building (`S04–S12, S14`):**
  - **North `E7` Upper:** Mass B has **`4 + 1 = 5`** tall `1-over-1` windows on `F2`, **`4 + 1 = 5`** on `F3`, and **`4 + 1 = 5`** horizontal attic vents; Mass A has **`2-1-2-2-2-1 = 10`** tall `1-over-1` windows on `F2` and **`10`** horizontal attic vents above (`S04, S05, S14`).
  - **North `E7` Ground (`F1`):** Multi-storefront rhythm of recessed single/double wood-and-glass doors, chamfered NW `329` corner entrance with steel column, multi-pane wooden/aluminum display windows with upper transom bands, and dark-brown paneled bulkheads with basement vent grilles (`S04, S05, S08, S09`).
  - **West `E0` (Pierce St.):** `F2` has **`6`** tall narrow segmental-arched `1-over-1` windows (`2` spaced north + `4` grouped south); `F1` has wrapped corner display window, **`2`** small high rectangular bar windows, and **`1`** south loading door (`S04, S05`).
  - **East `E6` (1-Story `315`):** **`8`** ground-floor masonry openings (`E6-1..E6-8`, predominantly `5×4`-pane industrial steel sash with security bars, limestone lug sills, and `2` window AC units in `E6-1` and `E6-5`), plus **`5`** `F3` windows, `F2` windows, and **`4`** attic vents on Mass B's set-back 3-story East wall (`X = 423.3 m`) (`S06, S07, S10, S11`).
  - **South `E5` & `E3`:** `1` central steel window on `E5`; wide recessed double service door + canopy on `E3`; segmental-arched windows + white steel fire escape on Mass B's 3-story South wall (`S11`).

### D05 — MAJOR (Materials & Color — 1.5 pts): Uniform unpainted pink-red procedural brick across walls that are actually cream-painted brick (`E7` & `E0` of Mass A/B) vs. dark red-brown wire-cut brick (`Mass C` & side/rear walls)
- **Baseline asset:** Applies one uniform pinkish-terracotta brick shader across every wall of the entire complex (`von_s_three_quarter.png`), with bright cyan-blue opaque glass boxes stuck onto the outer wall plane (`no reveals`) and a `0.38 m` continuous stone plinth ring.
- **Real building (`S04–S11`):** Sharp historic material split:
  - **Mass A (`319–329`) North `E7` & West `E0`, and Mass B (`317`) North `E7`:** **Warm cream/ivory painted brick** (`~#DDD6BE` in neutral daylight) with **dark chocolate-brown** (`~#3B2D28`) pilasters, cornices, window frames, and storefront bulkheads.
  - **Mass C (`315`) all walls (`E7, E6, E5`), and Mass B East/West/South upper & rear walls:** **Unpainted deep red-brown wire-cut brick** with light buff-gray mortar, **Indiana limestone** lug sills & lintels, and **dark glazed terracotta** wall coping on `E6`.

### D06 — IMPORTANT (Asset Hygiene / Glazing / Topology Gates): Stuck-on opaque glass, non-manifold joined shell (`14,872` open edges), and missing `AssetRoot` convention check
- **Baseline asset:** Joins everything into a single object named `"Von's"` (`14,872` open/non-manifold edges noted in `grade_report.md`) with opaque zero-recess glass boxes (`MATS["glass"]` metallic/opaque Principled BSDF without transmission or interior backing), and lacks `AssetRoot` at identity if rebuilt via `sp_kit` unless carefully reconciled with `manifest.json` (`objects: ["Von's"]`, `collection: "Asset_massing_von_s_d207e41"`).
- **Required fix:** Cut or recess real `0.12–0.20 m` masonry window/storefront reveals, use reflective/partially transmissive dark glass backed by floor slabs (`F1/F2/F3`), ceiling planes (white pressed-tin/acoustic at `Z ≈ 3.7 m`), and simple warm dark retail shelving/blinds so exterior views show realistic depth with zero black voids or light leaks (`AGENT_BRIEF.md` §1.6). Check `tools/fresh_open_check.py` expectations for `AssetRoot` vs. `"Von's"` in `Asset_massing_von_s_d207e41`.
