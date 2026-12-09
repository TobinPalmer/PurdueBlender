# Master Campus Alignment Fix Report — Centennial Mall, KFPC (Ross-Ade), RAIL & VA2

**Date:** 2026-12-08  
**Author:** `alignment-fixer`  
**Blender Version:** Blender 5.3.0 (saved & fresh-open verified)  
**Modified Files:** `purdue_campus_master.blend`, `modular/manifest.json`, `modular/verification.json`, `audit/alignment_10_of_10/` (no edits to `walc.blend`, `build_walc_second_pass.py`, `README.md`, or git commits)

---

## Summary of Fixes & Critical Pre-Fix Discoveries

Before editing `purdue_campus_master.blend`, a read-only Blender 5.3 + Purdue GIS geometry inspection (`pre_fix_inspect.py`) uncovered **three critical geometry facts** that prevented regressions and eliminated a second hidden Centennial Mall intruder:

1. **KFPC (`massing_purdue_football_performance_complex_f106c29`, Rank 179, FID 1202 / 937) — FIXED (+5.5725 m local offset compensated):**
   - **Pre-fix state:** `Placement_massing_purdue_football_performance_complex_f106c29` sat at `(-5.5725, 0.0000, 0.0000)`, engulfing Bell Tower (`30.14 m²`), WALC (`3,183 m²`), and Potter (`164.3 m²`).
   - **Local geometry finding:** A prior localization pass shifted KFPC's local mesh by `+5.5725 m` in X to center its west entrance steps (`-89.423`) with its east wall (`+89.423`), placing `KFPC | structural ground plinth` at `local_X = [-78.2230, +89.3680]` (`mid = +5.5725 m`, `Y = [-27.3030, +27.3030]`, `Z = [0.0, 0.45]`).
   - **Why naive placement would fail:** Moving the marker to GIS FID 1202's center `(-261.0447, 982.3368)` would leave every structural wall `5.5725 m` too far east (encroaching into John R. Wooden Drive curbs).
   - **Applied fix:** Moved `Placement_massing_purdue_football_performance_complex_f106c29` to **`[-266.617178, 982.336821, 0.0]`**, `rot = (0°, 0°, 0°)`.
   - **Fresh-open verification:** All 22 structural plinth vertices match Purdue GIS FID 1202 (`X=[-344.8401, -177.2492], Y=[955.0338, 1009.6399]`) with **max vertex error `0.000055 m` (0.055 mm)**, mean error `0.030 mm`, flush `Z = [0.000, 14.550]`, **`41.31 m` clearance** to Ross-Ade Stadium structure (`0.0 m²` overlap), `5.19 m` clear of Ross-Ade Dining, and exact fit between the practice fields, John R. Wooden Drive, and south parking lot (visually verified against `audit/purdue_football_performance_complex/gis_footprint_on_esri_imagery.png`).
   - **Manifest fix:** Updated `placement_origin_xy_m`, `local_bounds_m`, `bounds_world_m`, `exterior_bounds_world_m`, and removed stale `master_visibility: "superseded by detailed purdue_football_performance_complex"` (confirmed no duplicate KFPC asset exists).

2. **SECOND CENTENNIAL MALL INTRUDER CAUGHT & FIXED — VA2 (`massing_veterinary_animal_isolation_building_2_ebb4142`, Rank 155, FID 942):**
   - **Pre-fix state:** A recent local-frame second-pass upgrade (`build_massing_veterinary_animal_isolation_building_2_ebb4142_second_pass.py`) re-centered VA2's mesh around `(0, 0)` expecting `Placement_massing_veterinary_animal_isolation_building_2_ebb4142` at `(-201.170017, -948.451900, 0.0)`. Because `purdue_campus_master.blend` still linked `Asset_massing_veterinary_animal_isolation_building_2_ebb4142` directly in `scene.collection.children` at world origin, VA2 (`X=[-8.515, +9.314], Y=[-21.440, +21.422], Z=[-0.220, 6.902]`) sat directly inside the WALC West Forecourt / Centennial Mall (970 m north of its Vet Med site!).
   - **Applied fix:** Unlinked direct `Asset_massing_veterinary_animal_isolation_building_2_ebb4142` from `scene.collection.children`, created `Placement_massing_veterinary_animal_isolation_building_2_ebb4142` at **`[-201.170017, -948.451900, 0.0]`** (`rot = 0°`), and updated `modular/manifest.json` (`kind: "detailed"`, `local_coordinates: true`, `placement_origin_xy_m`, `local_bounds_m`, `bounds_world_m`).
   - **Fresh-open verification:** Walls and recessed alcoves lock pixel-perfect inside GIS FID 942 (`0.306 m` total slice center delta including side HVAC pad; `< 0.01 m` main walls), cleanly positioned between VA1 (FID 943), ADDL (FID 241), and Vet Med roads.

3. **RAIL (`american_railway_building`, Rank 22, FID 107 & FID 110) — ALREADY ALIGNED TO 0.000 m (DO NOT MOVE):**
   - **Pre-fix geometry finding:** Separating RAIL's 2-story brick superstructure (`Z = 4..6 m` and roof `Z = 6..10 m`) from its NE 2.02m-tall screened equipment yard (`RAILX_Equipment_Yard_Estimate`, `Z = 0..2.02 m`, GIS FID 110) proved RAIL's main building center is **`(82.5598, 59.3854)`** vs Purdue GIS FID 107 **`(82.5598, 59.3854)`** — **`0.0000 m` error**!
   - The apparent `(+1.863 m E, +1.441 m N)` offset in `#7` was solely an artifact of the NE equipment yard fence extending the `Z = 0.5..4.0 m` slice bounding box. Moving `Placement_american_railway_building` would have broken a `0.000 m`-aligned historic building by 2.35 m.
   - **Applied action:** Preserved `Placement_american_railway_building = [83.037926, 60.043243, 0.0]` (`rot = 0°`) unchanged, refreshed stale pre-r02 `local_bounds_m` and `bounds_world_m` in `modular/manifest.json`, and visually confirmed dead-on fit against GIS FID 107/110 and `aerial_esri_z20_overlay.jpg` / `ortho_indiana_2023_3in.jpg` in `overlay_after_rail_closeup.png`.

4. **Bell Tower (`bell_tower`, Rank 3, FID 290) & WALC (`walc`, Rank 1, FID 906):**
   - `Placement_bell_tower = [-31.121593, -12.983627, 0.0]` and `Placement_walc = [28.930004, -1.219994, 0.0]` untouched.
   - Refreshed `bell_tower`'s stale `local_bounds_m` (`[[-4.2547, 4.2547], [-4.2547, 4.2547], [0.0, 48.768]]`) and `bounds_world_m` (`[[-35.3763, -26.8669], [-17.2383, -8.7289], [0.0, 48.768]]`) in `modular/manifest.json`.
   - Verified post-fix Bell Tower clearances: **39.31 m** to WALC, **36.39 m** to PSYC, **51.58 m** to SC, **978.43 m** to KFPC (`0.0 m²` overlap), **926.21 m** to VA2 (`0.0 m²` overlap), **zero intruders** in Centennial Mall.

5. **Hygiene Check — Union Club Hotel (`massing_union_club_hotel_0d22460`) & Campus Scan:**
   - **Union Club Hotel `(0, 0)` bbox root cause:** Mesh object `UCH_CantedBay_Walls` inside `modular/buildings/massing_union_club_hotel_0d22460.blend` has 8 vertices all collapsed at `(0.0, 0.0, 0.0)` (zero-area degenerate mesh), inflating the collection's world AABB to `[[0.0, 277.905], [-284.94, 0.0]]`. Zero visible geometry exists near `(0, 0)`; left untouched per ownership boundaries and logged for future UCH cleanup.
   - **Campus-wide scan:** Zero other misplaced/intruding buildings found in Centennial Mall or the Ross-Ade Stadium / Athletics zone.

---

## Master Blend Integrity (Fresh Open in Blender 5.3.0)

- **Status:** `PASS` (`errors: []`)
- **Libraries:** `857` total, **`0` missing**, all paths normalized to portable `//modular/...` relative paths
- **Placement markers:** `111` (`detailed_asset_count: 111`)
- **PGSC override:** `MasterOverride_NorthwesternParkingGarage_PGSC` — `PASS`
- **`modular/verification.json`:** Updated cleanly

---

## Generated Verification Evidence

- `audit/alignment_10_of_10/bell_tower_walc_fix/pre_fix_diagnostics.json`
- `audit/alignment_10_of_10/bell_tower_walc_fix/post_fix_verification.json`
- `audit/alignment_10_of_10/bell_tower_walc_fix/before_after_summary_sheet.png`
- `audit/alignment_10_of_10/bell_tower_walc_fix/overlay_after_centennial_wide.png`
- `audit/alignment_10_of_10/bell_tower_walc_fix/overlay_after_ross_ade_kfpc.png`
- `audit/alignment_10_of_10/bell_tower_walc_fix/overlay_after_rail_closeup.png`
- `audit/alignment_10_of_10/bell_tower_walc_fix/overlay_after_va2_vetmed.png`
- `audit/alignment_10_of_10/bell_tower_walc_fix/after_centennial_oblique_sw.png` & `after_ross_ade_kfpc_oblique.png`
- `audit/alignment_10_of_10/massing_purdue_football_performance_complex_f106c29/verification.json`
- `audit/alignment_10_of_10/american_railway_building/verification.json`
- `audit/alignment_10_of_10/massing_veterinary_animal_isolation_building_2_ebb4142/verification.json`
