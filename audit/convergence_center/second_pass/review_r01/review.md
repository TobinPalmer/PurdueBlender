# Independent Second-Pass Visual Review — R208 Convergence Center (`review_r01`)

- **Building:** R208 Convergence Center for Innovation and Collaboration (`convergence_center`, 101 Foundry Drive, Purdue GIS `FID 946`)
- **Asset:** `modular/buildings/convergence_center.blend`
- **Verified SHA-256:** `75355eb45f4148eff8425302e6bd3d4e6ef03a0344bf1f76bdf8353eaa3c0a05` (`7,071,445` bytes)
- **Reviewer:** `verifier-2` (Blender 5.3.1 `--factory-startup`)
- **Verdict (`review_r01`):** **Exterior `8.8/10.0` · Interior `6.4/10.0` · Overall `7.6/10.0` — `accepted: false`**

---

## 1. Automated Forensic Gate Audit (`inspection_report.json`)

| Gate / Check | Result | Status |
|---|---|---|
| Blender 5.3.1 fresh-open & SHA-256 match | `75355eb4...ea3c0a05` (`7,071,445` bytes) | PASS |
| Scene / Collection / Root / CustomProps contract | `Scene` / `Asset_convergence_center` / `root_ok=True`, `FID 946`, `local_coordinates=True`, `0` massing/cameras/fonts/libs | PASS |
| World bounds | `X: [-20.40, 22.83]`, `Y: [-51.50, 44.40]`, `Z: [0.00, 23.45]` | PASS |
| Packed textures & materials | `26/26` packed RGBA images, `59` materials (`0` flat 2-node shaders), `68/68` invisible AREA lights | PASS |
| Strict 2D-clipped same-facing BVH SAT (`4 mm` & `6 mm`) | `0 / 0 / 0` (`diff / cross / same`) on `153,484` triangles | PASS |
| Closed-shell normals & manifold | `0 / 11,233` inverted shells, `0` non-manifold edges | PASS |
| **Forensic Vertical Circulation Check (`F01`)** | **Connector Feature Stair: `7/15` treads blocked by uncut 1F ACT ceiling (`0.23 m` min headroom), bottom tread floats `150 mm` off floor (`0` stringers), `0` 2F guardrails; Fire Stairwells: `8/8` floor transitions blocked by uncut ACT ceilings** | **FAIL (CRITICAL)** |

---

## 2. Scoring Breakdown

### Exterior — `8.8 / 10.0`
- **Windows / openings (`2.7 / 3.0`):** Spot-on window counts/mullions and SW glass atrium; `-0.3` for missing L2–L5 translucent perforated metal veil screens on West & East Connector notches (`F04`).
- **Signature architecture (`2.1 / 2.5`):** Excellent FID 946 3-zone stepped massing, SW white cantilevered L-portal, and NW `DISCOVERY PARK DISTRICT` corner tower; `-0.4` for chunky flat-shaded low-poly South Plaza trees/shrubs (`F05`) and bare blank East Kohler generator with north-only arborvitaes (`F06`).
- **Proportions / roof / silhouette (`2.0 / 2.0`):** Exact footprint, heights, TPO roof, and central louvered mechanical enclosure.
- **Materials / color / depth (`1.2 / 1.5`):** `-0.3` for `F04`, `F05`, `F06`.
- **Whole-building consistency (`0.8 / 1.0`):** `-0.2` for remaining exterior site/connector discrepancies.

### Interior — `6.4 / 10.0`
- **Architectural layout / circulation / floorplan fidelity (`1.0 / 2.0`):** `-1.0` (`F01` ceiling-sealed stairwells & missing 2F guardrails, `F07` open restroom entries without doors/ADA plaques).
- **Furnishings / fixtures / equipment realism (`1.2 / 2.0`):** `-0.8` (`F02` monolith breakroom fridge/cabinets, `F03` Foundry Café occluded art & box appliances, `F08` barren upper-floor coworking/offices/boardrooms).
- **Materials / lighting / trim / signage (`1.3 / 2.0`):** `-0.7` (missing visible ceiling luminaires & dim/dark rooms, missing restroom doors/signage/dispensers/baseboards).
- **Zero clipping / floating / errors (`1.4 / 2.0`):** `-0.6` (`F01` floating `150 mm` feature stair stabbing through solid ACT ceiling + `8/8` ceiling-blocked fire stairwell flights).
- **Cutaway & room-by-room visual polish (`1.5 / 2.0`):** `-0.5` (`F01`, `F02`, `F03`, `F08`).

---

## 3. Actionable Findings for `revision_r02` (`F01`–`F08`)

1. **`F01` (Critical, Interior — Ceiling-Sealed Stairwells, Floating Feature Stair & Missing 2F Guardrails):**
   - **Evidence:** `review_r01/renders/r01_v_int_01_connector_stair_blocked.png`, `r01_v_int_02_2f_stair_opening_unguarded.png`, `inspection_report.json`.
   - **Issues:** (a) The 1F Connector Feature Stair (`15` treads) floats `150 mm` off the 1F floor with zero steel stringers/carriage beams; (b) the 1F `CONV_Acoustic_Ceiling` slab at `Z = 4.10 m` is uncut across the stairwell (`7/15` treads blocked, headroom down to `0.23 m`), visibly sealing the 2F floor opening with white ACT ceiling tiles; (c) the 2F stairwell opening has `0` safety guardrails on its 3 open edges; and (d) all `8/8` floor transitions (`Z = 4.10, 8.10, 12.15, 16.20 m`) inside BOTH Central and North Fire Stairwells are blocked by uncut `CONV_Acoustic_Ceiling` panels.
   - **Fix:** Cut clean stairwell openings in every ACT ceiling plane over the Connector Feature Stair (`Z = 4.10 m`) and both Fire Stairwells (`Z = 4.10, 8.10, 12.15, 16.20 m`); add twin grounded steel stringer/carriage beams supporting the Feature Stair from 1F floor to 2F slab; and enclose the 3 open sides of the 2F stairwell opening with a matching matte-black steel-and-cable guardrail.

2. **`F02` (Major, Interior — Monolithic 2F–5F Breakroom Kitchenettes):**
   - **Evidence:** `r01_v_int_03_2f_kitchenette_monoliths.png`, `int_07_2f_carr_offices_kitchen.png`.
   - **Issue:** Blank grey cube refrigerator and doorless monolithic brown cabinet blocks with zero doors, drawers, handles, toe-kick, sink/faucet, microwave, or coffee brewer.
   - **Fix:** Detail a proper split-door stainless refrigerator with handles/dispenser, individual paneled cabinet doors & drawers with pulls & dark toe-kick, a carved hollow stainless sink + gooseneck faucet, microwave, coffee station, and breakroom props on Floors 2–5.

3. **`F03` (Major, Interior — 1F NW Foundry Café Artwork Occlusion, Box Appliances & Dark Ceiling):**
   - **Evidence:** `r01_v_int_04_foundry_cafe_clip.png`, `int_04_foundry_cafe_nw.png`.
   - **Issue:** Opaque white box pastry case occludes the `PURDUE FOUNDRY` art panel (whose text also clips at the right edge), bare grey box espresso machine, and zero visible ceiling light fixtures.
   - **Fix:** Replace with a clear glass pastry display case positioned clear of the artwork, fix artwork text margins, add a detailed 2-group espresso machine/grinder/POS/menu board, and add visible ceiling troffers / bar pendants.

4. **`F04` (Major, Exterior — Missing 4-Story Perforated Veil Screen on West & East Connector Notches):**
   - **Evidence:** `r01_v_ext_02_west_connector_veil.png` vs `sources/sv_06_W_south_portal.jpg`, `sv_07_SW_plaza_corner.jpg`, `sv_10_E_facade_from_SE.jpg`.
   - **Fix:** Add the signature 4-column × 10-row translucent white-silver perforated metal screen grid proud of the L2–L5 recessed connector glazing on BOTH West and East facades.

5. **`F05` (Major, Exterior — Low-Poly Faceted South Plaza Trees/Shrubs & Monument Contrast):**
   - **Evidence:** `r01_v_ext_01_sw_plaza_trees_monument.png`, `ext_08_south_monument_canopy.png` vs `sources/official_purdue_2021_exterior.jpg`.
   - **Fix:** Replace faceted icosphere blob trees (with downward-hanging stick stubs) and angular boulder shrubs with realistic multi-limb leafy trees and organic ornamental planter foliage; improve contrast and match upward-reading lowercase `convergence` on the South monument sign.

6. **`F06` (Moderate, Exterior — Bare East Kohler Generator & North-Only Arborvitaes):**
   - **Evidence:** `r01_v_ext_03_east_generator_arborvitae.png` vs `sources/sv_11_E_facade_from_NE.jpg`.
   - **Fix:** Add recessed service doors, intake louvers, exhaust muffler stack, and `KOHLER` decals on the generator housing, and wrap organic evergreen arborvitaes along the long East side facing the lawn/drive.

7. **`F07` (Moderate, Interior — Open Restroom Entries, Missing ADA Signage & Restroom Fixtures):**
   - **Evidence:** `r01_v_int_05_1f_restroom_access_core.png`, `int_10_restrooms_vanity_stalls.png`.
   - **Fix:** Add restroom entry doors (or privacy vestibule baffles) with lever handles and Men's/Women's ADA plaques on Floors 1–5, plus visible recessed troffers, soap/towel dispensers, and baseboards inside restrooms.

8. **`F08` (Major, Interior — Sparse/Under-Lit Upper-Floor Suites, Coworking & 3F–5F Boardrooms):**
   - **Evidence:** `int_05_carr_1f_coworking.png`, `int_08_3f_panoramic_boardroom.png`, `int_12_4f_innovation_suites.png`, `cut_02`, `cut_03`.
   - **Fix:** Add visible ceiling troffers/linear pendants and brighter balanced lighting across 1F Carr Coworking, 3F–5F Boardrooms, and 2F–5F open suites & glass perimeter offices; replace lonely grid desks with clustered coworking benches, low acoustic dividers, storage credenzas, whiteboards, rugs, and plants; equip 3F–5F South Boardrooms with 85" wall AV displays, credenzas, and baseboards; and furnish glass-front offices with credenzas/guest chairs/art.
