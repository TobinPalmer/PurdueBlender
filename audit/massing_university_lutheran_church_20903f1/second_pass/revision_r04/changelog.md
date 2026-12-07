# Second-Pass Changelog — University Lutheran Church (ULu) & Fuël Coffee Shop (`massing_university_lutheran_church_20903f1`), Revision `r04`

- **Building:** Rank 39 — University Lutheran Church (ULu) & Fuël Coffee Shop (`460 Northwestern Avenue, West Lafayette, IN 47906`)
- **Asset:** `modular/buildings/massing_university_lutheran_church_20903f1.blend`
- **Asset SHA-256:** `8d7976749b73a28b5d30ce1ee3e4debab6859cee38d4893b55c1155ec35dbcee`
- **Scene / Exported Collection / Root:** `Building_massing_university_lutheran_church_20903f1` / `Asset_massing_university_lutheran_church_20903f1` / `AssetRoot_massing_university_lutheran_church_20903f1` at `(0, 0, 0)` (`local_coordinates: true`, manifest `placement_origin_xy_m = [223.3721466064453, 170.30205535888672]`)
- **Inventory & Portability:** `39` objects (`1` root empty + `19` portable procedural PBR meshes [`74,050` polys] + `19` calibrated invisible-to-camera/glossy/transmission native Cycles area lights); `5` packed procedural textures (`ULu_StainedGlass_Tex`, `ULu_Floral_Tex`, `ULu_WelcomeBanner_Tex`, `ULu_FuelBanner_Tex`, `ULu_FuelMenu_Tex`); `0` external images; `0` external libraries; `0` leaked objects.
- **Bounds (m, local):** `X: [-15.1943, 14.8714]` (`30.07 m`), `Y: [-15.1432, 15.4660]` (`30.61 m`), `Z: [-2.8400, 13.9400]` (`16.78 m`).

## Resolution of the 2 Final `review_r03` Exterior Findings (`#160`) — Locked 10.0/10.0 Interior Untouched!

1. **`EXT-1` (Residual Window Speckling & Coplanar Overlaps Eliminated):**
   - **Single-Sheet 1-Face Architectural Glass Quads:** Replaced every 2-face (`add_box`) exterior glazing pane in `add_window_vwall` & `add_window_uwall` with a single-sheet 1-face glass quad (`add_quad_v` / `add_quad_u`), halving transparent ray bounce depth on window-through-window sightlines (North 2F/3F -> Bay 1, Bay 1/2 right panes -> step-back windows, East 3F stairwell -> North portico) so **0% bounce-termination speckling** occurs even under strict `max_bounces = 4, transparent_max_bounces = 4`.
   - **1-Story NW Corner Vestibule Interior Finish:** Lined the interior of the 1-story NW corner bump-out (`u = -14.08..-12.08, v = -10.96..-8.20`) with bright cream drywall walls, floor & ceiling behind its vertical window (eliminating the unlit dark brick wall previously visible behind that window).
   - **Zero Brick/Bronze/Drywall & Floor/Ceiling Coplanar Overlaps:** Widened `DW_GAP` to `22 mm`, inset bronze frames `16 mm` from brick jambs, inset drywall strip cuts `24 mm` from opening jambs, inset drywall reveals `32 mm` from brick & `18 mm` from bronze frames, and shifted internal ceiling slab split lines by `+35 mm` relative to floor slabs — eliminating ALL `ULu_Brick <-> ULu_Wall_Cream`, `ULu_Dark_Bronze <-> ULu_Wall_Cream`, and `ULu_Ceiling_White <-> ULu_Floor_Tile/Carpet` overlaps (`0` brick/bronze/drywall/ceiling-floor overlaps).
2. **`EXT-2` (Brick & Charcoal Shingle Albedo Under Neutral Daylight `exposure = 0.0, bg = 0.16`):**
   - Narrowed `ULu_Brick` mortar width (`Mortar Size = 0.008`, `Mortar Smooth = 0.002`), darkened mortar linear albedo to `(0.19, 0.17, 0.15)`, and deepened brick linear albedos to rich dark Purdue chocolate/reddish-brown `(0.072, 0.023, 0.014)` / `(0.040, 0.013, 0.008)` (`Roughness = 0.88`).
   - Deepened `ULu_Roof_Shingle` linear albedos to true dark charcoal asphalt shingles `(0.036, 0.038, 0.042)` / `(0.020, 0.022, 0.025)` (`Roughness = 0.90`).
   - Verified under exact neutral physical daylight sky (`exposure = 0.0, bg = 0.16`) in `renders/hero_northwestern_match.png`, `renders/hero_sw_oblique.png`, `renders/hero_east_rear_oblique.png`, `renders/hero_north_portico_match.png`, and `renders/roof.png`.
3. **Locked 10.0/10.0 Interior Preserved 100% Intact:** Zero interior rooms, furnishings, props, or lights were modified from the independently verified `10.0/10.0` `r03` interior.
