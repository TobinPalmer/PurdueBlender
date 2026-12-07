# Lawson Computer Science Building (LWSN): exterior facade schedule

Second pass, Rossen batch, exterior-only mode (brief 1.6). Written 2026-12-07.

**Frame.** Local metres: +X east, +Y north, origin at the manifest placement origin (campus -282.5, 44.0).
**Footprint.** GIS ring `modular/buildings/target_buildings_gis.json["LWSN"]`.
**Heights.** All heights are above local grade z0 = 189.405 m NAVD88, from Indiana LiDAR tile in2018_29951885_12, aligned to the GIS (shift dx -2.50, dy -0.50, IoU 0.959).
**Status labels.** **M** = measured (GIS, LiDAR, plan scaling). **P** = read from photos (proportional reading, ±0.3 m). **E** = estimate (no direct evidence; plausible for the type and era and consistent with the other faces).

## 1. Levels, 5-level reconciliation, and envelope

**GIS `NUM_LEVELS=5` reconciliation** (confirmed via Purdue CS facility overview and Gibraltar Design portfolio):
1. **Basement (`B`):** fully below grade (labs, 2 lecture rooms, south mechanical room; poured concrete foundation visible in `cs_2005_movie_steel_slabs.jpg`). Out of scope under `sp_render` ground rule.
2. **First Floor (`L1`):** main public level (`0.90 m`), Kurz Lobby, 2-storey Commons `1130`, lecture room `1142`, Port Café `1114`, faculty offices; SE, SW, West-porch, and North entrances.
3. **Second Floor (`L2`):** offices, labs, upper Commons atrium void.
4. **Third Floor (`L3`):** offices, labs, meeting rooms `3102A/B` (bow bay), Lounge `3114`, **Tolopka Terrace**.
5. **Fourth Floor (`L4`):** unoccupied rooftop **mechanical equipment penthouse** (`15.08–18.62 m`).

| Item | Value (m above z0) | Status & Evidence |
|---|---|---|
| Grade (plaza and sidewalk) | 0.00 | M (LiDAR ground plane `189.405 m` NAVD88) |
| L1 finished floor | 0.90 | P/M (7 risers × ~0.13 m at SE steps in `ext_storefront_steps` + steel frame `cs_2005_movie_steel_slabs.jpg`) |
| L2 finished floor | 5.40 ± 0.15 (`5.10–5.50` clears all windows) | P (`cs_2005_movie_steel_slabs.jpg` steel girder `0.85 m` below `6.43 m` L2 window sill and `1.30 m` above `4.07 m` L1 window head) |
| L3 finished floor | 10.00 ± 0.15 | M/P (`LiDAR` Tolopka Terrace `10.32 m` p10 incl. pedestal pavers + `cs_2005_movie_steel_slabs.jpg` girder beneath bow ledge) |
| Main roof membrane deck | 15.04–15.13 (`15.08` mean) | M (`LiDAR`; charcoal EPDM/TPO with 4 diamond drainage crickets on east half in `indiana_gio_2023_ortho_3in.jpg`) |
| Typical brick parapet coping top | 15.85 (`0.18 m` metal cap over `15.67 m` brick) | M (`LiDAR` 15.76–15.87) + P (`w23` brick-course count: 230 modular courses × `0.06773 m`) |
| North-east stair & SE brick block parapet | 16.10–16.20 | M (`LiDAR` `16.14` NE, `16.17` SE) |
| Commons curtain-wall metal top cap | 15.45 (no brick parapet above glass) | P (`gibraltar_design_se_2017.jpg`, `purdue_news_2006_lawson-ext.jpg`, `w23_crop_f`) |
| Raised rooftop penthouse (`L4` mechanical) | top 18.62 (cap `18.25–18.62`); main bar `x -11.5..+2.5, Y -19.4..+27.5`, south L-leg widening to `x -15.2` over `Y -30.5..-19.4` | M (`LiDAR` + `indiana_gio_2023_ortho_3in.jpg`); 2 dark upper louvers on south wall (`cs_2006_lawson-dedication4.jpg`); 2 white cylindrical boiler flues at `x ≈ -12.5, Y ≈ -26.5 & -28.0` to `~19.0 m` (`indiana_gio_2023_ortho_3in.jpg`, `LiDAR` max `18.90 m`) |
| North elevator/stair overrun | top 18.00; `x -7.5..-1.5, Y 27.5..32.0` | M (`LiDAR` + `indiana_gio_2023_ortho_3in.jpg`) |
| SE stone tower | top 17.10 incl. `~1.1 m` moulded cornice; 6.0 m wide diagonal face | M (`LiDAR`) / P |
| SE Tolopka Terrace deck & guard | deck ~10.05; inner brick parapet + stone coping `10.75`; 2-rail silver pipe guardrail top `11.15` | M (`LiDAR`) + P (`cs_2006_dedication_terrace_rail.jpg`) |
| SE entrance canopy | fascia `4.60–5.87` (`1.27 m` deep) | M (`LiDAR` `5.87`) + P |
| West 1-storey porch roof | coping top `5.45` (deck `5.30`); `x -18.0..-13.3, Y 2.5..8.0` | M (`LiDAR` p50 `5.45`, `indiana_gio_2023_ortho_3in.jpg`) |
| SW 1-storey vestibule roof | coping top `4.46` (cast-stone fascia matching L1 belt); `x -17.1..-15.53, Y -33.6..-26.2` | M (`LiDAR` p50 `4.46`, `lawson_1.PDF`) + P (`cs_2006_movie_south_frontal.jpg` left edge) |
| North 1-storey vestibule roof | coping top `4.51`; `x 4.6..7.8, Y 40.6..42.1` | M (`LiDAR` p50 `4.51`, `lawson_1.PDF`) |
| North flush areaway grate (GIS bump) | `z = 0.00..0.08` (flush at grade; **not** a 0.9 m brick landing) | M (`LiDAR` 24 pts `-0.08..+0.11 m`; `lawson_1.PDF` shows office windows, zero door) |

**Wall build-up (brick elevations — brick-course physical ruler verified on 4032×3024 `w23_commons`, 1 course = `0.06773 m`).**
- Warm buff cast-stone water table from `z = 0.00` to `1.43 m` (`~1.20 m` along East-North sidewalk grade). Wraps around the SW corner (`gibraltar_design_se_2017.jpg`).
- Warm russet red-brown running-bond brick (`course = 0.06773 m`) with warm buff-grey mortar up to `15.67 m`.
- Warm buff cast-stone belt course at top of L1: **`z = 4.07–4.88 m`** (`12 brick courses = 0.81 m` tall), wrapping around the SW corner and aligning with Commons Transom #2.
- Off-white / light silver-grey painted metal parapet coping **`z = 15.67–15.85 m`** (`0.18 m` tall, small drip overhang), wrapping all brick parapets.
- Lightning-rod air terminals spaced along parapets, penthouse cap, and stone tower (`w23_zoom_g`, `w23_zoom_h`).
- No stone belt courses between L2 and L3 (`cs_2006_movie_south_frontal.jpg`, `gibraltar_design_se_2017.jpg`).

## 2. Window and opening schedule

Standard punched window, type **PW** (brick-course verified on `w23_commons` + homography on `cs_2006_movie_south_frontal.jpg`):
- **Clear-anodized silver-grey aluminium frame:** **`1.09 m` wide × `1.64 m` tall** (`24 brick courses`; ~`0.07 m` frame width, glass recessed `~0.15 m`);
- **Cast-stone sill block beneath frame:** **`0.36 m` tall** (`5.5 brick courses`), `1.19 m` wide (`0.05 m` projection past jambs each side);
- **Total masonry opening (sill bottom to lintel head):** **`2.00 m`** (`29.5–30 brick courses`).
- **Vertical datum on brick faces:**
  - **L2 PW:** stone sill `6.06–6.43 m`, aluminium window frame **`6.43–8.07 m`** (`P/M` brick-course ruler on `w23_commons`).
  - **L3 PW (east & west wings):** aligned with L3 bow vision zone — stone sill `10.75–11.11 m`, aluminium window frame **`11.11–12.75 m`** (`P`: `ext_east_face_far_right.jpg`, `gibraltar_design_se_2017.jpg`).

### East face, north part (`x ≈ 14.94–15.01, Y -0.73..35.5`)
| Floor | Openings | Positions | Status & Evidence |
|---|---|---|---|
| L3 | **11 × PW**, sill block `10.75–11.11`, frame `11.11–12.75` | `Y = 32.6 − 3.1k, k = 0..10` (`32.6 … 1.6`), slight wider pier before northernmost two (`3154G/F`) | M (`lawson_3.PDF` 11 offices) + P (`flickr`, `gibraltar`, `ext_east_face_far_right`) |
| L2 | **11 × PW**, sill block `6.06–6.43`, frame `6.43–8.07`, aligned with L3 | same `Y` centres | M (`lawson_2.PDF`) + P (`flickr`, `gibraltar`) |
| L1 | **8 tall storefront windows** (`7 × 3-column wide` ~`2.8 m` + `1 narrower northernmost bay` ~`1.8 m` in `1201`); sill `~1.0` (stone water table), head `4.07` (under belt course); transom bar at `3.25`; cast-stone jamb surrounds with brick piers between | `4.57 m` module across `1142` lecture hall and `1211..1201` (`Y ≈ 33.4` southwards; exterior mullions run on structural bay grid independent of interior office partitions) | M (`lawson_1.PDF` shows all 8 exterior window marks) + P (`flickr_east_face`, `gibraltar_design_se_2017`, `ext_east_face_far_right`) |

### NE stair tower (`x 8.6..14.79, Y 35.5..40.55`)
- Warm buff cast-stone cladding full height (`0..16.14 m`), set back `0.23 m` west from the east brick face at `Y = 35.5`, wrapping the NE corner onto the north stair wall (`x 8.6..14.79`).
- **East face opening (confirmed P + M):** **1 continuous full-height vertical glazed slot** (`~1.3 m` wide, `z ≈ 1.0..13.5 m`, dark glass in silver aluminium frame), proven by `lawson_1..3.PDF` east stair wall window marks AND `flickr_east_face.jpg`, `gibraltar_design_se_2017.jpg`, and `ext_east_face_far_right.jpg`. North wall of NE stair is solid blank stone/masonry (`plan_L1..3_north.jpg`).

### East curved Commons curtain wall (`x 14.94 → 16.96 → 14.91, Y -0.73..-19.59`)
- **Vertical divisions:** **10 curved glass bays (9 interior vertical mullions)** at ~`1.98 m` arc spacing between silver jamb channels (`M`: 9 mullion ticks on `lawson_1..3.PDF` `plan_strip_east_S.png`; `P`: confirmed in `cs_2006_building-update-march3.jpg` interior and `gibraltar_design_se_2017.jpg` / `flickr_se_block_commons.jpg` exterior).
- **Horizontal divisions:** **6 tall glass rows separated by 5 thin silver horizontal transoms**, running continuously from a low grade curb (`z ≈ 0.20 m`) all the way to a **thin silver metal roof cap (`z ≈ 15.45 m`)**:
  - Row 1: `0.20–2.40 m` (pedestrian/door-head height; dark spandrel backing behind `0.90 m` L1 slab edge inside)
  - Row 2: `2.40–4.70 m` (Transom #2 at `4.70 m` aligns flush with top of L1 cast-stone belt course on both adjacent brick wings)
  - Row 3: `4.70–7.50 m` (Transom #3 aligns with middle stone bar on SE brick block)
  - Row 4: `7.50–10.10 m` (Transom #4 aligns with L3 floor slab / top of 2-storey Commons ceiling visible inside)
  - Row 5: `10.10–12.75 m` (Transom #5 aligns with L3 window heads and top stone bar on SE brick block)
  - Row 6: `12.75–15.45 m` (roof-parapet dark glass row capped directly by `~0.18 m` silver metal coping at `15.45 m`).
- **Corrections vs r01:** **NO brick parapet above the Commons glass**, **NO opaque metal/stone exterior spandrel bands**, and sill is at **`~0.20 m` grade curb** (not `0.95 m`). (`P`: `gibraltar_design_se_2017.jpg`, `purdue_news_2006_lawson-ext.jpg`, `w23_crop_f`, `cs_2006_movie_se_wide.jpg`.)

### SE brick block, east face (`x 14.66, Y -33.9..-19.6`)
- Red-brown brick with cast-stone water table (`0..1.2 m`), L1 cast-stone belt course (`4.07–4.88 m`), **3 horizontal flush cast-stone accent bars** aligned roughly with Commons Transoms #2/#3/#5 (`z ≈ 6.3, 9.4, 12.5 m`), and metal parapet coping at `16.17 m` (`P`: `gibraltar_design_se_2017.jpg`, `flickr_se_block_commons.jpg`).

### SE corner, ashlar pavilion, storefront, canopy, and steps
- **Pavilion (`L1–L2`, warm buff limestone/ashlar):** Flat 45° front face (`8.6 m` wide at `n = 2.87`), angled side cheeks continuing to south (`x = 6.19`) and east (`y = -33.89`) wedge tips (`M/P`). Carved `"2006"` cornerstone at base of east ashlar pier (`ext_storefront_steps.jpg`).
- **L2 front & cheeks:** **8-light ribbon window** (`7.2 m` wide, `z ≈ 6.35–7.85 m`, clear-anodized silver mullions, vertical blinds) beneath a recessed **segmental-arch stone panel** (`crown ~8.8 m`); **1 narrow punched window** (`1 light`) on each angled side cheek (`P`).
- **L1 storefront geometry (`ext_storefront_steps.jpg`, `purdue_science_2024_entrance.jpg`, `cs_2006_movie_se_wide.jpg`):**
  - **Central projecting vestibule box** (projects `~0.65 m` forward of two recessed flanking wide windows, with narrow glazed side-return cheeks): front face contains `[left narrow sidelight | left double-door pair | narrow glazed center mullion bay | right double-door pair | right narrow sidelight]`, horizontal pushbar/mid-rail at `~1.0 m`, door-head rail at `~3.05 m` (`2.15 m` above `0.90 m` landing), and **4 equal horizontal transom lights** (`z ≈ 3.05–4.15 m`) above.
  - **Flanking recessed windows (left & right):** 1 wide single-column vision pane above a low knee-rail (`~0.75 m` above landing) + bottom glass panel, recessed flush with the ashlar cheek piers (each pier carries 1 cylindrical silver-grey wall sconce).
  - **Frame & door colour (verified in sunny `ext_storefront_steps.jpg` + overcast `cs_2006_movie_se_wide.jpg`):** **ALL storefront framing, jambs, transom bars, and mullions are clear-anodized / matte silver-grey aluminium** (`sunlit linear RGB ≈ 0.57, 0.58, 0.58`), **NOT dark bronze/black** (the upper transom appears dark in sunny photos solely because of the 4.5 m deep canopy shadow). The 4 door leaves have wide (`~0.13 m`) stiles and `~0.25 m` bottom rails in bright clear/white-anodized aluminium (`linear RGB ≈ 0.62, 0.62, 0.62`) with vertical tubular pulls.
- **Convex canopy:** Warm buff cast-stone/limestone fascia (`z = 4.60–5.87 m`, `R ≈ 7.7 m`, projecting ~`4.2 m` past storefront), light grey-buff flat soffit with **6 recessed circular downlights**, and brushed stainless/silver raised block letters **`LAWSON COMPUTER SCIENCE BUILDING`** (`P`).
- **Steps, rails, and planters:** **7 concrete risers** (`6 treads + top landing`, rising `0.90 m`), flanked by cast-stone cheek walls and **2 trapezoidal planted stone planter boxes** (`z ≈ 0.55–1.05 m`). **4 full-flight silver pipe handrails** (left cheek, left-center double-loop, right-center double-loop, right cheek) **plus 1 short center U-loop divider rail** on the top landing between the two door pairs (`ext_storefront_steps.jpg`).

### L3 around SE Tolopka Terrace (`cs_2006_dedication_terrace_rail.jpg`, `terrace_door.jpg`, `gibraltar_design_se_2017.jpg`)
- **Terrace guard:** Above the pavilion's projecting moulded limestone cornice (`z ≈ 10.1–10.75 m`), the inner parapet face is red-brown brick with a flat buff limestone coping (`z ≈ 10.75 m`), topped by a **2-rail silver/grey tubular metal guardrail** on posts (`top at z ≈ 11.15 m`).
- **Lounge `3114` east wall (`x ≈ 4.9, Y -42.3..-36.7`):** **4 columns × 2 rows** silver-framed window (`sill ~10.9, head ~13.7 m`); brick wall meets terrace pavers on a `~0.25 m` cast-stone plinth band.
- **SE stone tower (`top 17.10 m`):** Warm buff ashlar panels (`4 columns × 3 courses` above opening), deep classical moulded cornice, **6-light transom over glazed terrace door + sidelights** (`~3.6 m` wide, silver aluminium frame) flanked by 2 silver sconces.

### South brick face (`y ≈ -42.5, x -15.55..+6.19`) — Measured by 4-corner homography + brick-course ruler
- **L3 cantilevered bow bay** (`3102A/B`, **this is the building's single high-level projecting multi-panel glazed bay**):
  - Outer chord **`x = -11.27 .. +0.92 m`** (`12.19 m` span; plan arc projects `~0.3 m` at ends to `~1.2 m` at center);
  - **8 curved panels × 3 rows** in silver clear-anodized aluminium frames: bottom opaque dark blue-grey spandrel glass (`10.45–11.28 m`), tall middle vision glass with vertical blinds (`11.28–13.45 m`), upper vision row (`13.45–14.50 m`);
  - Curved warm buff cast-stone sill ledge (`9.95–10.45 m`); `20` courses (`1.35 m`) of brick above bow head to metal coping (`15.85 m`). (`P/M`: `gibraltar_design_se_2017.jpg`, `cs_2006_movie_south_frontal.jpg`, `w23_commons`.)
- **L2 punched windows (CORRECTED COUNT = 6 × PW, NOT 7):**
  - **6 × PW** (1 per office `2116N..2116H` on `lawson_2.PDF`, confirmed all the way to the SW corner in `gibraltar_design_se_2017.jpg` and `cs_2006_movie_south_frontal.jpg`);
  - Measured centres (west → east): **`x = -13.42, -10.05, -6.73, -3.33, +0.08, +3.49 m`** (`3.38 m` module, `1.09 m` frame width, `z = 6.43–8.07 m` frame on `6.06–6.43 m` stone sill). Corner brick piers: `1.58 m` at SW, `2.15 m` at SE.
- **L1 storefronts, belt & ramp:**
  - Cast-stone surround zone **`x = -10.21 .. +0.03 m`** holding **2 × (3-column × 3-row) storefront windows**: west window **`x = -9.53 .. -6.33 m`** (`3.20 m`), central stone pier `-6.33..-4.90 m`, east window **`x = -4.90 .. -1.70 m`** (`3.20 m`); head `4.07 m` (`transom 3.25–4.07 m`, vision `1.45–3.25 m`, low sill panel above ramp);
  - Cast-stone water table `0.00–1.43 m` and belt course `4.07–4.88 m` (both wrap around SW corner); **3 silver hooded wall sconces** mounted 2 brick courses above the belt (`z ≈ 5.05 m`) at `x ≈ -12.8, -5.6, +2.8 m`;
  - Concrete accessible ramp with silver double-pipe rails on both sides rising west → east along the face to the SE landing.

### West face (`x ≈ -13.3, Y -19.36..40.6`) and SW block (`x -15.53, Y -42.5..-19.36`)
*Coverage note:* Street-level West elevation photography remains **unobtainable** in public open repositories (Wikimedia Commons, Flickr, KartaView, Purdue CS/news/archives, and SSL-gated Kettelhut checked 2026-12-07). Geometry is constrained by `lawson_1..3.PDF`, `LiDAR`, `indiana_gio_2023_ortho_3in.jpg`, and SW corner wrap in `gibraltar_design_se_2017.jpg` / `cs_2006_movie_south_frontal.jpg`:
- **L2 & L3 (`Y -19.36..40.61`, `59.97 m`):** **19 × PW per floor**, centres `Y ≈ 38.6 − 3.13k, k = 0..18` (`38.6 … -17.7 m`, `M` plan marks / `E` PW `1.09 × 1.64 m` type matching east & south offices; window sills `6.06/6.43` and `10.75/11.11 m`).
- **Mid-west projection (`Y 2.5..8.0, x -18.0..-13.3`):** **Proven 1-storey flat-roofed porch/canopy** (`LiDAR` coping top `5.45 m`, charcoal membrane roof in `indiana_gio_2023_ortho_3in.jpg`; L2 & L3 windows #12–#13 run continuously on the main `x = -13.3` wall above it). L1 has **1 pair of double glass entrance doors** (`Y ≈ 5.3–7.5 m`) and support piers (`M` plan + LiDAR / `E` pier detail).
- **L1 windows & blank bay:**
  - North office run (`1179..1165`): **8 × PW** at `Y ≈ 39.1, 36.3, 33.4, 30.3, 27.3, 24.4, 21.4, 17.8` (`sill ~1.6, head 4.07 m`; `M` plan / `E` height);
  - Service/copy core (`Y 8.0..15.8`, `1155`): **solid blank brick** (`0` openings on `lawson_1.PDF`);
  - South office run (`1147B..1123H`): **7 × PW** at `Y ≈ 2.4, -1.0, -4.4, -7.3, -10.4, -13.4, -16.2` (`M` plan / `E` height).
  - Note: a green pad-mounted utility transformer/enclosure sits detached in the landscape bed at `x -18..-14, Y -16..-12.5` (`LiDAR z = 3.16 m`, `indiana_gio_2023_ortho_3in.jpg`) — campus site equipment, not part of the building shell.
- **SW block west face (`x = -15.53, Y -42.5..-19.36`):**
  - **SW stair (`Y -19.36..-26.2`) & south-west classroom/meeting wall (`Y -33.6..-42.5`):** **Solid blank brick on L1, L2, and L3** (`lawson_1..3.PDF` `plan_strip_west_S.png` draws continuous solid double-line wall with **zero window marks** on the SW stair, unlike the NE stair; cast-stone water table `0–1.43 m`, L1 belt course `4.07–4.88 m`, and `15.85 m` metal coping wrap from South face as seen in `gibraltar_design_se_2017.jpg`).
  - **SW 1-storey Entrance Vestibule (`Y -26.2..-33.6`, projecting west to `x = -17.1`, roof `4.46 m`):** Cast-stone top fascia aligning with L1 belt course (`cs_2006_movie_south_frontal.jpg` far left); **2 pairs of exterior double doors** on west face (`north pair` = SW stair exit, `south pair` = corridor airlock; `M` `lawson_1.PDF`).

### North face (`y ≈ 40.6, x -13.21..+14.79`)
*Coverage note:* Street-level North elevation photography remains **unobtainable** in public open sources; constrained by high-res `plan_L1..3_north.jpg`, `LiDAR`, and `indiana_gio_2023_ortho_3in.jpg`:
- **L1 (`plan_L1_north.jpg` — CORRECTED COUNT = 4 × PW + Vestibule):**
  - **4 × PW** for offices `1183, 1185, 1187, 1189` at **`x = -5.45, -2.41, +0.57, +3.54 m`** (`sill ~1.6, head 4.07 m`). **Corner office `1179` (`x -13.2..-9.7`) has NO north window** on `lawson_1.PDF` (solid north brick wall; its window is on the west face).
  - **North 1-storey Entrance Vestibule (`x +4.6..+7.8`, projecting to `y = 42.1`, roof `4.51 m`):** Glazed vestibule with cast-stone fascia and **1 pair of exterior double doors** on north face (`M` plan + LiDAR).
  - **GIS low north projection (`x -3.0..+0.96, y 40.6..42.27`):** **Flush-at-grade (`z = 0.00..0.08 m`) concrete-curbed steel mechanical areaway grate** (`LiDAR` all 24 returns `-0.08..+0.11 m`; `plan_L1_north.jpg` shows solid office wall with windows and **zero exit door** — remove the 0.9 m raised brick landing and handrails).
- **L2 (`plan_L2_north.jpg`):** **1 wide corridor window** (`x ≈ +1.0..+3.8 m`, `2 lights`, `z = 6.43–8.07 m`); remainder of north wall (`-13.2..+1.0` and `+3.8..+14.79`) is solid blank wall (`M` plan).
- **L3 (`plan_L3_north.jpg` — CORRECTED COUNT = 1 wide corridor window only):** **1 wide 2-light corridor window** (`x ≈ +1.0..+4.2 m`, `z = 11.11–12.75 m`). **NW office `3183` has NO north window** on `lawson_3.PDF` (solid north wall; remove the extra `x = -9.9` pair).
- **Corner material transitions:** NE corner (`x +8.6..+14.79`) wraps the full-height **warm buff cast-stone NE stair tower** (`parapet 16.14 m`) to the east jamb of the North Vestibule; from `x +4.6` westward to the NW corner (`x = -13.21`), the north wall is **red-brown brick** with continuous cast-stone water table, L1 stone belt course, and `15.86–16.07 m` metal parapet coping (`M/P` consistent with SW corner).

## 3. Calibrated exterior materials, colours, and perimeter ground

Cross-calibrated across neutral winter sunlight (`w23_commons` 4032×3024, separating individual brick faces from mortar joints on `w23_zoom_h`), sunny SE close-ups (`purdue_news_2006_lawson-ext.jpg`), and diffuse overcast sky (`cs_2006_movie_se_wide.jpg`). *Note: photographic linear-RGB albedo estimates for Cycles procedural shaders, normalized against sunlit concrete steps (`lin ~0.40`); do not calibrate colours from `gibraltar_design_se_2017.jpg`, which has heavy polarizing/saturation grading.*

| Material | Calibrated Linear RGB (Base Albedo) | Notes & Evidence |
|---|---|---|
| Running-bond brick | Median **`(0.22, 0.115, 0.068)`**; per-brick range **`(0.13, 0.065, 0.035)`** (dark brown headers) to **`(0.28, 0.145, 0.085)`** (warm russet stretchers) | Keep `G/B ≈ 1.7–1.8` and `R/G ≈ 1.9` so brick reads warm earthy russet-brown, eliminating r01's mauve/crimson cast (`w23_zoom_h` pixel-separated bricks + `cs_2006_movie_se_wide.jpg`) |
| Mortar joints | **`(0.46, 0.43, 0.37)`** | Warm buff-grey mortar (`w23_zoom_h`); avoid cool blue-grey mortar |
| Limestone / cast stone (pavilion ashlar, canopy, tower, water table, belt, sills, bow ledge) | **`(0.56, 0.51, 0.41)`** (`±6%` per-panel ashlar variation) | Distinctly **warm cream-buff / tan**, not white (`w23_crop_b`, `ext_storefront_steps`, `cs_2006_movie_se_wide`) |
| Rooftop precast penthouse (`L4`) | **`(0.58, 0.56, 0.50)`**; recessed louver panels **`(0.16, 0.17, 0.18)`** | Slightly paler/cooler cream-grey architectural precast than the warm limestone below (`w23_zoom_g`, `cs_2006_lawson-dedication4.jpg`) |
| Parapet metal coping | **`(0.64, 0.64, 0.61)`**, roughness `0.35` | Off-white / light neutral grey Kynar metal (`w23_zoom_h`) |
| Storefront, curtain-wall & PW frames | Clear-anodized silver-grey **`(0.56, 0.58, 0.58)`** (metallic `0.35–0.45`, roughness `0.32`); SE door leaves **`(0.62, 0.62, 0.62)`** | **Uniform clear-anodized aluminium** across PW, bow bay, Commons mullions, AND full SE storefront/transoms (`ext_storefront_steps.jpg`, `cs_2006_movie_se_wide.jpg`) |
| Vision glass (Commons, bow, PW, storefront) | Base/tint **`(0.04, 0.065, 0.075)`** (cool slate blue-green-grey), `IOR 1.52`, roughness `0.03–0.05`, partial transmission over dark interior / cream blinds `(0.55, 0.53, 0.47)` | Reflects sky/trees at grazing angles (`Commons`, `bow` top) while faintly showing blinds/ceilings straight-on (`w23`, `cs_2006_movie_se_wide`). Bow bottom spandrel row (`10.45–11.28 m`) is opaque **`(0.055, 0.075, 0.082)`** |
| Roof membrane | **`(0.025, 0.026, 0.028)`**, roughness `0.75` | Charcoal/black EPDM on main roof (`15.08 m`), penthouse roof, and vestibule roofs (`indiana_gio_2023_ortho_3in.jpg`) |
| Site ground & paving (`RESEARCH REQUEST 7`) | Red-brown clay plaza pavers **`(0.16, 0.09, 0.065)`** with light grey concrete radial/concentric grid bands **`(0.42, 0.40, 0.35)`**; turf lawn **`(0.06, 0.13, 0.04)`** | **SE corner:** radial/arc red paver fan on ~3 m concrete band grid + 2 raised stone planters (`cs_2006_lawson-dedication4.jpg`, `w23_commons`). **South:** green turf lawn rectangle between Third St walk and concrete ramp. **East:** concrete sidewalk + turf parkway strip along University St. **West:** N–S asphalt/concrete service drive (`x < -18`), mulched tree bed + concrete porch/SW-vestibule walks (`indiana_gio_2023_ortho_3in.jpg`). **North:** wide concrete entrance plaza/walk + flush grate at `x -3..0.96`. |
