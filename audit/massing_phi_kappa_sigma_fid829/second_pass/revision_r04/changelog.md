# R182 Phi Kappa Sigma (`massing_phi_kappa_sigma_fid829`) — `revision_r04` Changelog

- **Asset:** `modular/buildings/massing_phi_kappa_sigma_fid829.blend`
- **Builder:** `modular/buildings/build_massing_phi_kappa_sigma_fid829_second_pass_r04.py` (forked cleanly from `build_massing_phi_kappa_sigma_fid829_second_pass.py`)
- **Verified SHA-256:** `4c5a5f50602b14532924dd799e259a78e5ef001905c95f1d54a587b2545c327b`
- **Prior Review:** `review_r03` (`10.0 / 10.0` Exterior · `9.6 / 10.0` Interior)

## Surgical Fixes Implemented (Zero Regressions)

### 1. `R03-F01` (Interior Millwork — 4 Remaining Crown/Baseboard Gaps + Dining Doorway/Pass-Through Trim)
1. **2F South Lounge connector-side wall (`u = 10.45..10.79, v = 8.34..10.88, z = 3.66..6.66`):**
   - Split the 1F/2F connector east closing wall into clean per-floor boxes flush to `v = 8.34` (matching 3F and eliminating the 34 cm corner notch), and added full continuous crown molding & baseboard along `u = 10.79, v = 8.36..10.85` wrapping seamlessly from the connector archway corner into the TV wall (`int_10_2f_south_lounge_conn.png`, `int_26_r04_2f_south_lounge_conn_crown.png`).
2. **1F Formal Dining Hall East end wall (`u = 15.00, v = 0.34..8.34, z = 0.32..3.38`) + Kitchen Doorway & Serving Pass-Through:**
   - Added `"PKS_DiningWall"` to `add_missing_millwork`'s `wall_mats` filter so continuous crown runs unbroken across the entire East wall (`v = 0.38..8.32`) including over the kitchen doorway.
   - Added `reveal_mat="PKS_WhiteTrim"`, stepped classical pediment cap (`z = 2.688..2.740`), and matching wainscoting/baseboard/crown to the left of the kitchen doorway (`v = 7.70..8.32`).
   - Built a real solid Dining-to-Kitchen service partition (`u = 10.79..15.00, v = 8.34..8.48`) backing the Dining Hall wainscoting & crown, with a cleanly cased serving pass-through window (`u = 11.40..14.30, z = 1.37..2.93`), overhanging white marble counter ledge, white jamb reveals, and molded white architrave casing on both sides (`int_05_dining_hall_connector.png`, `int_27_r04_dining_east_wall_passthrough.png`, `int_28_r04_dining_east_wall_closeup.png`).
3. **1F North Sun Porch Conservatory East window wall (`u = 18.46, v = 33.75..37.61`):**
   - Removed the mistaken Sun Porch exclusion (formerly mislabeled as a 1F bath due to its checkered tile floor) and added crisp continuous crown molding and baseboards to the East (`u = 18.46`), West (`u = 10.94`), and South (`v = 33.75`, with continuous crown over the archway) walls (`int_03_sunporch_conservatory.png`, `int_29_r04_sunporch_east_wall_trim.png`).
4. **2F Stair Gallery WNW Pavilion Window Alcove (`u = 9.94..10.79, v = 20.49..24.15, z = 3.66`):**
   - Added continuous wrap-around white baseboards along the back triple-window wall (`u = 9.94`), north/south alcove side walls (`v = 20.49` & `24.15`), return pockets (`u = 10.45`), and opening reveal cheeks (`v = 20.85` & `23.79`) in `PKS_ArchitecturalTrim` (preserving 0 GIS footprint containment errors) seamlessly linking into the adjacent `u = 10.79` gallery baseboards (`int_09_2f_stair_gallery.png`, `int_30_r04_2f_stair_alcove_baseboard.png`).

### 2. `R03-F02` (Shared Lounge Sofa & Armchair Backrest Silhouette)
- Rebuilt `add_sofa` for all 4 facings (`N`, `S`, `E`, `W`) across all rooms (1F Great Room, 1F Sun Porch, 1F Trophy Den, 2F Stair Gallery, 2F South Lounge, 3F Stair Lounge, 3F South Lounge):
  - Removed the separate rear cylindrical bolster roll that created a double-ridge / twin-bolster backrest with a ~4 cm air slot.
  - Replaced the rear structural back frame with a single closed extruded upholstered panel (`12 cm` thick, flush with the armrest backs, lowered ~10 cm below the top of the back cushions to `z0 + 0.725`, with a soft top-rear shoulder bevel).
  - Seated the plump back cushions flush (`10 mm` tucked into the rear frame, zero air gap, zero SAT overlap) rising to a single continuous rounded cushion crest at `z0 + 0.827` (`int_02_great_room_fireplace.png`, `int_03_sunporch_conservatory.png`, `int_10_2f_south_lounge_conn.png`, `int_16_3f_lounge_stair.png`, `int_17_3f_south_lounge_bed.png`, `int_23_great_room_sofa_rear.png`, `int_31_r04_sofa_back_side_macro.png`).

## Fresh-Open Technical Gate Verification (Blender 5.3.1)
- **Contract:** Scene `Building_massing_phi_kappa_sigma_fid829`, sole Collection `Asset_massing_phi_kappa_sigma_fid829`, identity Root Empty `AssetRoot_massing_phi_kappa_sigma_fid829` at `(0,0,0)`, 69 objects (6 meshes: `160,378` verts / `123,680` faces; `62/62` invisible Cycles AREA lights), 0 stray/unparented/cameras/fonts.
- **Portable Dependencies:** `5/5` packed RGBA images, `0` unpacked images, `0` external libraries.
- **Bounds:** `X=[875.564, 912.5907]`, `Y=[-218.8269, -178.5191]`, `Z=[0.0, 10.72]` (exact match to baseline & r03).
- **SAT Coplanar Overlaps (4 mm & 6 mm):** `0 / 0 / 0` same-normal overlaps across all 3 categories (`diff_mat`, `cross_obj_same_mat`, `same_obj_same_mat`).
- **Outward Normals:** `0` inverted closed mesh components across all `12,053` closed shells (centroid-referenced signed volume).
- **Interior Containment:** `0` outside GIS footprint, `0` above roof, `0` below Floor 1 slab (`min Z = 0.30 m`, `max Z = 9.54 m`).
- **Exterior Glazing (3x3 Raycast):** `92 / 92` exterior panes unblocked (`0` blocked, `0` partial).
- **Materials:** `0` flat 2-node untextured shaders, `77` with bump/normal maps.
- **Exterior Confirmation:** 4 hero/elevation views (`ext_01`, `ext_03`, `ext_04`, `ext_08`) rendered and visually inspected — zero regressions.
