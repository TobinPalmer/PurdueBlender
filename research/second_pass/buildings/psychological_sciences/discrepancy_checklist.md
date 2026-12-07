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
  - **Main-block North (`43.0 m`, `w001`, `k7_006`, `w004`, `EARCH-2621`, `k7_005`):** **12 narrow windows + 13 blank recessed coffers/row** (`11 x 3.26 m` + wider end coffers, matching `k7_005`'s 12 black bars + 13 grey boxes and `w001`/`k7_006`'s west-end coffer before the NW corner).
  - **Stem West (`~17.8 m`, `PEIRCE-P1`):** **buff precast 2-row narrow-window + blank-coffer system** (`3` windows + `3` coffers visible north of `y~-18`; `5` narrow windows/row full length; overturns `r01` windowless-brick assumption).

## D3. NW corner and 4th-floor (animal facility) TWO-MATERIAL SPLIT & stepped north edge: resolved
- **Major resolution (`EARCH-2617`, `EARCH-2618`, `EARCH-2621`, `EARCH-2622`, `EARCH-2613`, `IND-ORT-2023`, `LIDAR-2018`):** Reconciles why `w001`/`PEIRCE-P1` showed brick on F4 West while `k7_005` cartoon and `EVENTS-PSYC-2022` showed light grey/buff precast on F4 East! F4 (`z_deck = 17.0 m`) consists of **two distinct volumes & materials**:
  1. **West Brick Bar (`x ~ -13.3..-3.5, y ~ -8.0..20.8`, coping `17.6-17.9 m`):** **FULL RED-BROWN BRICK** on all exposed walls (West flush with main-block W at NW corner — no 13.3 m recessed pier; North `x = -13.3..-3.5` at `y ~ 20.8`; South-over-Stem at `y ~ -8.0` with an orange-painted metal roof door at `x ~ -11` and cantilevered hood/louver at `x ~ -7`).
  2. **East Precast Wing (`x ~ -3.5..+28.5, y ~ 0.0..19.2`, coping `17.5 m`):** **SMOOTH LIGHT BUFF PRECAST PANELS** on North (`y ~ 19.2`, stepping `~1.5 m` south of the West brick bar per `EARCH-2613`, `EARCH-2621` & `lidar_fine_edges.json`), East (`x ~ 28.5`, explaining the buff precast strip seen above the main parapet in `EVENTS-PSYC-2022`), and South (`y ~ 0.0`), topped by a `~0.15 m` silver metal coping cap, windowless except **one dark double-door / louver (`~1.4 x 2.6 m`) on the South precast wall centered at `x ~ +6.5 m`** (aligned above `W3`, ~10 m east of the `x ~ -3.5` brick seam / ~8.5 m east of `x = -2.0`; `EARCH-2617`).
- **Penthouse (`x ~ -8.0..-2.0, y ~ -2.0..7.0, z ~ 20.4 m`):** confirmed **red-brown brick** with flat grey membrane roof and silver metal coping (`EARCH-2617`, `EARCH-2621`, `EARCH-2613`).

## D4. Brick-to-precast split height (`z ~ 2.65 m`) and upper row elevations: resolved
- `EVENTS-PSYC-2022` (`events_e_solve_fix_Z.json` + 37 brick courses), `PEIRCE-P1`, and `EARCH-2617` prove F1 brick rises to **`z ~ 2.65 m`** rel. `z0` (overhung `~0.12-0.18 m` by the precast spandrel casting a crisp dark shadow line).
- Upper rows rel. `z0`: **F2** sloped-sill outer recess `4.83-6.56 m` (glass sill `~5.06 m`), **F3** outer recess `8.99-10.72 m` (glass sill `~9.24 m`), parapet metal cap `13.15-13.25 m`.

## D5. Stem East lower bays and Stem width: partial / system estimate
- `EARCH-2621` confirms Stem East upper wall is **buff precast**; lower bays are occluded by Peirce Hall, so `~5-6` modules on the `3.26 m` system over `2.65 m` brick F1 are modelled as an estimate. Raw LiDAR (`req1_verify.json`) places the 3-storey Stem at `x ~ -13.0..-2.0` (`~11.0 m` wide).

## D6. Main-block West elevation & 1-storey West wing: resolved (massing/fascia/roof) / estimate (F1 slots)
- Main-block West wall (`y > -6.5`) is **windowless red-brown brick** (`PEIRCE-P1`, `EARCH-2617`, `s7_001`).
- 1-storey West wing (`4.4 m` deck, `~4.95 m` coping) has red-brown brick walls, a `0.70 m` buff precast fascia + metal cap, and a `2x4` grid of 8 roof-drain crickets (`IND-ORT-2023`); tree-occluded F1 slot counts remain estimates.

## D7. Storey count & glazing-vs-slab discipline: resolved
- 4 storeys + basement (`OEP-2026`, `LIDAR-2018`). Use reflective dark-backed glass (or re-level interior slabs below the `5.06 m` and `9.24 m` glass sills) so first-pass slabs never appear across windows.

## D8. Entrances and registration of PSYC-V1 door lettering to North Main Entrance: resolved (face) / partial (leaf count)
- **PSYC-V1 (`2014-04-01 16:25:52 EDT`) is registered to the North Main Entrance (`x ~ -8.0, y ~ 24.1`), west glass panel:** its reflection shows Hovde Hall's two stepped 4-storey red-brick, limestone-base, red-tile-hipped-roof wings (`+57, +126`, NNE `~25 deg`) across the 3rd-Street angled parking and oval sign island (`IND-ORT-2023`), with single-mirror parity for a North-facing (`normal = 0 deg`) storefront recessed inside perpendicular red-brown brick jambs (`k7_006`).
- **Stem W & E vestibules (`IND-ORT-2023`):** symmetric 1-storey flat-roofed boxes (`z ~ 3.4 m`, dark membrane + metal coping, no extra overhanging canopy) with dark-bronze storefronts on outer W/E faces (`OSM`).

## D9. Wall lanterns and NE brick strip openings: resolved
- Two dark-bronze wall lanterns on the North face (`w004`, `k7_006`, `k7_005`) sit **wholly on the lower precast spandrel** (`z ~ 3.1-3.9 m`) above the `2.65 m` brick split.
- `EARCH-2621` & `EARCH-2622` confirm the `16.4 m` NE brick strip has **2 recessed dark stair windows on its North face** (matching `k7_005`), windowless brick East & South faces (with a 3-course dark band at `2.65 m`), a sloped metal exhaust hood on its roof, and a west bulkhead roof door + 2 white gooseneck vents + galvanized gooseneck ladder (`EVENTS-PSYC-2022`).

## D10. Materials, colours, and frame finish: resolved
- **Frames were never replaced:** `EVENTS-PSYC-2022` (2022) and `PSYC-V1` (2014) prove all window and storefront frames are **dark bronze / charcoal anodized aluminium**; the white pixels in 1999 GIF `w001` were sunlit buff-precast sloped sills and side nibs around blank precast coffers.
- **Brick:** subdued dark brown-red / umber modular brick (`EVENTS-PSYC-2022` NE strip `sRGB 110,69,67`, linear `~0.15, 0.062, 0.054`, correcting `r01`'s pinker tone).
- **Precast:** two-tone exposed-aggregate buff-grey (`wide coffer strips linear ~0.48, 0.45, 0.40`; `narrow window strips ~3-5% warmer/darker tan ~0.44, 0.40, 0.35`).
- **Glass:** dark neutral-grey reflective insulated glass (sky reflection on F3, foliage reflection on F2).

## D11. LiDAR perimeter anomalies: resolved (outside-ring / below-grade features excluded)
- `EARCH-2621`, `EARCH-2622`, and `IND-ORT-2023` confirm the ~5 m return at `x = 32.4..38.8, y = 20.8..26.0` is a 1-storey walled service enclosure outside GIS FID 239 (`y = 20.75`), and `-4.2 m` at `(-22, 20)` is a below-grade service well; both excluded to preserve `no_footprint_regression` and `sp_render` grade `z = 0`.

## D12. East stair fire chimney (OEP): resolved (roof hood & vents documented)
- `EARCH-2622` (`1:1` crop) identifies the sloped metal exhaust/relief hood centered on the `16.0 m` NE east-stairwell roof plus two gooseneck vents beside the stair bulkhead; no taller brick chimney stack exists.

## D13. Footprint & Peirce interface: resolved
- GIS FID 239 perimeter preserved; Stem south wall (`y = -21.5..-24.3`) is party wall to Peirce Hall below `~11.5 m` (`OEP-2026` F2-F3 fire doors) with a windowless buff-precast parapet band (`~11.5-13.15 m`) above Peirce's roof (`EARCH-2617`, `IND-ORT-2023`).
