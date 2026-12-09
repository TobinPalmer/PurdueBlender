# WALC Independent Visual Review — Round 2 (`review_r02`)

- **Building:** Thomas S. and Harvey D. Wilmeth Active Learning Center (`walc`, Rank 1)
- **Reviewed Asset:** `modular/buildings/walc.blend` (saved `2026-12-08 17:11`, 18,163,321 bytes)
- **Asset SHA-256:** `8bafdf3475890c6af72b1f2d18adcdd0a73c34ba2796325e01a5fb47ce4ce342`
- **Reviewer:** `walc-grader` (fresh-open in Blender 5.3.0, Cycles OPTIX calibrated daylight, 26 exterior/interior/cutaway renders)
- **Acceptance Standard:** **10.0 / 10.0** on BOTH exterior and interior

## Scores Summary

| Track | r01 | **r02** | Target | Status |
|---|---:|---:|---:|---|
| **Exterior** | 5.10 | **9.45 / 10.0** | 10.0 | Almost there — 3 surgical fixes |
| **Interior** | 3.60 | **9.20 / 10.0** | 10.0 | Almost there — 4 surgical fixes |

Massive leap from `r01`! Materials (`1.50/1.50`), brick/terracotta/ashlar/bronze/canopies, glazing transparency, all 4 facade rhythms, continuous smooth round atrium columns, Boilerhouse mural, Grand Reading Room, L1 West Commons, Hiler Theater, elevator lobby, and portable packed textures are near-photorealistic. Only **6 surgical, concrete defects** remain before a genuine **10.0/10.0**:

## Remaining Surgical Fix List for `r03` (to reach 10.0 / 10.0)

1. **Cut the limestone base plinth out at East & North ground-floor doorways (`E2-W1`, `E2-S1`, `-0.35 ext`):**
   - On the SE wing east entrance (`ext_13_det_se_bay_east.png`), central east low-wing limestone entrance (`ext_08_elev_east.png`), and North center entrance (`ext_09_elev_north.png`), the continuous `Z = 0..1.0 m` stone base wall runs straight across the bottom of the doorways, cutting off the lower ~1 m of the double doors. Cut the stone base cleanly around every doorway and extend the glazed double doors/frames down to `Z = 0.0` threshold/steps (matching the West arcade doors).
2. **Pull the protruding L2 SW classroom chair/table back inside the canted bay (`E2-W2`, `I2-F1`, `-0.10 ext / -0.20 int`):**
   - `WALC_SP_Interior_chair` (48 verts around `(2.63, -41.75, 5.94)`) and `WALC_SP_Interior_steel` stick **0.72 m outside** the east-chamfered wall of the SW canted bay right beneath the L2 window sill (`ext_10_elev_south.png`, `ext_03_obl_se_hero.png`). Clip/reposition furniture inside the canted polygon with `>= 0.5 m` wall clearance (verify zero interior vertices cross any exterior wall!).
3. **Remove solid white wall/door panels colliding with the L3 east atrium glass curtain wall (`I2-F2`, `I2-L1`, `I2-S1`, `-0.25 int`):**
   - In `int_02_atrium_L2_NE.png` and `int_03_atrium_L2_S_elev.png` (upper-left), solid white classroom wall strips & orphaned door frames at `X ≈ 15.0` overlap/protrude right through the continuous L3 east atrium glass curtain wall. Remove those overlapping solid west walls on the L3 atrium-facing rooms so the atrium east wall is clean, uninterrupted floor-to-ceiling dark-framed glazing looking straight into the orange/lime classrooms (`turner_002.jpg`).
4. **Upgrade L2 library book spines texture (`I2-M1`, `-0.15 int`):**
   - `WALC_SP_Book_Spines` (`int_07_L2_stacks_east.png`) still uses a chunky oversized `TEX_BRICK` pattern with wide uniform beige bands that reads like striped paneling. Generate and pack a realistic multi-shelf `walc_book_spines.png` texture (varied book widths/heights/colors with dark shelf recesses, portable relative path).
5. **Polish Hiler Theater corner seam/blackout & L3 study pod lighting (`I2-S2`, `I2-S3`, `-0.10 int`):**
   - Close the narrow vertical white wall strip at stage-right rear corner of Hiler Theater (`int_05_hiler_theater.png`) and add dark charcoal blackout backing/shades behind the L1 SW canted-bay glass behind/beside the theater so exterior sunlight doesn't leak onto stage-left (`turner_005.jpg`).
   - Add crisp linear white LED ceiling troffers inside the L3 glass study pods and along the L3 walkway (`int_06_L3_walkway_pods.png`, matching `turner_004.jpg`).
6. **Clean tiny SW roof hip-to-west-gable valley sliver (`E2-R1`, `-0.05 ext`):**
   - Tidy the tiny white diagonal sliver at the SW hip-to-west-gable ridge intersection (`ext_14_det_roof_monitor.png` top-center) and tiny dark eave notch at the SW valley corner (`ext_06_top_ortho_v10.png` lower-left).
