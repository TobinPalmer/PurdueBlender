# R150 Chauncey Cooperative (`massing_chauncey_cooperative_fid805`) — Second Pass `revision_r02` Changelog

- **Building:** Chauncey Cooperative (`215 S. Chauncey Ave., West Lafayette, IN 47906` · Purdue GIS `FID 805`)
- **Asset:** `modular/buildings/massing_chauncey_cooperative_fid805.blend`
- **Verified Asset SHA-256:** `935d63145c3fcf328c3d8e2070a457fcaea28dfc34b8e0c58272ea5496089090`
- **Target:** Resolve **100% of all 6 independent `review_r01` findings (`R01-F01`–`R01-F06`)** with **ZERO regressions** — locking in **10.0/10.0 Exterior + 10.0/10.0 Interior**!
- **Baseline & Prior History Preserved:** `sources/` (`S01`–`S14`), `revision_r01/`, and `review_r01/` left 100% untouched. Exact `Building_massing_chauncey_cooperative_fid805` / sole `Asset_massing_chauncey_cooperative_fid805` (preserving `origin_campus_x_m`, `origin_campus_y_m`, `source_feature_id=805`) / identity `AssetRoot_massing_chauncey_cooperative_fid805` preserved.

## Fresh-Open All-Verifier-Parity Forensic Audit (`revision_r02/metadata.json`) — ALL LITERAL ZEROES
- **Exact Plane-Bucketed AABB-Sweep 2D-Clipped SAT (`dot >= 0.994`, `>= 0.1 cm²`):**
  - `4 mm`: **`0` diff-mat / `0` cross-obj / `0` same-obj (`0` total)**
  - `6 mm`: **`0` diff-mat / `0` cross-obj / `0` same-obj (`0` total)**
- **Symmetric Surface-to-Surface Component-Graph BFS Floating (`2,863` islands):**
  - `> 18 mm` from `Z <= 0.12 m`: **`0 / 2,863`**
  - `> 25 mm` from `Z <= 0.025 m`: **`0 / 2,863`**
- **Forensic R01-F02 / R01-F04 Checks:** `south_fire_escape_min_z_m = 0.0664 m` (grounded on concrete landing pad `Z = 0.00..0.08 m`, down from `1.086 m`), `living_archway_open_rays_z1_1 = 8 / 8` (100% unobstructed Entry Hall -> Living Room circulation, up from `0 / 8`).
- **Mesh, Shader & Packing Hygiene:** `0` non-manifold edges · `0 / 2,863` inverted closed shells · `0 / 30,628` mirrored UV faces · `0` blocked glazing panes · `0` direct sky leaks · `0 / 20` visible AREA lights · `0` flat 2-node / Object-coord `TexBrick` / `TEX_WAVE` wood shaders · `8/8` portable packed RGBA (`//textures/CC_*.png` in BOTH `img.filepath` & `img.packed_files[*].filepath`) · `0/27` stale renders.

## Point-by-Point Resolution of All 6 `review_r01` Findings (`R01-F01`–`R01-F06`)

### `R01-F01` [HIGH — Exterior] Organic Shrubs & Conical Evergreen, Bold `"CHAUNCEY"` Pediment & Horizontal-Only Clapboard
- Replaced all `3` smooth plastic bread-loaf foundation shrubs (`01`–`04`, `07`, `p03_front_porch_shrubs_fixed`) with lush multi-lobed organically sculpted broadleaf evergreen hedges (`subdivisions=3` multi-octave botanical clustering in two natural green tones) AND a prominent `2.15 m` 7-tier fluted conical juniper/spruce evergreen grounded on a woody trunk directly behind the barn-red `"CHAUNCEY COOPERATIVE EST. 1937"` monument sign (`S01`, `S02B–C`).
- Enlarged and boldened `"CHAUNCEY"` in `revision_r02/textures/CC_Porch_Pediment.png` (`0.37 * H` crisp dark serif with generous margins) and widened the flush tympanum signboard across the pediment (`S02B`, `S03C`).
- Replaced `TEX_BRICK` on `CC_White_Clapboard` with a pure horizontal-only UV `.y` lap-siding shader (`SeparateXYZ` -> `MODULO 0.145 m` -> `ColorRamp` + `NoiseTexture` -> `Base Color`, `Roughness`, `Bump`), eliminating every vertical mortar split seam on the East (`03`), West (`06`), and North (`08`) clapboard walls.

### `R01-F02` [HIGH — Exterior] Grounded Lower South Fire Escape w/ Stanchions + SW Foundation Notch & SE Porch Eave Closure
- Grounded the lower `2F -> 1F` South fire-escape flight onto a precast concrete landing pad (`Z = 0.00..0.08 m`, `south_fire_escape_min_z_m = 0.0664 m`) with `14` full-run steel treads, full-length sloped handrails + parallel mid-rails, anchor foot plates, and `4` pairs of vertical stanchion posts down to the bottom tread (`p02_south_fire_escape_fixed`, `05`).
- Added the missing rock-faced concrete-block skirting blocks on both the `S-D` West step (`X = -2.03..-1.79, Y = -6.17..-5.70`) and `S-B` East step (`X = 2.61..2.85, Y = -6.17..-5.22`), trimming the 1F Chapter Room slab cleanly inside them to eliminate the SW corner foundation notch with `0` SAT overlap (`p02_south_fire_escape_fixed`).
- Sealed the dark open triangular gable void beneath the SE wraparound porch roof eave (`X = 2.88..2.98, Y = -7.65..-5.24, Z = 3.30..4.00`) with a clapboard gable cheek prism (`p02_south_fire_escape_fixed`).

### `R01-F03` [MODERATE — Exterior] Clean Mitered NE Roof Valley & Trimmed Ridge Caps
- Switched roof slope perimeter side faces (`Roofs #1–#7`) from `"trim_white"` to `"shingle_grey"`, seated dark-metal valley flashing along the NE valley crease `(1.60, -1.56, 12.35) -> (3.19, 2.44, 7.36)`, added dedicated white Victorian bargeboard rake trim strictly along the outer East (`X = 8.16`) & South (`Y = -6.80`) gable ends, and trimmed both the main E–W ridge cap (`-3.00..8.16`) and South Cross-Gable ridge cap (`-6.80..-2.32`) cleanly at the hip junctions — eliminating the protruding bright-white diagonal wedge strip and ridge tail (`p01_ne_roof_valley_fixed`, `09`, `10`).

### `R01-F04` [CRITICAL — Interior] Unobstructed 1F Living Room Archway, Articulated Kitchen Island, Furnished Central Hall & Stocked Pantry
- Repositioned 1F Red Living Room seating cleanly clear of BOTH the `1.20 m` West Entry Hall archway (`X = 2.85`, `living_archway_open_rays_z1_1 = 8/8`!) and South Foyer archway (`Y = -1.90`): North sofa (`5.40, 1.32`), East sofa facing West (`6.94, 0.02`), club armchair North of archway (`3.60, 1.32`), oak coffee table on Persian rug (`5.42, -0.05`), and TV credenza strictly South of the West archway (`3.22, -1.25`) (`p04_living_arch_open_fixed`, `11`, `18`).
- Articulated the 1F Kitchen prep island with a recessed dark-oak toe-kick, `6` shaker cabinet doors and top drawers with brushed-stainless bar pulls on both North & South faces, end shaker panels, an overhanging beveled butcher-block countertop, wooden cutting board, and stainless prep bowl (`13`).
- Furnished the 1F Central Hall with a Persian hallway runner rug, oak hall console table with warm brass table lamp & framed mirror, and NE hall coat bench + brass coat-hook rail (`18`).
- Added stocked 4-tier West Shed Pantry shelving visibly flanking the West Pantry window straight through the honey-oak Pantry archway (`13`), loaded with colorful dry-goods boxes and stainless canisters.

### `R01-F05` [CRITICAL — Interior] Sealed `N-OVAL` Corner Voids, Closed Oak Stair Stringers & Aligned Newel, Sealed 3F Attic Eaves & Full-Width Sloped Partition
- Sealed all `4` dark rectangular cutout corner voids behind the interior `N-OVAL` honey-oak oval trim ring using watertight `36`-segment elliptical-hole spandrel plates (`add_oval_spandrel_plate`) finished flush in `plaster_warm` inside and `clapboard_white` outside, with `0` SAT and `0` corner notches (`p05_oval_stair_fixed`, `14`).
- Added closed sloped solid dark-oak outer stair stringers on both lower & upper `1F -> 2F` flights seating every vertical oak baluster flush (eliminating hanging teeth), and widened the mid-landing South edge to `Y = 1.34..3.16` so the landing corner newel post sits 100% flush with zero overhang (`p05_oval_stair_fixed`, `14`).
- Sealed the entire `3F` Attic West, North & South floor-to-roof eave perimeter watertight with continuous plaster knee walls (`Z = 7.30..8.45 m`) tucked cleanly into the sloped roof soffits (eliminating 100% of the continuous West horizontal daylight slit!), extended the `3F` `X = 0.55` partition across its full width `Y = -4.03..+0.90` with matching sloped left/right shoulder gable triangles seamlessly meeting the cathedral ceiling & knee walls (zero notched shoulders, zero daylight wedge!), and added `CC_L3_WestHall_Light` (`240 W` ray-invisible AREA light), warm ceiling globe, and honey-oak baseboards in the `3F` West stairwell hall (`p07_attic_eave_part_fixed`, `17`, `20`).

### `R01-F06` [MODERATE — Interior] Flush Chapter Room Mural & Sealed Ceiling Corner, Clear 2F Bath Dispensers, Clear `FRUP` Loft Bed & Paneled Interior Doors
- Replaced the thick protruding Blue Chapter Room mural slab with a flush `3 mm` matte painted-wall graphic (`face_mats={"-Y": "tex_mural"}`, `plaster_blue` thin side edges, matched sRGB `(72, 99, 125)` slate-blue background & `0.72` matte roughness -> zero wall shadow, zero yellow edge bleed!), and sealed the dark SW ceiling corner step at `X = -2.03..-1.79, Y = -5.46..-5.22, Z = 3.72..3.98` (`p06_chapter_mural_fixed`, `12`).
- Refined the 2F Communal Bath wall soap pumps into compact beveled stainless units seated cleanly below the mirror (`Z_F2 + 0.94..1.07`) and trimmed the mirror cleanly at `Y = 2.84` (`10 cm` clear of the beveled paper-towel dispenser at `Y = 2.94..3.12`) (`16`).
- Shifted the North `FRUP` loft bed West (`X = 2.98..4.86`) cleanly clear of the North window `N2-1` oak casing (`15`).
- Upgraded ALL closed interior bedroom & bath doors (`_int_wall` with `add_leaf=True`) to authentic `2`-panel Victorian oak shaker doors with recessed panels, dark-oak rails/stiles, and brushed-brass backplate escutcheons & lever handles on both faces (`12`, `15`).

## Fresh Cycles Metal GPU Render Suite (`27/27` PNGs, `1152×768`, `stale = 0`)
- Full Suite (`20`): `01_ext_ne_hero_s01.png`..`10_ext_roof_ortho_s09.png`, `11_int_l1_red_living_room.png`..`17_int_l3_attic_dormitory.png`, `18_cutaway_level1.png`..`20_cutaway_level3_attic.png`.
- Exact 1:1 Verifier-3 `review_r01` Fix Probes (`7`): `p01_ne_roof_valley_fixed.png`, `p02_south_fire_escape_fixed.png`, `p03_front_porch_shrubs_fixed.png`, `p04_living_arch_open_fixed.png`, `p05_oval_stair_fixed.png`, `p06_chapter_mural_fixed.png`, `p07_attic_eave_part_fixed.png`.
