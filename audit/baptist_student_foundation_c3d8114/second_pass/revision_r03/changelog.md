# Baptist Student Foundation ("The Found at Purdue") — Second-Pass `revision_r03` Changelog

- **Asset ID:** `massing_baptist_student_foundation_c3d8114`
- **Asset Path:** `modular/buildings/massing_baptist_student_foundation_c3d8114.blend`
- **Asset SHA-256:** `488d001fda1212c05805192ddb093882065cd9800b1cc07a928768f1cc7a9637`
- **Strict Reopened Audit (`reopen_verification.json`):** `48` objects (`28` procedural PBR mesh groups [`52,580` verts / `44,470` faces], `19` invisible native Cycles `AREA` lights, `1` root empty), `0` leaked/stray objects, `0` cameras, `0 / 19` bad visible lights, `10` self-contained packed RGBA textures (`0` external), **`visible_true_2d_sat_diff_overlaps: 0`** (`<= 6.0 mm`), **`visible_true_2d_sat_same_overlaps: 0`** (`<= 6.0 mm`, including intra-object), **`blocked_glazing_count: 0 / 33`**.

## Both Final `review_r02` Interior Findings Resolved (`#334`)
1. **`INT-1` (Leadership Seminar Room Doorway & Solid Main Restroom North Wall):**
   - Shifted the **Main-Level ADA Restroom** West wall East to `U = 12.10..12.24` (`V = 13.815..16.325`, tucked `25 mm` into both South & North walls for a completely airtight floor-to-ceiling NW/SW corner with `0` SAT; South corridor door at `U = 13.55`), tightened the Shaker oak vanity upper front/back rail joinery against the closed end panels (`int_06_main_restroom.png`, `int_12_lower_restroom.png`), and relocated the **Leadership Seminar Room** door (`V = 16.30..16.44`) from `U = 13.40` to **`U = 11.35`** (`0.96 m` wide -> `10.87..11.83`), strictly inside the open Main Cross-Corridor between Pastor's Study (`10.67`) and the Restroom West wall (`12.10`).
   - Verified in `cutaway_main_level.png` and `int_06_main_restroom.png`: Seminar Room opens cleanly into the Main Cross-Corridor, and the Main Restroom North wall is 100% continuous solid plaster + subway-tile wainscot with zero buried doorway.
2. **`INT-2` (Flush-Mounted Curved Chair Backrest Uprights & Top-Right Stair Landing Fascia Seal):**
   - Moved the twin black-steel backrest uprights on `add_contoured_chair` inward to `±0.085 m` hugging the exact outer rear contour of the curved backrest shell (`d = -0.232..-0.244`) with horizontal steel mounting lugs bolted directly into the rear face of the shell (`-0.222`) — verified zero floating rods and zero front/rear clipping across `int_04_main_fellowship.png`, `int_05_main_pastor_study.png`, `int_09_bsm_game_lounge.png`, and `int_11_coffeehouse_bar.png`.
   - Added a clean white plaster under-landing fascia (`U = 3.92..4.188, V = 14.17..14.19, Z = 0.89..1.04`) sealing the tiny `2 cm` dark underside notch beneath the top-right edge of the Entry Vestibule UP stair landing (`int_01_entry_vestibule.png`), while preserving `0 / 0` exact SAT at `<= 6.0 mm`.
