# LWSN coverage matrix (exterior; interior out of scope under brief 1.6)

**Legend:**
- **S** = strong (clear, near-frontal or close).
- **P** = partial (oblique, distant or partly occluded).
- **–** = not covered.

| Face / feature | lawson-ext 2006 | Flickr 2018 | W23 2023 | 2024 entrance / 2020 plaza | Gibraltar 2017 | CS 2005–06 movie & ded | Flickr WSW/WNW aerials 2015 (×3, CC BY) | Plans L1–L3 | LiDAR 2018 | IGIO 2013 off-nadir & 2023 3in |
|---|---|---|---|---|---|---|---|---|---|---|
| SE pavilion front, L2 band, arch panel, cornice | S | P | P (crop d) | P | S | S (`se_wide`, `south_frontal`) | – | P | P (heights) | P |
| SE canopy, lettering, soffit | S | P | P | S (soffit, plaza) | S | S | – | P (arc) | S (5.87) | S (arc) |
| SE storefront, steps, rails, planters | S (`ext_storefront_steps`) | P | P (crop e) | S (`2024` + `2020_thirdstreet`) | S | S (overcast anodized ref) | – | P | – | S (paver grid) |
| Stone tower and cornice | P | P | S (crop c, zoom g) | – | S | S | – | P | S (17.1) | P |
| SE terrace deck and 2-rail metal guard | P | P | P | – | P | S (`terrace_rail`, `terrace_door`) | – | S (Tolopka Terrace) | P | S (pavers) |
| L3 corner window (lounge 3114 east wall) | P | S | P | – | S | S | – | S | – | – |
| South face L1 storefronts, belt, SW wrap | P | P | S (crop a) | – | S (to SW corner) | S (`south_frontal`, tree-free) | P (`23598271231` SW belt) | S | – | S (ramp/lawn) |
| South face L2 windows (6 × PW) | P | P | P (cropped west) | – | S (proves 6) | S (`south_frontal` homography) | – | S (6 offices) | – | – |
| South face L3 bow bay (8 × 3) | P | P | S (crop b) | – | S | S (`south_frontal`) | – | S | P | P |
| East face north part L1–L3 (11 PW / 8 L1) | P (far right) | S (counts) | – | – | S | P (`se_wide`) | – | S (8 L1, 11 L2/L3) | S (parapet) | S (`2013` off-nadir shows all bays) |
| Commons curtain wall & L2 atrium void (`x = +1.25`) | S | S | S (crop f) | – | S (`se_2017` + `commons_void`) | S (`se_wide`, `march3` interior) | – | S (9 mullions, void `x +1.25`) | – | S (`2013` off-nadir + `2023` curve) |
| SE brick block east face (3 stone bars) | S | S | P | – | S | S | – | P | S (16.17) | S (`2013` off-nadir 3 bars) |
| NE stair tower & east vertical glazed slot | P (edge) | P (slot visible) | – | – | P (slot visible) | P | – | S (east slot, blank N) | S (16.14) | S (`2013` + `2023` 0.23m setback) |
| North face, vestibule & flush areaway grate | – | – | – | – | – | – | P (`23053681713` NW corner & N parapet coping) | S (4 L1, 1 L2, 1 L3; no door at bump) | S (grate 0.0m, vest 4.51m) | S (roof/plaza) |
| West face (19×PW L2/L3), 1-storey porch, SW blank wall & vestibule | – | – | – | – | P (SW belt wrap) | P (SW vest stone fascia) | **S** (`23598271231`, `23053681713`, `23053682113`: 19 PW+sills, belt, porch, blank SW stair, SW vest) | S (19 L2/L3, 8+7 L1, blank SW stair) | S (porch 5.45m, SW 4.46m) | S (roofs/walks) |
| Roof membrane, precast penthouse, flues, overrun, 4+1 crickets | – | – | P (zoom g, h) | – | – | S (`dedication4` louvers/flues, `steel_slabs`) | **S** (precast W/N walls, overrun, dark membrane) | – | S (18.62 / 18.0 / 15.08) | **S** (`2005/2013/2018/2023`: 4 east + 1 south crickets, 2 flues) |
| Parapet coping and lightning rods | P | P | S (zoom h) | – | S | S | S (W & N metal coping) | – | S | S |

**Remaining unobtainable gaps & dated exhausted-source register (updated 2026-12-08):**
- **West elevation & SW block west wall are now photographically verified (`P` + `M`)** by three CC BY 2.0 oblique aerials (`flickr_wenyuzhang_23598271231_wsw_close_2015.jpg`, `23053681713`, `23053682113`); only close ground-level mullion/door-stile profiles of the 1-storey West porch and SW vestibule remain `E`.
- **North elevation below parapet (`y = 40.6`):** No public street-level or N-to-S low-oblique photograph exists in unauthenticated open sources. Exhaustive search completed `2026-12-07`–`2026-12-08` across **13 repositories/viewers**: (1) Wikimedia Commons API (`geosearch` 350 m + categories + File search), (2) Mapillary (`mapillary.com/app` HTTP 400; `graph.mapillary.com` requires API token prohibited by brief §6), (3) KartaView API (`api.kartaview.org/2.0/photo/` 150 m radius at N & W -> `0` photos), (4) OpenAerialMap API (`bbox` -> `0` results), (5) Purdue Virtual Tour & Concept3D Campus Map (`youvisit` 404, `admissions/virtualtour.php` `0` Lawson hits, `api.concept3d.com` `map=1822` `0` exterior LWSN photos, `events.purdue.edu` 404), (6) YouTube official/campus videos (`E8x-5oSm1_s` CS Tour full storyboard inspected, `ef_yfmxK79Q` drone tour, `fIwhGmwMK7E` 4K walk -> SE/interiors/terrace only), (7) Purdue Libraries e-Archives CONTENTdm API (`pbuildings/2753–2754` = SE & interior only), (8) Purdue CS & Purdue News 2004–2024 archives (`buildingmovie.pps` 19 imgs, `LawsonBuildingDedication.pdf` 52 imgs, `2020` Third St release), (9) Purdue Exponent (`0` N/W facade photos), (10) Architect/contractor portfolios (Gibraltar Design `8` photos = SE + `7` interiors; REA `9` Third St Greenway renders west of Russell St; Sasaki `3` Krach photos; CE Solutions `1` PGU photo facing NE; Kettelhut SSL invalid cert), (11) Flickr (`37` Purdue aerial/Lawson/Armory/train photos inspected; Wenyu Zhang's NNE Ross-Ade shot `23654649656` crops east of University St outside Lawson), (12) Indiana GIO (`44` services, `2005–2023` orthos), and (13) sibling repo dossiers (`armory` `gsv_*` excluded per brief §6 no-GSV rule; `beering_hall` drone photos face Beering). North wall opening counts (`4 × L1 PW`, `1 × L2`, `1 × L3`), `4.51 m` North vestibule, `0.05 m` flush mechanical grate (`x -3.0..+0.96`), `16.14 m` NE stone stair return, and NW brick parapet (`23053681713`) are verified by `lawson_1..3.PDF`, `LiDAR`, and IGIO orthophotos; window heights/frames follow the verified East/South/West `PW` vocabulary (`E`).
