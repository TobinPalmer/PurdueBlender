# Second-Pass Build & Verification Plan — Rank 104: Alpha Tau Omega (`massing_house_301840870_c45a5f4`)

## 1. Exact Manifest & Coordinate Contract
- **Asset:** `modular/buildings/massing_house_301840870_c45a5f4.blend`
- **Scene:** `Building_massing_house_301840870_c45a5f4`
- **Collection:** `Asset_massing_house_301840870_c45a5f4`
- **Root Empty:** `AssetRoot_massing_house_301840870_c45a5f4` at `(0, 0, 0)`
- **Coordinate System (`kind = massing`):** Campus WORLD meters via orthogonal FID 785 frame:
  - `ORIGIN_X = -425.2839`, `ORIGIN_Y = 65.0183`, `THETA_DEG = +1.4017°`
  - Shell footprint matching FID 785 `V00..V16`:
    - 1920 North Wing: `u ∈ [-9.65, +5.63], v ∈ [+3.86, +18.79]` (stepped NW recess `u ∈ [-9.65, -5.35], v ∈ [+17.85, +18.79]`)
    - Central Crenellated Gothic Entry Tower: `u ∈ [-11.52, -8.18], v ∈ [-0.84, +3.86]` (chamfered limestone buttress corners)
    - 1963 South Brick Addition: `u ∈ [-8.18, +4.53], v ∈ [-18.73, -0.84]`
    - 1940s East Kitchen Wing (1-story): `u ∈ [+5.64, +11.84], v ∈ [+9.93, +17.52]`
- **Neighbor Clearance Guard:** Full site pad & parking strictly inside `X ∈ [-444.5, -407.2], Y ∈ [40.0, 91.5]` (`>= 3.0 m` clear of East neighbor `massing_house_301840871_5d1bc06` at `X = -404.18`, `>= 9.0 m` clear of South neighbor BIDC at `Y = 30.82`).

## 2. Modular Builder Architecture (`<= 450` lines per file)
1. `generate_ato_textures.py` — 18 packed 2x-supersampled TrueType RGBA textures (`ato_brick_clinker.png`, `ato_limestone_ashlar.png`, `ato_flagstone_foyer.png`, `ato_slate_shingle.png`, `ato_stucco_cream.png`, `ato_oak_floor.png`, `ato_subway_tile.png`, `ato_rug_persian.png`, `ato_monument_sign.png`, `ato_maltese_crest.png`, `ato_tower_plaque.png`, `ato_fireplace_motto.png`, `ato_heritage_wall.png`, `ato_composite_board.png`, `ato_chapter_banner.png`, `ato_study_board.png`, `ato_art_purdue.png`, `ato_us_flag.png`).
2. `scripts/ato_core.py` — `uv_to_world`, `MeshBuilder`, `add_sphere_uv`, 2D-grid multi-story `add_wall_with_openings_uv`, crisp white-muntin limestone-quoined `add_gothic_window_uv`, `add_partition_with_doors_uv` w/ automatic continuous walnut baseboards, `add_baseboard_strip_uv`, organic branching trees & shrubs.
3. `scripts/ato_mats.py` — Packed Principled BSDF materials + single-sheet `Geometry.Backfacing` glazing (`glass_arch`) + frosted privacy glass.
4. `scripts/ato_exterior.py` — Full FID 785 Collegiate Gothic / Tudor Revival exterior: crenellated Gothic limestone-quoined entry tower (`10.15 m`) w/ pointed limestone archway & arched mahogany `Α Τ Ω` door, twin steep West brick/limestone wall dormers (`10.85 m`), steep variegated dark-slate hipped roofs (`13.10 m` North, `12.00 m` South), East 3F shed dormer, massive `15.25 m` tapered North brick chimney + cantilevered 2F half-timbered espresso/stucco Oriel Bay, 1-story `4.50 m` NE brick kitchen wing w/ exhaust blower & grounded East service steps, low brick/limestone front terrace wall w/ wide entry stairs.
5. `scripts/ato_site.py` — N. Russell St. & W. 4th St. sidewalks, concrete front entry walk, `Α Τ Ω • GAMMA OMICRON CHAPTER • 1904` brick & limestone monument sign + silver flagpole w/ properly oriented double-sided US flag, North & East chapter parking stalls strictly clear of KKG (`X <= -407.2`), organic foundation boxwoods & mature branching campus oaks outside camera cones.
6. `scripts/ato_furniture.py` — Grounded oak/walnut chairs, tufted leather sofas/wingbacks, smooth-sphere billiards table w/ 6 dark pockets & overhead brass 3-shade lamp, dynamic-shelf bookcases, open glowing laptops, richly furnished chapter suites (proportional rug, bed w/ azure-blue & old-gold throw, lit nightstand, study desk, wardrobe w/ brass pulls, reading chair & Purdue art), and hollow-basin 4-wall ADA restroom.
7. `scripts/ato_interior_f1.py` — Polygonal flagstone Grand Foyer, iconic full-height octagonal-newel oak staircase w/ ascending row of 6 walnut ATO paddles, Formal Living Room & Inglenook w/ floor-to-ceiling dressed Indiana limestone Tudor-arch fireplace & carved motto plaque, Billiards & Trophy Lounge w/ Gothic oak trophy case & wall cue rack, Formal Chapter Dining Hall, 4-wall subway-tiled 1940s Commercial Kitchen (closed apron hollow sink, 6-burner range, hood, dressed prep island), Study Library, and 4-wall tiled ADA Restroom.
8. `scripts/ato_interior_upper.py` — Floor 2 double-loaded corridor, North Oriel Study Lounge, 7 furnished Chapter Bedroom Suites & Brothers' Tiled Restroom; Floor 3 vaulted Gamma Omicron Ritual/Chapter Hall (Maltese Cross `Α Τ Ω` dais banner, Shaker lectern, oak benches), 3F Dormer Suites & 1963 Cold-Air Dormitory Bunk Hall; 20 invisible native Cycles AREA lights (`visible_camera = visible_glossy = visible_transmission = False`).
9. `modular/buildings/build_massing_house_301840870_c45a5f4_second_pass.py` — Clean orchestrator writing `modular/buildings/massing_house_301840870_c45a5f4.blend` with zero leaked cameras/fonts/collections/strays.
10. `audit_ato.py` & `render_ato_review.py` — 16-gate technical audit (`PASS_ALL = True`, `0/0` SAT, `0` blocked glazing outward & inward, `0` neighbor collisions) + 25-view Cycles OPTIX GPU post-save review suite (`10` ext + `12` int + `3` multi-floor cutaways).
