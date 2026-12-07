# PSYC second pass: discrepancy checklist

Status key: **resolved** (evidence decides), **interpretation** (reasoned choice, could be wrong), **estimate** (no direct close-up; system-consistent fill), **open** (unresolved, not modelled).

Frame and source ids match `audit/psychological_sciences/second_pass/reference_index.json`.

## D1. PSYC-V2, PEIRCE-P1 foreground and building1.jpg show Peirce Hall; PEIRCE-P1 far-left background shows PSYC: resolved
- `PSYC-V2` (2014 sign), `PEIRCE-P1` center foreground (`px 176..595`), and `building1.jpg` (`k7_001`/`w006`/`w027`) show Peirce Hall's 9-bay west brick facade; white multi-light windows are excluded from PSYC.
- Full-size `PEIRCE-P1` (`750x499`, looking due east `~88 deg`, locked by Bell Tower spire tip at `px 165`) captures PSYC at `px 0..176`: Stem West precast rows + brick F1, Main-block West brick wall, and 4th-floor West & South-over-Stem brick walls.
- Board of Trustees minutes (`BOT-1980`, 1980-11-21) confirm PSYC was constructed as "Classroom-Office-Laboratory Building" and renamed "Psychological Sciences Building" in Nov 1980 while finishing connection to Peirce Hall by 1983.

## D2. Unified 3.26 m (10 ft 8 in) precast narrow-window + blank-recessed-coffer system across ALL 3-storey precast faces: resolved
- `EVENTS-PSYC-2022` (`750x563`, 2-D fit `events_e_solve_fix_Z.json` RMS `0.42 px`), `PEIRCE-P1` (Stem W), `EARCH-2617`/`2618` (South courtyard), `EARCH-2621` (E, N, Stem E), `k7_006`/`w001`/`w004`/`k7_005` (North), and `IND-ORT-2023` prove every 3-storey precast face shares ONE modular system on a **`3.26 m` (`10'-8"`) center-to-center module**:
  - **Narrow window-panel strip (`~0.91 m` = `3'-0"`, warmer tan aggregate):** houses one narrow dark-bronze-framed window per row (`~0.68 m` outer sloped-sill recess, `~0.54 m` glass width, `~0.35 m` reveal depth).
  - **Wide spandrel-panel strip (`~2.35 m` = `7'-8"`, cooler light buff-grey aggregate):** houses a **wide (`~2.10 m`) blank recessed precast coffer** (`~0.30-0.35 m` deep with sloped sill), **not glass**.
- **Verified per-face upper-row window counts:**
  - **Main-block East (`19.86 m`, `EVENTS-PSYC-2022`, `EARCH-2621`):** **6 narrow windows/row** (`s = 2.22, 5.36, 8.64, 12.00, 15.30, 18.53 m` from SE) + 5 wide (`2.10 m`) coffers + S partial coffer (`1.35 m`) + N narrow coffer (`0.65 m`).
  - **Main-block South courtyard (`37.4 m` east of Stem E wall `x ~ -2.0` to SE `+35.36`, `EARCH-2617`, `EARCH-2618`):** **11 narrow dark windows/row** at exact `19.1 px = 3.26 m` spacing (`x_local ~ +0.2, 3.4, 6.7, 10.0, 13.2, 16.5, 19.8, 23.0, 26.3, 29.5, 32.8 m`, sub-pixel luminance `28-58` vs sunlit precast `215-235`; see `sources/EARCH-2617_south_11windows_annot.jpg`), alternating with **10 full wide (`2.10 m`) blank recessed precast coffers** + a W partial coffer + an E narrow blank coffer (`~0.85 m`, `x_px 1268..1274`, `lum 136` — coffer reveal shadow, not a window). F1 brick slots (`~0.5 x 1.3 m`) align directly on the same `3.26 m` column centers (`4` visible under `W3..W6` before Stanley Coulter's roof). *(Refutes an eye-estimate of 16-17 small windows, which came from counting vertical shadow lines inside the wide recessed coffers.)*
  - **Main-block North (`43.00 m`, `x = -11.38..31.63`, `w001`, `k7_006`, `w004`, `EARCH-2621`, `k7_005`):** **13 narrow windows/row** (`12` spacings x `3.26 m` = `39.12 m` + `~3.88 m` ends) alternating with **12 full wide (`2.10 m`) blank recessed coffers** + a **`~1.6 m` partial blank coffer at the NW end** (`w001` & `k7_006`, `W13` center `~2.4 m` east of NW corner) + a **`~0.65-0.80 m` narrow blank coffer + margin at the NE pier** (`W1` center `~1.4 m` west of NE pier `x = 31.63`, matching `k7_005`'s 13 dark bars `[x = 63..198]` flanked by partial grey end coffers in both rows, and matching the `Rn` termination on the East face; `w004` foliage hides the first two F2 bays at the NE corner).
  - **Stem West (`~17.8 m`, `PEIRCE-P1`):** **buff precast 2-row narrow-window + blank-coffer system** (`3` windows + `3` coffers visible north of `y~-18`; `5` narrow windows/row full length; overturns `r01` windowless-brick assumption).

## D3. NW corner and 4th-floor (animal facility) TWO-MATERIAL SPLIT & stepped north edge: resolved
- **Major resolution (`EARCH-2617`, `EARCH-2618`, `EARCH-2621`, `EARCH-2622`, `EARCH-2613`, `IND-ORT-2023`, `LIDAR-2018`):** Reconciles why `w001`/`PEIRCE-P1` showed brick on F4 West while `k7_005` cartoon and `EVENTS-PSYC-2022` showed light grey/buff precast on F4 East! F4 (`z_deck = 17.0 m`) consists of **two distinct volumes & materials**:
  1. **West Brick Bar (`x ~ -13.3..-3.5, y ~ -8.0..20.8`, coping `17.6-17.9 m`):** **FULL RED-BROWN BRICK** on all exposed walls (West flush with main-block W at NW corner — no 13.3 m recessed pier; North `x = -13.3..-3.5` at `y ~ 20.8`; South-over-Stem at `y ~ -7.6..-8.0` with an orange-painted metal roof door near `x ~ -11.5` and a **vertical red-brown brick exhaust/stair shaft rising from the `12.6 m` Stem deck to `z = 16.27 m` (`~1.6 m` below the `17.9 m` F4 coping) at `x ~ -9.0..-7.5, y ~ -8.6..-7.5` with a dark overhanging top cap/louver**, verified in `2018` `0.5 m` LiDAR, `PEIRCE-P1`, and `IND-ORT-2023`; occluded by temporary scaffolding/chute in `2007` `EARCH-2617/2618`).
  2. **East Precast Wing (`x ~ -3.5..+28.5, y ~ 0.0..19.2`, coping `17.5 m`):** **SMOOTH LIGHT BUFF PRECAST PANELS** on North (`y ~ 19.2`, stepping `~1.5 m` south of the West brick bar per `EARCH-2613`, `EARCH-2621` & `lidar_fine_edges.json`), East (`x ~ 28.5`, explaining the buff precast strip seen above the main parapet in `EVENTS-PSYC-2022`), and South (`y ~ 0.0`), topped by a `~0.15 m` silver metal coping cap, windowless except **one dark double-door / louver (`~1.4 x 2.6 m`) on the South precast wall centered at `x ~ +6.5 m`** (aligned above `W3`, ~10 m east of the `x ~ -3.5` brick seam / ~8.5 m east of `x = -2.0`; `EARCH-2617`).
- **Penthouse (`x ~ -8.0..-2.0, y ~ -2.0..7.0, z ~ 20.4 m`):** confirmed **red-brown brick** with flat grey membrane roof and silver metal coping (`EARCH-2617`, `EARCH-2621`, `EARCH-2613`).

## D4. Brick-to-precast split height (`z = 2.49-2.50 m` above local grade) and upper row elevations: resolved
- `EVENTS-PSYC-2022` (`events_e_solve_fix_Z.json` with `Z_cam = 1.6 m` -> **`2.49 m`**, corroborated by **37 modular brick courses x `67.73 mm` = `2.506 m`** in `g_bottom_right.jpg`), `PEIRCE-P1`, and `EARCH-2617` prove F1 brick rises to **`z = 2.49-2.50 m` above local grade (`z = 0` model base)**, overhung `~0.12-0.18 m` by the precast spandrel casting a crisp dark shadow line. *(An earlier `2.65 m` figure included a `+0.14 m` NAVD88 east-lawn offset relative to `z0 = 189.80 m`, which should NOT be added above the flat `z = 0` `SP_Ground` plane.)*
- Upper rows above `z = 0` model grade: **F2** sloped-sill outer recess **`4.70-6.42 m`** (glass sill `~4.92 m`), **F3** outer recess **`8.86-10.60 m`** (glass sill `~9.10 m`), parapet metal cap **`13.15-13.25 m`**.

## D5. Stem East lower bays and Stem width: partial / system estimate
- `EARCH-2621` confirms Stem East upper wall is **buff precast**; lower bays are occluded by Peirce Hall, so `~5-6` modules on the `3.26 m` system over `2.65 m` brick F1 are modelled as an estimate. Raw LiDAR (`req1_verify.json`) places the 3-storey Stem at `x ~ -13.0..-2.0` (`~11.0 m` wide).

## D6. Main-block West elevation & 1-storey West wing: resolved (massing/fascia/roof) / estimate (F1 slots)
- Main-block West wall (`y > -6.5`) is **windowless red-brown brick** (`PEIRCE-P1`, `EARCH-2617`, `s7_001`).
- 1-storey West wing (`4.39 m` deck, `~4.94 m` coping) has red-brown brick walls, a `0.70 m` buff precast fascia + metal cap, **8 raised capped square roof curbs (`~0.75 x 0.75 m`, `z_top ~ 4.60-4.70 m`)** in 3 rows (`y ~ +13.0, +6.2, -1.0 m` at `x ~ -24.8` and `-15.4 m`, plus `(-31.2, -1.0)` and 2 smaller `~0.45 m` W-edge curbs at `(-34.4, +13.0/+6.2)`), and **`2x3 = 6` primary roof-drain strainers (`x ~ -29.8, -19.2 m; y ~ +16.0, +9.6, -3.5 m`)** in shallow tapered-insulation diamond crickets (`z = 4.32 m` lows vs `4.41 m` ridges, `~0.08 m` relief; `IND-ORT-2023` + `LIDAR-2018`). Tree-occluded F1 slot counts remain estimates.

## D7. Storey count & glazing-vs-slab discipline: resolved
- 4 storeys + basement (`OEP-2026`, `LIDAR-2018`). Use reflective dark-backed glass (or re-level interior slabs below the `5.06 m` and `9.24 m` glass sills) so first-pass slabs never appear across windows.

## D8. Entrances and registration of PSYC-V1 door lettering to North Main Entrance: resolved (face) / partial (leaf count)
- **PSYC-V1 (`2014-04-01 16:25:52 EDT`) is registered to the North Main Entrance (`x ~ -8.0, y ~ 24.1`), west glass panel:** its reflection shows Hovde Hall's two stepped 4-storey red-brick, limestone-base, red-tile-hipped-roof wings (`+57, +126`, NNE `~25 deg`) across the 3rd-Street angled parking and oval sign island (`IND-ORT-2023`), with single-mirror parity for a North-facing (`normal = 0 deg`) storefront recessed inside perpendicular red-brown brick jambs (`k7_006`).
- **Stem W & E vestibules (`IND-ORT-2023`):** symmetric 1-storey flat-roofed boxes (`z ~ 3.4 m`, dark membrane + metal coping, no extra overhanging canopy) with dark-bronze storefronts on outer W/E faces (`OSM`).

## D9. Wall lanterns and NE brick strip openings: resolved
- Pixel scaling on `w004` (`24.2 px/m` across the `2.21 m` solid spandrel `z = 2.50..4.71 m` at `x_px = 165`) gives the North-face bronze lantern dimensions: bottom bracket tail `z ~ 2.67 m` (`~0.17 m` above the `2.50 m` brick top), wall plate `z ~ 2.77-3.06 m`, arm `z ~ 2.89 m` (projecting `~0.38 m`), glass cage `z ~ 3.18-3.76 m` (`~0.58 m` tall x `~0.33 m` wide), top cap `z ~ 3.88 m` (`~0.55` of spandrel height; agrees within `0.08 m` of `r02`'s `2.62 / 3.22-3.84 / 3.96 m`).
- `EARCH-2621`, `EARCH-2622`, `EVENTS-PSYC-2022`, and `LIDAR-2018` confirm the `16.4 m` NE brick strip (`x = 32.38..38.86, y = 16.53..20.75`) has **2 upper recessed dark stair windows on its North face (`y = 20.75`)** and **ZERO F1 slot windows on its North, East, or South faces** (`EVENTS-PSYC-2022` & `EARCH-2621/2622` show solid windowless brick down to grade on E and S with a 3-course dark band at `2.50 m`, while N F1 abuts the walled service court; only the recessed NE corner entrance door sits in the `x = 32.38, y = 20.76..24.34` pocket).
- **NE-strip & connecting-neck (`x = 28.5..32.38, y = 16.8..19.4`) roof items (GIS local m, `EARCH-2622` + `IND-ORT-2023` + `0.5 m` LiDAR):**
  1. **Sloped galvanized exhaust/relief hood:** on the **`16.00 m` NE-strip deck**, centered at **`x = 35.2, y = 19.0 m`**, **`~1.2 x 1.2 m`** footprint, top **`z = 16.53 m`** (`~0.53 m` tall).
  2. **West bulkhead roof door:** flush metal door (`~0.9 x 2.1 m`) at **`x ~ 29.4..30.3, y ~ 16.8 m`**, facing **South (`-Y`) onto the `12.60 m` Main-block roof deck** (`threshold z = 12.60 m, head ~14.70 m`).
  3. **2 white gooseneck vent pipes:** side-by-side (`~0.15 m` dia, `~0.4 m` apart) at **`x ~ 29.3..29.9, y ~ 18.9..19.3 m`** on the **`z ~ 14.50 m` stepped NW neck shelf** (rising to `z ~ 15.2-15.3 m`, just east of F4 E `x = 28.5`).
  4. **Galvanized gooseneck ladder / step-over rail:** crosses the NE-strip west parapet at **`x = 32.38 m` (`x ~ 31.8..32.6, y ~ 17.2..17.8 m`, hoop top `z ~ 17.2 m`)** onto the `16.00 m` NE-strip deck (visible in both `EARCH-2622` and `EVENTS-PSYC-2022`).

## D10. Materials, colours, and frame finish: resolved
- **Frames were never replaced:** `EVENTS-PSYC-2022` (2022) and `PSYC-V1` (2014) prove all window and storefront frames are **dark bronze / charcoal anodized aluminium**; the white pixels in 1999 GIF `w001` were sunlit buff-precast sloped sills and side nibs around blank precast coffers.
- **Brick:** subdued dark brown-red / umber modular brick (`EVENTS-PSYC-2022` NE strip `sRGB 110,69,67`, linear `~0.15, 0.062, 0.054`, correcting `r01`'s pinker tone).
- **Precast:** two-tone exposed-aggregate buff-grey (`wide coffer strips linear ~0.48, 0.45, 0.40`; `narrow window strips ~3-5% warmer/darker tan ~0.44, 0.40, 0.35`).
- **Glass:** dark neutral-grey reflective insulated glass (sky reflection on F3, foliage reflection on F2).

## D11. LiDAR perimeter anomalies: resolved (outside-ring / below-grade features excluded)
- `EARCH-2621`, `EARCH-2622`, and `IND-ORT-2023` confirm the ~5 m return at `x = 32.4..38.8, y = 20.8..26.0` is a 1-storey walled service enclosure outside GIS FID 239 (`y = 20.75`), and `-4.2 m` at `(-22, 20)` is a below-grade service well; both excluded to preserve `no_footprint_regression` and `sp_render` grade `z = 0`.
- **South courtyard `x = -2..+7, y = -8.5..-4.5` dark ortho rectangle:** raw 2018 LiDAR (`max h = -0.16..+0.09 m` across `x = -2..+12, y = -10..-5`) and `EARCH-2617/2618` confirm this is **ground-level paving/grate + shadow (`z ~ 0.0 m`), NOT a 1-storey canopy or screen** — nothing above grade exists there.

## D12. East stair fire chimney (OEP): resolved (roof hood & vents documented)
- `EARCH-2622` (`1:1` crop) and `0.5 m` LiDAR identify the **`~1.2 x 1.2 x 0.53 m` sloped galvanized exhaust/relief hood centered at `(35.2, 19.0)` on the `16.00 m` NE east-stairwell roof (`z_top = 16.53 m`)** plus the two `~0.75 m` white gooseneck vents on the `14.50 m` neck shelf at `(29.6, 19.1)`; no taller brick chimney stack exists.

## D13. Footprint & Peirce interface: resolved
- GIS FID 239 perimeter preserved; Stem south wall (`y = -21.5..-24.3`) is party wall to Peirce Hall below `~11.5 m` (`OEP-2026` F2-F3 fire doors) with a windowless buff-precast parapet band (`~11.5-13.15 m`) above Peirce's roof (`EARCH-2617`, `IND-ORT-2023`).
