# Revision r02 Changelog — France A. Córdova Recreational Sports Center (CoRec / CREC)

- **Asset:** `modular/buildings/massing_france_a_c_rdova_recreational_sports_center_ae69df0.blend`
- **Asset SHA-256:** `81925a57ef0128894adcfe098dd0f65af87b3f68836c3f3c1505a077e9a83c11`
- **Scene / Collection / Root:** `Building_massing_france_a_c_rdova_recreational_sports_center_ae69df0` / `Asset_massing_france_a_c_rdova_recreational_sports_center_ae69df0` / `AssetRoot_massing_france_a_c_rdova_recreational_sports_center_ae69df0` at `(0.0, 0.0, 0.0)`
- **Reopened Strict Verbatim Audit (`revision_r02/reopen_verification.json`):**
  - `70` objects (`28` semantic PBR meshes [`114,996` verts / `42,632` faces], `41` strictly invisible native Cycles `AREA` lights [`0 / 41` bad visible], `1` root empty), `0` stray/cameras/fonts, `10 / 10` packed RGBA textures (`0` unpacked / `0` external deps), thin-sheet non-TIR glazing (`CREC_Glass_Curtain`, `CREC_Glass_Interior`).
  - **Exact Quadruple-Zero under `@verifier-3`'s Verbatim Shared-Basis Polygon SAT (`<= 6.0 mm`, `>= 0.004 m²`, ZERO non-glass skips, incl. intra-object across `34,786` audited faces):**
    - `visible_true_2d_sat_diff_overlaps: 0` (down from `101`)
    - `visible_true_2d_sat_same_overlaps: 0` (down from `13`)
    - `blocked_glazing_count: 0 / 28`
    - `bad_visible_lights: 0 / 41`

## Resolution of ALL 6 `review_r01` (`#516`) Findings

1. **`SAT-1` (`101` diff-mat + `13` same-mat -> EXACT `0 / 0`):**
   - **Power Racks (`96x`):** Seated Purdue Gold top crossbars cleanly ON TOP of the 4 black posts (`z0 + 2.33 .. z0 + 2.43`, 10 mm clear of `2.32` post tops — `0` SAT hits).
   - **NW Wing <-> North Gym Closure (`2x`):** Trimmed inner plaster wall top 20 mm below the limestone parapet (`Z_NORTH_GYM - 0.36`) and cleared `V = 43.08` from `43.02`.
   - **Exterior Louver Panels (`3x`):** Separated dark backing plenums (`±0.012..0.024`) from perimeter frames (`±0.034..0.080`, 10 mm clear) and slats (`±0.046..0.088`).
   - **Juniper Shrubs (`13x`):** Added unique irrational `yaw_off` azimuth offsets and varied `(u_segs, v_segs)` per tuft across all East, SE, and West planter beds (`0` same-mat SAT hits).
   - Upgraded `audit_crec.py` to `@verifier-3`'s verbatim shared-basis SAT checker (ZERO non-glass skips) so future checks match 1:1.

2. **`EXT-1` (Watertight Exterior Envelope & Real 3D Glazed Staircase — `ext_p01`, `ext_p02`, `ext_p03`, `ext_08`):**
   - **East Atrium Prow (`ext_p01`):** Added solid cream-limestone vertical step parapet wall (`U = 21.02..39.23, V = 8.86..9.23, Z = Z_SE_FIT - 0.34 .. Z_ATR_S - 0.37`), South pier (`39.25..42.10`), and ground-level closure (`39.25..39.82, 8.86..9.98`) completely eliminating the upper-left blue-sky triangle.
   - **North Brick Tower Seams (`ext_p02`, `ext_08`):** Extended both NW & NE tower inner return brick leaves into watertight overlapping corners (`V = 92.42..95.46`, inset 10 mm, continuous limestone coping `92.58..95.14`), eliminating all vertical daylight slits at `0` SAT.
   - **SE Glazed Stair Link & South Pavilion (`ext_p03`):** Added East-facing South Pavilion limestone cornice & lower spandrel fascia (`V = -93.18..-86.64`), recessed ground clerestory glass, corner pilaster (`V = -86.62..-86.51`), stair link fascia lip, and a **real 3D switchback terrazzo & stainless-steel staircase** (L1 `0.20` -> mid-landing `2.78` -> L2 `5.35` w/ handrails) clearly visible through the crystal-clear glazed stair link!

3. **`EXT-2` (Canopy Sign Aspect/Contrast, Unclipped Architectural Mural & Deeper Brick — `ext_p01`, `ext_p03`, `ext_01`, `ext_03`, `ext_06`):**
   - Regenerated `crec_canopy_sign_east.png` and `crec_canopy_sign_west.png` at exact **`2560 × 160` (`16:1`)** with bold high-contrast dark charcoal lettering (`East`) / crisp white (`West`), mapped onto exact `16.4:1` / `15.9:1` canopy fascia quads (zero squishing, razor-sharp legibility).
   - Refined `crec_giant_leaps_mural.png` (`1024 × 840`) to a clean Purdue slate & Old Gold geometric pinnacle graphic with Purdue `"P"` badge and crisp typography, and shifted it strictly onto unobstructed brick at `U = 27.45..36.45, Z = 1.45..8.85` (zero clipping by the stair link!).
   - Deepened `CREC_Ext_Brick` to rich Purdue crimson-brown (`(0.046, 0.0085, 0.0045)` / `(0.022, 0.005, 0.0025)` with warm mortar `(0.110, 0.095, 0.080)`).

4. **`INT-1` (Guarded L2 Mezzanine, Watertight Walls, Cased Doors, MAC Indoor Soccer & Enclosed Spin/Group-X Studios — `int_p01..06`, `int_05`, `int_08`, `int_14`):**
   - **Atrium Stair & L2 Mezzanine (`int_p06`):** Added continuous stainless + tempered-glass safety guardrails + stanchions along the **South edge (`V = 9.03`) and West return (`U = 1.32`)** sealing the 4.5 m drop-off, plus a watertight Atrium-to-MAC & Atrium-to-Feature-Gym glass/plaster partition along `V = 8.52..8.78` (eliminating the floor crack and opening cased double doors + L2 Feature Gym spectator glass!).
   - **Grounded Walls & Cased Doors:** Grounded all L1 interior walls at `Z_L1 - 0.02` (embedded into slabs -> zero black floor gaps), sealed the NE corner seam in Gold/Black Gyms (`int_05`), Feature Gym SE corner (`int_08`), and Turf East ceiling seam (`int_14`), and installed 3-sided brushed-aluminum cased oak/glazed double doors (with ajar leaves & stainless pulls) across all gym, MAC, locker, Spin, and Group-X doorways.
   - **MAC Indoor Soccer (`int_p01`):** Added full-height interior white plaster West wall (`U = -34.72..-34.58`) with cased Aquatic Connector double door (zero raw exterior red brick indoors!), protective wall padding, digital scoreboard, North Atrium spectator viewing glass wall, and **white braided net grid cords** on both soccer goals.
   - **L2 Spin Cycling (`int_p03`) & L2 Group-X (`int_p04`) Studios:** Enclosed both studios watertight on all 4 sides embedded cleanly into floors & ceilings (eliminating the Spin ceiling trough/wall slit and the Group-X gray ceiling fin above the mirror!), added cased glazed entry doors, continuous dark baseboards, framed acoustic wall panels, glowing wall AV leaderboard/screens, kettlebell/dumbbell racks, wall PA speakers, instructor stage bike / audio podium + mic.

5. **`INT-2` (Flush Restroom Vanity, True 3D Hollow Demo Kitchen Sink & Stocked Equipment Checkout — `int_13`, `int_11`, `int_p05`):**
   - **Restroom Vanity (`int_13`):** Added flush upper walnut front apron & end cheeks rising cleanly to `zv - 0.044` (8 mm clear of quartz underside — zero SAT, zero floating black gap while keeping all 3 hollow recessed porcelain basins open from above).
   - **Wellness Demo Kitchen (`int_11`):** Split the quartz countertop and notched the walnut island around `U = 2.45..3.75, V = -86.10..-85.20` to drop a **true 3D hollow recessed stainless sink basin** with dark strainer drain & arched chrome gooseneck faucet, plus warm oak cutting board & stainless prep bowl.
   - **SE Equipment Checkout (`int_p05`):** Grounded walls + continuous dark baseboards on both sides, added 2 POS checkout terminals + grounded staff chairs, replaced the bare rear block with **4-tier stocked athletic equipment shelving** (red basketballs, gold volleyballs, folded white gym towel stacks, blue kettlebells), properly proportioned horizontal framed `PURDUE RECREATION & WELLNESS` wall plaque, and leafy potted parlor palm.

6. **`INT-3` (Leafy Parlor Palms, Grounded Contoured Seating, Subdivided Climbing Pinnacle & Framed L2 Admin — `int_01`, `int_02`, `int_03`, `int_11`, `int_12`, `int_p06`):**
   - Replaced all chunky sphere plants with slender multi-cane **14-frond leafy parlor palms** (`add_potted_plant`).
   - Upgraded Bistro cafe chairs, Demo Kitchen barstools, and L2 Admin conference/office chairs with grounded pedestal base plates, chrome footrest rings, contoured upholstered backrests, and armrests.
   - Subdivided the 55-ft Climbing Pinnacle to **18 vertical strata × 22 ridges** smooth-shaded natural sandstone strata reaching cleanly into the sloped Atrium ceiling (`Z = 15.26 m`), replacing the hovering dark ceiling collar slab with sleek flush steel top-rope anchor rails (`Z = 15.16 m`).
   - Framed all 4 glass-fronted L2 Admin offices with brushed-aluminum mullions, headers, glass doors w/ stainless pulls, and stocked 4-shelf walnut bookcases, and added continuous dark cove baseboards throughout.
