# Independent Visual & Forensic Review (`review_r02`) — R146 Herrick Laboratories / Herrick Acoustics (`massing_herrick_laboratories_2138103`)

- **Reviewer:** `verifier-2` (Independent Gemini Reviewer)
- **Asset Audited:** `modular/buildings/massing_herrick_laboratories_2138103.blend` (`8,646,484` bytes)
- **Verified SHA-256:** `db3a106885aaa49e8571b672e03d446fcd346590e86a2be0e4361769259184f3`
- **Blender Version:** `5.3.1` (`--factory-startup` fresh-open)
- **Verdict:** **NEAR-PASS — 2 SURGICAL FIXES (`accepted: false`)** — **Exterior `9.90 / 10.0` (+1.30)** · **Interior `9.90 / 10.0` (+3.90)** · **Overall `9.90 / 10.0` (+2.60)**

---

## 1. Executive Summary

`revision_r02` is a **phenomenal museum-grade overhaul** that cleanly resolved **all 10 `review_r01` findings (`F01`–`F10`)**:
- **`F01` (Watertight Envelope):** 100% resolved — `probe_r02_02` and `1,573` upward/oblique rays across 13 interior rooms confirm **literal `0` direct sky leaks**.
- **`F02` (1919 Barn Arches & Flanking Windows):** 100% resolved — authentic 4-column segmental-arched North hay-hood window w/ 11-voussoir radial brick soldier arch + limestone keystone/springers, paired tall `2×3`-pane flanking North barn windows, and 7-voussoir curved segmental brick arches on 1919 E/W gable & SW openings (`probe_r02_01`, `ext_02b`, `ext_06`, `ext_09`).
- **`F03` (Signage & Brick):** Smooth vector-stroke brushed-aluminum `HERRICK LABORATORIES` lettering and deepened weathered Purdue red-brown brick both verified (`probe_r02_01`, `ext_02b`).
- **`F04`–`F10` (Doors, East Vestibule, Corridor, Capped F2 Offices, Shop/Chiller/Reverb/Control/Anechoic/Restroom/Lobby Craft):** 100% visually verified across all 31 `revision_r02` renders and all 6 independent Cycles verification probes (`probe_r02_01`–`probe_r02_06`). East Vestibule is wide open (`19.98 m` ray into East Wing, glazed South storefront in `probe_r02_05`), West Wing headers sit cleanly at `Z=4.29..4.43 m` below the `4.54 m` bar joists, and all signage/graphic UVs have `0` mirrored faces.

**ONLY 2 tiny, surgical fixes (`R02-F01` & `R02-F02`)** caught by our upgraded **exact surface-to-surface BVH BFS floating audit (`18 mm` & `25 mm`)** and close-up `probe_r02_01` separate R146 from a spotless **10.0 / 10.0 Ext + 10.0 / 10.0 Int** pass on `revision_r03`!

---

## 2. Independent Fresh-Open Forensic Gates (`inspection_report.json`)

| Gate | Measured Result | Status |
| --- | --- | --- |
| Fresh-open Blender 5.3.1 & SHA-256 | `db3a106885aaa49e8571b672e03d446fcd346590e86a2be0e4361769259184f3` | PASS |
| Scene / Collection / Root Identity | `Building_...` / sole `Asset_...` / `AssetRoot` `(0,0,0)` scale `(1,1,1)` | PASS |
| World Bounds (`Z >= 0.000 m`) | `X=[-651.825, -573.230]`, `Y=[-536.265, -452.470]`, `Z=[0.000, 14.550]` | PASS |
| Stray Cams / Fonts / Curves / Unparented | `0 / 0 / 0 / 0` (`8` meshes, `28` lights, `64,515` polys) | PASS |
| Visible AREA Lights (`cam/glossy/trans`) | `0 / 28` | PASS |
| Portable Packed RGBA Images | `30/30` packed, `0` `/Users/` or `/tmp/` in `filepath` or `packed_files` | PASS |
| Shader Hygiene (Flat 2-Node / `TEX_WAVE` Wood / Obj `TexBrick`) | `0 / 0 / 0` (`80` multi-node PBR shaders) | PASS |
| Topology (Non-Manifold / Smooth `>65°` / Inverted Shells) | `0 / 0 / 0` | PASS |
| AABB-Sweep Exact 2D-Clipped Coplanar SAT (`4 mm` / `6 mm`) | `0 / 0` | PASS |
| Direct Interior-to-Sky Leak Raycast (13 rooms × 121 rays) | **`0`** (`f2_hayloft_lounge_east_gap = 0`, `center = 0`, `west = 0`) | PASS |
| East Vestibule (`V24..V27`) Connectivity | **`west_to_wing = 19.98 m`**, `south_storefront = 2.02 m` (`glass_clear`) | PASS |
| AABB-Only BFS Floating (`>18 mm`) | `0 / 6,956` islands | PASS |
| **Exact Surface-to-Surface BVH BFS Floating (`>18 mm` / `>25 mm`)** | **FAIL — `23` (`>18 mm`) / `15` (`>25 mm`)** (`15` East Portico shrubs + `8` F2 South truss members) | **FAIL (`R02-F01`/`R02-F02`)** |

---

## 3. Remaining Surgical Findings (`R02-F01` & `R02-F02`)

1. **`R02-F01` (MEDIUM — Exterior):** **15 Hovering & Faceted East Portico Shrub Icosahedrons (`HERL_1919_Barn_Exterior` #243–257, `X=[-612.85, -610.75], Y=[-483.38, -482.65], Z=[0.864, 1.325]`)**
   - **Evidence:** `probe_r02_01_portico_hayhood_arch_letters.png` (bottom center-right planter shows visible hover gap & jagged 12-vertex flat-faceted green rock shapes) and exact surface-to-surface BVH BFS (`34.3–155.9 mm` above `HERL_1919_Barn_Exterior#242['mulch']`).
   - **Required Fix:** Seat every portico & colonnade shrub cluster solidly (`-0.08..-0.12 m`) into the mulch bed so exact surface-to-surface BVH BFS hits `0` at both `18 mm` and `25 mm`, and upgrade the foliage clusters to smooth/subdiv-2 organic boxwood mounds (zero sharp 12-vert rock facets; keep `smooth_gt65=0` and `SAT=0`).

2. **`R02-F02` (LOW — Interior):** **4 F2 South Stem Heavy-Timber Trusses Floating `22.5 mm` Below Ridge Soffit (`HERL_Interior_Structure` #493–500 at `Y = -521.0, -516.5, -512.0, -507.5`, `Z = [8.45, 10.20]`)**
   - **Evidence:** Exact surface-to-surface BVH BFS (`nearest_mm = 22.5 mm` from the 4 king posts to the gambrel ridge soffit; `149.9 mm` from the 4 collar beams to the sloped roof rafters).
   - **Required Fix:** Extend the 4 South Stem king posts `+0.05 m` up into the ridge soffit (`Z ≈ 10.25 m`) and widen the 4 collar beams `±0.18 m` in X to bear cleanly into the sloped gambrel roof rafters (`0` SAT, `0` exact surface-to-surface BVH BFS floating at `18 mm` and `25 mm`).
