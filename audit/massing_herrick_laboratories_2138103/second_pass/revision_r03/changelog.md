# R146 Herrick Laboratories (`massing_herrick_laboratories_2138103`) — `revision_r03` Changelog

- **Verified Asset:** `modular/buildings/massing_herrick_laboratories_2138103.blend`
- **Verified SHA-256:** `db26d9121879ab376ae048d0f67ae6ad7e386fb7f20c36e0615492db0a0bca09`
- **Coordinate Contract:** Preserved `Building_massing_herrick_laboratories_2138103` / sole `Asset_massing_herrick_laboratories_2138103` / identity `AssetRoot_massing_herrick_laboratories_2138103` at `(0,0,0)` scale `(1,1,1)`, exact FID 246 world bounds `X=[-651.825, -573.230]`, `Y=[-536.265, -452.470]`, `Z=[0.000, 14.550]`.
- **Fresh-Open Forensic Audit (`audit_report.json`):** `8` semantic meshes (`63,399` polys), `28/28` ray-invisible AREA lights, `80` non-flat multi-node PBR materials, `30/30` portable packed RGBA `//textures/...` images (`0` unpacked, `0` host paths), **`4 mm SAT = 0`**, **`6 mm SAT = 0`**, **`EXACT Surface-to-Surface BVH BFS Floating (>18 mm & >25 mm) = 0 / 6,836 islands`** (down from `23 / 15`!), **`Non-manifold = 0`**, **`Smooth >65° = 0`**, **`Inverted Shells = 0`**, **`Direct Sky Leaks (64-ray × 8 probes) = 0`**, **`East Vestibule west_to_wing = 20.08 m` (wide open)**, **`stale_renders = 0 / 31`**.

---

## Resolution of BOTH Remaining `review_r02` Findings (`R02-F01` & `R02-F02`)

| Finding | Severity | Resolution in `revision_r03` | Verified In |
|---|---|---|---|
| **`R02-F01`** | MED (Ext) | **Rooted Sculpted Multi-Lobed Evergreen Boxwood Hedges (Portico & NE/NW Colonnades):** Replaced all hovering 12-vertex flat-faceted shrub icosahedrons with single watertight sculpted C∞ multi-lobed evergreen boxwood hedge shells deeply embedded `-12 mm` into each planter mulch bed, smooth-shaded across the organic canopy with multi-tone foliage shading (`shrub_dark`, `shrub_green`, `shrub_olive`) and zero smooth edges `>65°`. Eliminated all 15 hovering shrub islands (`EXACT surface-to-surface BVH BFS floating = 0 / 6,836` at both `18 mm` and `25 mm`) with `0 / 0` SAT (`4 mm` & `6 mm`). | `ext_01_north_courtyard_hero.png`, `ext_02_portico_hayhood_cupola.png`, `ext_02b_portico_arch_letters_closeup.png`, `ext_03_ne_courtyard_colonnade_east.png`, `ext_04_nw_courtyard_colonnade_west.png`, `audit_report.json` |
| **`R02-F02`** | LOW (Int) | **Bearing F2 Gambrel Heavy-Timber Trusses into Ridge Soffit & Rafters:** Extended all F2 Mass A1 & South Stem Mass A2 heavy-timber king posts up to `Z_RIDGE - 0.18` (`Z = 10.30 m`, bearing cleanly `+8 cm` into the inner ridge soffit while staying `18 cm` below exterior shingles) and widened all 5 South Stem collar beams to `A2_KNUCKLE_W + 0.06 .. A2_KNUCKLE_E - 0.06` bearing cleanly into the sloped gambrel roof rafters. Eliminated all 8 floating South Stem truss islands (`EXACT surface-to-surface BVH BFS floating = 0 / 6,836` at both `18 mm` and `25 mm`, `0` roof poke-through, `0 / 0` SAT). | `int_14_f2_hayloft_lounge_stair.png`, `int_14b_f2_hayhood_seal_probe.png`, `audit_report.json` |
