STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/lawson_hall/research_report.md: updated with closed/partially-closed status of Gaps 1–8, answers to `RESEARCH REQUEST 1`–`7`, and unobtainable West/North photo search log
- research/second_pass/buildings/lawson_hall/facade_schedule.md: brick-course-verified window/belt datums, South L2 6-window fix, North L1 (4 PW) & L3 (1 corridor window) fixes, flush north areaway grate, Commons 10×6 all-glass curtain wall (no brick parapet above), SE clear-anodized storefront & 7 risers, rooftop flues/louvers/terrace 2-rail guard, calibrated linear-RGB albedos, 5-level GIS reconciliation, and site paving map
- research/second_pass/buildings/lawson_hall/README.md: second-pass split-research synthesis and source summary
- research/second_pass/buildings/lawson_hall/coverage_matrix.md: added Gibraltar 2017, CS 2005–06 movie/dedication extracts, and 2023 native 3-inch IGIO orthophoto columns
- research/second_pass/buildings/lawson_hall/discrepancy_checklist.md: resolved items #4, #5, #8, #9, #10, #11, #13 and added resolved items #17 (South L2 / North L1 & L3 counts) and #18 (SE clear-anodized storefront colour)
- audit/lawson_hall/second_pass/reference_index.json: registered `indiana_gio_2023_ortho_3in`, `gibraltar_design_portfolio`, `cs_buildingmovie_2006`, and `cs_dedication_slideshow_2006`
- audit/lawson_hall/second_pass/sources/indiana_gio_2023_ortho_3in.jpg: 1400×1400 native 3-inch (0.0762 m/px) 2023 Indiana GIO vertical orthophoto
- audit/lawson_hall/second_pass/sources/gibraltar_design_se_2017.jpg: 1256×657 architect-of-record SE + full South-to-SW + Commons + East exterior photograph
- audit/lawson_hall/second_pass/sources/cs_2006_movie_south_frontal.jpg: 1000×599 unobstructed near-frontal South elevation + SW 1-storey vestibule stone fascia (`buildingmovie.pps`)
- audit/lawson_hall/second_pass/sources/cs_2006_movie_se_wide.jpg: 1000×500 diffuse overcast neutral-daylight SE/South/Commons/East photograph (`buildingmovie.pps`)
- audit/lawson_hall/second_pass/sources/cs_2005_movie_steel_slabs.jpg: 900×603 exposed structural steel floor slabs L1/L2/L3/roof (`buildingmovie.pps`)
- audit/lawson_hall/second_pass/sources/cs_2006_dedication_terrace_rail.jpg: 456×304 close-up of L3 Tolopka Terrace brick inner parapet, stone coping, and 2-rail silver metal guard (`LawsonBuildingDedication.pdf`)
- audit/lawson_hall/second_pass/sources/cs_2006_dedication_terrace_door.jpg: 460×306 close-up of Tolopka Terrace door/window framing and L3 cast-stone plinth (`LawsonBuildingDedication.pdf`)

Verified:
- Brick-course physical ruler on 4032×3024 `lawson_2023_commons_CC_BY_SA.jpg` (`brick_ruler_and_plans.py`, `1 course = 0.06773 m`, zero closure error over 230 courses = `15.85 m`) -> verified `L1 belt 4.07–4.88 m`, `L2 PW frame 6.43–8.07 m` (`1.64 m` = 24 courses) on `0.36 m` stone sill (`6.06–6.43 m`), `L3 bow sill ledge 9.95–10.45 m`, `coping 15.67–15.85 m`
- 4-point projective homography on `cs_2006_movie_south_frontal.jpg` + inspection of `gibraltar_design_se_2017.jpg` + `lawson_2.PDF` -> **6 × PW** on South L2 (`x = -13.42, -10.05, -6.73, -3.33, +0.08, +3.49 m`, `3.38 m` module, `1.09 m` width), South L1 stone surround `x = -10.21..+0.03 m`, South L3 bow outer chord `x = -11.27..+0.92 m`
- High-res PDF plan inspection (`plan_L1..3_north.jpg`, `plan_strip_west_N/S.png`, `plan_strip_east_N/S.png`) + aligned 2018 LiDAR point queries (`verify_swatches_and_igio.py`) + 2023 3-inch IGIO orthophoto -> North L1 has **4 × PW** (`1179` solid north wall), North L3 has **1 wide corridor window** (`3183` solid north wall), GIS north bump `x -3.0..+0.96` has 24 LiDAR points all at `z = -0.08..+0.11 m` and zero door (flush mechanical areaway grate, not 0.9 m brick landing); West mid-projection (`5.45 m`) and SW vestibule (`4.46 m`) are 1-storey; SW stair west wall has zero window symbols on L1–L3 plans
- Cross-lighting colorimetric sampling (`verify_swatches_and_igio.py`, `rectify_and_measure.py`) across sunlit `w23_commons`/`ext_storefront_steps` and diffuse overcast `cs_2006_movie_se_wide.jpg` -> SE storefront frame, mullions, and 4-light transom are uniform clear-anodized silver-grey aluminium (`lin 0.56, 0.58, 0.58`), darkened at top in sunny photos solely by the 4.2 m canopy shadow; calibrated linear-RGB brick/mortar/limestone/precast/glass values recorded in `facade_schedule.md`

Unverified:
- Street-level photography of the **West long elevation** (`x ≈ -13.3 / -15.53`) and **North end elevation** (`y ≈ 40.6`) — **unobtainable** from public unauthenticated sources. Tried: Wikimedia Commons API (`geosearch` 350 m + full-text), KartaView API (`api.kartaview.org/2.0/photo/` 150 m radius around N/W approaches -> 0 photos), Flickr search & photo pages (`49472634441` verified SE; `4062111086` PGU roof faces away; 12 staticflickr hits HTTP 403), Purdue CS news/resources (`lawson.html`, `lawson_celebration.html`, `virtual_tour.html`, `LawsonBuildingDedication.pdf` [52 images], `buildingmovie.pps` [19 images]), Purdue EHPS BEP, Purdue e-Archives (`earchives.lib.purdue.edu`), and Gibraltar Design portfolio (1 exterior SE + 6 interiors). Window sill/head heights and frame subtypes on West and North remain `E` from the East/South office vocabulary.
- Primary review `review_r01/result.json` — reviewer `11ecfda2` is still running (`result.json` not yet written at commit time).

Skipped (out of scope):
- Interior layout and room modeling (`mode: exterior_only`, brief 1.6)
- `www.kettelhut.com` (SSL self-signed certificate failure) and `maps.tippecanoe.in.gov/arcgis/rest/services` (HTTP 404)
- Asset, builder, render, and `status.json`/`HANDOFF.md` files (owned by modeler `fb59ef2e`)

Concerns:
- Do not calibrate material colours from `gibraltar_design_se_2017.jpg` (heavy architectural-photo polarizer and contrast saturation); use `w23_commons` and overcast `cs_2006_movie_se_wide.jpg`.
- Modeler WIP note (`HANDOFF.md:23`) proposed darkening the SE storefront frame/transom to dark bronze/black; sunny lower-jamb pixels (`sRGB 198,201,200` vs door stile `206,207,207`) and overcast `cs_2006_movie_se_wide.jpg` prove the entire frame + transom grid is clear-anodized silver-grey aluminium (darkened at top in sunny shots by the deep canopy shadow).

---

# Lawson Hall (`lawson_hall`, rank 26) — Ranked Exterior Evidence Gap Status

Mode: **exterior-only** (brief 1.6), **Split research mode — joining in progress** (brief 1.7).

## Gap Resolution Summary

1. **Gap 1 (`RESEARCH REQUEST 1` — West long elevation, mid-west porch, SW stair & SW vestibule): PARTIALLY CLOSED (plan/LiDAR/3in-ortho/corner-wrap verified; street photo unobtainable).**
   - Street-level photo unobtainable across public open sources (see Unverified log).
   - Verified from `lawson_1..3.PDF`, `LiDAR`, `indiana_gio_2023_ortho_3in.jpg`, `gibraltar_design_se_2017.jpg`, and `cs_2006_movie_south_frontal.jpg`: L2/L3 have **19 × PW** (`Y ≈ 38.6 − 3.13k`); L1 has **8 north + 7 south × PW** with blank core `Y 8.0..15.8`; mid-west projection (`Y 2.5..8.0, x -18.0..-13.3`) is **1-storey** (`5.45 m` coping, L2/L3 windows continuous above); **SW stair (`Y -19.36..-26.2`) has zero window marks on L1–L3 plans** (blank brick); SW 1-storey vestibule (`4.46 m`) has a **cast-stone top fascia** matching the L1 belt course and 2 exterior double-door pairs; cast-stone water table (`0–1.43 m`), L1 belt (`4.07–4.88 m`), and `15.85 m` coping wrap around the SW corner.
2. **Gap 2 (South brick face L2 window count & SW corner return): CLOSED.**
   - `gibraltar_design_se_2017.jpg`, `cs_2006_movie_south_frontal.jpg` homography, and `lawson_2.PDF` prove **6 × PW** at `x = -13.42, -10.05, -6.73, -3.33, +0.08, +3.49 m` (`3.38 m` pitch), **not 7**.
3. **Gap 3 (`RESEARCH REQUEST 2` — North end elevation, NE stair, north vestibule & low GIS bump): PARTIALLY CLOSED (counts & flush areaway proven; street photo unobtainable).**
   - `plan_L1..3_north.jpg` prove North L1 has **4 × PW** (`1183..1189` only; `1179` has no north window), L2 has **1 wide corridor window** (`x +1.0..+3.8`), and L3 has **1 wide 2-light corridor window** (`x +1.0..+4.2`; `3183` has no north window).
   - GIS bump `x -3.0..+0.96, y 40.6..42.27` is proven by 24 LiDAR points (`z = -0.08..+0.11 m`), `plan_L1_north.jpg` (zero door), and 3-inch ortho to be a **flush-at-grade (`z ≈ 0.05 m`) basement mechanical areaway grate**, not a 0.9 m brick landing with rails.
   - NE stair (`x 8.6..14.79, Y 35.5..40.55`, `0.23 m` east setback, `16.14 m` parapet) is full-height warm buff cast stone with a **confirmed full-height vertical glazed slot** on its east face and blank north wall.
4. **Gap 4 (`RESEARCH REQUEST 3` — SE main entrance storefront, canopy & steps): CLOSED.**
   - Central 2-double-door vestibule box projects `~0.65 m` ahead of 2 wide recessed single-column windows (`[sidelight | 2-leaf door | glazed center divider | 2-leaf door | sidelight]` + **4-light transom** above `3.05 m` door head); **all framing is clear-anodized silver-grey aluminium** (not dark bronze); **7 concrete risers**, **4 step rails + 1 short center landing rail**, 2 stone planters, `"2006"` cornerstone.
5. **Gap 5 (`RESEARCH REQUEST 4` — East curved Commons curtain wall, East-North L1 & projecting bay): CLOSED.**
   - Commons curtain wall has **10 curved bays (9 mullions) × 6 glass rows (5 transoms at `z ≈ 2.40, 4.70, 7.50, 10.10, 12.75 m`)** from `~0.20 m` grade curb to **`~15.45 m` silver metal top cap** (**no brick parapet above Commons glass**, **no opaque exterior spandrel bands**).
   - East-North L1 has **8 openings** on both `lawson_1.PDF` and photos (`7` wide 3-col + `1` narrower northernmost bay in `1201`).
   - The building's single high-level projecting multi-panel glazed bay is the **South L3 8×3 cantilevered bow bay** (`x = -11.27..+0.92 m`); there is no projecting bay on the east face.
6. **Gap 6 (`RESEARCH REQUEST 5` — Neutral-daylight colour calibration): CLOSED.**
   - Calibrated linear-RGB base albedos recorded in `facade_schedule.md` section 3 (`brick` median `0.22, 0.115, 0.068` russet range eliminating mauve cast; `mortar` `0.46, 0.43, 0.37`; warm cream-buff `limestone/cast stone` `0.56, 0.51, 0.41`; paler `rooftop precast` `0.58, 0.56, 0.50`; `clear-anodized aluminium` `0.56, 0.58, 0.58`; cool slate `glass` `0.04, 0.065, 0.075`).
7. **Gap 7 (`RESEARCH REQUEST 6` — Rooftop penthouse, equipment, parapets & L3 Tolopka Terrace guard): CLOSED.**
   - Native 3-inch IGIO ortho + `cs_2006_lawson-dedication4.jpg` + `w23_zoom_g` + LiDAR confirm `18.62 m` precast L4 penthouse (widening to `x -15.2` at `Y -30.5..-19.4`, enclosed black roof with no open RTU fans, **2 dark upper south louvers**, **2 cylindrical white SW boiler flues to `~19.0 m`**, `18.0 m` north overrun) and `15.08 m` charcoal main roof with 4 east diamond drainage crickets.
   - `cs_2006_dedication_terrace_rail.jpg` proves Tolopka Terrace has an inner brick parapet + limestone coping (`10.75 m`) topped by a **2-rail silver tubular metal guardrail (`11.15 m`)**.
8. **Gap 8 (`RESEARCH REQUEST 7` — Floor-to-floor heights, 5-level GIS reconciliation & site paving): CLOSED.**
   - `cs_2005_movie_steel_slabs.jpg` + brick-course datums confirm `L1 = 0.90 m`, `L2 = 5.40 ± 0.15 m`, `L3 = 10.00 ± 0.15 m`, `Roof = 15.08 m`; GIS `NUM_LEVELS=5` = `Basement + L1 + L2 + L3 + L4 Penthouse`; perimeter paving/turf/planter layout documented in `facade_schedule.md` section 3.
