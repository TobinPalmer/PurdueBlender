# Second-Pass Build & Verification Plan — Rank 92: Kappa Kappa Gamma (`massing_house_301840871_5d1bc06`)

## 1. Asset & Manifest Contract
- **File:** `modular/buildings/massing_house_301840871_5d1bc06.blend`
- **Scene:** `Building_massing_house_301840871_5d1bc06`
- **Collection:** `Asset_massing_house_301840871_5d1bc06`
- **Root Empty:** `AssetRoot_massing_house_301840871_5d1bc06` at `(0, 0, 0)` (WORLD campus coordinates, `kind = massing`)
- **Permanent Saved Bounds:** `X = [-404.15, -379.40]`, `Y = [43.35, 83.25]`, `Z = [0.00, 12.40]` (strictly inside manifest XY envelope; `0` neighbor collisions).
- **Render-Only Context:** Waldron St, 4th St, campus sidewalks, surrounding grass lawn, and mature deciduous campus trees staged strictly during audit rendering inside `kkg_audit_render.py` with self-contained render-only materials.

## 2. Architectural Geometry & Datum
- **12-Vertex U-Plan Footprint (`650.0 m²`, cardinal-aligned):**
  - North Wing: `X = [-402.45, -379.75]`, `Y = [71.85, 82.88]` (with NE courtyard corner step `V4–V5–V6` at `X = [-390.98, -388.84], Y = [71.85, 75.05]`).
  - Central Spine: `X = [-402.45, -390.98]`, `Y = [54.98, 75.05]`.
  - South Wing: `X = [-403.78, -384.72]`, `Y = [43.72, 54.98]`.
- **Vertical Datum (LiDAR-matched):**
  - Limestone water-table plinth: `Z = 0.00..0.60 m`.
  - 1F Formal Level: floor `Z = 0.60 m`, ceiling `Z = 3.85 m`, slab `3.85..4.10 m`.
  - 2F Residential Level: floor `Z = 4.10 m`, ceiling `Z = 7.10 m`, slab `7.10..7.35 m`.
  - Dentil Eave Cornice: `Z = 7.08..7.34 m` continuously wrapping all 3 wings.
  - 3F Mansard Attic Level: floor `Z = 7.35 m`, ceiling `Z = 10.55 m`, flat mansard deck `Z = 10.90 m`, sloped variegated slate mansard walls (`63.4°`, `1.80 m` horizontal setback), recessed arched limestone dormers on all slopes, corner mansard turret dormer on the North wing courtyard corner, and 3 tall cream limestone chimneys to `Z = 12.40 m`.

## 3. Modular Script Architecture (Every File <= 440 Lines)
Under `audit/massing_house_301840871_5d1bc06/second_pass/scripts/`:
1. `gen_kkg_textures.py` — 2×-supersampled TrueType RGBA textures: carved limestone lawn sign (`Kappa Kappa Gamma / GAMMA DELTA CHAPTER` w/ bronze Golden Key), courtyard portal `ΚΚΓ` spandrel plaque, Gamma Delta 1919 Charter plaque, chapter composite photo wall, unique Purdue/Greek paintings, laptops/smart TV screens, wall clocks, EXIT signs, and patterned rugs.
2. `kkg_config.py` — Exact world-coordinate constants, wing rectangles, window bay schedules, dormer schedules, and shared bmesh primitives (box, prism, arched surround, cylinder, lathe/porcelain bowl, UV-mapped planar sign, Backfacing single-sheet glass helper).
3. `kkg_mats.py` — Procedural & packed PBR materials: Rostone ashlar stone block coursing, Indiana limestone trim, variegated blue-green/sage/slate-gray French mansard slate, Kappa Blue shutters & front door, verdigris patina copper downspouts, green Vermont slate entry floor, herringbone oak, walnut wainscoting, marble & ceramic tiles, soft linens, brass/chrome metals, Backfacing single-sheet glazing.
4. `kkg_exterior.py` — True perforated Rostone ashlar exterior walls (zero raw exterior stone indoors!), limestone plinth, dentil eave cornice, steep mansard roof + flat decks + chimneys, arched limestone dormers + North corner turret dormer, paired cream casement windows w/ Kappa Blue shutters, verdigris copper downspouts w/ hopper heads, and carved arched courtyard portal (`ΚΚΓ`, wrought-iron lantern, Kappa-blue door, stoop & railings).
5. `kkg_site.py` — Strictly within-parcel courtyard landscaping: concrete entry walkway, raised front limestone stoop steps, carved limestone `Kappa Kappa Gamma` lawn monument sign w/ angled piers & key crest, organic multi-frond evergreen conical spruces, foundation boxwood hedges, colorful courtyard flower clusters, stone garden benches, and perimeter curbing.
6. `kkg_furniture.py` — Reusable museum-grade interior prop builders (0 SAT overlaps, 0.000 mm flush floor/counter contact): plush tufted sofas, wingback chairs, curved-back dining chairs, mahogany dining tables w/ place settings, baby grand piano w/ bench, sculpted fireplace w/ hearth glow, hollow 5-wall porcelain & stainless sinks w/ gooseneck faucets, sculpted porcelain toilets w/ chrome Sloan flushometers & grab bars, sorority beds w/ pillows & quilts, study desks w/ laptops, bookshelves w/ varied books, chandeliers & recessed LED drums.
7. `kkg_interior_f1.py` — Complete 1F interiors: Green-Slate Foyer & Grand Staircase, Formal Living Parlor (fireplace + baby grand piano), Formal Dining Room (3 tables / 24 chairs), Commercial Sorority Kitchen & Butler's Pantry (hollow recessed stainless sink, range/hood, twin fridges), Walnut Study/Library Lounge, House Director Suite, and enclosed 1F ADA Powder/Restroom.
8. `kkg_interior_upper.py` — Complete 2F + 3F interiors: 2F Chapter Hallway, 6 furnished 2-bed/4-bed sorority suites, 2F Corner Study/Recruitment Lounge, 2F Multi-Stall Sister Bathroom & Shower Room, and 3F Mansard Attic Dormer Sleeping Wings + Chapter Archive/Study Alcove.
9. `kkg_audit_render.py` — Fresh-open 8-gate technical validator (manifest scene/collection/root/bounds, `0` neighbor collisions, ALL-mesh 3D BVH/SAT overlap check INCLUDING glazing, `0` blocked exterior glazing bi-directionally, `100%` packed images, `100%` invisible native Cycles AREA lights across cam/glossy/transmission, `0` NaNs/leaks) + RTX 5080 OPTIX GPU 25-view renderer (`ext_01..10`, `int_01..12`, `plan_01..03`) with render-only Waldron St / 4th St / campus lawn & organic deciduous trees context.
10. Master entry point: `modular/buildings/build_massing_house_301840871_5d1bc06_second_pass.py`.

## 4. Target Review Suite (`r01/`, 25 Post-Save OPTIX GPU Renders)
- **Exterior (`ext_01..10`):** East Courtyard Hero (1:1 `purdue_student_life_2017.jpg` match!), SE Waldron oblique, NE Waldron & 4th St corner, North 4th St facade, NW rear corner, West rear elevation, SW rear corner, South elevation, High SE aerial, and Arched Portal & Monument Sign architectural close-up.
- **Interior (`int_01..12`):** 1F Green-Slate Foyer & Grand Stair, 1F Formal Living Parlor (fireplace & sofas), 1F Parlor Baby Grand Piano corner, 1F Formal Chapter Dining Hall, 1F Commercial Kitchen & Recessed Sink, 1F Walnut Study/Library Lounge, 1F Enclosed ADA Restroom & Vanity, 1F House Director Suite, 2F Chapter Corridor & Landing, 2F Furnished Sorority Bedroom Suite, 2F Corner Recruitment Lounge & 2F Multi-Stall Sister Restroom (`int_11` Lounge, `int_12` 3F Mansard Dormer Sleeping Dorm & Study Alcove — or dedicated `int_11` 2F Restroom & `int_12` 3F Mansard Attic Dorm!).
- **Cutaways (`plan_01..03`):** 1F Full Plan Cutaway, 2F Full Plan Cutaway, and 3F Mansard Dormer Cutaway / Oblique Section.
