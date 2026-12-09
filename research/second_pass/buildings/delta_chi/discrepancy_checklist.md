# Delta Chi (`delta_chi`, 501 N. Russell St.) — Second-Pass Exterior Discrepancy Checklist

Status key: **resolved** (direct photo/LiDAR/archival evidence decides), **estimate** (system-consistent Colonial Revival fill where unseen at ground level), **open** (unverified minor detail).

All coordinates are in **local asset metres** (`Collection: Asset_delta_chi`, `AssetRoot` at `(0, 0, 0)`, manifest `placement_origin_xy_m = [-496.696637, +238.535261]`, `+X` east, `+Y` north, `+Z` up, `z = 0.000 m` at East/South sidewalk & lawn grade `190.247 m NAVD88`). Baseline inspected: `modular/buildings/delta_chi.blend` (`SHA 9b3df6a36a3de940b08f1319e6bbffd475b7c5083615e90e240160025f20e696`, builder `modular/buildings/build_delta_chi.py`, previews `audit/delta_chi/preview_overview.png` and `audit/delta_chi/preview_front_elevation.png`).

---

## D1. Missing `AssetRoot`, stray preview/image datablocks & `z = -0.03 m` ground offset (Gate blocker): resolved
- **Baseline defect (`build_delta_chi.py` lines 28–36, `fresh_open_validation.json`):** `Asset_delta_chi` has no `AssetRoot` empty at identity `(0, 0, 0)` parenting its 564 objects (failing the second-pass `collection` gate), retains a `Preview_Only` collection and `external_image_count: 2`, starts the brick shell at `z = +0.25 m`, and drops step/mulch geometry to `z = -0.030 m`.
- **Required correction:** Parent all exported geometry under `AssetRoot` at `(0, 0, 0)` inside `Asset_delta_chi` (`0` linked libraries, `0` external/unpacked images), extend masonry walls cleanly to `z = 0.000 m` (no floating gap and no geometry below `z = 0.000 m` so `sp_render.py`'s `SP_Ground` sits flush at grade), and remove schematic cartoon cones/spheres outside the architecture.

## D2. 90° principal-facade & entrance reversal (fictional porch on East Gable End vs. real South Portal & East `"501"` Portico): resolved
- **Baseline defect (`build_delta_chi.py` lines 118–142, `preview_front_elevation.png`):** Placed a fictional single-door flat canopy, pilasters, steps, 3 box dormers, and 11 mulch beds on the **`13.45 m` East Gable End of the 1952 South Wing (`V2->V3`)**, omitting both actual entrances.
- **Evidence (`S01–S08`, `S10–S14`, `GIS-PURDUE-813`):**
  1. **South Principal Entrance (`1952 Cross-Wing`, `Y = -15.45 m`, centered at `X = -1.75 m`):** Recessed Georgian portal (`0.42 m` reveal depth) with white pilasters and molded flat entablature, matte charcoal-black front door, two black scroll-arm coach lanterns on the flanking brick piers, raised concrete/limestone terrace stoop (`X = -5.06..+4.74 m`, `Y = -15.45..-17.65 m`, `z = +0.80 m`) and 3 wide south risers (`S01–S05`, `S14`).
  2. **East N. Russell Street Entrance (`1986 North Stem`, centered at `Y = +8.88 m`):** Central brick pavilion (`Y = +4.30..+13.47 m`) stepping `+0.88 m` East (`X = +5.55 -> +6.43 m`), fronted by a projecting white shallow-pedimented canopy bearing **`"501"`** (`X = +6.43..+9.05 m`, `Y = +6.32..+10.10 m`, roof `z = +3.85 m`), 4 concrete risers with 3 white pipe handrails, flanking `1.90 m` wide concrete-capped brick seating cheek walls (`z = +0.77 m`), and recessed double entrance doors (`S08`, `S11`, `S14`).

## D3. Wrong roof form & 2.0 m height deficit (truncated `9.25 m` hipped pyramid vs. `11.26 m` Cross-Gable + Stepped Monitor): resolved
- **Baseline defect (`build_delta_chi.py` lines 114–116, `preview_overview.png`):** Modeled the roof as a single flat-topped hipped frustum from `z = 7.37 m` to a flat top polygon at `z = 9.25 m`.
- **Evidence (`S06`, `S07`, `S10`, `S11`, `S14` 2018 QL2 LiDAR RANSAC `RMSE = 0.022–0.054 m`):**
  - **1952 South Cross-Wing:** True **E–W gable roof** with vertical brick gable ends on the East and West, **`8.5:12` (`35.0°`) pitch**, ridge at **`z = +11.26 m`** along `Y = -9.75 m`, South boxed cornice eave at **`z = +7.25 m`** (`Y = -15.45 m`), and North asymmetric catslide eave at **`z = +6.33 m`** (`Y = -2.78 m`), finished with short Greek Revival boxed cornice returns on both gable ends (`S06`).
  - **1986 North Stem:** **Two-tier stepped monitor gable roof** (`S11`, `S14`): lower `8.5:12` shingle skirts rise from **`z = +6.58 m`** eaves (`X = -6.85 m` West, `+6.65 m` East, and `+20.9 m` North hip end) to `z = +7.55 m` at `X = ±5.00 m`; vertical white-trimmed 3rd-floor monitor walls rise from `z = +7.55 m` to **`z = +9.20 m`** along `X = -5.00 m` and `X = +5.05 m` (`Y = -2.0..+19.5 m`); upper **`4.75:12` (`21.6°`)** gable slopes meet at the N–S ridge along `X = 0.00 m` at **`z = +11.16 m`**, intersecting the South Wing ridge cleanly in a `T` valley.

## D4. Missing front pediment, 14 gable dormers & 3 two-flue brick chimneys (replaced by 3 brick boxes): resolved
- **Baseline defect (`build_delta_chi.py` lines 163–170):** Placed 3 oversized `2.15 m` red-brick flat-capped boxes along the East eave and 0 chimneys.
- **Evidence (`S01`, `S04–S07`, `S10`, `S11`, `S13`, `S14`):**
  - **South Front Pediment (`P-S`):** White clapboard/flush-panel triangular gable pediment (`X = -4.85..+1.35 m`, cornice base `z = +7.25 m`, apex `z ≈ +9.15 m`, molded raking cornice) centered over the 3-bay entrance composition (`S01`, `S04`, `S05`).
  - **6 South-Slope Gable Dormers (`D-S1..D-S6`):** Centered at `X = -9.65, -5.74, -2.05, +1.91, +5.79, +9.33 m` (`width ~1.40 m`, front face `Y ≈ -14.80 m`, ridge `z = +9.45 m`), white lap-sided cheeks, molded white raking eaves, charcoal shingle roofs, `1/1` sashes (`S01`, `S05–S07`, `S11`, `S14`).
  - **2 South-Wing North-Slope Gable Dormers (`D-SN-W`, `D-SN-E`):** Centered at `X = -9.40 m` (`Y_front = -5.05 m`) and `X = +9.30 m` (`Y_front = -4.55 m`), ridge `z = +9.36 m` (`S11`, `S14`), plus 2 grey exhaust curbs (`z = +8.4 m`) in the NW valley.
  - **6 North-Stem East Monitor Gable Dormers (`D-NE1..D-NE6`):** Evenly spaced at `2.90 m` o.c. (`Y = +2.2, +5.1, +8.0, +10.9, +13.8, +16.7 m`, `X_front = +5.05 m`, peak `z = +9.48 m`); **0 dormers** on the West slope (`S11`, `S13`, `S14`).
  - **3 Exterior/End-Wall 2-Flue Brick Chimneys:**
    1. `CH-E` (`East Gable End`, `X = +11.42..+11.90 m`, `Y = -9.50 m`, cap `z = +12.59 m`): wide lower breast (`1.85 m`) narrowing via sloped shoulders below eave to `1.25 m` upper stack (`S06`, `S11`, `S14`).
    2. `CH-W` (`West Gable End`, `X = -13.15..-14.02 m`, `Y = -7.52 m`, cap `z = +12.14 m`): `0.87 m × 1.94 m` projecting stack north of ridge (`OSM-301840867`, `S11`, `S14`).
    3. `CH-N` (`North End`, `X = -1.85 m`, `Y = +20.95 m`, cap `z = +12.07 m`): `2-flue` brick stack west of N–S ridge (`S11`, `S14`).

## D5. Generic `length/3.4` window loop vs. true 9-bay Colonial South facade, East Gable End & North Wing grids: resolved / constrained estimate
- **Baseline defect (`build_delta_chi.py` lines 143–160):** Placed uniform 2×2 muntin windows every ~3.4 m around all walls, ignoring chimneys, pavilions, tripartite windows, the SE box bay, and sash variations.
- **Required correction:** Implement the per-face, per-floor opening schedules in `README.md` §4:
  - **South Facade (9 bays `S-1..S-9`):** `0.30 m` setback east of `X = -4.85 m`; 1F `6/6` left bays (`S-1..S-3`), `2/2|6/6|2/2` (`4-12-4`) tripartite windows (`S-4`, `S-6`), recessed portal (`S-5`), `2×4` recessed brick grille, `6/6|20-lite|6/6` white Colonial box bay (`S-7..S-9`); 2F `1/1` sashes on `S-1..S-6` and `6/6` sashes on `S-7..S-9`; rock-faced limestone sills throughout (`S01–S07`).
  - **East Gable End (`1952 Wing`):** 2×1F, 3×2F (including narrow sash immediately north of chimney), and 2×3F attic windows + triangular louver flanking `CH-E`, with 1952 shutters removed (`S06`, `S15`).
  - **1986 North Stem & West Gable:** Align East facade bays to the verified 6-bay (`2.90 m` o.c.) dormer/pavilion grid and `"501"` entrance (`S08`, `S11`), include the `4.67×1.98 m` (`z = +2.31 m`) 1-story North rear service vestibule (`OSM-301840867`, `S11`, `S14`), and label unseen ground-level bays on the North/West/courtyard faces as architectural estimates.

## D6. Material palette, nonexistent dark brick dado & interior slab/glazing alignment: resolved
- **Baseline defect (`build_delta_chi.py` lines 56–60, 107, 173):** Added a nonexistent `0.80 m` dark-brown brick foundation band (`DCI_stone_foundation_course`), oversaturated orange-red brick (`linear .60, .205, .105`), opaque noise glass, and an attic slab at `z = 7.50 m` (which bisects 3rd-floor/dormer glazing).
- **Required correction:** Run uniform warm Colonial red-tan running-bond brick (`diffuse overcast sRGB ~#b57f68`, `linear ~[0.46, 0.21, 0.14]`) cleanly to `z = 0.000 m` on the 1952 South Wing (`with precast water-table coping at z = +0.77 m on the 1986 East pavilion piers per S08`), use reflective/transmissive dark architectural glass backed by slabs aligned to **`1F z = +0.80 m`**, **`2F z = +3.95 m`**, and **`3F z = +6.85 m`** (zero slab-across-window intersections), charcoal-grey architectural shingles (`sRGB ~#646669`), warm off-white painted wood trim (`sRGB ~#dae2e9` overcast / `#f0efe9` albedo), and pale buff-grey Indiana limestone sills (`S01–S05`, `S10`).
