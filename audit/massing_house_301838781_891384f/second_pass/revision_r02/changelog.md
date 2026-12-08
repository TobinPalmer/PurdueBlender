# Revision r02 Changelog — Pi Beta Phi (Indiana Delta Chapter House, 1012 W. State St.)

- **Building ID:** `massing_house_301838781_891384f`
- **Asset Path:** `modular/buildings/massing_house_301838781_891384f.blend`
- **Asset SHA-256:** `3514642a7aee894daab5816cb28c9544b030a0fa23642ae6c0038710fdce84d7`
- **Manifest Contract:** `local_coordinates: true`, `placement_origin_xy_m = [-429.57778493112545, -311.88038117902056]`, Scene `Building_massing_house_301838781_891384f`, Export Collection `Asset_massing_house_301838781_891384f`, Root Empty `AssetRoot_massing_house_301838781_891384f` at `(0, 0, 0)`.
- **Strict Reopened Polygon/Quad-Level Audit (`reopen_verification.json`):** `59` objects (`7` portable procedural PBR meshes [`101,719` verts / `90,066` faces], `51` native invisible Cycles `AREA` lights, `1` root empty), `59` materials, `4` self-contained packed RGBA textures, `0` leaked objects, `0` cameras, **`0 / 51` bad visible lights**, `0` external images/fonts/libraries, **`sat_diff_material_overlaps: 0`** and **`sat_same_material_overlaps: 0`** at strict polygon/quad-level `<= 6.0 mm` / `>= 0.003 m²`, and **`blocked_glazing_count: 0 / 946`**.

## Complete Resolution of All 6 `review_r01` Findings (#306)

1. **`EXT-1` (Grounded Lush Dark-Forest-Green Boxwoods & Calibrated Brick Mortar):**
   - Rebuilt `add_organic_shrub` into 2 grounded tiers of 24 ruffled, dark-forest-green foliage tufts (`PBP_Shrub_Boxwood` = `(0.018, 0.048, 0.016)`, `PBP_Shrub_Highlight` = `(0.030, 0.072, 0.022)`) seated firmly into dark mulch beds (`z_min = 0.008 m`) beneath ALL foundation shrubs and flanking the SW `PI BETA PHI` monument sign — zero floating shrubs, zero pastel balloons!
   - Narrowed `PBP_Brick_Colonial` mortar (`Mortar Size: 0.014`, weathered mortar `(0.22, 0.20, 0.17)`) so sunlit brick elevations read as rich, cohesive Georgian red-brick matching `sv_02` & `sv_05`.

2. **`INT-1` (Basement Dryer Clearance, Watertight NE Step Corner & F1 Veranda Light Leak):**
   - Relocated the 6 Basement Laundry stacked dryers cleanly to `u = 4.45, 5.65, 6.85, 8.05` (West) and `12.25, 13.65` (East) — leaving a `3.4 m`-wide 100% unobstructed exit path in front of the NE stairwell doorway (`u = 9.45..10.40`, verified in `int_15_probe_bsm_laundry_door.png`).
   - Sealed the NE exterior step corner (`U = 15.18..15.81, V = 13.44..13.78`) watertight across ALL 4 levels: added the missing Basement concrete corner block, set interior end-caps (`start_end_mat` / `end_end_mat`) to `PBP_Plaster_Cream` on `U_NEP1` & `U_NE1`, and added a continuous plaster interior corner casing from Basement through 3F — zero exterior sky, brick, or white siding visible in Basement Laundry (`int_15`) or 3F NE Suite (`int_14_probe_f3_ne_suite.png`).
   - Added a watertight SE Courtyard re-entrant corner plug (`U = 3.04..3.38, V = 0.58..0.92`) and tightened partition wall bottoms (`z0 + 0.008`) & full-width baseboards (`sa + 0.012 .. sb - 0.012`), completely eliminating the triangular sunlight leak at the F1 Veranda Lounge North baseboard (`int_04`).

3. **`INT-2` (Central Stairwell Grounded Mid-Landing Columns, Closed Cutout & Double-Sided Balustrades):**
   - Set `v_bot = v0 + 0.02` in `add_switchback_stair`, eliminating the `0.40 m` floor trench at the South Library edge of the 1F Grand Stairwell cutout (`int_03`).
   - Added 4 continuous grounded square white structural support columns at all 4 mid-landing corners running continuously from the Basement concrete slab through every mid-landing (`Z_BSM_FLR -> z_m0 -> z_m1 -> z_m2`) — zero cantilevered landings (`int_01`, `int_04`).
   - Added complete double-sided balustrades (dense `<= 0.10 m` vertical white balusters, corner walnut newels & continuous walnut handrails) along BOTH inner and outer edges of both lower and upper stair flights plus a mid-landing back guardrail (`int_01`, `int_03`).

4. **`INT-3` (Seamless Flush Undermount Bathroom Sinks, Paneled Shaker Vanity & Enclosed Toilet Stalls):**
   - Replaced oval basins over rectangular holes with flush rectangular hollow recessed porcelain undermount basins overlapping the quartz countertop cutouts by `24 mm` on all 4 sides — zero dark corner gaps (`int_09_f2_community_bathroom.png`).
   - Articulated every vanity base with paired recessed Shaker cabinet doors, drawer panels, vertical chrome pulls, and walnut toe-kick.
   - Enclosed BOTH toilet stalls completely with South end, center, and North end partition walls (`st_v0 + 0.05`, `v_tdiv`, `st_v1 - 0.05`), and trimmed the NE stairwell South partition cleanly at `u = 8.98` while making the East bathroom wall `u = 8.88` continuous (`7.21..13.42`) — removing the stray vertical rib beside the toilet tank (`int_09`).

5. **`INT-4` (Interior Furniture Craftsmanship Polish):**
   - Densely stocked all walnut bookcases (`85%+` shelf fill with varied book widths, heights & classic leather/cloth colors over a dark recessed walnut backing panel, `int_03`).
   - Articulated suite dressers (`add_dresser`: molded overhanging top, recessed walnut plinth, 4 proud drawer fronts w/ twin brass pulls) and study desk pedestals (3 drawer fronts + brass pulls, `int_07`, `int_08`, `int_10`).
   - Upgraded sofa throw pillows to smooth-shaded plump tilted bolster cushions (`int_02`, `int_04`).
   - Upgraded Dining Hall centerpieces to delicate porcelain vases with slender green stems & floral blossoms (`int_05`).
   - Richly furnished the 2F Portico Lounge (`int_13_probe_f2_portico_lounge.png`): wine sofa, legged walnut coffee table, twin oak end tables w/ glowing lamps, stocked walnut bookcase, framed Campus Art & Pi Beta Phi Crest.

6. **`TECH-1` (Zero Quad-Level & Triangulated SAT Overlaps):**
   - Raised partition door jamb bottoms to `z0 + 0.018` (`10 mm` clear of partition bottoms at `z0 + 0.008`), resolving all `76` quad-level `PBP_Trim_White` vs `PBP_Plaster_Cream` overlaps.
   - Upgraded `render_pbp_review.py` to run strict native polygon/quad-level 2D-clipped SAT (`<= 6.0 mm`, `>= 0.003 m²`) and verified **`sat_diff_material_overlaps: 0`**, **`sat_same_material_overlaps: 0`**, **`blocked_glazing_count: 0 / 946`**.
