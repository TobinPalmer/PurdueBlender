# Phi Mu Fraternity — Delta Epsilon Chapter (`massing_house_301836574_fff1661`) — Second Pass `revision_r03` Changelog

- **Address:** 201 Waldron St, West Lafayette, IN 47906 (Purdue GIS `FID = 772`, `BLDG_ABBR = SOFM`, founded at Purdue 1929)
- **Asset:** `modular/buildings/massing_house_301836574_fff1661.blend`
- **Final SHA-256:** `f047d8ec91df1b68992395d8ac93e2cc45509d2ef466ef1170d50501300013c2`
- **Builder Script:** `modular/buildings/build_massing_house_301836574_fff1661_second_pass.py`
- **Verification Report:** `audit/massing_house_301836574_fff1661/second_pass/revision_r03/verify_r03.json`
- **Render Set (28 PNGs):** `renders_exterior/` (10 neutral-daylight views) + `renders_interior/` (15 native-lit eye-level views + 3 orthographic cutaways `plan_f1..f3`)

## Reopened Verification Summary (`verify_r03.json`)
- **Scene / Collection / Root Contract:** Scene `Building_massing_house_301836574_fff1661`, Collection `Asset_massing_house_301836574_fff1661`, Root Empty `AssetRoot_massing_house_301836574_fff1661` at `(0, 0, 0)` (Campus World Space, `identity`).
- **Counts:** `67` objects (`13` portable procedural PBR meshes [`100,218` verts / `83,421` faces], `53` native invisible Cycles lights, `1` root empty), `0` stray/leaked objects, `0` cameras.
- **Exact World Bounds (m):** `X = [-403.134, -374.407]`, `Y = [-116.772, -74.641]`, `Z = [0.000, 12.060]`.
- **Coplanar / Z-Fighting Audit (`<= 5.5 mm`, `area >= 0.005 m²`):**
  - `true_2d_diff_mat_sat_total`: **`0`**
  - `same_facing_zfighting_total`: **`0`** (reduced from `169` in `r01` and `37` in `r02` -> **absolute zero!**)
- **Strict 4-Quadrant `0.45 m` Blocked Exterior Glazing Raycast:** **`0 / 157`** (plus visual verification that 1F SE Courtyard window `u = 9.25..10.45` is now 100% unobstructed).
- **Portability & Native Lighting:** `0 / 53` bad visible lights, `3` self-contained packed RGBA PNGs (`0` unpacked external images, `0` external libraries/fonts).

## Complete Resolution of All 4 `review_r02` Findings (`#296`)

1. **`EXT-1` — Relocated 1F SE Powder Room / Mudroom Divider Cleanly Clear of South Courtyard Window:**
   - Moved the dividing partition wall from `u = 9.72..9.88` to **`u = 10.75..10.91`** (`add_door_open` at `u = 10.83, v = 8.40..9.45`), strictly between the 1F South Courtyard window (`u = 9.25..10.45`, now 100% unobstructed inside the SE Powder Room) and the SE Courtyard 6-panel door (`u = 12.25..13.25`, inside the SE Mudroom Vestibule).
   - Updated Powder Room subway-tile wainscot to drop cleanly to `z <= zf + 0.62 m` below BOTH South courtyard windows (`6.45..7.65` and `9.25..10.45`) and shifted Mudroom rug, built-in coat locker/bench, framed `Φ M` crest, and ceiling luminaire cleanly into `u = 10.91 .. UI_NE` (`ext_04_ne_wing_courtyard.png`, `int_13_f1_se_powder_room.png`, `plan_f1_cutaway.png`).

2. **`INT-1` — Eliminated 1F Dining Hall Structural Pier Collision:**
   - Replaced the split `-19.20..-12.80` / `-11.40..-6.80` openings along `U_MW` with **one continuous grand cased Dining Hall archway (`-19.20 .. -6.40, Z_F1_FLR .. Z_F1_CLG - 0.18`)**, completely eliminating the middle pier so all 3 long banquet tables (`tv = -17.20, -13.00, -8.80`) and all 24 sculpted dining chairs stand 100% unobstructed (`int_04_f1_dining_hall.png`, `plan_f1_cutaway.png`).

3. **`INT-2` — Sealed 2F North-Wing `6 cm` Ceiling Gap & 1F `2 cm` Door Header Slits:**
   - Raised all 2F North-Wing partition walls, corridor walls, subdivided East-Wing partition, and North-Wing/Bridge ceiling fixtures flush to **`zc2_nw = Z_N_ROOF - 0.26 = 6.30 m`**, eliminating the `6 cm` dark horizontal gap above 2F North-Wing walls (`int_14_f2_ne_suite.png`).
   - Matched all 4 1F interior doorway cutouts (`zf + 2.20` -> **`zf + 2.18`**) to `add_door_open(h=2.18)`, completely closing the `2 cm` dark slit above every 1F doorframe (`int_13_f1_se_powder_room.png`).

4. **`INT-3` — Eliminated ALL `37` Remaining Same-Material SAT Overlaps (`37 -> 0`):**
   - Trimmed 1F Kitchen South partition `6 mm` clear of `U_MW`/`UI_MW` (`-2`), inset F2 South corridor walls `6 mm` north of `-15.72` (`-4`), separated F2 bathroom shower curb corner boxes cleanly (`-6`), added deterministic per-tuft scale/z variation across foundation shrubs (`-7`), inset main roof horizontal eave fascia `8 mm` in V clear of sloped roof end caps (`-4`), started switchback mid-landing baluster loop at `range(1, 8)` to remove duplicate corner balusters (`-8`), stopped front entrance pilasters cleanly below overdoor header at `2.936 m` (`-2`), and spanned the SE courtyard door header strictly between jambs (`12.312..13.188`, `-4`) -> **`same_facing_zfighting_total: 0`**, **`true_2d_diff_mat_sat_total: 0`**!
