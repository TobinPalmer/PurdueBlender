# Independent Visual Review — R144 Wood Street Parking Garage (`PGW`, `massing_wood_street_garage_pgw_2fa056e`) — `review_r01`

- **Reviewer:** `verifier-2` (Independent Visual Reviewer #2)
- **Asset Verified:** `modular/buildings/massing_wood_street_garage_pgw_2fa056e.blend` (`1,061,127` bytes)
- **Asset SHA-256:** `ca74db47741d008da369ff6e8e814d83ff697b1eb546c4358259e530ff078d6d` (exact match)
- **Blender Version:** `5.3.1` (`--factory-startup` fresh-open verification)
- **Score:** **Exterior `9.4 / 10.0` · Interior `7.2 / 10.0` · Overall `8.3 / 10.0`**
- **Decision:** **`ACCEPTED = FALSE`** (extraordinary exterior engineering & literal `0/0/0` AABB-sweep SAT mesh purity; 5 concrete visual/craft findings `F01`–`F05` required in `revision_r02` to reach strict `10.0 / 10.0`)

---

## 1. Independent Quantitative & Technical Gate Audit (`inspection_report.json`)

Every quantitative geometric and packaging gate PASSED at literal zeroes on independent fresh-open Blender 5.3.1 verification:

| Gate | Independent Result | Status |
|---|---|---|
| Asset SHA-256 | `ca74db47741d008da369ff6e8e814d83ff697b1eb546c4358259e530ff078d6d` | PASS |
| Scene / Collection / Root | `Building_...` / sole `Asset_...` / `AssetRoot_...` identity (`0` unparented, `0` stray cams/fonts/curves/libs) | PASS |
| GIS `FID 254` Bounds | `X=[-19.3928, +19.4189]`, `Y=[-60.4469, +60.4567]`, `Z=[0.0000, +27.9500]` | PASS |
| Portable Packed RGBA | `5/5` packed RGBA (`0` unpacked, `0` `/tmp/` paths, `0` host `/Users/` paths in `packed_files`) | PASS |
| Cycles AREA Lights & Shaders | `64/64` camera/glossy/transmission invisible; `27/27` non-flat PBR (`0` Object `TexBrick`, `0` `TEX_WAVE` wood) | PASS |
| **True AABB-Sweep SAT (`49,752` tris)** | **`4 mm`: `0 / 0 / 0` · `6 mm`: `0 / 0 / 0`** | **PASS** |
| Manifold / Winding / Floating | `3,794` closed shells · `0` inverted · `0` non-manifold · `0 / 3,794` BFS floating `>18 mm` | PASS |

---

## 2. Actionable Findings (`F01`–`F05`)

### `F01` (Major — Interior `T1`/`T2`/`T3` Stairwell Guardrails, Handrail Turns & Fire Standpipes)
- **Location:** `PGW_Tower_Stairs` & `PGW_Lighting_LifeSafety` across all 3 circulation towers (`T1`, `T2`, `T3`).
- **Issue:**
  1. Vertical steel guardrail posts poke noticeably above the top sloped handrail bar (`r01_v_int_02_t1_stair_handrail_gap.png`).
  2. Stair flights carry only a single top bar on widely spaced (`~1.2 m`) posts with **zero intermediate horizontal guard bars or vertical pickets**, and lower/upper flight handrails fail to connect around the landing turns (`int_08`), leaving overhanging sticks and open drop gaps.
  3. Bright red fire standpipes stand bare in the center stair gap with zero wall brackets, hose valves, or gauges, and sloped stair undersides display stepped horizontal block seams.
- **Required Fix:** Cap posts cleanly under the continuous top handrail, join landing-turn rails continuously, add 2–3 intermediate horizontal guard rails (or `<=12 cm` vertical pickets), bracket the red fire standpipe neatly to a shaft corner wall with brass hose valves, and smooth concrete stair waist-slab soffits.

### `F02` (Major — Interior Covered Decks 1–7 Under-Lit & Dark Concrete Albedo)
- **Location:** Covered parking decks (`Decks 1–7` West & East driving aisles, crown crossovers & portals).
- **Issue:** Covered interior aisles render gloomily charcoal-black with harsh localized light puddles under widely spaced `180–260 W` AREA lights, causing the concrete floor and double-tee ceiling ribs to read like dark asphalt tunnels instead of bright weathered concrete matching `S08` (`r01_v_int_01_deck3_lighting_check.png`, `int_04`, `int_05`, `int_01`).
- **Required Fix:** Increase covered deck luminaire count and broad soft overhead AREA fill energy (`~2.5–3.5×`) along both driving aisles, crossovers, and portals, paired with glowing linear ceiling fixtures, and brighten `Mat_Deck_Concrete` & `Mat_Soffit_Concrete` albedo to match `S08` and `Deck 8`.

### `F03` (Major — Interior `Bay W01` Grant St Portal Open Stair Edge & Unmarked Solid-Blue ADA Stalls)
- **Location:** West `Bay W01` vehicular portal (`X=-19..-10, Y=+49..+57, Z=0..3`).
- **Issue:**
  1. On the left, the `T2` concrete stair drops directly next to the active vehicular entry lane with no glazed vestibule door or protective pedestrian guardrail/curb return (`r01_v_int_04_w01_ada_and_stair_open.png`, `int_03`).
  2. On the right, the 3 ADA stalls are bare solid-blue rectangles sitting right in the entry throat with zero white wheelchair ISA icons, zero cross-hatched van-accessible loading aisles, and zero upright ADA signs.
- **Required Fix:** Enclose or guard the `T2` ground stair edge along the `Bay W01` drive lane with a glazed door frame or protective pipe guardrail + yellow curb stripe; upgrade the ADA spaces with packed-texture white wheelchair ISA icons, diagonal cross-hatched access aisles, and upright `ADA ACCESSIBLE PARKING` signs cleanly clear of the turning throat.

### `F04` (Moderate — Exterior + Interior `T1`/`T2`/`T3` Frosted Ground Doors & Blank SE Exit Booth)
- **Location:** `T1`/`T2`/`T3` ground doors (`Mat_Glass_ClearLobby`) & freestanding SE exit booth (`+16.5, -60.0`).
- **Issue:**
  1. `Mat_Glass_ClearLobby` has `Roughness = 0.50` (`inspection_report.json`), making ground doors on `T3` SW, `T2` NW (`PGW1`), and `T1` Mid-West read as frosty opaque pale white slabs instead of clear dark-framed glazed doors (`S01`, `r01_v_ext_01_sw_t3_door_and_booth.png`, `ext_07`); a narrow dark vertical slit also shows beside `T3`'s West door jamb.
  2. The freestanding white SE exit booth is an un-detailed brown-glazed box with no corner mullions, sliding attendant window, access door, or visible interior (`r01_v_ext_02_se_exit_booth_close.png`).
- **Required Fix:** Lower `Mat_Glass_ClearLobby` roughness to `0.04–0.06` with proper dark-bronze door stiles/rails/hardware (`PGW1` signage at NW `T2`) and close the vertical slit at `T3`'s West jamb; articulate the SE exit booth with mullions, sliding transaction window + stainless shelf, access door, and lit interior cashier desk/monitor/stool.

### `F05` (Moderate — Interior `T2` Elevator Lobbies & South Portal Ticket Kiosks)
- **Location:** `T2` NW elevator lobbies (`Levels 1–8`) & South `ENTER`/`EXIT` ticket kiosks.
- **Issue:**
  1. The `T2` elevator hall call station is a blank grey box with no UP/DOWN illuminated buttons or fire-service keyhole, overhead lanterns are featureless glowing white rectangles, and the raised lobby curb lacks a safety nosing (`r01_v_int_03_t2_elevator_lobby_close.png`, `int_06`).
  2. South `ENTER`/`EXIT` ticket kiosks display plain blank glowing white squares without screen graphics, card tap pads, or ticket slots (`int_01`, `int_02`).
- **Required Fix:** Detail the stainless hall call plate with illuminated UP/DOWN buttons + key switch, add framed directional arrows/floor indicators to overhead elevator lanterns, add a safety-yellow beveled curb edge, and apply a crisp packed kiosk faceplate graphic to South `ENTER`/`EXIT` kiosks.

---

## 3. Scoring Breakdown

### Exterior — `9.4 / 10.0`
- **Windows, glazing & openings:** `2.7 / 3.0` (`-0.3` `F04`)
- **Signature architectural features:** `2.3 / 2.5` (`-0.2` `F04`)
- **Proportions, roof & silhouette:** `2.0 / 2.0`
- **Materials, color & depth:** `1.4 / 1.5` (`-0.1` `F04`)
- **Whole-building consistency:** `1.0 / 1.0`

### Interior — `7.2 / 10.0`
- **Architectural layout, circulation & floorplan fidelity:** `1.6 / 2.0` (`-0.4` `F03`)
- **Furnishings, fixtures & equipment realism:** `1.5 / 2.5` (`-1.0` `F01`/`F03`/`F05`)
- **Materials, lighting, trim & signage:** `1.2 / 2.0` (`-0.8` `F02`)
- **Zero clipping, floating & geometry integrity:** `1.7 / 2.0` (`-0.3` `F01`)
- **Cutaway & room-by-room visual polish:** `1.2 / 1.5` (`-0.3` `F01`–`F05`)
