# Independent Visual & Forensic Review (`review_r01`) — R218 Phi Kappa Psi / Indiana Delta (`phi_kappa_psi_fid856`)

- **Reviewer:** `verifier-2` (Independent Gemini Reviewer)
- **Asset Audited:** `modular/buildings/phi_kappa_psi_fid856.blend` (`2,054,731` bytes)
- **Verified SHA-256:** `373e290f542a2e0772938f5c6ebed2fbf38b0c49e7b3d48f5825075ac6dec60a`
- **Blender Version:** `5.3.1` (`--factory-startup` fresh-open)
- **Verdict:** **REVISE (`accepted: false`)** — **Exterior `8.20 / 10.0`** · **Interior `5.50 / 10.0`** · **Overall `6.85 / 10.0`** (Acceptance threshold: `10.0 / 10.0` on BOTH exterior and interior with zero remaining defects and all gates passing)

---

## 1. Executive Summary

`revision_r01` fixes the critical **180° Tower Drive orientation error** from the first-pass model and establishes a strong Georgian / Greek Revival architectural envelope (`ext_01`–`08`), exact 12-vertex `FID 856` footprint & `placement_origin_xy_m`, clean `Z >= 0.000` grounding, upright 2× RGBA `PHI KAPPA PSI` Foyer floor crest mosaic (`int_01`), and signature 12-segment segmental Formal Lounge archway (`int_02`), along with clean topology/floating/sky-leak hygiene (`0/5,351` exact BVH BFS floating, `0` non-manifold, `0` inverted shells, `0` sky leaks, `0` mirrored image UVs, `3/3` portable packed RGBA, `0/26` visible AREA lights).

However, inspecting all **10 primary photographic/aerial sources (`photo_1`–`photo_8`, `esri_aerial_1307_tower.jpg`)**, all **19 `revision_r01` renders**, our independent polygon-level SAT audit (`4` overlaps at `4 mm`, `8` at `6 mm`), and **6 independent Cycles verification probes** (explicitly probing unrendered rooms such as the **LL Commercial Kitchen**, **2F Communal Bathroom stall/shower side**, **3F Residential Floor**, and **1F Formal Lounge reverse angle**) exposed **8 concrete defects (`R01-F01`–`R01-F08`)** requiring resolution in `revision_r02`.

---

## 2. Independent Fresh-Open Forensic Gates (`inspection_report.json`)

| Gate | Measured Result | Status |
| --- | --- | --- |
| Fresh-open Blender 5.3.1 & SHA-256 | `373e290f542a2e0772938f5c6ebed2fbf38b0c49e7b3d48f5825075ac6dec60a` | PASS |
| Scene / Collection / Root Identity & Origin Props | `Building_...` / sole `Asset_...` / `AssetRoot` `(0,0,0)` + `placement_origin_xy_m` | PASS |
| Local Bounds (`Z >= 0.000 m`) | `X=[-19.3718, 18.5444]`, `Y=[-15.3803, 15.9019]`, `Z=[0.0000, 17.6900]` | PASS |
| Stray Cams / Fonts / Curves / Massing / Unparented | `0 / 0 / 0 / 0 / 0` (`7` meshes, `26` lights, `41,425` polys) | PASS |
| Visible AREA Lights (`cam/glossy/trans`) | `0 / 26` | PASS |
| Portable Packed RGBA Images | `3/3` packed, `0` `/Users/` or `/tmp/` in `filepath` or `packed_files` | PASS |
| Shader Hygiene (Flat 2-Node / `TEX_WAVE` Wood / Obj `TexBrick`) | `0 / 0 / 0` (`51` multi-node PBR shaders) | PASS |
| Topology (Non-Manifold / Smooth `>65°` / Inverted / Mirrored UVs) | `0 / 0 / 0 / 0` | PASS |
| Exact Surface-to-Surface BVH BFS Floating (`>18 mm` / `>25 mm`) | `0 / 5,351` (`18 mm`) · `0 / 5,351` (`25 mm`) | PASS |
| Direct Interior-to-Sky Leak Raycast (13 zones × 121 rays) | `0` | PASS |
| **True Polygon AABB-Sweep 2D-Clipped SAT (`4 mm` / `6 mm`)** | **FAIL — `4` (`4 mm`) / `8` (`6 mm`)** (up to `114.3 cm²` on foliage + stair carpet) | **FAIL (`R01-F08`)** |

---

## 3. Actionable Findings (`R01-F01`–`R01-F08`)

1. **`R01-F01` [CRITICAL — Interior]: Exposed Exterior Red Brick & Raw CMU Indoors (`probe_04`, `probe_02`, `probe_03`)**
   - The ENTIRE South wall of the 2F Communal Bathroom is raw unfinished exterior red brick with a raw brick/CMU window cavity (`probe_04`); a vertical strip of raw exterior red brick is exposed inside the 1F Formal Lounge SE corner (`probe_02`); a raw dark CMU block strip is exposed inside the LL Commercial Kitchen (`probe_03`).
   - **Fix:** Line all 2F/3F bathroom exterior walls & window reveals cleanly with drywall + glossy subway tile wainscot, conceal the 1F Formal Lounge SE corner brick strip behind continuous drywall & baseboard, and wrap the LL Commercial Kitchen interior walls cleanly in sanitary tile/FRP/drywall (`0` exposed exterior masonry indoors).

2. **`R01-F02` [CRITICAL — Interior]: Solid Blank Silver Metal Cube "Commercial Kitchen" (`probe_03`)**
   - Unrendered in `revision_r01`; our independent probe `probe_03` shows a giant closed solid silver coffin block ("prep island"), two completely blank silver cubes ("fridges"), and a blank silver cube ("range") with zero legs, shelves, cabinet doors, handles, oven controls, grates, or commercial sink.
   - **Fix:** Rebuild with articulated commercial stainless kitchen equipment: open-leg prep island w/ lower shelf & prep props, 6-burner range w/ grates/oven doors/pulls/red knobs under a baffled hood, double-door stainless reach-in fridges w/ seams/handles/top grilles, carved hollow double-basin scullery sink w/ pre-rinse sprayer, wall racks, and dish pass-through.

3. **`R01-F03` [HIGH — Exterior]: Oversized `2.4 m` Prison-Grid SE Rear Fence, Sharp Crystal Foliage, Front Entry Railings & Portico Lantern (`probe_01`, `ext_01`–`07`, `int_01`–`02`)**
   - SE rear black fence is a giant `2.4 m` vertical wire grid cage instead of a `~1.1 m` black wrought-iron picket railing on a stepped curb (`photo_3`/`4`/`7`); ALL exterior conifers, foundation shrubs, and indoor ficus trees are jagged flat-faceted low-poly icosahedron crystals (causing `6` of the `8` SAT overlaps); front entry steps have bare 2-pin handrails and unguarded CMU cheek walls (`ext_01`, `ext_03`); hanging portico lantern is a solid black cup (`ext_02`); over-door `ΦΚΨ` crowds door trim.
   - **Fix:** Rebuild SE rear railing as a `~1.1 m` black wrought-iron picket railing on stepped curb; replace ALL crystal shrubs/conifers/ficus trees with smooth multi-lobed organic foliage/tiered conifers (`>=7 mm` clearance -> `0` SAT); add picket stair guardrails along front entry steps & cheek walls; detail portico lantern w/ glazed panels & warm bulb and lift over-door `ΦΚΨ` `~0.08 m`.

4. **`R01-F04` [HIGH — Interior]: Ultra-Primitive Cardboard L-Slab Chairs, Flat Salmon Rug, Lego-Block Beds & Bare Green Slab Billiard Table (`probe_02`, `int_02`–`09`, `probe_06`)**
   - Every chair across all 4 levels is 2 flat right-angle slabs on 4 sticks; Formal Lounge sofa is boxy on a flat bright salmon-pink untextured rug; 2F/3F member suites (`int_09`) have monolithic Lego-block beds (brick pillow, flat blue sheet) and zero dressers/closets/art/blinds; LL billiard table (`int_07`) is a bare flat green slab on 4 dining legs.
   - **Fix:** Upgrade chairs to contoured/cushioned dining, leather lounge (w/ armrests matching `photo_5`), and ergonomic study chairs; replace flat salmon rug with a rich patterned deep crimson woven rug; soften Formal Lounge sofa w/ rolled arms & tufted cushions; furnish 2F/3F bedrooms w/ contoured pillows/draped bedding, wood dressers w/ pulls, closet doors, wall posters, desk monitors/keyboards & window blinds; detail LL billiard table w/ pockets, balls/rack, wall cue rack & overhead billiard pendant.

5. **`R01-F05` [HIGH — Interior]: Doorless Communal Toilet Stalls, Missing Subway Tile Wet-Walls, Blurry Unframed Mirrors & Solid Cube Waste Bin (`probe_04`, `probe_06`, `int_05`, `int_10`)**
   - 2F & 3F communal toilet stalls have NO doors (exposing open toilets straight into the 3F corridor in `probe_06`) and lack flushometers, TP dispensers & grab bars; all restrooms have bare white drywall behind sinks/mirrors, blurry unframed mirror slabs, zero paper towel/hand dryers, and a solid closed grey concrete cube "waste bin" in 1F ADA bath.
   - **Fix:** Add hinged stall doors w/ hardware, chrome Sloan flushometers, TP dispensers & stainless ADA grab bars; add glossy 3×6 subway tile wet-wall wainscot behind vanities & stalls, crisp framed mirrors (`Roughness<=0.02`) w/ overhead vanity sconces, soap & stainless paper towel dispensers, and hollow open-top waste bins.

6. **`R01-F06` [HIGH — Interior]: 2F Oval Window Black Hairline Cutout Slits, Lounge Vertical Seam & Corner-Jammed Windows (`probe_05`, `int_02`, `int_08`, `int_09`)**
   - 4 sharp dark hairline slits frame a square wall patch around the 2F Oval Window (`probe_05`); a vertical floor-to-ceiling recessed slot cuts the 1F Formal Lounge wall (`int_02`); 2F bedroom/gallery corner windows jam flush into perpendicular walls with hairline head gaps and zero casings (`int_09`, `probe_05`).
   - **Fix:** Seal the 2F Oval Window plaster surround seamlessly w/ wide circular casing (`0` dark patch slits); close the 1F Lounge vertical slot seam; add full interior white wood window casings & sills and offset partitions clear of corner window jambs.

7. **`R01-F07` [MEDIUM — Interior]: Disconnected Stair Handrails, Open Stair Underside, Missing Baseboards/Wainscoting & Empty 1F Rear Hall (`int_01`, `probe_05`, `int_06`–`08`, `int_11`, `probe_06`)**
   - Short floating wall handrail stubs on 1F & 2F lower stair steps fail to turn the corner; Grand Staircase underside is open instead of enclosed drywall (`photo_6`); baseboards & crown molding are missing across 2F/3F galleries/corridors/bedrooms & LL dining/rec; LL Dining Hall lacks wood wainscoting & buffet; 1F Rear SE Hall (`int_11`) is a large empty bare tile room.
   - **Fix:** Connect wall handrails continuously around stair corners and enclose stair soffits w/ drywall; run continuous dark-oak baseboards (and crown molding on 1F/2F galleries) everywhere; add wood wainscoting, buffet counter & wall art to LL Dining Hall; furnish 1F Rear SE Hall w/ console, runner rug, mirror/art & accent chairs.

8. **`R01-F08` [MEDIUM — Exterior+Interior]: `4` SAT Overlaps at `<=4 mm` / `8` at `<=6 mm` (`inspection_report.json`)**
   - `6` overlapping foliage clusters (`1.25–5.60 mm`, up to `114.3 cm²` in `PKP_Portico_And_Site` & `PKP_Interior_Furniture`) + `2` stair carpet-vs-oak overlaps (`6.00 mm` at `Z=3.33` & `6.55` in `PKP_Interior_Stairs`).
   - **Fix:** Offset stair carpet `+2 mm` and keep foliage shells separated `>=7 mm` -> literal `0 / 0` SAT at `4 mm` & `6 mm`.
