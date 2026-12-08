# Independent Visual Review — Campus Edge on Pierce (`massing_campus_edge_343e3d8`, R145) — `r02`

- **Reviewer:** `v-2` (Independent Visual Reviewer 2)
- **Reviewed Asset:** `modular/buildings/massing_campus_edge_343e3d8.blend`
- **Verified Asset SHA-256:** `8c4aab4b7b430626fdd1500c228452421d3d8b837b3d5e26a86ad62109f16cf5` (verified on disk via `sha256sum`, matching `fresh_open_check.json`)
- **Exterior Score:** **9.15 / 10.0**
- **Interior Score:** **7.95 / 10.0**
- **Acceptance Status:** **NOT ACCEPTED (`accepted: false`)** — Threshold is `10.0 / 10.0` on BOTH exterior and interior with all 7 gates passing.

---

## Summary of Strengths in `r02`

- **Technical Audit (`fresh_open_check.json`):** `0 / 0` strict 2D-clipped SAT (`<= 6.0 mm` across `319,882` polygons!), `0 / 5,828` blocked glazing panes, `0 / 319` bad visible lights, `9 / 9` packed RGBA textures, `0` unpacked/external libs/cameras/fonts/strays, exact manifest scene/collection/root!
- **Exterior:** Exceptional 1:1 match to completed 2019 Campus Edge Street View (`sv_01_2019`, `sv_06_2019`, `sv_07_2019`) & `orthophoto_uv_grid.png` — 3-wing E-shaped 11-story massing, vertical podium + horizontal tower corrugated metal cladding, ironspot brick transfer beams & warm ochre-gold soffits, cylindrical portico columns, crisp unclipped `CAMPUS EDGE` fascia signs, balconies, rooftop HVAC arrays, and L4 courtyards.
- **Interior:** Complete 11-floor (`L1`–`L11`) layout with L4 Pool Deck, Social Courtyard (stainless BBQ, ping-pong, outdoor TVs, firepit, Adirondack chairs), fluted-wood L4 Clubhouse, L1 Leasing Lobby & Fitness Center, and sculpted oval bathroom toilets.

---

## Concrete Fixes Required for `r03` (Path to `10.0 / 10.0`)

1. **`GATE-R2-1` — Fresh Full Render Pass After Final `.blend` Save:** All 29 PNGs in `revision_r02/renders/` (`13:44–14:11`) pre-date the final `.blend` save (`14:12:43`). Render ALL 29 views freshly strictly AFTER saving final `r03` `.blend`!
2. **`EXT-R2-1` — Deep Translucent Sapphire/Turquoise Acrylic Pool Window + Corner Frame Seal (`ext_02`, `ext_11`, `int_02` vs `sv_03`):** Deepen the underwater pool volume & liner shading behind the Pierce St. acrylic window so it reads rich deep sapphire/turquoise water (matching `sv_03_west_mid_pierce.jpg`) instead of flat pale milky pastel blue, and seal the 2 thin dark vertical seam notches at the bottom-left and bottom-right corners of the acrylic frame.
3. **`EXT-R2-2` — Smooth-Shaded Organic Street Tree & Planter Foliage (`ext_08`):** Subdivide & smooth-shade the faceted low-poly diamond/octahedron leaf chunks on street trees and planter shrubs.
4. **`INT-R2-1` — Smooth-Shaded Upholstered Furniture & Detailed L5 Apartment Kitchen (`int_05`, `int_06`, `int_08`, `int_09`):** Apply smooth shading (with clean sharp-edge splits or multi-step bevels) to all sofas, armchairs, bed mattresses, pillows, lampshades, and potted plant leaves so they read plush rather than flat-shaded origami facets; detail the L5 apartment kitchen (`int_08` left: replace blank floating pale-blue box under upper cabinet w/ stainless microwave/hood, detail oven door/handles/knobs/cooktop & backsplash).
5. **`INT-R2-2` — Furnish L2 Podium Unit & L1 East Spine, Close Baseboards/Slits & Bath Counter Cracks (`int_13`, `int_08`, `int_09`, `int_10`, `int_06`, `plan_01_l1`):** Furnish `int_13` L2 podium unit (chair, laptop, nightstand/lamp, rug, art, sofa, kitchen) & East-spine L1 rooms; add continuous baseboards & close dark floor-wall slits in `int_13` (plus bright upper-left glowing seam strip), `int_08` (left wall), `int_09` (right corner), and `int_10` (behind toilet); flush the L5 bath countertop around the sink (removing the 2 dark countertop cracks in `int_10`) + add shower mixing valve/drain, and eliminate the dark seam line slicing across the L1 Lobby rug (`int_06`).
6. **`INT-R2-3` — Stairwell Railing/Light Fix, Fitness Ceiling LED Alignment, Lobby/Corridor Polish & Core Lighting (`int_12`, `int_07`, `int_06`, `int_11`, `plan_01b..04`):** Terminate the `int_12` bottom-right black handrail cleanly into its newel post (no mid-air cantilever) and shift the upper ceiling LED clear of the handrail/balusters; align `int_07` Fitness ceiling linear LED strips parallel between columns (no diagonal clashes into column tops) and add a loaded dumbbell rack; add wall art to bare Lobby side walls (`int_06`), add unit number plaques + ceiling `EXIT` signs to L5 Corridor (`int_11`), and illuminate the dark unlit core/vestibule zones in `plan_01b..04`.
