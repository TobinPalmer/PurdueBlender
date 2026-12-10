# Independent Visual & Forensic Review (`review_r01`) — R146 Herrick Laboratories / Herrick Acoustics (`massing_herrick_laboratories_2138103`)

- **Reviewer:** `verifier-2` (Independent Gemini Reviewer)
- **Asset Audited:** `modular/buildings/massing_herrick_laboratories_2138103.blend` (`7,221,359` bytes)
- **Verified SHA-256:** `ef1f4cf4e95cc1f17bf4be76eec61ed89f641c8f590983e9af7f4651b50fe2e2`
- **Blender Version:** `5.3.1` (`--factory-startup` fresh-open)
- **Verdict:** **REVISE (`accepted: false`)** — **Exterior `8.60 / 10.0`** · **Interior `6.00 / 10.0`** · **Overall `7.30 / 10.0`** (Acceptance threshold: `10.0 / 10.0` on BOTH exterior and interior with zero remaining material discrepancies and all gates passing)

---

## 1. Executive Summary

`revision_r01` represents a dramatic structural leap over the legacy `r2` baseline (`D01`–`D08`): the 1919 T-shaped cruciform gambrel barn orientation, bell-cast cupola spire, 6-pier (`1-1---1-1---1-1`) cast-stone portico, open-air 3-bay courtyard colonnades, 1957 wing window schedules (including East Wing Bay 1 brick infill and parapet duct crossover), sloped EPDM skylight wings (`Mass B1/B2`), windowless 2-story South Reverberation Block (`Mass C`), and technical mesh/shader hygiene (`0` SAT 4/6 mm, `0` non-manifold, `0` inverted shells, `0` BFS floating, `28/28` portable packed RGBA, `22/22` ray-invisible AREA lights) are all cleanly established.

However, independent fresh-open inspection of all **14 primary sources (`S01`–`S14`)**, all **28 `revision_r01` builder renders**, our **independent raycast/geometry forensic audit (`inspection_report.json`)**, and **6 targeted Cycles verification probes (`renders/probe_01`–`probe_06`)** identified **10 concrete defects (`F01`–`F10`)**—including **1 critical unsealed roof-wall sky gap** inside Floor 2 Hay-Loft (`probe_02`), key North hero facade misses (`probe_01`), doorless restrooms and rooms building-wide (`probe_03`), primitive Lego-box shop/lab equipment & missing shop lights (`probe_04`), mid-air terminating pipes (`probe_05`), and a board-formed plank floor & flat hardwareless vault door in the Reverberation Chamber (`probe_06`).

---

## 2. Independent Fresh-Open Forensic Gates (`inspection_report.json`)

| Gate | Measured Result | Status |
| --- | --- | --- |
| Fresh-open Blender 5.3.1 & SHA-256 | `ef1f4cf4e95cc1f17bf4be76eec61ed89f641c8f590983e9af7f4651b50fe2e2` | PASS |
| Scene / Collection / Root Identity | `Building_...` / sole `Asset_...` / `AssetRoot` `(0,0,0)` scale `(1,1,1)` | PASS |
| World Bounds (`Z >= 0.000 m`) | `X=[-651.825, -573.230]`, `Y=[-536.265, -452.470]`, `Z=[0.000, 14.550]` | PASS |
| Stray Cams / Fonts / Curves / Unparented | `0 / 0 / 0 / 0` (`8` meshes, `22` lights, `41,237` polys) | PASS |
| Visible AREA Lights (`cam/glossy/trans`) | `0 / 22` | PASS |
| Portable Packed RGBA Images | `28/28` packed, `0` `/Users/` or `/tmp/` in `filepath` or `packed_files` | PASS |
| Shader Hygiene (Flat 2-Node / `TEX_WAVE` Wood / Obj `TexBrick`) | `0 / 0 / 0` (`72` multi-node PBR shaders) | PASS |
| Topology (Non-Manifold / Smooth `>65°` / Inverted Shells) | `0 / 0 / 0` | PASS |
| AABB-Sweep Exact 2D-Clipped Coplanar SAT (`4 mm` / `6 mm`) | `0 / 0` | PASS |
| Component-Graph BFS Floating (`>18 mm` from `Z <= 0.12 m`) | `0 / 4,731` islands | PASS |
| **Direct Interior-to-Sky Leak Raycast** | **FAIL — `5` direct sky rays (`f2_hayloft_lounge_east_gap: 4`, `f2_hayloft_lounge_center: 1`)** | **FAIL (`F01`)** |
| **East Vestibule (`V24..V27`) Connectivity** | **FAIL — sealed blind box (`west_to_wing = 0.40 m`, no exterior/interior door)** | **FAIL (`F04`)** |

---

## 3. Scoring Breakdown

### Exterior Rubric (`8.60 / 10.0`)
- **Windows, Doors & Openings (`2.45 / 3.0`):** Strong 1957 ribbon bay fidelity, East Bay 1 infill, portico storefront, dormers, skylights, and windowless `Mass C`. Deducted for flat rectangular North hay-hood window lacking segmental arch & radial brick soldier arch (`F02`), single horizontal `2×2` flanking barn windows instead of paired tall vertical windows (`F02`), flat-lintel 1919 gable/SW openings (`F02`), and missing East Vestibule exterior door (`F04`).
- **Signature Architecture & Entrances (`2.05 / 2.5`):** Strong T-barn massing, cupola, 6-pier portico, colonnades, penthouse/RTUs, and parapet duct. Deducted for blocky 8-bit voxel `HERRICK LABORATORIES` lettering (`F03`), smooth plastic green capsule shrubs in all 4 planters (`F03`), and missing hay-hood radial brick arch (`F02`).
- **Proportions, Roof & Silhouette (`1.85 / 2.0`):** Excellent LiDAR-matched massing across all 7 sub-masses. Deducted for the unsealed North hay-hood/gambrel roof-wall gap breaching the building envelope (`F01`).
- **Materials, Color & Depth (`1.35 / 1.5`):** Clean multi-node PBR shaders and roof material separation; deducted because `brick_1919` renders overly pale/washed-out pink-salmon in direct sun (`probe_01`, `ext_07`–`ext_09`) vs deep weathered red-brown brick in `S04`/`S05A`/`S06` (`F03`).
- **Whole-Building Consistency (`0.90 / 1.0`):** All mesh/contract gates pass at literal zero; deducted for the unsealed sky gap (`F01`) and sealed blind East Vestibule (`F04`).

### Interior Rubric (`6.00 / 10.0`)
- **Architectural Layout, Circulation & Floorplan Fidelity (`1.65 / 2.5`):** Coherent two-story BEP-aligned program, but heavily penalized for doorless raw drywall cutouts throughout the building—including both ADA Restrooms (`F04`), a barren `32 m` F1 Central Barn Corridor (`F05`), sealed blind East Vestibule (`F04`), and open-top freestanding F2 office cubicles (`F05`).
- **Furnishings, Fixtures & Equipment Realism (`1.35 / 2.5`):** Cool anechoic wedges, psychrometric chambers, bar joists, and feature stair; heavily penalized for 2–3 box Lego mill/lathe and solid red cube chests (`F06`), bare cylinder chillers (`F06`), rounded 6-face orange cube "dodecahedron" & flat hardwareless vault door (`F07`), sparse bare lab tables, empty control-room bench w/ 3 duplicated screens, hoistless gantry (`F08`), and blocky/incomplete restroom fixtures (`F09`).
- **Materials, Lighting, Trim & Signage (`1.25 / 2.0`):** Clean AREA lights, reception crest, subway tile & CMU; penalized for board-formed formwork planks on the Reverb Chamber floor (`F07`), zero ceiling light fixtures in SW Machine Shop & SE Chiller Lab (`F06`), oversized pixelated square-confetti terrazzo, blotchy conference table + raw corner brick strip in `int_03`, wood-plank crates, and cartoonish barn posters (`F10`).
- **Geometry Integrity (`0.80 / 1.5`):** Clean SAT/BFS/manifold metrics, but failed by the wide open sky gap in F2 Hay-Loft (`F01`), mid-air red/blue pipe termination passing through West Wing bar joists (`F08`), and razor-edged unframed skylight ceiling cutouts (`F06`).
- **Cutaway & Room-by-Room Visual Polish (`0.95 / 1.5`):** Crisp cutaways expose large vacant floor zones (`Mass A2` hall, sparse labs, sparse South F2 loft) and unfinished F2 grad office corridor (`F05`).

---

## 4. Actionable Findings (`F01`–`F10`)

1. **`F01` (CRITICAL — Exterior+Interior):** **Unsealed Sky Gap at F2 Hay-Loft North Hay-Hood / Gambrel Junction** (`X≈-611.2..-609.5, Y≈-488.5..-485.0, Z≈5.5..8.5`; `probe_02`, `int_14`, `5` sky-leak rays). Seal the hay-hood valley walls, roof sheathing, vaulted wood soffit, and dormer cheeks completely watertight (`0` sky leaks).
2. **`F02` (HIGH — Exterior):** **Flat Hay-Hood Window & Single Flanking Barn Windows** (`probe_01`, `ext_02` vs `S04`, `S05A`, `S08`, `S09`). Rebuild North hay-hood window as a true **4-column segmental-arched window** with curved top rail and **radial brick soldier arch**; split both flanking barn North windows (`V10->V11`, `V14->V15`) into **paired tall vertical windows** with a wide central pier; add subtle segmental brick arch headers on 1919 West/East 2F gable & SW `V55->V56` openings (`S07`, `S11A/B`).
3. **`F03` (HIGH — Exterior):** **8-Bit Pixelated `HERRICK LABORATORIES` Letters, Smooth Capsule Shrubs & Pale Pink Brick** (`probe_01`, `ext_02`–`ext_04`, `ext_07`–`ext_09`). Replace pixel-block signage with clean extruded sans-serif aluminum letters; replace all `10` green pill-capsule shrubs with multi-cluster organic evergreen hedges; deepen `brick_1919` albedo/mortar contrast to rich weathered red-brown heritage brick.
4. **`F04` (HIGH — Exterior+Interior):** **Sealed East Vestibule (`V24..V27`) & Doorless Interior Cutouts Everywhere** (`probe_03`, `int_01`, `int_02`, `int_04`, `int_05b`, `int_10`–`int_12`, `int_15`, `ext_09`). Open East Vestibule with both exterior and interior doors; install framed wood/metal doors (hinged ajar `20°–35°` or closed w/ casings & lever hardware) on **both ADA Restrooms**, offices, conference room, hyphens, lab entries, and all 11 F2 graduate offices.
5. **`F05` (HIGH — Interior):** **Cavernous Empty `32 m` F1 Central Corridor & Open-Top F2 Office Cubicles** (`cut_01`, `cut_02`, `probe_02`, `probe_03`, `int_14`, `int_15`). Furnish F1 `Mass A2` hall (display vitrines, heritage boards, instrument cabinets, staging benches, room plaques); enclose/cap F2 graduate office partitions cleanly, add doors/placards/shelving/lamps/chairs, keep desks clear of doorways, and furnish the South F2 loft offices.
6. **`F06` (HIGH — Interior):** **Blocky Lego Shop Equipment, Bare Chillers, Unlit SW/SE Ceilings & Razor Skylight Cutouts** (`probe_04`, `int_11`, `int_12`). Detail SW knee mill, engine lathe, multi-drawer rolling red tool chests, drill press & benches; detail SE packaged chillers (compressors, valves, gauges, control panels, pumps) & calibration benches; install linear LED shop lights in both rooms; frame both skylight openings with finished drywall/trim light shafts.
7. **`F07` (HIGH — Interior):** **Reverberation Chamber Board-Formed Floor, Flat Vault Door & Rounded Cube Dodecahedron** (`probe_06`, `int_13` vs `S13B`). Apply smooth troweled sealed concrete to the floor (keeping board-formed concrete on walls/ceiling); rebuild the vault door with heavy steel frame, 3 bolted strap hinges, cam-latch levers & acoustic seal; build a true 12-face dodecahedron speaker with circular drivers on a 3-leg tripod.
8. **`F08` (HIGH — Interior):** **Mid-Air West Wing Header Pipes & Sparse Lab Instrumentation** (`probe_05`, `int_07`–`int_10`, `west_pipe_islands`). Route West Wing red/blue headers below the bar-joist bottom chords with hangers into equipment/wall drops (`0` mid-air ends or joist collisions); enrich Anechoic Control Room (3 distinct analyzer displays, keyboards, mice, audio interfaces, rack gear, headphones, chairs), Anechoic Chamber (mic capsules/tripods, detailed test rig), West Receiving/Calorimeter (gantry hoist/trolley/chain, realistic crates, test instrumentation), and Vibration Lab (shaker armatures, vibrometer tripods, carts).
9. **`F09` (MEDIUM — Interior):** **ADA Restroom Stall Headrail, Toilet Detail & Vanity Accessories** (`int_05`, `int_05b`). Add stall headrail bridging left wall pilaster to right partition; upgrade blocky box toilet to contoured bowl w/ flushometer & TP dispenser; replace straight floor drain with wall-entering chrome P-trap and add soap dispenser, paper towel/hand dryer & waste bin.
10. **`F10` (MEDIUM — Interior):** **Terrazzo Scale, Conference Table/Corner, Chair Realism & Office Art/Props** (`int_01`–`int_04`, `probe_03`). Refine chunky square-confetti terrazzo into fine natural chips; fix blotchy conference tabletop shader and finish raw brick/CMU corner strip in `int_03`; upgrade flat slab chairs to contoured ergonomic seating w/ armrests & 5-star bases; replace cartoonish 1919 barn posters with crisp archival-toned prints and add keyboards, mice, desk lamps & binders in `int_04`.
