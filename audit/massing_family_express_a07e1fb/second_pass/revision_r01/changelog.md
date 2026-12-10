# R228 Family Express #33 (`massing_family_express_a07e1fb`) — Second Pass `revision_r01` Changelog

- **Address:** 1812 Northwestern Avenue, West Lafayette, IN 47906 (Tippecanoe County Parcel `79-07-18-108-005.000-026`, OSM Store `way/374563309` [`380.32 m²`], OSM Fuel Canopy `way/860268807` [`46.13 m × 7.72 m`])
- **Asset File:** `modular/buildings/massing_family_express_a07e1fb.blend`
- **Verified SHA-256:** `dc7793d70e920b0804389dcc0a0df39a3c16d5915107cd3dbc6aa6c8eb62e2b5` (`2,350,024` bytes)
- **World-Space Contract:** `Scene = Building_massing_family_express_a07e1fb`, sole `Collection = Asset_massing_family_express_a07e1fb`, identity `AssetRoot_massing_family_express_a07e1fb` at `(0, 0, 0)`, bounds `X = [-610.1791, -551.7617]`, `Y = [1969.1050, 2020.6622]`, `Z = [0.0000, 7.2400]`
- **Composition:** `31` objects (`8` watertight semantic meshes [`52,536` verts / `34,942` polys / `92,868` tris / `3,051` closed shells], `22/22` ray-invisible AREA lights, `1` root), `49` multi-node PBR materials, `11/11` portable packed RGBA textures (`//textures/fexp_*.png`).

---

## Discrepancy Checklist (`D01`–`D08`) Complete Resolution

| ID | Primary Source(s) | Resolution in `revision_r01` |
|---|---|---|
| `D01` | `S01`–`S09` | Replaced first-pass boxy store shell and generic massing canopy with exact 9-vertex OSM `way/374563309` stepped russet-brick store + exact `46.13 m × 7.72 m` OSM `way/860268807` 6-bay inline brushed-silver fuel canopy (`u = -30.10..-22.38, v = -9.77..+36.36`). |
| `D02` | `S02`, `S04`, `S09` | Built stepped brown-charcoal shingle hipped mansard roof (`Z = 4.15..6.35 m`) with explicit right-handed eave-horizontal shingle UV projection on all 8 slopes + recessed white TPO roof well (`Z = 6.22 m`) screened by stepped white mechanical parapet (`Z = 6.95 m`) with tan metal coping and populated with 6 rooftop HVAC RTUs + 3 mushroom exhaust fans (`ext_07`, `ext_08`). |
| `D03` | `S09` | Modeled signature golden-yellow horizontal frieze band (`Z = 3.55..3.95 m`), overhanging white aluminum box cornice (`Z = 3.95..4.15 m`), 4 white corner downspouts, unobstructed illuminated `"FAMILY EXPRESS"` storefront roof emblem on twin steel piers, `"MILK $2.99"` cyan poster on SW brick wing, `"CRAVIN'S SQUARE DONUTS"` magenta poster on NW wing, single high frosted SSE restroom window, 11 white steel sidewalk bollards, and 4 deep-burgundy outdoor patio cafe umbrellas (`ext_01`, `ext_02`, `ext_04`, `ext_05`). |
| `D04` | `S09`, `S08` | Modeled rounded-corner brushed-silver fuel canopy with 5 horizontal cyan speed stripes on both long fascias, bold 3D magenta-and-cyan `"FAMILY EXPRESS"` emblems at both SSE & NNW end-caps, 12 recessed LED canopy downlights centered over bays, 14 glossy black cylindrical columns (7 pairs), 6 double-sided black-and-gold **Purdue Boilermakers** column flags on clean horizontal steel crossbar arms, and 6 detailed dual-sided dispensers (87/89/93 octane backlit displays, hoses/holsters, cyan headers, concrete stadium islands, black trash/squeegee valets) (`ext_01`, `ext_03`). |
| `D05` | `S09`, `interior_layout.md` | Built full walkable 8-zone Family Express / Cravin's Market retail interior with crystal-clear Cycles Architectural Glass (`Mat_Glass_ClearVision`), porcelain tile grid floor, `2×4` ACT ceiling grid, flush LED troffers, and balanced `85–125 W` camera-invisible AREA lights (`int_01`–`int_11`, `int_cut_01`). |
| `D06` | `interior_layout.md` | Furnished Checkout & `"CRAVIN'S TO ORDER"` touchscreen kiosk (`int_01`), Cravin's Market Square Donuts Bakery Case (3 tiers of glazed/chocolate/pink square donuts) + open-front glass pizza warmer + roller grill (`int_02`), Java Wave Gourmet Coffee / 3-barrel Squeeze Freeze / 6-head soda fountain bar w/ subway-tile backsplash (`int_03`), articulated Cravin's Prep Kitchen (conveyor pizza oven w/ wings/dials, exhaust hood, 3-bay hollowed sink, stainless prep table w/ cutting board & hotel pans, `int_04`), 4 stocked retail gondolas w/ mixed carton/can silhouettes (`int_05`), 12-door reach-in glass cooler wall + Walk-In Beverage Cold Vault w/ capped bottles, evaporator unit & reserve cases (`int_06`, `int_07`), SW window cafe bar/stools & bistro nook (`int_08`), and BOH Manager's Office (walnut desk, 4-cam live CCTV monitor, 5-star chair, cash safe) + Dry Storage Stockroom (`int_10`, `int_11`). |
| `D07` | `interior_layout.md` | Built recessed SE Restroom Privacy Corridor feeding separate Women's & Men's 4-wall glossy white subway-tile ADA restrooms separated by a 100% solid floor-to-ceiling wall (zero pass-through, zero sales-floor sightline, tile wainscot cleanly gapped at jambs), each outfitted with walnut vanity, granite counter, hollowed porcelain sink, framed mirror, paper towel dispenser, open-top waste bin, commercial ADA toilet w/ Sloan flushometer, stainless grab bars & TP dispenser (`int_09`, `int_cut_01`). |
| `D08` | Forensic Gates | Verified all **26 verifier-parity fresh-open forensic gates at literal zeroes** (`audit_report.json` & `metadata.json`), purged `.blend1`/`__pycache__`, and visually inspected all 20 fresh Cycles Metal GPU renders (`stale_renders = 0 / 20`). |

---

## Verifier-Parity Fresh-Open Forensic Summary (`audit_report.json`)

- **True 3D-Grid AABB-Sweep Exact 2D-Clipped SAT (`92,868` tris, `dot >= 0.994`, `>= 0.1 cm²`):**
  - `4 mm`: `diff_mesh = 0`, `cross_mat = 0`, `same_mat = 0`
  - `6 mm`: `diff_mesh = 0`, `cross_mat = 0`, `same_mat = 0`
- **Exact Symmetric Surface-to-Surface BVH BFS Floating (`3,051` closed shells):**
  - `18 mm`: `0 / 3,051` · `25 mm`: `0 / 3,051`
- **Topology, Normals, UVs, Glazing & Shader Hygiene:**
  - `non_manifold_edges = 0` · `smooth_gt65_edges = 0` · `inverted_closed_shells = 0`
  - `mirrored_uv_face_count = 0 / 375` · `blocked_glazing = 0 / 102` · `sky_leaks = 0`
  - `min_z_below_zero = 0` (`Z_min = 0.0000 m`) · `unparented_objects = 0` · `stray_cameras = 0` · `stray_curves_fonts = 0`
  - `visible_area_lights = 0 / 22` · `flat_2node_shaders = 0` · `object_coord_texbrick = 0` · `wave_wood_shaders = 0` · `frosted_clear_glass = 0`
  - `packed_images = 11` · `unpacked_images = 0` · `tmp_image_paths = 0` (checked both `img.filepath` and `img.packed_files[*].filepath`)
  - `stale_renders = 0 / 20`
