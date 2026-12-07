# PSYC second pass: discrepancy checklist

Status key: **resolved** (evidence decides), **interpretation** (reasoned choice, could be wrong), **estimate** (no direct ground photo; system-consistent fill), **open** (unresolved, not modelled).

Frame and source ids match `audit/psychological_sciences/second_pass/reference_index.json`.

## D1. PSYC-V2, PEIRCE-P1 foreground and building1.jpg show Peirce Hall, while PEIRCE-P1 far-left background shows PSYC: resolved
- PSYC-V2 (2014 sign), PEIRCE-P1 center foreground (`px 176..595`), and `building1.jpg` (`k7_001`/`w006`/`w027`) show Peirce Hall's 3-storey red-brick facade with white multi-light punched windows and middle blind brick panels. White multi-light windows are excluded from PSYC.
- **New (2026-12-07 split research):** Full-size `PEIRCE-P1` (`750x499`, looking due east `~88 deg` across North University Street at Peirce Hall's west facade) captures PSYC at far left (`px 0..176`), locked geometrically by the Purdue Bell Tower spire tip at `px 165` above the stem coping: it directly shows PSYC's **Stem West face** (`x ~ -13.0`), **Main-block West brick face**, and **4th-floor West & South-over-Stem brick walls**.

## D2. Unified 3.26 m (10 ft 8 in) precast narrow-window + blank-recessed-coffer system across E, Stem-W, N and S faces: resolved
- `EVENTS-PSYC-2022` (`750x563`, Main-block East face, `19.86 m`) resolves the true upper-wall system: alternating full-height vertical precast panel strips on a **3.26 m (`10'-8"`) center-to-center module** (`events_e_solve_fix_Z.json`, RMS `0.42 px`):
  - **Narrow window-panel strip (`~0.91 m` = `3'-0"`, slightly warmer tan aggregate `sRGB 183,180,177`):** houses one narrow dark-bronze-framed window per row (`~0.68 m` outer sloped-sill recess, `~0.54 m` glass width, `~0.35 m` reveal depth).
  - **Wide spandrel-panel strip (`~2.35 m` = `7'-8"`, lighter buff-grey aggregate `sRGB 185-190`):** houses a **wide (`~2.10 m`) blank recessed precast coffer** (`~0.30-0.35 m` deep with sloped sill), **not glass**.
- **East face (`19.86 m`):** 6 narrow windows per row (`s = 2.22, 5.36, 8.64, 12.00, 15.30, 18.53 m` from SE corner), 5 wide interior coffers (`~2.10 m`), south partial coffer `Rs` (`~1.35 m`, `s = 0.51..1.86 m`), north narrow coffer `Rn` (`~0.65 m`, `s = 19.08..19.73 m`). *(Corrects an earlier 1-D foreshortened estimate of ~2.85 m module / ~1.8 m coffer.)*
- **Stem West face (`PEIRCE-P1` `px 62..175`):** directly shows the exact same buff precast two-row system (3 narrow dark windows + 3 wide blank recessed coffers visible per row north of Peirce Hall's corner, overturning `r01`'s windowless-brick assumption on Stem W).
- **North face (`43.0 m`, `w001`, `k7_006`, `w004`, `k7_005`):** re-inspection of `k7_006` (2003), `w001` (1999 dithered GIF), `w004` (two-tone vertical precast strips + deep fin reveals), and `k7_005` cartoon (**12 narrow black windows + 13 grey precast boxes** per row; `12 x 3.26 m = 39.12 m` + end bays = `43.0 m`) shows the North face uses this same narrow-window + shaded-recessed-precast-coffer module rather than wide glass panes.
- **South courtyard face (`39.3 m`, `PSYC-ORT-1` off-nadir sunlit wall band):** shows two horizontal rows of ~12 coffer/window modules over a dark F1 brick base.

## D3. NW corner and 4th-floor (animal facility) footprint & brick parapet: resolved
- `w001`, `k7_006`, `PEIRCE-P1`, and `LIDAR-2018` all show the 4th-floor brick west wall (`x ~ -13.5..-12.5`) flush with the main-block west plane (no 13.3 m recessed corner pier).
- Raw LiDAR (`req1_verify.json`) places F4 at `x ~ -13.5..28.5, y ~ 0..20.5` on the main block plus a southward extension `x ~ -14.0..-2.0, y ~ -8.5..0` over the north part of the Stem (`z_deck ~ 17.0 m`, `z_coping ~ 17.5-17.9 m`).
- `PEIRCE-P1` (`px 92..146`) confirms F4 is **red-brown brick all the way to its thin (~0.15 m) silver sheet-metal coping cap** (no light precast band on F4; the pale strip in `EVENTS-PSYC-2022` `g4_f4_left.jpg` is sky-glare-washed brick under the metal cap along the 6.9 m setback grazing ray `z > 16.66 m`), and shows a cantilevered hood/louver on the F4 south wall (`y ~ -8.0`) over the Stem roof.

## D4. Brick-to-precast split height (`z ~ 2.65 m`) and upper row elevations: resolved on E & Stem-W (applied across 3-storey precast faces)
- `EVENTS-PSYC-2022` (`events_e_solve_fix_Z.json` + brick-course count of 36-38 modular courses in `g_bottom_right.jpg`) and `PEIRCE-P1` (`px 270..300`) prove F1 brick rises to **`z ~ 2.62-2.70 m`** rel. `z0` (`~2.48 m` above east mulch at `+0.14 m`), **not 4.06 m**. The precast spandrel overhangs the brick by `~0.12-0.18 m`, casting the dark shadow line seen in `EVENTS-PSYC-2022` and `w004`.
- Upper rows rel. `z0` (`EVENTS-PSYC-2022`): F2 outer sloped-sill recess **`4.83-6.56 m`** (glass sill `~5.06 m`), F3 outer sloped-sill recess **`8.99-10.72 m`** (glass sill `~9.24 m`), parapet metal cap **`13.15-13.25 m`**.

## D5. Stem East, South courtyard F1, and NE strip East faces: estimate (constrained by system + LiDAR + ortho)
- Stem East has no ground photo; modelled with the verified `3.26 m` precast narrow-window + blank-coffer system over a `2.65 m` brick F1 base.
- Raw LiDAR (`lidar_stem_vest_p90_x_minus17_to_0`) shows the 3-storey Stem (`12.6-13.1 m`) spans **`x ~ -13.0..-2.0`** (`~11.0 m` wide), with 1-storey West (`x ~ -16.0..-13.0, y ~ -22..-16`, `z ~ 3.4-3.5 m`) and East (`x ~ -2.0..+0.5, y ~ -22..-16`, `z ~ 3.3-3.6 m`) vestibules.

## D6. Main-block West elevation & 1-storey West wing: resolved (massing/materials) / estimate (wing slot count)
- Both `s7_001` (1995) and `PEIRCE-P1` (2022 `px 0..62`) show the Main-block West wall (`y > -6.5`) is **windowless red-brown brick**.
- The 1-storey West wing (`4.4 m` deck, `~4.95 m` coping) has a brick base and `~0.7 m` light precast fascia (`s7_001`, `PSYC-ORT-1`); exact F1 slot counts remain estimates.

## D7. Storey count (4 storeys + basement): resolved
- OEP (`OEP-2026`) + LiDAR (`4.4 m` wing, `12.6 m` 3-storey deck, `17.0 m` F4 animal facility, `20.0-20.4 m` penthouse) resolve the exterior levels. If exterior glass is made reflective/semi-transmissive, interior slabs must not cross F1/F2/F3 openings.

## D8. Entrances and PSYC-V1 door lettering: partial / active analysis
- OSM locates four entrances: N main (`-8.0, 24.07`), NE (`32.92, 21.5`), W vestibule (`-15.7, -17.89`), E vestibule (`-0.55, -17.66`). `k7_006` partially glimpses the recessed N main entrance behind a parked van.
- `PSYC-V1` (2014-04-01 16:25:52 EDT) reflects Hovde Hall's red-tile hipped wings across 3rd Street / Hovde lot (NNE), pointing to a North/NE-side glazed entrance with a perpendicular brick reveal jamb on the right; exact entrance verification continues under Request 3/4.

## D9. Wall lanterns and F1 slot dimensions: resolved on E, estimate (±10%) on N
- East face (`EVENTS-PSYC-2022`): visible north-end F1 window is **`~0.48 x 1.28 m`** (`sill ~1.11 m`, head 2 brick courses below `2.65 m` precast soffit).
- North face (`w004`, `k7_006`): two dark-bronze wall lanterns sit **wholly on the precast spandrel above the `~2.65 m` brick split**; F1 brick slots sit below the `2.65 m` precast overhang.

## D10. Materials and colours: resolved from 2022/2014 daylight photos
- Two-tone architectural precast (`EVENTS-PSYC-2022`, overcast neutral daylight): wide coffer strips cool light buff-grey `sRGB (185,186,184)-(190,189,192)` (`linear ~0.49, 0.49, 0.49`), narrow window strips slightly warmer tan `sRGB (183,180,177)` (`linear ~0.47, 0.46, 0.44`); in direct sun (`PEIRCE-P1`, `w004`) warms to buff `(205,194,178)`.
- Brick (`EVENTS-PSYC-2022` NE strip `sRGB (110,69,67)`, shaded F1 `(61,49,46)`, `PSYC-V1` dark brown-red): subdued brown-red modular brick (less pink/saturated than `r01`) with light grey-buff mortar.
- Window frames (`EVENTS-PSYC-2022`, `PSYC-V1`): dark bronze/anodized charcoal aluminium; glass is dark neutral-grey reflective (`sky reflection ~180-210 sRGB` on F3 vs dark tree reflection on F2).

## D11. LiDAR perimeter anomalies: resolved (outside-ring features, not modelled)
- `east_end.jpg` and `north_strip_roof.jpg` (`z20` Esri ortho) show the ~5 m LiDAR feature at `x = 32.4..38.8, y = 21.0..26.0` is a 1-storey flat-roofed service/screen enclosure north of the NE brick strip, outside GIS FID 239 (`y = 20.75`); excluded to preserve `no_footprint_regression`.
- The `-4.2 m` return near `(-22, 20)` is a below-grade service well/areaway beside the West wing north wall; excluded per brief 1.5/1.6 `sp_render` ground plane constraint.

## D12. East stair fire chimney (OEP) & gooseneck ladder: partial
- `EVENTS-PSYC-2022` documents a galvanized gooseneck roof ladder at the NE brick strip (`x ~ 31.5, y ~ 16.0`), while no tall chimney stack exceeds the `16.4 m` NE strip / `17.6 m` F4 roof in `EVENTS-PSYC-2022` or LiDAR.

## D13. Footprint & Peirce interface: resolved
- GIS FID 239 outer perimeter kept; Stem south end (`y = -21.5..-24.3`) meets Peirce Hall's ~11.5 m roof (`PSYC-ORT-1`), leaving a solid precast parapet band above ~11.5 m and an interior party wall below (`OEP-2026` F2-F3 fire doors).
