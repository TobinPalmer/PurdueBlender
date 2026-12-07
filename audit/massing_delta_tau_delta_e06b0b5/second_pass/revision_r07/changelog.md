# Revision r07 Changelog — Delta Tau Delta (`massing_delta_tau_delta_e06b0b5`)

- **Asset:** `modular/buildings/massing_delta_tau_delta_e06b0b5.blend`
- **SHA-256:** `eec620e4aa405a791f2f0c119ca702bdf562c49186920f032654583fcd6ffe05`
- **Collection:** `Asset_massing_delta_tau_delta_e06b0b5` (`91` objects: `42` procedural PBR mesh groups [`88,316` verts / `58,335` faces], `48` invisible native Cycles area lights, `1` root empty; `0` leaked objects, `0` cameras, `0` visible lights, `0` external images/libraries)
- **World Bounds:** `X=[312.665, 336.200]`, `Y=[61.060, 104.220]`, `Z=[0.000, 17.390]` m
- **Coplanar Z-Fighting Audit (exact `@verifier-2` 2D SAT):** **`visible_true_2d_sat_diff_overlaps: 0`** (down from `2,521` in `r06`!)

## Fixes Addressing Every `review_r06` Finding + Self-Audit Polish

1. **`EXT-1` (Gable Coping, Roof Ends, 3F East Gallery & Dormers):**
   - Replaced cylindrical gable verge rods with crisp rectangular sloped Indiana limestone parapet verge copings (`d=-0.305..+0.075`) with gable-end slate roofs stopping cleanly behind the coping (`ov_gable=0.02`, zero white gable slivers).
   - Rebuilt 1928 North roof end as strictly planar West/East slopes + clean North hip terminating at `Y_HYP_S=88.20` (zero shark fins) and cleanly valley-mitered the 1928 Main West slate slope along the North Cross-Gable valley so zero slate enters the 3F Cross-Gable interior.
   - Repositioned 3F East Gallery strictly inside `Y=88.20..93.72, Z=9.58` and moved all 10 1970 North/South shed dormers cleanly to `Y_N_S+0.70 / Y_N_N-0.70, Z_base=8.85` with roof-slope-trimmed dark copper wedge cheeks and perfectly level caps (zero dormer cheek protrusion, zero gallery collision).
   - Sealed the 1970 East masonry wall gap beneath the 3F East window (`Z=7.35..7.90`) and closed the 2 cm SE alley brick corner hairline (`trim_out_end=0.32`).

2. **`EXT-2` (Diamond Diaper Brickwork, Tudor Entry Doors, Round-Arched Windows & Blind Arcade):**
   - Fixed inverted `ShaderNodeTexBrick.Fac` mask (`1.0 - br.Fac`) in `DTD_Brick_Diaper` so bold 45° burnt-clinker diamond diaper brickwork reads unmistakably on the Central Entry Gable peak matching the 1961 *Rainbow* cover.
   - Upgraded Central Entrance double doors to deeply stained `DTD_Oak_Entry` paneled Tudor doors with true punched 4-pane leaded vision lights, wrought-iron strap hinges, brass handles, and smooth radial leaded fanlight.
   - Smoothed the 3 iconic Great Room 1F round-arched windows (midpoint-cosine spandrels, continuous brick rings, flush keystones & imposts) and built a smooth 4-bay semicircular corbelled brick blind arcade along the Recessed Connector.

3. **`EXT-3` (Weathered Charcoal Slate Roof Realism):**
   - Deepened `DTD_Slate_Roof` linear albedo (`(0.016,0.020,0.026)`–`(0.030,0.036,0.044)`), raised roughness (`0.88`), lowered specular (`0.16`), and added crisp bump (`0.38`) + multi-scale weathering noise.

4. **`INT-1` (Watertight Rooms, 3F Dorm Clearance, Stairwells & Window Reveals):**
   - Sealed 1F Chapter Room SE step-corner floor, ceiling, oxblood carpet, plaster walls, wrapped dark-oak wainscot flush around the step corner, and extended the 1970 East ceiling over the East Stair Annex partition (`X_N_E-0.36..X_N_E-0.24`) eliminating the ceiling daylight sliver above the Delt crest.
   - Replaced 3F Attic Dormitory ceiling-clipping bunks with 4 single Tudor sleeping beds (`X=324.08/328.22`, `>60 cm` clearance below sloped plaster roof) + clear-spaced bedside nightstands with oak top caps, drawer fronts & brass knobs.
   - Added 3-sided 3F stairwell oak guardrails w/ iron balusters, dark-oak anti-slip stair tread nosings, closed the 2 cm foyer ceiling seam (`74.78->74.80`), pulled the Great Room South header girder strictly indoors (`Y=80.88..81.10`, zero exterior poke-through), and extended interior oak window casings to `-0.195` sealing the 2F bathroom window reveal gap.

5. **`INT-2` (Material Polish & Hero Interior Fixtures/Furniture):**
   - Deepened `DTD_Carpet_Burgundy` to rich oxblood `(0.095,0.013,0.018)` / `(0.064,0.008,0.012)` and replaced wave shaders with 3D anisotropic wood grain noise across all wood materials (zero corduroy striping).
   - Upgraded 1F Kitchen with recessed double-basin stainless sink + drains, backsplash & curved gooseneck sprayer, cast-iron spider range grates, red control knobs, stockpot/skillet, and upper stainless plate shelf.
   - Upgraded Library bookshelves with individually varied-height colored hardcovers, air gaps & brass bookends, and classic stepped-brass curved-emerald-glass banker's lamps.
   - Upgraded Chapter Room benches (contoured angled backrests, sculpted end standards, cognac leather seat pads), bathroom vanities (recessed dark toe-kick, shaker doors, brushed-steel pulls), and all bed pillows (smooth parametric rounded plush pillows replacing stepped blocks).

6. **`TECH-1` (Zero True-2D SAT Coplanar Overlaps):**
   - Eliminated all `2,521` non-ground different-material coplanar overlaps down to **`0`** verified by `@verifier-2`'s exact 2D SAT audit algorithm.
