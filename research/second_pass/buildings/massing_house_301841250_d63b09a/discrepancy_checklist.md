# Discrepancy Checklist — Current Asset vs Verified Evidence (`massing_house_301841250_d63b09a`)

## Baseline Asset & Render Inspected
- **Asset `.blend`:** `modular/buildings/massing_house_301841250_d63b09a.blend` (Git LFS pointer on sparse disk: `131 bytes`, SHA-256 `3fef8e1779791765d8eed79d9fe33519500f84675fb04df43b4328daeb0358e1`; validated scene stats from `origin/master:audit/sigma_phi_epsilon/reopen_validation.json`: scene `Building_massing_house_301841250_d63b09a`, collection `Asset_massing_house_301841250_d63b09a`, `639` objects / `638` meshes + `1` curve `"SPE"`, shell XY bounds `[-330.626, -312.112] × [376.470, 416.700]`, total height `13.45 m`).
- **Builder Script:** `modular/buildings/build_massing_house_301841250_d63b09a.py` (`20,170 bytes`, SHA-256 `6450e53c6051a939600cc45070f637d4f597693f3f9ddf9bc0ac3bf380738796`).
- **Baseline Render & First-Pass Audit:** `origin/master:audit/sigma_phi_epsilon/preview.png` and `independent_grade_r3/independent_grade_r3.json` (first-pass score `8.65/10`, built from only a single cropped nighttime header `official_chapter_house_2025.png` plus OSM way `301841250`).

---

## Prioritized Discrepancies (Ordered by Visual & Rubric Impact)

### P0 — Critical Architectural Massing, Roof & Identity Errors

1. **`D01` — Uniform `8.75 m` Extrusion across Entire 21-Vertex OSM Footprint + Missing Four Attached Subvolumes (`EV1`, `S01`, `S06`, `S17`):**
   - **Current Asset (`build_...py` L236, `preview.png`):** Extrudes `OSM way/301841250` uniformly to `wall_height = 8.75 m` everywhere (`1.30–1.65 m` too tall vs LiDAR eaves `+7.10–7.45 m`) and completely **omits** the four attached subvolumes outside `OSM 301841250`: (a) the **1-story projecting West Brick Veranda & stepped terrace** (`X = -331.50..-327.60 m`), (b) the **NW sunken basement walkout well** (`X = -334.5..-330.62 m`), (c) **`Mass B`, the 1-story North Brick Sunroom & 2F balcony** (`Y = 416.68..420.55 m, Z_deck = +4.20 m`), and (d) **`B-Patio`, the Walled North Patio** (`Y = 416.68..426.50 m, Z_wall = +1.95 m`).
   - **Required Fix:** Set `Mass A/C` main eaves to `+7.45 m`, `Mass D` eaves to `+7.10–7.30 m` (with `Mass D` East Arm at `+8.45→+9.40 m`), and explicitly build `A-Porch`, `A-BsmtWalkout`, `Mass B`, and `B-Patio` to their LiDAR/ortho coordinates (`README.md` Section 5.2).

2. **`D02` — Fabricated Overlapping N–S Gable Boxes & Flat Roof Slabs Instead of Clipped Jerkinhead Cross-Gables, Asymmetric Hip/Gable Spine & Cruciform South Roof (`S01`, `S02`, `S14`, `EV1`, `EV2`):**
   - **Current Asset (`build_...py` L265–301, `preview.png`):** Places 3 generic north–south running gable prisms (`Roof_NorthWing`, `Roof_CenterSpine`, `Roof_SouthSpine`, all running along `Y`!), caps the East Gable Wing and South Addition arms with **flat `z = 8.75–8.93 m` concrete-trim slabs** (`FlatRoof_EastProjection`, `FlatRoof_SouthEastProjection`, `FlatRoof_SouthTip`), and scatters **5 tiny toy gable dormers** (`DormerRoof_0..4`) down a single western roof plane.
   - **Real Building:**
     - `Mass A`'s NW (`e00`), SW (`e05`), and East (`e17`) wings are **E–W cross-gables** (`ridge +11.12 m`) with **clipped jerkinhead peaks** (`clip at +9.55 m`), **half-timbered cream stucco aprons** (`M8` + `M9`, zero diagonal braces), and **deep dark-umber bargeboards on heavy curved timber brackets**!
     - `Mass A`'s central spine (`ridge +13.05 m` at `X = -321.8 m`) has a steep `45.4°` West slope carrying **1 wide `6-light` clay-tile shed dormer (`WD1`)**, a `33.6°` East slope carrying **1 wide clay-tile shed dormer (`ED1`)**, and a `27.1°` North hip slope carrying **2 dormers (`ND1, ND2`)** (plus `NWD1` on the NW gable's north slope).
     - `Mass D` (South Addition) has a `+11.12 m` N–S **red clay barrel-tile** ridge with **4 metal ridge vents**, a **flush buff-brick 2-bay West wall-dormer (`WD2`, eave `+9.31 m`)** roofed in `21.7°` **dark-red standing-seam metal (`M7`)**, a pitched clay-tile South Stem (`e09–e11`), and a `21.6°` sloped East Arm (`e12–e14`).

3. **`D03` — Fake Tall Skinny Columns, Floating `z = 4.05 m` Slab Canopies & Wrong Latin `"SPE"` Sign at `z = 6.58 m` Instead of Historic 1F Brick Veranda, Stone Orbs, `ΣΦΕ` Plaque & Red Doors (`S01`, `S02`, `S07`, `S09`):**
   - **Current Asset (`build_...py` L304–348, `preview.png`):** Floats two flat `z = 4.05 m` tile slabs (`TileCanopy_MainVeranda`, `TileCanopy_NorthVeranda` — the latter wrongly pasted over the 3-story NW Gable face!), props the central slab on 4 skinny `0.30 m` tall columns (`z = 0..4.05 m`), puts a dark brown door with white frame at `z = 0`, and extrudes Latin letters `"SPE"` onto the upper wall at `z = 6.58 m`.
   - **Real Building:**
     - **1F Projecting Brick Veranda (`X = -331.50..-327.60 m`):** 4 stout square tapestry-brick piers (`0.62 m`), solid brick parapet (`+2.85 m` limestone coping), **2 carved limestone spheres (`+3.18 m`)**, **4 diamond limestone inlays**, carved Greek **`ΣΦΕ` limestone tablet** centered at `Z ≈ +2.53 m` on the porch parapet, tiered brick cheek walls, 6 brick steps, and 2 red wooden benches.
     - **Recessed Main Portal (`S09`):** **Satin crimson-red (`#7F1F1E`) double 8-light wood French doors** (`NO sidelights, NO transom`) inside a segmental brick arch, with the illuminated **Golden Heart `ΣΦΕ` shield** on the porch lintel beam above.
     - **2F Loggia Hood:** Steep (`~42°`) **clay-tile pent canopy** (`+4.80 → +6.70 m`) carried on **4 heavy curved dark-umber timber brackets** above the black wrought-iron 2F balcony railing.

---

### P1 — Major Fenestration, Chimney & Material Discrepancies

4. **`D04` — Four Fake Continuous White `StoneCourse` Horizontal Bands Wrapping All 21 Edges (`build_...py` L239–245, `preview.png`):**
   - **Current Asset:** Wraps bright limestone bands (`0.14–0.28 m` tall, protruding `40 mm`) around the entire perimeter at `z = 0.42, 3.25, 6.35, 8.58 m`.
   - **Real Building (`S01`, `S02`, `S06`, `S08`, `S11a`):** Both `Mass A/C` and `Mass D` have **unbroken running-bond brick walls from foundation to eaves** — **zero** continuous horizontal stone belt courses exist on the main walls! Limestone is used strictly for individual window lug sills, porch/patio copings, lozenge inlays, sphere finials, chimney caps/band, and the `ΣΦΕ` plaque.

5. **`D05` — Uncut Solid Brick Shell with Proud-Pasted White `2×2` Toy Windows (`build_...py` L160–221, `preview.png`):**
   - **Current Asset:** Does not cut any openings into `House_301841250`; instead pastes `int(length // 3.05)` uniform `1.18 × 1.56 m` **bright white** `2×2`-pane frames **proud** of the exterior brick across all 21 edges (`producing ~500+ tiny trim/mullion mesh objects` and placing windows blindly across solid return walls and behind porch roofs).
   - **Real Building (`S01`–`S06`, `README.md` Section 3):**
     - All F1–F3 windows (completed Summer 2025 Phase III) have **matte dark architectural bronze (`#302F34`, `M11`)** frames recessed **`~120 mm`** into cut masonry reveals with vertical brick soldier lintels and limestone sills (`sole white openings: the 2 double French basement doors on e00`).
     - Opening widths, groupings, and counts vary strongly by wing (`paired 1.85 m 12-light casements` + `3.60 m 4-unit gable ribbons` on `e00`/`e05`; `5.80 m 6-unit dormer ribbon` on `WD1`; `2.10 m wide mulled dorm windows` on `Mass D` `e07`/`e09`; `2×2` narrow casements on `e06`).

6. **`D06` — Missing Extant Chimneys & Missing Summer 2024 Ridge Vents (`S01`, `S06`, `S12`, `LIDAR_JSON`):**
   - **Current Asset:** Zero chimneys and zero roof vents modeled.
   - **Real Building:** Two prominent exterior brick chimneys anchor the north and south ends of the silhouette: (a) **North red-brick chimney** (`X = -329.0, Y = 416.2, Z = +12.02 m` w/ limestone band & 2 metal flue shrouds), and (b) **South buff-brick chimney** (`X = -319.35, Y = 376.55, Z = +12.77 m` w/ limestone cap), plus **4 metal ridge vents** along `Mass D`'s `+11.12 m` spine (`while omitting the demolished 1917 central chimney`).

7. **`D07` — Missing Two-Epoch Brick Color Contrast (`1917 Brazil Tapestry Brick` vs `Post-1951 Buff-Brown Brick`) & Barrel-Tile Relief (`EV5`, `S01`, `S02`):**
   - **Current Asset:** Uses a single uniform flat-colored `BrickWall` shader (`(0.32, 0.14, 0.10)`) across the entire building and smooth flat polygons for `ClayTileRoof`.
   - **Real Building:** Clear daylight (`S02`, `S05`) and winter drone (`S01`) views show an unmistakable material boundary at `Y = 391.80 m` (`v06–v07`): the 1917 house (`Mass A/B/C`) is dark variegated plum/red-brown Brazil tapestry brick (`M1–M3`), whereas `Mass D` (`e07–e15` + South Chimney) is **lighter, warmer buff-tan/ochre-brown brick (`M4`, `#D6B79A`)**; and the roof is deeply ribbed terra-cotta barrel clay tile (`M5/M6`) contrasted against the flat-ribbed dark-red standing-seam metal (`M7`) on `WD2`.

---

### P2 — Scene Organization & Immediate Site Integration

8. **`D08` — Excessive Object Fragmentation (`639` Objects) & Missing Immediate Porch/Walkout Grading (`reopen_validation.json`, `S01`):**
   - **Current Asset:** Spawns `638` separate mesh primitives (one object per sill, frame, horizontal bar, vertical bar, and stone segment) with zero front steps, zero NW basement walkout well, and zero North Patio walls.
   - **Required Fix:** Consolidate wall, roof, frame, mullion, trim, and brick-terrace geometry cleanly by material/assembly (`target <= 80–150` named objects) while adding the 6 porch risers, stepped cheek walls, NW sunken walkout well, and Walled North Patio within the asset's footprint apron.
