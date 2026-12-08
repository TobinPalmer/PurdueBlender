# Maclure Cooperative (`maclure_cooperative`, 128 Wiggins St., Purdue GIS `FID 822`) — Second-Pass `revision_r03` Changelog

- **Asset Path:** `modular/buildings/maclure_cooperative.blend`
- **Asset SHA-256:** `2c1a3ff561099cd09b151c8d85f5ea7d991a6a86bfdbf9435a9ea06e05bcb917`
- **Strict Reopened Audit (`verify_r03.json` & `fresh_open_check.json`):**
  - `Scene = Building_maclure_cooperative`, `Collection = Asset_maclure_cooperative`, `Root = AssetRoot_maclure_cooperative` at `(0, 0, 0)`, `local_coordinates = true`, `placement_origin_xy_m = [588.724845, -56.856275]`
  - `38` objects (`11` procedural PBR meshes, `26` strictly invisible native Cycles `AREA` lights, `1` root empty), `0` cameras, `0` fonts, `0` objects outside collection
  - `8 / 8` packed RGBA textures (`0` unpacked external images, `0` external libraries, `0` external fonts)
  - Thin-sheet non-TIR glazing (`MC_Glass_Exterior`), **`0 / 62` blocked exterior glazing**
  - **`0 / 26` bad visible lights** (`visible_camera = visible_glossy = visible_transmission = visible_volume_scatter = False`)
  - **`0` diff-material SAT** and **`0` same-material SAT** at `<= 6.0 mm`, `>= 0.004 m²` (including all intra-object polygon pairs!)

## Complete Resolution of All 8 `review_r02` Findings (`#79`, `@v-2`)

### Exterior (`EXT-R2-1` .. `EXT-R2-5`)
1. **`EXT-R2-1` — Slope-Aligned Horizontal Roof Shingles on Every Plane & Matte Granular Shading (`ext_05..10`, `ext_p02`, `plan_02`, `plan_03`):**
   - Implemented universal 3D slope-aligned UV mapping (`u_dir = (-n.y, n.x, 0)` strictly horizontal along every eave, `v_dir = n × u_dir` strictly up-slope) across ALL roof slabs (Main West, NE East, SE East Hip, Front E–W, SE Cross-Gable, East Cross-Gable, SE Hipped Porch, West Canted Bay Hips, and Pediment Pent Cornices) — **100% eliminating 90°-rotated vertical shingle courses on every East/West roof slope**.
   - Raised `MC_Roof_Shingle` roughness to `0.94`, lowered `Specular IOR Level` to `0.08`, deepened slate-charcoal values, and raised bump strength to `0.42` — eliminating grazing specular beige washout on the West roof in `ext_06_nw_corner.png`.
2. **`EXT-R2-2` — Queen Anne Horizontal Closed-Pediment Eave-Return Cornices (`ext_01`, `ext_02`, `ext_05`, `ext_09` vs `35_EXT`, `36_EXT`):**
   - Added crisp horizontal white projecting pediment cornices topped with sloped gray-shingle pent flashing across the full base of BOTH the projecting SE South front cross-gable and the SW West gable directly above the 2F windows.
3. **`EXT-R2-3` — Hipped SE Covered Entry Porch Roof (`ext_02`, `ext_03`, `ext_08`, `ext_10`, `plan_02` vs `35_EXT`, `36_EXT`):**
   - Replaced the flat-ended shed porch roof & white South triangular gable with an authentic hipped gray-shingle roof wrapping cleanly around the SE corner with dark hip flashing and a level white fascia/soffit underneath.
4. **`EXT-R2-4` — Tall Slender Central Red-Brick Chimney (`ext_01`, `ext_02`, `ext_05`, `ext_08` vs `35_EXT`, `36_EXT`):**
   - Resized the central red-brick chimney to a slender `0.58 m × 0.64 m` shaft rising `~1.85 m` above the main ridge (`Z = 12.95 m`) with a flush slim mortar crown and narrow dark metal flue hood & rain cap.
5. **`EXT-R2-5` — 3-Sided Canted Victorian West 1F Dining Bay Window & Dark East Valley Miter (`ext_01`, `ext_05`, `ext_06`, `ext_09`, `ext_p02`, `plan_01`, `plan_02`):**
   - Rebuilt the West 1F bay as a true 3-sided canted trapezoidal Victorian bay with framed double-hung sash windows (sills, headers, horizontal meeting rails, corner mullions) on all 3 faces, matching trapezoidal interior floor/ceiling, and a 3-sided hipped gray-shingle roof cap (`35_EXT_img-8619.jpg`).
   - Painted internal roof ridge/valley seam edges dark charcoal flashing (`MC_Flashing_Dark`) and mitered the East cross-gable valley transition — eliminating the bright white valley crease in `ext_p02`.

### Interior (`INT-R2-1` .. `INT-R2-3`)
6. **`INT-R2-1` — Zero Remaining Seams, Baseboard Gaps, or Stair Ceiling Notches (`int_03`, `int_06`, `int_08`, `int_09b`, `int_p02`):**
   - Joined 2F Bath North partition `0.0 mm` flush to `Edge 2` at `X = 5.298` — **eliminating the vertical seam behind the mirror in `int_09b`**.
   - Joined all `add_floor_with_cutout` slab cutout edges `0.0 mm` flush — **eliminating the faint Yeehaw ceiling seam in `int_08`**.
   - Extended 1F Office South baseboard cleanly to `X = 4.048` (`int_06`) and added continuous SW notch `V10` baseboard wraps on 1F (`int_03`) & 2F (`int_07`).
   - Added a crisp white ceiling-cutout rim liner along the West edge of the 2F→3F stairwell cutout — **eliminating the small dark notch at the top of the 2F→3F stair stringer in `int_p02`**.
7. **`INT-R2-2` — 2F Bath Dark Charcoal Slate Tile Grid, Recessed Vanity Basins & Upgraded Verification Views (`int_01`, `int_08`, `int_09`, `int_09b`, `int_p03`, `int_p05`):**
   - Upgraded `MC_Tile_Slate` to a dark charcoal ceramic tile grid with crisp grout lines (`26_2F_1_2.jpg`) while giving dark matte props (foyer doormat, printer tray, washer panels, cube bins, fan blades) a dedicated `MC_Charcoal_Matte` shader.
   - Upgraded `MC_Shower_Curtain` with dark-espresso & taupe-gray geometric square patterning (`26_2F_1_2.jpg`) and widened the 2F Bath central aisle to `70 cm`.
   - Rebuilt the 2F Bath double vanity with true recessed undermount porcelain basins set inside open quartz countertop cutouts, drain rings, curved multi-segment chrome gooseneck faucets, and twin hot/cold lever handles (`int_09b`).
   - Upgraded camera framing for `int_01` (full `M` tile inlay), `int_08` (clear view of all 5 Yeehaw dresser drawers & 10 brass pulls), `int_09` & `int_p03` (unobstructed North-to-South and South-to-North aisle views showing patterned curtains, stall doors & vanity), and `int_p05` (BUM TV console, smart TV, olive X-braced barn door & Boiler Room doorway).
8. **`INT-R2-3` — Radiator Clearance, Hero Furniture Craft, Window Curtains & 3F CAD Beadboard/Planks (`int_01..03`, `int_06`, `int_10`, `int_11`, `int_p01`, `int_p04`):**
   - Shifted 1F Foyer dark-green radiator cleanly West (`X = 0.88..1.60`) clear of the South window oak casing (`01_1F_img-8297.jpg`).
   - Softened `add_swivel_chair` with contoured rounded seat/backrest bolsters & curved loop armrests, and furnished 1F Office with matching mahogany printer stand, white inkjet printer w/ feeder paper, desk mug, candle & twin framed wall prints (`11_1F_img-0562`).
   - Upgraded 1F Living parlor chairs to sculpted Victorian Louis-XVI oval-back medallion chairs and added a framed oak serving tray under the floral bouquet (`04_1F_img-8289.jpg`).
   - Replaced twin colliding BUM sofas with a continuous L-shaped camel microfiber sectional with open corner wedge & SE chaise ottoman (`30_BSM_img-8303.jpg`).
   - Added twin pleated sheer white curtains on dark rods in 1F Foyer & Living (`01_1F`, `04_1F`) plus subtle white roller-blind valances on Kitchen windows (`0` blocked glazing), and upgraded `MC_CAD_Navy` to painted midnight-navy tongue-and-groove plank & beadboard coursing (`28_CAD_img-0228-orig.jpg`).
